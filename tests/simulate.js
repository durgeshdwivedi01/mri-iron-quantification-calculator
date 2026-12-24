/* Monte Carlo check: known T2*, Rician magnitude noise. node tests/simulate.js > docs/simulation.json */
const E = require('../assets/engine.js');
let seed = 20261224; const rnd = () => { seed = (seed + 0x6D2B79F5) | 0; let t = Math.imul(seed ^ seed >>> 15, 1 | seed); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; };
const g = () => Math.sqrt(-2 * Math.log(1 - rnd())) * Math.cos(2 * Math.PI * rnd());
/* ROI mean of `px` Rician pixels */
const roi = (A, sg, px) => { let z = 0; for (let i = 0; i < px; i++) z += Math.hypot(A + sg * g(), sg * g()); return z / px; };
const protos = { 'Liver 3 T, TE1 1.4, spacing 1.05, 16 echoes': ['liver', 3, 1.4, 1.05, 16, [0.8, 1.2, 1.6, 2, 3, 5, 8, 14]], 'Liver 3 T, TE1 0.7, spacing 0.7, 16 echoes': ['liver', 3, 0.7, 0.7, 16, [0.8, 1.2, 1.6, 2, 3, 5, 8, 14]], 'Liver 1.5 T, TE1 0.9, spacing 1.0, 16 echoes': ['liver', 1.5, 0.9, 1, 16, [0.8, 1.2, 2, 3, 5, 10, 25]], 'Heart 3 T, TE1 1.2, spacing 0.98, 15 echoes': ['heart', 3, 1.2, 0.98, 15, [2.5, 4, 5.5, 8, 12, 20, 33]], 'Heart 1.5 T, TE1 2, spacing 2.29, 8 echoes': ['heart', 1.5, 2, 2.286, 8, [4, 7, 10, 15, 20, 35]] };
const RUNS = +(process.argv[2] || 300), out = [];
for (const [name, [organ, field, t1, dt, n, T2s]] of Object.entries(protos)) for (const snr of [15, 40]) for (const T2 of T2s) {
  const te = Array.from({ length: n }, (_, i) => +(t1 + i * dt).toFixed(3)); const c = { acceptable: 0, caution: 0, unreliable: 0 }; const errs = [], off = []; let bad = 0, wrongGrade = 0, shown = 0, cov = 0, gr = 0;
  const truth = organ === 'heart' ? E.gradeHeart(T2, field) : E.gradeLiver(E.iron(1000 / T2, organ, field, 'garbowski', 'storey').value);
  for (let k = 0; k < RUNS; k++) { const s = te.map(t => roi(1000 * Math.exp(-t / T2), 1000 / snr, 40)); const r = E.analyze({ organ, field, te, rois: [s] }); c[r.qc]++;
    if (r.R2) { const e = r.R2 / (1000 / T2) - 1; errs.push(e); if (r.qc === 'acceptable' && Math.abs(e) > 0.2) bad++; if (r.grade) { gr++; if (r.ciR2[0] <= 1000 / T2 && r.ciR2[1] >= 1000 / T2) cov++; shown++; if (r.grade.key !== truth.key) wrongGrade++; } } const o = r.rois[0].alt.offset; if (o) off.push(o.R2 * T2 / 1000 - 1); }
  const med = a => a.length ? +(100 * a.slice().sort((x, y) => x - y)[a.length >> 1]).toFixed(1) : null;
  out.push({ protocol: name, snr, T2, trueGrade: truth.name, runs: RUNS, ...c, medianR2ErrorPct: med(errs), offsetMedianErrorPct: med(off), acceptedWithErrorOver20pct: bad, gradesShown: shown, wrongGrade, scatterRangeCoveragePct: gr ? Math.round(100 * cov / gr) : null });
}
/* Contaminated ROIs: a fraction f of the signal comes from slowly decaying tissue such as vessels. */
const mix = [];
for (const [f, Ts] of [[0, 1], [0.1, 25], [0.2, 20], [0.3, 15]]) for (const snr of [15, 40]) { const m = { slowFraction: f, slowT2: f ? Ts : null, snr, runs: 0, acceptable: 0, caution: 0, unreliable: 0, badlyWrongAcceptable: 0, badlyWrongTotal: 0 };
  for (const [organ, field, t1, dt, n, T2s] of [['liver', 1.5, 0.9, 1, 16, [2, 3, 4, 6, 9]], ['liver', 3, 0.8, 0.8, 12, [2, 3, 4, 6, 9]], ['heart', 3, 1.2, 1, 15, [4, 6, 8, 12, 18]], ['heart', 1.5, 2, 2.29, 8, [4, 6, 8, 12, 18]]]) for (const T2 of T2s) for (let k = 0; k < RUNS / 5; k++) { const te = Array.from({ length: n }, (_, i) => t1 + i * dt), s = te.map(t => roi(1000 * ((1 - f) * Math.exp(-t / T2) + f * Math.exp(-t / Ts)), 1000 / snr, 40)), r = E.analyze({ organ, field, te, rois: [s] }); m.runs++; m[r.qc]++; if (r.R2 && Math.abs(r.R2 * T2 / 1000 - 1) > 0.2) { m.badlyWrongTotal++; if (r.qc === 'acceptable') m.badlyWrongAcceptable++; } }
  mix.push(m); }
console.log(JSON.stringify({ clean: out, contaminated: mix }, null, 1));
