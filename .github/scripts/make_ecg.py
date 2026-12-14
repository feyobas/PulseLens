# Creates a synthetic 30 s, 500 Hz single-lead ECG the way the Galaxy Watch app stores it on the phone.
import json, math, os, random, struct, sys
out = sys.argv[1]; os.makedirs(out, exist_ok=True)
fs, dur, start = 500, 30, 1765000000000
random.seed(1)
n = fs * dur; x = [0.0] * n; t = 0.4
while t < dur - 0.5:
    rr = 0.72 + 0.04 * math.sin(2 * math.pi * 0.25 * t) + 0.01 * random.gauss(0, 1)
    for mu, w, a in [(-.17, .025, .1), (-.03, .01, -.1), (0, .011, 1.0), (.03, .012, -.2), (.25, .05, .25)]:
        m = t + mu
        for i in range(max(0, int((m - 5 * w) * fs)), min(n, int((m + 5 * w) * fs) + 1)):
            z = (i / fs - m) / w; x[i] += a * math.exp(-.5 * z * z)
    t += rr
for i in range(n): x[i] += 0.1 * math.sin(2 * math.pi * 0.3 * i / fs) + 0.015 * random.gauss(0, 1)
open(f'{out}/{start}.bin', 'wb').write(struct.pack('<%df' % n, *x))
json.dump({"id": str(start), "start": start, "fs": 500.0, "n": n, "leadOff": 0, "source": "Galaxy Watch (test)"}, open(f'{out}/{start}.json', 'w'))
print('ok', n)
