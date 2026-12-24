'use strict';
/* Candidate fitting models, written separately from assets/engine.js. TE in ms, R in 1/ms. */
const RMAX = 8;
function lin(t, y, w, a, b) { let W = 0, X = 0, Y = 0; for (let i = a; i < b; i++) { const v = w ? w[i] : 1; W += v; X += v * t[i]; Y += v * y[i]; } X /= W; Y /= W; let xx = 0, xy = 0; for (let i = a; i < b; i++) { const v = w ? w[i] : 1, d = t[i] - X; xx += v * d * d; xy += v * d * (y[i] - Y); } return { m: xy / xx, c: Y - xy / xx * X }; }
function loglin(t, s, n, wt) { const y = new Float64Array(n), w = wt ? new Float64Array(n) : null; for (let i = 0; i < n; i++) { y[i] = Math.log(s[i]); if (w) w[i] = s[i] * s[i]; } const l = lin(t, y, w, 0, n); return l.m < 0 ? { R: -l.m, S0: Math.exp(l.c), n } : null; }
/* S0 eliminated. fixed c2: S = sqrt(S0^2 E^2 + c2), solved by golden section on R with inner Newton for S0 */
function mono(t, s, n) {
  if (n < 2) return null; const l = loglin(t, s, n, true); let R = l ? Math.min(RMAX, Math.max(5e-4, l.R)) : 0.005, ok = false, A, B, C, D, E;
  for (let k = 0; k < 100; k++) { A = B = C = D = E = 0; for (let i = 0; i < n; i++) { const e = Math.exp(-R * t[i]), q = e * e; A += q; B += t[i] * q; C += t[i] * t[i] * q; D += s[i] * e; E += s[i] * t[i] * e; }
    const d = -(E * A - D * B) * A / (D * (C * A - B * B)), r = Math.min(RMAX, 2 * R, Math.max(1e-4, .5 * R, R + d)); if (Math.abs(r - R) < 1e-10 * R) { ok = true; break; } R = r; }
  if (!ok || R <= 1.01e-4 || R >= .999 * RMAX) return null; const S0 = D / A; let rss = 0, m = 0, tss = 0; for (let i = 0; i < n; i++) { rss += (s[i] - S0 * Math.exp(-R * t[i])) ** 2; m += s[i] / n; } for (let i = 0; i < n; i++) tss += (s[i] - m) ** 2;
  return { R, S0, n, rss, r2: 1 - rss / tss, se: n > 2 ? Math.sqrt(rss / (n - 2) / (S0 * S0 * (C - B * B / A))) : Infinity };
}
function golden(f, lo, hi, G) { let b = Infinity, k = 0; const a = Math.log(lo), h = (Math.log(hi) - a) / G; for (let i = 0; i <= G; i++) { const v = f(Math.exp(a + i * h)); if (v < b) { b = v; k = i; } } if (k === 0 || k === G) return null; let x = a + (k - 1) * h, y = a + (k + 1) * h; const g = .6180339887498949; let c = y - g * (y - x), d = x + g * (y - x), fc = f(Math.exp(c)), fd = f(Math.exp(d)); for (let i = 0; i < 32; i++) { if (fc < fd) { y = d; d = c; fd = fc; c = y - g * (y - x); fc = f(Math.exp(c)); } else { x = c; c = d; fc = fd; d = x + g * (y - x); fd = f(Math.exp(d)); } } return Math.exp((x + y) / 2); }
function offset(t, s, n) { if (n < 4) return null; let o; const f = R => { let X = 0, Y = 0, xx = 0, xy = 0, yy = 0; for (let i = 0; i < n; i++) { const e = Math.exp(-R * t[i]); X += e; Y += s[i]; xx += e * e; xy += e * s[i]; yy += s[i] * s[i]; } const d = xx - X * X / n; let a = (xy - X * Y / n) / d, c = (Y - a * X) / n; if (c < 0) { c = 0; a = xy / xx; } o = { a, c }; return yy - 2 * a * xy - 2 * c * Y + a * a * xx + 2 * a * c * X + n * c * c; }; const R = golden(f, .004, RMAX, 40); if (!R) return null; const rss = f(R); return o.a > 0 ? { R, S0: o.a, C: o.c, n, rss: Math.max(0, rss) } : null; }
function quadFree(t, s, n) { const q = Float64Array.from(s.subarray(0, n), v => v * v), o = offset(t, q, n); return o ? { R: o.R / 2, S0: Math.sqrt(o.S0), C: Math.sqrt(o.C), n } : null; }
/* S = sqrt(A^2 + P^2), plateau P known: Gauss-Newton on (ln S0, R) */
function quadFixed(t, s, n, P) {
  let st = mono(t, s, Math.max(2, Math.min(n, 3))); if (!st) return null; let R = st.R, L = Math.log(st.S0), pr = Infinity, lam = 1e-3; const cost = (L, R) => { let r = 0; for (let i = 0; i < n; i++) { const a = Math.exp(L - R * t[i]); r += (s[i] - Math.sqrt(a * a + P * P)) ** 2; } return r; }; let c = cost(L, R), a11, a12, a22;
  for (let k = 0; k < 80; k++) { a11 = a12 = a22 = 0; let g1 = 0, g2 = 0; for (let i = 0; i < n; i++) { const a = Math.exp(L - R * t[i]), m = Math.sqrt(a * a + P * P), j1 = a * a / m, j2 = -t[i] * j1, r = s[i] - m; a11 += j1 * j1; a12 += j1 * j2; a22 += j2 * j2; g1 += j1 * r; g2 += j2 * r; } const p = a11 * (1 + lam), q = a22 * (1 + lam), d = p * q - a12 * a12, dl = (g1 * q - g2 * a12) / d, dr = (g2 * p - g1 * a12) / d; const c2 = R + dr > 1e-4 && R + dr < RMAX ? cost(L + dl, R + dr) : Infinity; if (c2 <= c) { const e = c - c2; L += dl; R += dr; c = c2; lam /= 5; if (Math.abs(dr) < 1e-9 * R) break; } else { lam *= 6; if (lam > 1e8) break; } }
  if (R <= 1e-4 || R >= .99 * RMAX) return null; const det = a11 * a22 - a12 * a12; return { R, S0: Math.exp(L), n, rss: c, se: n > 2 ? Math.sqrt(c / (n - 2) * a11 / det) : Infinity };
}
/* Rician first moment, sigma free (golden over R, coarse-to-fine over sigma given plateau start) */
function i0e(x) { const a = Math.abs(x); if (a < 3.75) { const y = (x / 3.75) ** 2; return Math.exp(-a) * (1 + y * (3.5156229 + y * (3.0899424 + y * (1.2067492 + y * (.2659732 + y * (.0360768 + y * .0045813)))))); } const y = 3.75 / a; return (.39894228 + y * (.01328592 + y * (.00225319 + y * (-.00157565 + y * (.00916281 + y * (-.02057706 + y * (.02635537 + y * (-.01647633 + y * .00392377)))))))) / Math.sqrt(a); }
function i1e(x) { const a = Math.abs(x); if (a < 3.75) { const y = (x / 3.75) ** 2; return Math.exp(-a) * a * (.5 + y * (.87890594 + y * (.51498869 + y * (.15084934 + y * (.02658733 + y * (.00301532 + y * .00032411)))))); } const y = 3.75 / a; return (.39894228 + y * (-.03988024 + y * (-.00362018 + y * (.00163801 + y * (-.01031555 + y * (.02282967 + y * (-.02895312 + y * (.01787654 - y * .00420059)))))))) / Math.sqrt(a); }
const ricMean = (A, g) => { const z = A * A / (4 * g * g); return g * 1.2533141373155 * ((1 + 2 * z) * i0e(z) + 2 * z * i1e(z)); };
function ricFixed(t, s, n, P) { const g = P / 1.2533141373155; /* sigma from plateau */ let st = mono(t, s, Math.max(2, Math.min(n, 3))); if (!st) return null; let L = Math.log(st.S0), R = st.R, lam = 1e-3; const M = (L, R, i) => ricMean(Math.exp(L - R * t[i]), g), cost = (L, R) => { let r = 0; for (let i = 0; i < n; i++) r += (s[i] - M(L, R, i)) ** 2; return r; }; let c = cost(L, R);
  for (let k = 0; k < 60; k++) { let a = 0, b = 0, d = 0, x = 0, y = 0; for (let i = 0; i < n; i++) { const m = M(L, R, i), j1 = (M(L + 1e-5, R, i) - m) / 1e-5, j2 = -t[i] * j1, r = s[i] - m; a += j1 * j1; b += j1 * j2; d += j2 * j2; x += j1 * r; y += j2 * r; } const p = a * (1 + lam), q = d * (1 + lam), D = p * q - b * b, dl = (x * q - y * b) / D, dr = (y * p - x * b) / D, c2 = R + dr > 1e-4 && R + dr < RMAX ? cost(L + dl, R + dr) : Infinity; if (c2 <= c) { L += dl; R += dr; c = c2; lam /= 5; if (Math.abs(dr) < 1e-7 * R) break; } else { lam *= 6; if (lam > 1e8) break; } } return R > 1e-4 && R < .99 * RMAX ? { R, S0: Math.exp(L), n, rss: c } : null; }
