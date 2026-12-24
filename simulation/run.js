'use strict';
/* node run.js conditions.json out.bin [part parts] : Float32 rows, NF fields per dataset */
const M = require('./models.js'), E = require('../assets/engine.js'), { execFileSync } = require('child_process'), fs = require('fs');
const NF = 26, [, , cf, of, part = 0, parts = 1] = process.argv, C = JSON.parse(fs.readFileSync(cf)), QC = { acceptable: 0, caution: 1, unreliable: 2 }, fd = fs.openSync(of, 'w');
const v = x => x ? 1000 * x.R : NaN;
function heFixed(t, s, n) { /* cardiac rule with absolute stability and a re-check of R2 after the last removal */ let f = M.mono(t, s, n), k = n; if (f && f.r2 > .995) return f; while (k > 4 && !(f && f.r2 > .995)) f = M.mono(t, s, --k); if (!(f && f.r2 > .995)) return null; while (k > 4) { const g = M.mono(t, s, k - 1); if (!g || g.r2 <= .995) return f; const d = Math.abs(1 - g.R / f.R); if (d < .025) return f; f = g; k--; } return f; }
for (let ci = +part; ci < C.length; ci += +parts) {
  const c = C[ci], buf = execFileSync('/tmp/gen', { input: [c.seed, c.reps, c.L, c.np, c.snr, c.T2, c.n, c.te1, c.dte, c.ff || 0, c.B || 3, c.dphi || 0, c.het || 0, c.vf || 0, c.vT || 1, c.mot || 0, c.clip || 0, c.scl || 0, c.miss || 0, 0].join(' ') + '\n', maxBuffer: 1 << 28 });
  const D = new Float64Array(buf.buffer.slice(buf.byteOffset, buf.byteOffset + buf.length)), n0 = c.n, te0 = Array.from({ length: n0 }, (_, i) => +(c.te1 + i * c.dte).toFixed(4)), out = new Float32Array(c.reps * NF);
  for (let r = 0; r < c.reps; r++) {
    const raw = Array.from(D.subarray(r * n0, r * n0 + n0)), idx = []; raw.forEach((x, i) => { if (x > 0) idx.push(i); }); const n = idx.length, t = Float64Array.from(idx, i => te0[i]), s = Float64Array.from(idx, i => raw[i]), o = r * NF;
    const cur = E.analyze({ organ: 'liver', field: 3, te: te0, rois: [raw] }), P = M.plateau(t, s, n), all = M.mono(t, s, n); out[o] = ci; out[o + 1] = cur.R2 || NaN; out[o + 2] = QC[cur.qc]; out[o + 3] = cur.ciR2 ? cur.ciR2[1] - cur.R2 : NaN;
    out[o + 4] = v(all); out[o + 5] = v(M.loglin(t, s, n)); out[o + 6] = v(M.loglin(t, s, n, true)); const of3 = M.offset(t, s, n); out[o + 7] = v(of3); out[o + 8] = v(M.quadFree(t, s, n));
    const qf = P ? M.quadFixed(t, s, n, P.P) : all; out[o + 9] = v(qf); out[o + 10] = P ? v(M.ricFixed(t, s, n, P.P)) : v(all);
    const tr = k => { if (!P) return all; let m = 0; while (m < P.k && s[m] > k * P.P) m++; return m >= 3 ? M.mono(t, s, m) : null; }; const t2 = tr(2); out[o + 11] = v(tr(1.5)); out[o + 12] = v(t2); out[o + 13] = v(tr(3));
    out[o + 14] = P ? (P.k >= 3 ? v(M.mono(t, s, P.k)) : NaN) : v(all); out[o + 15] = P ? (P.k >= 3 ? v(M.loglin(t, s, P.k)) : NaN) : out[o + 5];
    if (of3) { let m = 0; while (m < n && t[m] <= 4.5 / of3.R) m++; out[o + 16] = m >= 3 ? v(M.mono(t, s, m)) : NaN; } else out[o + 16] = v(all); out[o + 17] = v(heFixed(t, s, n));
    out[o + 18] = P ? P.k : 0; out[o + 19] = P ? s[0] / P.P : NaN; let u = 0; if (P) while (u < P.k && s[u] > 2 * P.P) u++; out[o + 20] = P ? u : n; out[o + 21] = qf ? 1000 * qf.se : NaN; out[o + 22] = t2 ? 1000 * t2.se : NaN; out[o + 23] = t2 ? t2.n : 0; out[o + 24] = all ? Math.sqrt(all.rss / n) / all.S0 : NaN; out[o + 25] = P ? P.sd / P.P : NaN;
  }
  fs.writeSync(fd, Buffer.from(out.buffer));
}
