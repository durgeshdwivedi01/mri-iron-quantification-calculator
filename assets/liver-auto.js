/*
 * Liver "Auto" fitting for ROI-mean magnitude signals (development version 3).
 * Pure functions, no DOM, no network. The website and the simulations run this same file.
 * TE in ms, R in 1/ms inside this file.
 *
 * Signal model: S(TE) = sqrt( [A exp(-R TE)]^2 + P^2 ), P = apparent plateau (0 if not needed).
 */
(function (root, factory) {
  if (typeof module === 'object' && module.exports) module.exports = factory();
  else root.LiverAuto = factory();
})(typeof self !== 'undefined' ? self : this, function () {
  'use strict';
  const RMAX = 8, RMIN = 2e-4;
  /* Every value is an engineering choice made on simulated development data (seed families 11 and 12).
     None is a published clinical threshold, and none was fitted to patient results.
     3.1: muscle reference, limit on T2*, and other changes after independent review (docs/v3/05-changes-after-review.md). */
  const K = {
    minEchoes: { v: 4, text: 'Fewest valid echoes' },
    minUsable: { v: 4, text: 'Fewest echoes above 2 × plateau' },
    keep: { v: 2, text: 'An echo counts as usable when it exceeds this multiple of the plateau' },
    plateauF: { v: 30, text: 'F ratio above which a plateau is modeled even if the tail detector finds none' },
    noiseRatio: { v: 80, text: 'Highest noise plateau considered, as a multiple of the residual scatter' },
    faultAlpha: { v: 0.003, text: 'Two-sided significance for fault tests (divided by the number of echoes when every echo is tried)' },
    concaveAlpha: { v: 0.02, text: 'One-sided significance for decay that is faster than exponential' },
    faultShift: { v: 0.15, text: 'Relative change in R2* from a detected fault that blocks the result' },
    gainStep: { v: 0.05, text: 'Detected signal step that blocks the result' },
    up: { v: 0.5, text: 'Upper 95% limit of R2* (relative) that blocks the result unless noise is low' },
    lowNoise: { v: 0.0125, text: 'Residual error divided by first signal below which a wide upper limit is tolerated' },
    down: { v: 0.4, text: 'Lower 95% limit of R2* (relative) that blocks the result' },
    te1: { v: 1.5, text: 'First TE divided by T2* that blocks the result' },
    te1Warn: { v: 0.8, text: 'First TE divided by T2* that prompts caution' },
    accUp: { v: 0.3, text: 'Widest 95% limit allowed for the Acceptable label' },
    accFault: { v: 0.25, text: 'Largest R2* change from an undetected slow component or curvature allowed for the Acceptable label' },
    t2max: { v: 60, text: 'Fitted T2* (ms) above which a liver result is blocked as implausible' },
    muscle: { v: 0.5, text: 'Fitted liver signal at TE 0 divided by muscle signal on the first echo, below which the result is blocked' },
    allowance: { v: 0.04, text: 'Extra uncertainty added to every interval for small faults that cannot be detected' }
  };
  const lg = x => { const g = [76.18009172947146, -86.50532032941677, 24.01409824083091, -1.231739572450155, 0.1208650973866179e-2, -0.5395239384953e-5]; let y = x, t = x + 5.5; t -= (x + .5) * Math.log(t); let s = 1.000000000190015; for (const k of g) s += k / ++y; return -t + Math.log(2.5066282746310005 * s / x); };
  function cf(a, b, x) { let c = 1, d = 1 / (1 - (a + b) * x / (a + 1)), h = d; for (let m = 1; m < 300; m++) { const q = 2 * m; let z = m * (b - m) * x / ((a + q - 1) * (a + q)); d = 1 / (1 + z * d); c = 1 + z / c; h *= d * c; z = -(a + m) * (a + b + m) * x / ((a + q) * (a + q + 1)); d = 1 / (1 + z * d); c = 1 + z / c; h *= d * c; if (Math.abs(d * c - 1) < 1e-13) break; } return h; }
  function ib(a, b, x) { if (x <= 0) return 0; if (x >= 1) return 1; const l = Math.exp(lg(a + b) - lg(a) - lg(b) + a * Math.log(x) + b * Math.log(1 - x)); return x < (a + 1) / (a + b + 2) ? l * cf(a, b, x) / a : 1 - l * cf(b, a, 1 - x) / b; }
  /* t value with two-sided tail probability alpha */
  const cache = new Map();
  function tq(alpha, df) { if (df < 1) return Infinity; const k = alpha.toPrecision(8) + '|' + df; let v = cache.get(k); if (v === undefined) { let x = 0, y = 1; while (ib(df / 2, .5, df / (df + y * y)) > alpha && y < 1e9) y *= 2; for (let i = 0; i < 70; i++) { const m = (x + y) / 2; ib(df / 2, .5, df / (df + m * m)) > alpha ? x = m : y = m; } v = (x + y) / 2; cache.set(k, v); } return v; }
  const tc = d => tq(.05, d);
  /* 10th percentile of chi-square */
  const CH = [0, .0158, .211, .584, 1.064, 1.61, 2.204, 2.833, 3.49, 4.168, 4.865, 5.578, 6.304, 7.042, 7.79, 8.547, 9.312, 10.085], ch = d => CH[d] || d * Math.pow(1 - 2 / (9 * d) - 1.2816 * Math.sqrt(2 / (9 * d)), 3);
  const med = a => { const b = Array.from(a).sort((x, y) => x - y), m = b.length >> 1; return b.length % 2 ? b[m] : (b[m - 1] + b[m]) / 2; };

  /* Solve a small symmetric system; returns { x, inv } or null. */
  function solve(N, g) {
    const p = g.length, M = N.map((r, i) => r.concat(N.map((_, j) => i === j ? 1 : 0)));
    const sc = N.map((r, i) => r[i]);
    for (let i = 0; i < p; i++) { let k = i; for (let r = i + 1; r < p; r++) if (Math.abs(M[r][i]) > Math.abs(M[k][i])) k = r; if (!(Math.abs(M[k][i]) > 1e-13 * Math.abs(sc[i]))) return null; [M[i], M[k]] = [M[k], M[i]]; const d = M[i][i]; for (let c = i; c < 2 * p; c++) M[i][c] /= d; for (let r = 0; r < p; r++) if (r !== i) { const f = M[r][i]; if (f) for (let c = i; c < 2 * p; c++) M[r][c] -= f * M[i][c]; } }
    const inv = M.map(r => r.slice(p)); return { inv, x: inv.map(r => r.reduce((a, v, j) => a + v * g[j], 0)) };
  }
  /* For a trial R: best A^2 = a and P^2 = c (both >= 0). Gauss-Newton from the linear solution on squared signals. */
  function inner(t, s, R, c0, cmax) {
    if (cmax !== undefined) { const v = inner(t, s, R); return v.c <= cmax ? v : inner(t, s, R, cmax); }
    const n = t.length, q = new Float64Array(n); let X = 0, Y = 0, xx = 0, xy = 0;
    for (let i = 0; i < n; i++) { q[i] = Math.exp(-2 * R * t[i]); }
    /* weights 1/(4 s^2) make squared-signal errors comparable with signal errors */
    let W = 0; for (let i = 0; i < n; i++) { const w = 1 / (s[i] * s[i]), y = s[i] * s[i]; W += w; X += w * q[i]; Y += w * y; xx += w * q[i] * q[i]; xy += w * q[i] * y; }
    const D = W * xx - X * X; let a = (W * xy - X * Y) / D, c = (Y - a * X) / W; const fix = c0 !== undefined; if (fix || !(c > 0) || !(a > 0)) { c = fix ? c0 : 0; a = Math.max(1e-12, (xy - c * X) / xx); }
    const cost = (a, c) => { let r = 0; for (let i = 0; i < n; i++) { const e = s[i] - Math.sqrt(a * q[i] + c); r += e * e; } return r; };
    let f = cost(a, c), lam = 1e-4;
    for (let k = 0; k < 40; k++) {
      let A = 0, B = 0, C = 0, g = 0, h = 0; for (let i = 0; i < n; i++) { const m = Math.sqrt(a * q[i] + c) || 1e-12, r = s[i] - m, j1 = q[i] / (2 * m), j2 = 1 / (2 * m); A += j1 * j1; B += j1 * j2; C += j2 * j2; g += j1 * r; h += j2 * r; }
      let da, dc; if (fix || (c === 0 && h * A - g * B <= 0)) { da = g / A; dc = 0; } else { const p = A * (1 + lam), z = C * (1 + lam), d = p * z - B * B; da = (g * z - h * B) / d; dc = (h * p - g * B) / d; }
      let na = a + da, nc = c + dc; if (nc < 0) { nc = 0; na = a + g / A; } if (na <= 0) na = a / 4;
      const v = cost(na, nc); if (v <= f) { const e = f - v; a = na; c = nc; f = v; lam /= 5; if (e < 1e-13 * f + 1e-18) break; } else { lam = Math.max(lam, 1e-6) * 10; if (lam > 1e7) break; }
    }
    return { a, c, f };
  }
  function golden(f, x, y, it) { const g = .6180339887498949; let c = y - g * (y - x), d = x + g * (y - x), fc = f(c), fd = f(d); for (let i = 0; i < it; i++) { if (fc < fd) { y = d; d = c; fd = fc; c = y - g * (y - x); fc = f(c); } else { x = c; c = d; fc = fd; d = x + g * (y - x); fd = f(d); } } return (x + y) / 2; }
  /* Global fit over R on a log grid, then golden section. free=false gives the plain exponential (P = 0). */
  function fit(t, s, free, c0) {
    const f = u => inner(t, s, Math.exp(u), free ? undefined : c0 || 0).f, a = Math.log(RMIN), b = Math.log(RMAX), G = 26, h = (b - a) / G; let k = 0, best = Infinity;
    for (let i = 0; i <= G; i++) { const v = f(a + i * h); if (v < best) { best = v; k = i; } } if (k === 0 || k === G) return null;
    const R = Math.exp(golden(f, a + (k - 1) * h, a + (k + 1) * h, 30)), q = inner(t, s, R, free ? undefined : c0 || 0); return { R, A: Math.sqrt(q.a), P: Math.sqrt(q.c), rss: q.f, n: t.length, p: free ? 3 : 2 };
  }
  /* Noise is smaller where signal sits on the floor: a Rayleigh pixel has 0.43 of the variance of a bright one. */
  const vf = (m, c) => 1 - 0.55 * Math.min(1, c / (m * m));
  function sigma2(t, s, R, a, c, p) { let r = 0; const n = t.length; for (let i = 0; i < n; i++) { const m = Math.sqrt(a * Math.exp(-2 * R * t[i]) + c); r += (s[i] - m) ** 2 / vf(m, c); } return r / Math.max(1, n - p); }
  /* Profile-likelihood limits of R with A and P free. floor2 = smallest variance allowed (rounding of exported values). */
  function profile(t, s, q, crit, s2, cmax) {
    const f0 = q.rss, lim = crit * crit * s2, g = u => inner(t, s, Math.exp(u), undefined, cmax).f - f0 - lim, u0 = Math.log(q.R), side = d => { let a = u0, st = .02; for (;;) { const b = a + d * st; if (Math.abs(b - u0) > 4) return d > 0 ? Infinity : 0; if (g(b) > 0) { let x = a, y = b; for (let i = 0; i < 14; i++) { const m = (x + y) / 2; g(m) > 0 ? y = m : x = m; } return Math.exp((x + y) / 2); } a = b; st *= 1.7; } };
    return [side(-1), side(1)];
  }
  /* Added-variable tests: if the scan also contained this fault, how far would R move, and is there evidence for it? */
  function probes(t, s, q, clean) {
    const n = t.length, m = new Float64Array(n), J = [], r = []; const c = q.P * q.P;
    for (let i = 0; i < n; i++) { const e2 = (q.A * Math.exp(-q.R * t[i])) ** 2; m[i] = Math.sqrt(e2 + c); J.push([e2 / m[i], -t[i] * e2 / m[i], q.usesP ? 1 / (2 * m[i]) * m[0] : 0]); r.push(s[i] - m[i]); }
    const w = Array.from(m, v => 1 / vf(v, c)), one = z => {
      const p = q.usesP ? 3 : 2; if (n - p - 1 < 1) return null; const X = J.map((j, i) => j.slice(0, p).concat(z(i))), P = p + 1, N = [], g = []; for (let a = 0; a < P; a++) { N.push(new Array(P).fill(0)); g.push(0); } for (let i = 0; i < n; i++) for (let a = 0; a < P; a++) { g[a] += w[i] * X[i][a] * r[i]; for (let b = 0; b < P; b++) N[a][b] += w[i] * X[i][a] * X[i][b]; }
      const S = solve(N, g); if (!S) return null; let f = 0; for (let i = 0; i < n; i++) { let e = r[i]; for (let a = 0; a < P; a++) e -= X[i][a] * S.x[a]; f += w[i] * e * e; } const df = n - P, v = Math.max(f / df, 2.5e-7 * m[0] * m[0]); return { t: S.x[P - 1] / Math.sqrt(v * S.inv[P - 1][P - 1]), d: S.x[1] / q.R, se: Math.sqrt(v * S.inv[1][1]) / q.R, x: S.x[P - 1], df };
    };
    const o = { curve: one(i => -t[i] * t[i] * J[i][0]), slow: one(i => Math.exp(-t[i] / 20)) }; let best = null, gb = null; for (let j = 0; j < n; j++) { const e = one(i => i === j ? 1 : 0); if (j === 0) o.first = e; if (e && (!best || Math.abs(e.t) > Math.abs(best.t))) best = Object.assign(e, { j }); if (j) { const h = one(i => i >= j ? m[i] : 0); if (h && (!gb || Math.abs(h.t) > Math.abs(gb.t))) gb = Object.assign(h, { j }); } } o.echo = best; o.gain = gb; return o;
  }
  /* Tail plateau: starts at the LAST four echoes and grows backward, so early echoes cannot enter it by construction. */
  function slope(t, y, a, b) { let X = 0, Y = 0, xx = 0, xy = 0; const n = b - a; for (let i = a; i < b; i++) { X += t[i] / n; Y += y[i] / n; } for (let i = a; i < b; i++) { xx += (t[i] - X) ** 2; xy += (t[i] - X) * (y[i] - Y); } return { m: xy / xx, c: Y - xy / xx * X }; }
  function plateau(t, s) {
    const n = s.length, need = 4, S = Array.from(s); if (n < need + 1) return null; const lv = k => { const v = S.slice(k), m = med(v); return { m, sd: Math.max(1.4826 * med(v.map(x => Math.abs(x - m))), .02 * m) }; };
    let k = n - need, q = lv(k); while (k > 1 && S[k - 1] <= q.m + 3 * q.sd) q = lv(--k);
    const P = q.m, y = S.map(Math.log); if (P > .7 * S[0]) return null; const tail = -slope(t, y, k, n).m, l = slope(t, y, 0, Math.max(2, Math.min(k + 1, n))), early = -l.m; if (!(early > 0)) return null;
    const pred = Math.exp(l.c + l.m * t[(k + n - 1) >> 1]); if (tail > .35 * early || P < 1.3 * pred) return null; return { level: P, sd: q.sd, from: k, count: n - k };
  }
  const pc = x => (100 * Math.abs(x)).toFixed(0) + '%';
  /* The automatic liver method. t in ms, s > 0. opt.muscle = mean muscle signal on the first echo, same image scaling (optional). Returns R in 1/ms, limits, flags and everything the report needs. */
  function auto(tIn, sIn, opt) {
    const ord = Array.from(tIn, (_, i) => i).sort((a, b) => tIn[a] - tIn[b]), t = Float64Array.from(ord, i => tIn[i]), s = Float64Array.from(ord, i => sIn[i]), n = t.length, flags = [], add = (level, code, msg, fix) => flags.push({ level, code, msg, fix: fix || '' }), k = x => K[x].v;
    const end = o => { o.flags = flags; o.qc = flags.some(f => f.level === 'unreliable') ? 'unreliable' : flags.some(f => f.level === 'caution') ? 'caution' : 'acceptable'; return o; };
    if (n < k('minEchoes')) { add('unreliable', 'too-few', 'Only ' + n + ' valid echoes; at least ' + k('minEchoes') + ' are needed.', 'Repeat with more echoes.'); return end({ R: null }); }
    const m = fit(t, s, false), q = n >= 5 ? fit(t, s, true) : null, tail = plateau(t, s);
    if (!m) { add('unreliable', 'no-fit', s[n - 1] >= s[0] ? 'Signal does not fall with echo time.' : 'No meaningful decay could be fitted.', 'Check that echo times and signals belong to the same ROI and series.'); return end({ R: null, tail }); }
    const F = q ? (m.rss - q.rss) / (q.rss / (n - 3) + 1e-12 * s[0] * s[0]) : 0, useP = !!q && (F > k('plateauF') || (!!tail && F > Math.max(4, tc(n - 3) ** 2))), b = useP ? q : m, c = b.P * b.P; b.usesP = useP;
    const df = n - 3, scatter = Math.sqrt(b.rss / (df > 0 ? ch(df) : .0158)), cmax = Math.max(useP ? c : 0, (k('noiseRatio') * scatter) ** 2), s2 = Math.max(sigma2(t, s, b.R, b.A * b.A, c, b.p), 1e-10 * s[0] * s[0]);
    let ci = profile(t, s, b, tc(Math.max(1, df)), s2, cmax); const up = ci[1] / b.R - 1, dn = 1 - ci[0] / b.R, rel = Math.sqrt(b.rss / n) / s[0], x = b.R * t[0];
    let usable = n; if (useP) { usable = 0; while (usable < n && s[usable] > k('keep') * b.P) usable++; }
    const o = { R: b.R, S0: b.A, P: b.P, rss: b.rss, n, p: b.p, model: useP ? 'plateau' : 'exponential', usable, tail, F, mono: m, quad: q, rel, up, dn, ci: [ci[0] * (1 - k('allowance')), ci[1] * (1 + k('allowance'))], probes: null };
    /* decay sampling */
    if (useP && usable < k('minUsable')) add('unreliable', 'plateau-early', 'Only ' + usable + ' echo' + (usable === 1 ? '' : 'es') + ' lie above twice the apparent plateau, so the decay is barely sampled.', 'Iron may be high. Repeat at 1.5 T if possible, with a first TE and echo spacing of 1 ms or less, or use an ultrashort-TE sequence.');
    else if (useP && usable < k('minUsable') + 1) add('caution', 'few-usable', 'Only ' + usable + ' echoes lie above twice the apparent plateau.', 'Closer echo spacing would help.');
    if (x > k('te1')) add('unreliable', 'te1-long', 'The first echo comes after ' + x.toFixed(1) + ' T2* periods, so most of the signal was already gone.', 'Use a shorter first TE.');
    else if (x > k('te1Warn')) add('caution', 'te1-long', 'The first echo comes after ' + x.toFixed(1) + ' T2* periods.', 'A shorter first TE would help.');
    /* uncertainty */
    if (dn > k('down') || (up > k('up') && !(rel < k('lowNoise') && F < 4 && !useP))) add('unreliable', 'uncertain', 'R2* is poorly determined: the data allow ' + (1000 * o.ci[0]).toFixed(0) + ' to ' + (o.ci[1] < 5 ? (1000 * o.ci[1]).toFixed(0) : 'very high values') + ' s⁻¹.', 'More echoes, a longer echo train or higher signal is needed.');
    else if (up > k('accUp') || dn > k('accUp')) add('caution', 'wide', 'The 95% range of R2* is wide (' + (1000 * o.ci[0]).toFixed(0) + ' to ' + (o.ci[1] < 5 ? (1000 * o.ci[1]).toFixed(0) : 'above 5000') + ' s⁻¹).', 'Longer echo times or higher signal would narrow it.');
    if (n < 5) add('caution', 'few-echoes', 'With only ' + n + ' echoes, signal faults cannot be tested.', '');
    if (1 / b.R > k('t2max')) add('unreliable', 'too-long', 'Fitted T2* is over ' + k('t2max') + ' ms, longer than any healthy liver. The curve probably shows vessels or noise, not liver.', 'Check that liver is visible on the first echo. Iron may be very high.');
    /* Muscle reference: if most liver signal vanished before the first echo, what is left (vessels, noise) extrapolates to far less than muscle. */
    if (opt && opt.muscle > 0) { o.toMuscle = b.A / opt.muscle; if (o.toMuscle < k('muscle')) add('unreliable', 'below-muscle', 'The fitted signal is only ' + pc(o.toMuscle) + ' of muscle, so most liver tissue is missing from this curve. Its signal was probably lost before the first echo.', 'Iron may be very high. Repeat with a shorter first TE, at 1.5 T, or with an ultrashort-TE or R2-based method.'); }
    /* clipping: two or more equal signals at the top of the scale while the decay is not flat */
    const flat = Math.abs(s[0] - s[1]) < 1e-6 * s[0] && b.R * (t[1] - t[0]) > .02; if (flat) add('unreliable', 'clipping', 'The first signals are identical although the signal is decaying: they are probably clipped (saturated) or copied twice.', 'Check image scaling and re-export the values.');
    /* fault tests */
    /* A faint plateau, too weak to change the estimate, can still imitate a fault. So the fault tests allow for one whenever it improves the fit. */
    const useQ = !useP && !!q && q.P > 0 && F > 4, bt = useQ ? Object.assign(q, { usesP: true }) : b;
    const pr = o.probes = probes(t, s, bt);
    const T = (z, a) => z && Math.abs(z.t) > tq(a, z.df), hit = (z, code, what, fix, extra) => { const bad = Math.abs(z.d) > k('faultShift') || extra; add(bad ? 'unreliable' : 'caution', code, what + (Math.abs(z.d) >= .005 ? ' Allowing for it would change R2* by about ' + pc(z.d) + '.' : ''), fix); if (z.d < 0) o.ci[0] = Math.max(0, Math.min(o.ci[0], b.R * (1 + z.d))); else o.ci[1] = Math.max(o.ci[1], b.R * (1 + z.d)); };
    /* One odd echo can imitate every other fault. If a single echo stands out, the other tests are repeated without it. */
    const al = k('faultAlpha'), odd = T(pr.first, al) && pr.first.x < 0 ? Object.assign(pr.first, { j: 0 }) : T(pr.echo, al / n) ? pr.echo : null; let rest = pr;
    if (odd && n >= 6) { const t2 = t.filter((_, i) => i !== odd.j), y2 = s.filter((_, i) => i !== odd.j), b2 = fit(t2, y2, useP || useQ); if (b2) { b2.usesP = useP || useQ; rest = probes(t2, y2, b2); rest.shifted = b2.R / bt.R - 1; if (rest.gain) rest.gain.j += rest.gain.j >= odd.j ? 1 : 0; } }
    const cu = rest.curve, slow = rest.slow, gain = rest.gain;
    if (cu && cu.t > 0 && (T(cu, al) || cu.t > tq(2 * k('concaveAlpha'), cu.df))) hit(cu, 'concave', 'Signal falls faster at late echoes than an exponential can. This suggests an uneven magnetic field, clipped early echoes or a scaling change, and makes iron look too high or too low.', 'Move the ROI away from lung, bowel and metal; check image scaling.');
    else if (T(cu, al) || T(slow, al)) hit(!cu || (slow && Math.abs(slow.t) > Math.abs(cu.t)) ? slow : cu, 'slow-part', 'Part of the signal decays more slowly than the rest. This suggests vessels, bile ducts, fat or patchy iron inside the ROI.', 'Redraw the ROI in uniform liver, away from vessels.');
    if (T(gain, al / n) && Math.abs(gain.x) > .02) hit(gain, 'gain-step', 'Signal jumps by about ' + pc(gain.x) + ' at echo ' + (gain.j + 1) + '.', 'Check whether the images were rescaled between echoes, or belong to two series.', Math.abs(gain.x) > k('gainStep'));
    if (odd && odd.j === 0 && odd.x < 0) hit(odd, 'first-low', 'The first echo is lower than the later echoes predict. Clipping (saturation) or fat-water cancellation can cause this.', 'Check image scaling and possible liver fat.');
    else if (odd) hit(pr.echo, 'outlier', 'Echo ' + (pr.echo.j + 1) + ' does not fit the decay.', 'Look for motion or an ROI that moved on that echo.');
    if (useP && b.P > 1.25 * k('noiseRatio') * scatter) add('caution', 'high-plateau', 'The apparent plateau is high for its scatter. It may be slowly decaying tissue such as vessels. Large ROIs or many coil channels can also cause this.', 'Check the ROI on the late echoes.');
    const lim = z => z ? Math.abs(z.d) + tq(.1, z.df) * z.se : 1; o.undetected = Math.max(lim(pr.curve), lim(pr.slow));
    if (n >= 5 && o.undetected > k('accFault') && !flags.some(f => f.level !== 'info')) add('caution', 'fault-possible', 'The data cannot rule out a hidden slow component, such as a vessel, that would change R2* noticeably.', 'Confirm ROI placement on the images.');
    return end(o);
  }
  return { K, tq, plateau, auto, sigma2, profile, probes, tc, med, solve, inner, fit, golden, RMAX, RMIN };
});
