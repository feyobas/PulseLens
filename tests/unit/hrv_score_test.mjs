// Unit tests for the stress level: the thesis HRV parameters scored against the user's own normal,
// combined with the heart-rate model. Pulls the real functions out of www/index.html and www/en.html.
//   node tests/unit/hrv_score_test.mjs
import { readFileSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import path from 'node:path';
const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '../..');
let failed = 0, passed = 0;
const check = (name, ok, info) => { if (ok) passed++; else failed++; console.log((ok ? 'PASS ' : 'FAIL ') + name + (info !== undefined ? '  ' + JSON.stringify(info) : '')); };

function load(file) {
  const s = readFileSync(path.join(ROOT, file), 'utf8');
  const cut = (a, b) => { const i = s.indexOf(a), j = s.indexOf(b, i); if (i < 0 || j < 0) throw Error(`${file}: marker not found: ${a}`); return s.slice(i, j); };
  const line = re => { const m = s.match(re); if (!m) throw Error(`${file}: not found: ${re}`); return m[0]; };
  const src = [
    line(/const isDemoName=.*\n/), line(/function median\(a\)\{.*\n/),
    cut('const LV=', 'const LVI='), cut('const TAGS=[', 'function baseDrop'),
    cut('/* ---------- stress score (repo rules)', '/* ---------- file parsing'),
    'return {RULES,score,hrvBaseline,hrvScore,combine,assess,finScore,mlLevel,HV};'].join('\n');
  return new Function('load', src);
}

const M = (o = {}) => ({ sdnn: 60, rmssd: 40, pnn50: 20, dur: 300, freq: { lfhf: 1.2, total: 1500 }, ...o });
const H = (o = {}, i = 0) => ({ id: 1000 + i, rid: 'r' + i, name: 'Kayıt ' + i, dur: 300, sdnn: 60, rmssd: 40, pnn50: 20, lfhf: 1.2, total: 1500, tags: [], ...o });

for (const file of ['www/index.html', 'www/en.html']) {
  let hist = [];
  const P = load(file)(() => hist), t = n => `${file} ${n}`;
  const near = (a, b, e = 1) => Math.abs(a - b) <= e;

  // 1. fixed thesis thresholds while there is no personal history
  let h = P.hrvScore(M({ sdnn: 40, rmssd: 12, pnn50: 5, freq: { lfhf: 3, total: 300 } }), {});
  check(t('fixed: all stressed -> 100'), h.val === 100 && h.nP === 0 && !h.personal, h.val);
  h = P.hrvScore(M({ sdnn: 120, rmssd: 50, pnn50: 30, freq: { lfhf: .3, total: 2000 } }), {});
  check(t('fixed: all relaxed -> 0'), h.val === 0, h.val);
  h = P.hrvScore(M({ sdnn: 70, rmssd: 20, pnn50: 15, freq: { lfhf: 1, total: 700 } }), {});
  check(t('fixed: all middle -> about 44'), near(h.val, 44), h.val);
  check(t('fixed: thesis points per parameter'), h.parts.map(p => p.p).join() === '15,15,10,10,5', h.parts.map(p => p.p));

  // 2. short recordings: only RMSSD and pNN50 count
  h = P.hrvScore(M({ dur: 30, sdnn: 20, freq: null, rmssd: 50, pnn50: 30 }), {});
  check(t('short: only RMSSD and pNN50 used'), h.used === 2 && h.parts.filter(p => p.short).length === 1 && h.val === 0, { used: h.used, val: h.val });
  h = P.hrvScore(M({ dur: 90, sdnn: 20, rmssd: 50, pnn50: 30, freq: { lfhf: 5, total: 100 } }), {});
  check(t('short: LF/HF and total power left out under 2 min'), h.used === 2 && h.val === 0, h.val);

  // 3. personal thresholds after 5 clean measurements
  hist = [0, 1, 2, 3, 4, 5].map(i => H({ rmssd: 55 + i, sdnn: 70 + i, pnn50: 25 + i }, i));
  let B = P.hrvBaseline(hist, {});
  check(t('baseline: personal median'), B.rmssd.n === 6 && near(B.rmssd.typ, 57.5, 1), B.rmssd);
  h = P.hrvScore(M({ rmssd: 57, sdnn: 72, pnn50: 27 }), B);
  check(t('personal: usual values -> middle points'), h.personal && h.nP === 5 && h.parts.every(p => p.lvl === 1), h.parts.map(p => p.lvl));
  h = P.hrvScore(M({ rmssd: 30, sdnn: 72, pnn50: 27 }), B);
  const rm = h.parts.find(p => p.r.k === 'rmssd');
  check(t('personal: RMSSD 30 is low for this person -> top points (fixed threshold would give middle)'), rm.lvl === 0 && rm.p === 25 && rm.per, rm);
  // a person whose RMSSD is always low: a usual reading is not stress
  const low = [0, 1, 2, 3, 4].map(i => H({ rmssd: 11 + i * .5, pnn50: 2 + i * .2, sdnn: 35 + i }, i));
  h = P.hrvScore(M({ rmssd: 12, pnn50: 2.4, sdnn: 37 }), P.hrvBaseline(low, {}));
  check(t('personal: low-HRV person at their usual value -> middle'), h.parts.find(p => p.r.k === 'rmssd').lvl === 1, h.parts.map(p => p.lvl));
  check(t('personal: fixed threshold would have called it stress'), P.hrvScore(M({ rmssd: 12, pnn50: 2.4, sdnn: 37 }), {}).parts.find(p => p.r.k === 'rmssd').lvl === 0);
  // high LF/HF is the stress direction
  h = P.hrvScore(M({ freq: { lfhf: 6, total: 1500 } }), B);
  check(t('personal: high LF/HF -> top points'), h.parts.find(p => p.r.k === 'lfhf').lvl === 0, h.parts.find(p => p.r.k === 'lfhf'));

  // 4. what does not count toward the personal normal
  const bad = [H({ tags: ['kahve'] }, 10), H({ lowq: 1 }, 11), H({ name: 'Örnek · stres (sentetik)' }, 12), H({ kind: 'watch' }, 13), H({ rid: 'cur' }, 14), H({ id: 777 }, 15)];
  B = P.hrvBaseline(hist.slice(0, 4).concat(bad), { rid: 'cur', hid: 777 });
  check(t('baseline: confounded, low quality, demo, watch and the same recording excluded'), B.rmssd.n === 4 && B.rmssd.med == null, B.rmssd);
  B = P.hrvBaseline(hist.map(e => ({ ...e, dur: 60 })), {});
  check(t('baseline: SDNN and frequency only from recordings of 2 min or more'), B.rmssd.med != null && B.sdnn.med == null && B.lfhf.med == null, { rmssd: B.rmssd.n, sdnn: B.sdnn.n });
  h = P.hrvScore(M({ rmssd: 57 }), P.hrvBaseline(hist, {}), true);
  check(t('demo recordings use fixed thresholds'), h.nP === 0, h.nP);

  // 5. combining with the heart-rate model
  const per = P.hrvScore(M({ rmssd: 57, sdnn: 72, pnn50: 27 }), P.hrvBaseline(hist, {}));
  let f = P.combine({ score: 80 }, per, { val: 50 });
  check(t('combine: personal HRV weighs 50%'), f.w === .5 && f.score === Math.round(.5 * 80 + .5 * per.val), f);
  const fix = P.hrvScore(M(), {});
  f = P.combine({ score: 80 }, fix, { val: 50 });
  check(t('combine: fixed HRV weighs 25%'), f.w === .25 && f.score === Math.round(.75 * 80 + .25 * fix.val), f);
  f = P.combine(null, fix, { val: 50 });
  check(t('combine: no heart-rate model -> HRV score alone'), f.score === fix.val && f.hr == null, f);
  check(t('combine: at both normals the level is a bit tense, as before'), P.mlLevel(P.combine({ score: 43 }, per, {}).score).k === 'amber');

  // 6. assess() on a result object reads history, skipping the record itself
  hist = [0, 1, 2, 3, 4].map(i => H({}, i)).concat([H({ rmssd: 5 }, 99)]);
  const r = { id: 'r99', name: 'Kayıt', date: 5555, m: M({ rmssd: 40 }), ml: { score: 40, personal: true }, sc: P.score(M({ rmssd: 40 })) };
  P.assess(r);
  check(t('assess: fills hv and fin, own entry not in baseline'), r.hv && r.fin && r.hv.personal && P.finScore(r) === r.fin.score, { hrv: r.hv.val, fin: r.fin });
}
console.log(`\n${passed} passed, ${failed} failed`);
process.exit(failed ? 1 : 0);
