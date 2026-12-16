#!/usr/bin/env python3
"""Synthetic smartwatch recordings for the PulseLens simulation tests.

Writes realistic single-lead ECGs in the formats the real watches produce, plus hard cases
that the app's signal-quality check must reject, and a manifest with what each file should give.

  python3 tests/sim/watchsim.py OUTDIR

OUTDIR/apple/*.csv      Apple Health "Export All Health Data" ECG files (electrocardiograms/ecg_*.csv):
                        metadata header, 512 Hz, microvolts, one sample per line.
OUTDIR/samsung/*.csv    500 Hz recordings with a millisecond time column (Galaxy Watch rate, mV).
OUTDIR/galaxy/*.bin+json  exactly what the PulseLens Galaxy Watch app sends over the Wear OS Data Layer:
                        float32 little-endian mV samples, start time, fs = 500 (see wear MeasureActivity).
OUTDIR/manifest.json    expected outcome per file (accepted or rejected, heart rate, inversion, RMSSD).

Pure Python, deterministic (fixed seeds), no third-party packages.
"""
import json, math, os, random, struct, sys

# ---------------------------------------------------------------- signal model
WAVES = [  # (centre offset s, width s, amplitude, T-wave scales with RR) for P Q R S T
    (-0.17, 0.025, 0.10, False), (-0.03, 0.010, -0.12, False), (0.0, 0.011, 1.0, False),
    (0.03, 0.012, -0.22, False), (0.26, 0.050, 0.28, True)]


def rr_series(rng, dur, hr, lf=0.035, hf=0.045, jitter=0.012, ectopic=()):
    """Beat times and RR intervals (s). lf/hf: relative amplitudes of 0.1 Hz and 0.25 Hz modulation."""
    base = 60.0 / hr
    t, out, k = 0.45, [], 0
    while t < dur - 0.4:
        rr = base * (1 + lf * math.sin(2 * math.pi * 0.1 * t) + hf * math.sin(2 * math.pi * 0.25 * t + 0.6)) \
            + jitter * base * rng.gauss(0, 1)
        if k in ectopic:          # premature beat followed by a compensatory pause
            rr = base * 0.62
            out.append((t, rr, True)); t += rr; k += 1
            rr = base * 1.38
            out.append((t, rr, True)); t += rr; k += 1
            continue
        out.append((t, rr, False)); t += rr; k += 1
    return out


def ecg(rng, fs, dur, hr, amp=1.0, **kw):
    """Clean ECG in mV plus the true beats."""
    n = int(fs * dur)
    x = [0.0] * n
    beats = rr_series(rng, dur, hr, **kw)
    for t, rr, ect in beats:
        q = math.sqrt(max(0.3, rr))
        for mu, w, a, tscale in WAVES:
            if ect and mu < -0.1:          # ectopic beats have no P wave
                continue
            m = t + (mu * q if tscale else mu)
            aa = amp * a * (1 + 0.03 * rng.gauss(0, 1)) * (1.25 if ect and mu == 0 else 1)
            ww = w * (1.8 if ect and abs(mu) < 0.05 else 1)
            for i in range(max(0, int((m - 5 * ww) * fs)), min(n, int((m + 5 * ww) * fs) + 1)):
                z = (i / fs - m) / ww
                x[i] += aa * math.exp(-0.5 * z * z)
    return x, beats


def add_wander_noise(rng, x, fs, wander=0.08, mains=0.0, white=0.012, mains_hz=50):
    for i in range(len(x)):
        t = i / fs
        x[i] += wander * math.sin(2 * math.pi * 0.22 * t) + 0.5 * wander * math.sin(2 * math.pi * 0.05 * t + 1) \
            + mains * math.sin(2 * math.pi * mains_hz * t) + white * rng.gauss(0, 1)
    return x


def truth(beats):
    """Heart rate and RMSSD of the normal beats (what a correct pipeline should report)."""
    rr = [b[1] * 1000 for b in beats if not b[2]]
    norm = [b for b in beats]
    d = [(norm[i + 1][1] - norm[i][1]) * 1000 for i in range(len(norm) - 1) if not norm[i][2] and not norm[i + 1][2]]
    return 60000 / (sum(rr) / len(rr)), math.sqrt(sum(v * v for v in d) / len(d))


# ---------------------------------------------------------------- hard cases
def motion(rng, x, fs, share=0.45, scale=3.5):
    """Arm movement: bursts of large low-frequency swings and spikes (hand moving while the finger is on the crown)."""
    n, covered = len(x), 0
    while covered < share * n:
        L = int(fs * rng.uniform(1.0, 2.5)); s = rng.randrange(0, n - L)
        f1, f2, ph = rng.uniform(1, 4), rng.uniform(4, 9), rng.uniform(0, 6)
        for i in range(s, s + L):
            t = (i - s) / fs
            env = math.sin(math.pi * t / (L / fs))
            x[i] += scale * env * (math.sin(2 * math.pi * f1 * t + ph) + 0.6 * math.sin(2 * math.pi * f2 * t)) \
                + (scale * 1.5 * rng.choice((-1, 1)) if rng.random() < 0.004 else 0)
        covered += L
    return x


