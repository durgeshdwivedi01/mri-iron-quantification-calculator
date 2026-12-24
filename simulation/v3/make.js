'use strict';
/* node make.js family N outprefix : random examinations (same population as simulation/random_eval.js), stored so that every method sees identical data.
   Families: 11, 12 = development; 13 = held-out (generated once, after freezing). */
const { spawnSync } = require('child_process'), fs = require('fs'); const [, , fam, N, out] = process.argv;
let a = (+fam) * 7919 + 13; const u = () => { a = (a + 0x6D2B79F5) | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }, lu = (x, y) => x * Math.pow(y / x, u()), pick = z => z[Math.floor(u() * z.length)];
const kinds = ['clean', 'clean', 'clean', 'clean', 'clean', 'clean', 'clean', 'clean', 'fat', 'vessel', 'patchy', 'motion', 'missing', 'clipped', 'b0', 'gain'], fd = fs.openSync(out + '.jsonl', 'w');
for (let d = 0; d < +N;) { const P = []; let inp = ''; for (let i = 0; i < 4000 && d < +N; i++, d++) {
    const k = pick(kinds), c = { k, T2: lu(.3, 50), te1: u() * 1.5 + .5, dte: u() * 1.7 + .3, n: pick([6, 8, 12, 16, 20]), snr: lu(5, 200), L: pick([1, 4, 8, 16]), np: Math.round(lu(10, 200)), B: pick([1.5, 2.89, 3]) };
    const z = { ff: k === 'fat' ? .03 + .27 * u() : 0, dphi: k === 'b0' ? 10 + 50 * u() : 0, het: k === 'patchy' ? .1 + .4 * u() : 0, vf: k === 'vessel' ? .05 + .25 * u() : 0, vT: 15 + 15 * u(), mot: k === 'motion' ? .05 + .25 * u() : 0, clip: k === 'clipped' ? .5 + .4 * u() : 0, scl: k === 'gain' ? .7 + .6 * u() : 0, miss: k === 'missing' ? pick([1, 2, 3]) : 0 };
    P.push(Object.assign(c, z)); inp += [(+fam) * 1e11 + d, 1, c.L, c.np, c.snr, c.T2, c.n, c.te1, c.dte, z.ff, c.B, z.dphi, z.het, z.vf, z.vT, z.mot, z.clip, z.scl, z.miss, 0].join(' ') + '\n'; }
  const b = spawnSync('/tmp/gen', { input: inp, maxBuffer: 1 << 28 }).stdout, D = new Float64Array(b.buffer.slice(b.byteOffset, b.byteOffset + b.length)); let q = 0, o = '';
  for (const c of P) { c.s = Array.from(D.subarray(q, q + c.n), x => x > 0 ? +x.toPrecision(7) : null); q += c.n; c.te1 = +c.te1.toFixed(4); c.dte = +c.dte.toFixed(4); c.te = c.s.map((_, i) => +(c.te1 + i * c.dte).toFixed(4)); o += JSON.stringify(c) + '\n'; } fs.writeSync(fd, o); }