const med = a => { const b = Array.from(a).sort((x, y) => x - y), m = b.length >> 1; return b.length % 2 ? b[m] : (b[m - 1] + b[m]) / 2; };
/* New plateau detector: starts from the END and grows backward, so early echoes cannot enter by construction. */
function plateau(t, s, n, o = {}) {
  const need = o.min || 4, z = o.z || 3; if (n < need + 1) return null; let k = n - need, best = null;
  const ok = k => { const m = med(s.subarray(k, n)); let mad = 0; const d = []; for (let i = k; i < n; i++) d.push(Math.abs(s[i] - m)); mad = 1.4826 * med(d); return { m, sd: Math.max(mad, .02 * m) }; };
  let q = ok(k); const y = new Float64Array(n); for (let i = 0; i < n; i++) y[i] = Math.log(s[i]);
  while (k > 1) { const v = s[k - 1]; if (v > q.m + z * q.sd) break; k--; q = ok(k); }
  if (k < 1) return null; const P = q.m, tail = -lin(t, y, null, k, n).m;
  if (P > .7 * s[0]) return null;
  /* rate just before the plateau, from the echoes above it plus its first echo */
  const e = Math.min(k + 1, n), early = -lin(t, y, null, 0, Math.max(2, e)).m; if (!(early > 0)) return null;
  /* what one exponential through the early echoes predicts for the tail: a real plateau sits well above it */
  const l = lin(t, y, null, 0, Math.max(2, e)), mid = (k + n - 1) >> 1, pred = Math.exp(l.c + l.m * t[mid]);
  if (tail > .35 * early || P < 1.3 * pred) return null; return { P, sd: q.sd, k, count: n - k, tail, early };
}
module.exports = { lin, loglin, mono, offset, quadFree, quadFixed, ricFixed, plateau, med, ricMean };