def dropouts(rng, x, fs, gaps=((4, 2.2), (11, 3.4), (17.5, 2.6), (24, 3.0))):
    """Loose strap / finger lifted: contact lost, signal collapses to a small noisy level with step transients."""
    for start, length in gaps:
        a, b = int(start * fs), min(len(x), int((start + length) * fs))
        lvl = x[a]
        for i in range(a, b):
            x[i] = lvl * math.exp(-(i - a) / (0.15 * fs)) + 0.01 * rng.gauss(0, 1)
        for i in range(b, min(len(x), b + int(0.3 * fs))):   # electrode settles back
            x[i] += 1.5 * math.exp(-(i - b) / (0.08 * fs))
    return x


def clipped(rng, x, fs, rail=0.9, share=0.4):
    """Saturated front end: strong drift pushes the signal onto the rail, flat for seconds."""
    n, i = len(x), int(2 * fs)
    while i < n:
        L = int(fs * rng.uniform(1.5, 3.0))
        sign = rng.choice((-1, 1))
        for k in range(i, min(n, i + L)):
            x[k] = sign * rail
        i += L + int(L * (1 - share) / share)
    return [max(-rail, min(rail, v)) for v in x]


# ---------------------------------------------------------------- writers
def apple_csv(path, x_mv, fs, recorded, classification='Sinus Rhythm', comma_decimal=False):
    """Apple Health export ECG layout. Values in microvolts, 3 decimals."""
    head = ['Name,Test Kullanıcı', 'Date of Birth,"1 Jan 1995"', f'Recorded Date,{recorded}',
            f'Classification,{classification}', 'Symptoms,', 'Software Version,2', 'Device,"Watch7,2"',
            f'Sample Rate,{fs} hertz', '', 'Lead,Lead I', 'Unit,µV', '', '']
    with open(path, 'w', encoding='utf-8', newline='\n') as f:
        f.write('\n'.join(head))
        for v in x_mv:
            s = f'{v * 1000:.3f}'
            f.write((f'"{s.replace(".", ",")}"' if comma_decimal else s) + '\n')


def samsung_csv(path, x_mv, fs, start_ms):
    with open(path, 'w', newline='\n') as f:
        f.write('time_ms,ecg_mv\n')
        for i, v in enumerate(x_mv):
            f.write(f'{start_ms + i * 1000 / fs:.0f},{v:.5f}\n')


def galaxy_bin(outdir, x_mv, fs, start_ms, device='SM-R960 (test)'):
    """Bytes exactly as MeasureActivity.finishMeasurement() puts them in the Data Layer asset."""
    os.makedirs(outdir, exist_ok=True)
    with open(f'{outdir}/{start_ms}.bin', 'wb') as f:
        f.write(struct.pack('<%df' % len(x_mv), *x_mv))
    meta = {'id': str(start_ms), 'start': start_ms, 'fs': float(fs), 'n': len(x_mv), 'leadOff': 0.0, 'device': device}
    with open(f'{outdir}/{start_ms}.json', 'w') as f:
        json.dump(meta, f)
    return meta


