'use strict';
/* PROTOTYPE of "Auto". Simulation only; not connected to the website. Thresholds in K are tuned on development data. */
const M = require('./models.js');
const K = { keep: 2, minUsable: 4, dyn: 5, flat: 0.08, softCap: 0.6, te1Bad: 1.5, te1Warn: 0.8, wBad: 0.25, wWarn: 0.12, spreadWarn: 0.08, spreadBad: 0.25, rmseBad: 0.05, rmseWarn: 0.03, looWarn: 0.10, primary: 'quad' };
const TC = [0, 12.706, 4.303, 3.182, 2.776, 2.571, 2.447, 2.365, 2.306, 2.262, 2.228, 2.201, 2.179, 2.160, 2.145, 2.131, 2.120, 2.110, 2.101, 2.093, 2.086], tc = d => d < 1 ? Infinity : TC[Math.min(d, 20)];
function auto(t, s, k = K) {
  const n = s.length, f = [], bad = c => f.push([2, c]), warn = c => f.push([1, c]), done = (e, x) => ({ R: e ? e.R : NaN, h: x && x.h, qc: Math.max(0, ...f.map(q => q[0])), flags: f.map(q => q[1]), method: x && x.method, n: e ? e.n : 0, P: x && x.P, u: x && x.u, spread: x && x.spread });
  if (n < 4) { bad('too-few'); return done(null, {}); }
  const all = M.mono(t, s, n), P = M.plateau(t, s, n); let e, alt = [], soft = [], u = n, method;
  if (P) {
    u = 0; while (u < P.k && s[u] > k.keep * P.P) u++; const q = M.quadFixed(t, s, n, P.P), tr = u >= 3 ? M.mono(t, s, u) : null, sq = M.quadFree(t, s, n);
    e = k.primary === 'quad' ? q || tr : tr || q; alt = [q, tr, sq].filter(Boolean); method = 'plateau-aware';
    if (u < k.minUsable) bad('plateau-early'); if (s[0] < k.dyn * P.P) bad('low-dynamic-range');
  } else { e = all; method = 'exponential'; const sq = n >= 5 ? M.quadFree(t, s, n) : null, of = n >= 6 ? M.offset(t, s, n) : null;
    if (sq && all) soft = [all, sq];
    if (sq && all) { const p = { R: sq.R, S0: sq.S0, C: sq.C }; let rss = 0; for (let i = 0; i < n; i++) rss += (s[i] - Math.sqrt((p.S0 * Math.exp(-p.R * t[i])) ** 2 + p.C ** 2)) ** 2; const F = (all.rss - rss) / (rss / (n - 3)); if (F > tc(n - 3) ** 2) alt = [all, sq]; }
    if (of && all && (all.rss - of.rss) / (of.rss / (n - 3)) > tc(n - 3) ** 2) alt = [all, of].concat(alt.slice(1)); }
  if (!e) { bad('no-fit'); return done(null, { P, u }); }
  const w = tc(Math.min(e.n, P ? Math.max(u, 3) : n) - 2) * e.se / e.R, r = alt.map(a => a.R), spread = r.length > 1 ? (Math.max(...r) - Math.min(...r)) / e.R : 0, r2 = soft.map(a => a.R), wide = Math.max(spread, r2.length > 1 ? Math.min(k.softCap, Math.abs(r2[0] - r2[1]) / e.R) : 0);
  const m = P ? Math.max(3, u) : n; let loo = 0; if (m >= 5) { const x = M.mono(t.subarray(1), s.subarray(1), m - 1), y = M.mono(t, s, m - 1), b = M.mono(t, s, m); if (x && y && b) loo = Math.max(Math.abs(x.R / b.R - 1), Math.abs(y.R / b.R - 1)); }
  const h = e.R * Math.sqrt(w * w + wide * wide), W = h / e.R, rm = Math.sqrt(e.rss / e.n) / e.S0;
  const last = M.med(s.subarray(n - 3)), drop = 1 - last / s[0]; if (drop < k.flat) bad('no-measurable-decay');
  if (t[0] * e.R > k.te1Bad) bad('first-echo-late'); else if (t[0] * e.R > k.te1Warn) warn('first-echo-late');
  if (Math.hypot(w, spread) > k.wBad) bad('uncertain'); else if (W > k.wWarn) warn('uncertain'); if (spread > k.spreadBad) bad('model-dependent'); else if (wide > k.spreadWarn) warn('model-dependent');
  if (rm > k.rmseBad) bad('residuals'); else if (rm > k.rmseWarn) warn('residuals'); if (loo > k.looWarn) warn('echo-sensitive');
  return done(e, { h, method, P, u, spread });
}
module.exports = { auto, K };