# ---------------------------------------------------------------- cases
def build(out):
    for d in ('apple', 'samsung', 'galaxy'):
        os.makedirs(f'{out}/{d}', exist_ok=True)
    man = []

    def case(name, kind, fs, dur, hr, seed, expect, mod=None, amp=1.0, noise=None, ecg_kw=None, **extra):
        rng = random.Random(seed)
        x, beats = ecg(rng, fs, dur, hr, amp=amp, **(ecg_kw or {}))
        add_wander_noise(rng, x, fs, **(noise or {}))
        if mod:
            x = mod(rng, x, fs)
        hr_t, rm_t = truth(beats)
        e = dict(expect)
        if e.get('accept') is True:
            e.setdefault('hr', [round(hr_t - 4, 1), round(hr_t + 4, 1)])
            e.setdefault('rmssd', round(rm_t, 1))
        item = {'name': name, 'kind': kind, 'fs': fs, 'dur': dur, 'true_hr': round(hr_t, 1), 'true_rmssd': round(rm_t, 1), 'expect': e, **extra}
        if kind == 'apple':
            item['file'] = f'apple/{name}.csv'
            apple_csv(f'{out}/{item["file"]}', x, fs, extra.pop('recorded', '2026-12-16 09:14:05 +0300'), comma_decimal=extra.get('comma', False))
        elif kind == 'samsung':
            item['file'] = f'samsung/{name}.csv'
            samsung_csv(f'{out}/{item["file"]}', x, fs, 1765870000000 + seed)
        else:
            start = 1765870000000 + seed * 1000
            galaxy_bin(f'{out}/galaxy', x, fs, start)
            item['file'] = f'galaxy/{start}.bin'
            item['id'] = str(start)
        man.append(item)

    A, S = 512, 500
    ok = {'accept': True, 'inv': False}
    # Apple Watch ECG app: 30 s, 512 Hz, microvolts. Wrist-worn lead I has a smaller R wave than a chest lead.
    case('apple_rest_68', 'apple', A, 30, 68, 11, ok, amp=0.8)
    case('apple_right_wrist_inverted', 'apple', A, 30, 72, 12, {'accept': True, 'inv': True}, amp=0.7,
         mod=lambda r, x, fs: [-v for v in x], note='watch on the right wrist with the crown on the wrong side: inverted lead I')
    case('apple_brady_50', 'apple', A, 30, 50, 13, ok, amp=0.9)
    case('apple_tachy_112', 'apple', A, 30, 112, 14, ok, amp=0.8, ecg_kw={'lf': 0.01, 'hf': 0.01, 'jitter': 0.006})
    case('apple_noisy_but_usable', 'apple', A, 30, 76, 15, ok, amp=0.6, noise={'wander': 0.25, 'mains': 0.04, 'white': 0.03})
    case('apple_two_ectopics', 'apple', A, 30, 70, 16, ok, amp=0.8, ecg_kw={'ectopic': (9, 24)})
    case('apple_comma_decimal', 'apple', A, 30, 66, 17, ok, amp=0.8, comma=True, note='decimal comma, as some locales export')
    case('apple_motion', 'apple', A, 30, 80, 18, {'accept': False}, amp=0.7, mod=motion)
    case('apple_loose_strap', 'apple', A, 30, 74, 19, {'accept': False}, amp=0.7, mod=dropouts)
    case('apple_clipped', 'apple', A, 30, 70, 20, {'accept': False}, amp=0.8, mod=clipped)
    case('apple_too_short', 'apple', A, 8, 70, 21, {'accept': 'error'}, amp=0.8, note='finger lifted after 8 s')
    # Galaxy Watch: 500 Hz in mV, as CSV with a time column (file import path)
    case('samsung_rest_64', 'samsung', S, 30, 64, 31, ok, amp=1.1)
    case('samsung_motion', 'samsung', S, 30, 84, 32, {'accept': False}, amp=1.0, mod=motion)
    # Galaxy Watch app -> phone over the Data Layer (Android emulator injects these)
    case('galaxy_rest_70', 'galaxy', S, 30, 70, 41, ok, amp=1.0)
    case('galaxy_right_wrist_inverted', 'galaxy', S, 30, 66, 42, {'accept': True, 'inv': True}, amp=1.0,
         mod=lambda r, x, fs: [-v for v in x])
    case('galaxy_loose_strap', 'galaxy', S, 30, 75, 43, {'accept': False}, amp=1.0, mod=dropouts)

    with open(f'{out}/manifest.json', 'w') as f:
        json.dump(man, f, indent=1, ensure_ascii=False)
    return man


# ---------------------------------------------------------------- all-day (passive) readings
PASSIVE = {'rest': 57.0, 'sdnn': 48.0, 'rmssd': 36.0, 'hr_sed': 64.0, 'hr_act': 112.0}


def passive(now_ms, days=14, kind='sdnn', seed=5):
    """What the native plugins return from getPassive(): the shape of HealthKit (kind 'sdnn', with motion
    context) or Health Connect (kind 'rmssd', no motion context). Times in ms, UTC days.
    Today always has readings, whatever the time of day."""
    rng = random.Random(seed)
    day = 86400000
    today0 = now_ms - now_ms % day
    t, hr, mo, rt, rv, ht, hv = [], [], [], [], [], [], []
    hrv_mu = PASSIVE[kind]
    for d in range(days, -1, -1):
        d0 = today0 - d * day
        if d == 0:
            a, b = max(d0, now_ms - 8 * 3600000), now_ms - 60000
            if b - a < 2 * 3600000:          # just after midnight: put the readings in the minutes before now
                a = max(d0, now_ms - 50 * 60000)
            step = max(60000, (b - a) // 60)
        else:
            a, b, step = d0 + 7 * 3600000, d0 + 23 * 3600000, 5 * 60000
        k = 0
        for ts in range(int(a), int(b), int(step)):
            active = (k % 10) == 3
            t.append(ts); hr.append(round((PASSIVE['hr_act'] if active else PASSIVE['hr_sed']) + rng.gauss(0, 2.5), 1))
            mo.append((2 if active else 1) if kind == 'sdnn' else 0)
            k += 1
        rt.append(int(max(d0, min(b, d0 + 6 * 3600000)) if d else max(d0, now_ms - 120000)))
        rv.append(round(PASSIVE['rest'] + rng.choice((-1, 0, 0, 1)), 0))
        for j in range(4 if d else 2):
            ht.append(int(a + (b - a) * (j + 0.5) / (4 if d else 2)))
            hv.append(round(hrv_mu + rng.gauss(0, 3), 1))
    return {'source': 'Apple Health' if kind == 'sdnn' else 'Health Connect', 't': t, 'hr': hr, 'motion': mo,
            'restT': rt, 'rest': rv, 'hrvT': ht, 'hrv': hv, 'hrvKind': kind}


if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else 'sim-out'
    m = build(out)
    print(f'{len(m)} recordings in {out}')
    for c in m:
        print(f"  {c['name']:30s} {c['fs']} Hz {c['dur']:>3} s  HR {c['true_hr']:5.1f}  RMSSD {c['true_rmssd']:5.1f}  expect {c['expect']}")
