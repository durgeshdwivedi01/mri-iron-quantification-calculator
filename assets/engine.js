/*
 * MRI iron quantification: calculation engine.
 * Pure functions, no DOM, no network. Runs in the browser (window.IronEngine) and in Node (module.exports).
 * Internally TE is in ms and R2* in 1/ms; every public result reports R2* in 1/s and T2* in ms.
 */
(function (root, factory) {
  if (typeof module === 'object' && module.exports) module.exports = factory();
  else root.IronEngine = factory();
})(typeof self !== 'undefined' ? self : this, function () {
  'use strict';
  const VERSION = '2.0.0';

  /* ---------- Configurable thresholds. basis: "published" or "provisional" ---------- */
  const QC = {
    heR2: { v: 0.995, basis: 'published', src: 'he2008', text: 'R² needed to stop removing late echoes' },
    heStep: { v: 0.025, basis: 'published', src: 'he2008', text: 'T2* change per removed echo below which truncation is stable' },
    heNormalT2: { v: 20, basis: 'published', src: 'he2008', text: 'Cardiac T2* (ms) above which the full fit is accepted even if R² is below 0.995' },
    noPlateau: { v: 0.03, basis: 'provisional', text: 'RMSE divided by S0 below which a decay without a plateau is fitted whole (addition to the published rule)' },
    minFitEchoes: { v: 3, basis: 'provisional', text: 'Fewest echoes that can be fitted' },
    minReportEchoes: { v: 4, basis: 'provisional', text: 'Fewest echoes for a reportable result' },
    comfortableEchoes: { v: 5, basis: 'provisional', text: 'Fewer included echoes than this prompts review' },
    r2Caution: { v: 0.98, basis: 'provisional', text: 'R² below this prompts review' },
    r2Unreliable: { v: 0.90, basis: 'provisional', text: 'R² below this makes the result unreliable (unless residuals are small, see nRMSE)' },
    nrmseCaution: { v: 0.05, basis: 'provisional', text: 'RMSE divided by S0 above this prompts review' },
    nrmseUnreliable: { v: 0.10, basis: 'provisional', text: 'RMSE divided by S0 above this makes the result unreliable' },
    ciCaution: { v: 0.20, basis: 'provisional', text: '95% CI half-width of R2* (relative) that prompts review' },
    ciUnreliable: { v: 0.50, basis: 'provisional', text: '95% CI half-width of R2* (relative) that makes the result unreliable' },
    floorFactor: { v: 2, basis: 'published', src: 'storey2007', text: 'Signal should exceed this multiple of the noise level to be used' },
    te1Caution: { v: 1, basis: 'provisional', text: 'First TE divided by T2* above this prompts review' },
    te1Unreliable: { v: 2, basis: 'provisional', text: 'First TE divided by T2* above this makes the result unreliable' },
    t2min3T: { v: 2, basis: 'published', src: 'guo2009', text: 'T2* (ms) at 3 T below which measurement failed in some patients' },
    roiCv: { v: 0.20, basis: 'provisional', text: 'Between-ROI coefficient of variation of R2* that prompts review' },
    modelDiff: { v: 0.10, basis: 'provisional', text: 'R2* difference between fitting models that prompts review' }
  };

  const CAL = {
    garbowski: { organ: 'liver', field: 1.5, label: 'Garbowski 2014', src: 'garbowski2014', kind: 'power', a: 31.94, b: -1.014,
      eq: 'LIC = 31.94 × (T2* at 1.5 T)^−1.014', range: [1.7, 42.3] },
    hernando15: { organ: 'liver', field: 1.5, label: 'Hernando 2023 (1.5 T)', src: 'hernando2023', kind: 'linear', a: -0.16, b: 0.02603,
      eq: 'LIC = −0.16 + 0.02603 × R2*', range: null },
    hernando30: { organ: 'liver', field: 3, label: 'Hernando 2023 (3.0 T)', src: 'hernando2023', kind: 'linear', a: -0.03, b: 0.01349,
      eq: 'LIC = −0.03 + 0.01349 × R2*', range: null },
    hernando289: { organ: 'liver', field: 2.89, label: 'Hernando 2023 (2.89 T)', src: 'hernando2023', kind: 'linear', a: -0.03, b: 0.01400,
      eq: 'LIC = −0.03 + 0.01400 × R2*', range: null },
    carpenter: { organ: 'heart', field: 1.5, label: 'Carpenter 2011', src: 'carpenter2011', kind: 'power', a: 45.0, b: -1.22,
      eq: 'MIC = 45.0 × (T2* at 1.5 T)^−1.22', range: null }
  };
  /* R2*(3T) = slope * R2*(1.5T) + intercept */
  const CONV = {
    storey: { label: 'Storey 2007', src: 'storey2007', liver: { m: 2.00, c: -11 }, heart: { m: 1.88, c: -15 }, max15: { liver: 1400, heart: 346 } },
    alam: { label: 'Alam 2016', src: 'alam2016', liver: { m: 2.051, c: -25.426 }, heart: { m: 1.942, c: -13.33 }, max15: null }
  };

  const LIC_GRADES = [
    { max: 1.8, name: 'Normal', key: 'normal' }, { max: 3.2, name: 'Borderline', key: 'borderline' },
    { max: 7, name: 'Mild overload', key: 'mild' }, { max: 15, name: 'Moderate overload', key: 'moderate' },
    { max: Infinity, name: 'Severe overload', key: 'severe' }];
  /* Published boundaries: <1.8, 1.8-3.2, 3.2-7, 7-15, >15. A value exactly on a boundary goes to the higher band,
     except 15.0, which stays moderate because severe is published as >15. */
  function gradeLiver(lic) {
    if (!(lic > -1e9)) return null;
    if (lic < 1.8) return LIC_GRADES[0]; if (lic < 3.2) return LIC_GRADES[1];
    if (lic < 7) return LIC_GRADES[2]; if (lic <= 15) return LIC_GRADES[3]; return LIC_GRADES[4];
  }
  const HEART_CUTS = { 1.5: [20, 10], 3: [12, 5.5] };
  function gradeHeart(t2, field) {
    const c = HEART_CUTS[field >= 2.8 ? 3 : 1.5];
    if (!(t2 > 0)) return null;
    if (t2 > c[0]) return { name: 'Normal', key: 'normal' };
    if (t2 >= c[1]) return { name: 'Iron overload', key: 'moderate' };
    return { name: 'Severe iron overload', key: 'severe' };
  }

  const toT2 = r2 => 1000 / r2, toR2 = t2 => 1000 / t2;
  const is3T = f => f >= 2.8;
  function to15(r2, organ, method) { const k = CONV[method][organ]; return (r2 - k.c) / k.m; }
  function to3(r2, organ, method) { const k = CONV[method][organ]; return k.m * r2 + k.c; }
  function applyCal(id, r2) { const c = CAL[id]; return c.kind === 'power' ? c.a * Math.pow(1000 / r2, c.b) : c.a + c.b * r2; }

  /* Iron concentration from R2* (1/s) at the measured field. */
  function iron(r2, organ, field, calId, conv) {
    const c = CAL[calId]; let r = r2, converted = false;
    if (c.field === 1.5 && is3T(field)) { r = to15(r2, organ, conv); converted = true; }
    return { value: applyCal(calId, r), r2used: r, converted };
  }
  function defaultCal(organ) { return organ === 'heart' ? 'carpenter' : 'garbowski'; }
  function calOptions(organ, field) {
    if (organ === 'heart') return ['carpenter'];
    return field === 1.5 ? ['garbowski', 'hernando15'] : field === 2.89 ? ['garbowski', 'hernando289'] : ['garbowski', 'hernando30'];
  }

  /* ---------- statistics ---------- */
  function lgamma(x) { const g = [76.18009172947146, -86.50532032941677, 24.01409824083091, -1.231739572450155, 0.1208650973866179e-2, -0.5395239384953e-5];
    let y = x, t = x + 5.5; t -= (x + 0.5) * Math.log(t); let s = 1.000000000190015; for (const k of g) s += k / ++y; return -t + Math.log(2.5066282746310005 * s / x); }
  function betacf(a, b, x) { let c = 1, d = 1 - (a + b) * x / (a + 1); d = 1 / (Math.abs(d) < 1e-30 ? 1e-30 : d); let h = d;
    for (let m = 1; m < 300; m++) { const m2 = 2 * m; let aa = m * (b - m) * x / ((a + m2 - 1) * (a + m2));
      d = 1 + aa * d; c = 1 + aa / c; d = 1 / (Math.abs(d) < 1e-30 ? 1e-30 : d); if (Math.abs(c) < 1e-30) c = 1e-30; h *= d * c;
      aa = -(a + m) * (a + b + m) * x / ((a + m2) * (a + m2 + 1)); d = 1 + aa * d; c = 1 + aa / c; d = 1 / (Math.abs(d) < 1e-30 ? 1e-30 : d); if (Math.abs(c) < 1e-30) c = 1e-30;
      const del = d * c; h *= del; if (Math.abs(del - 1) < 1e-12) break; } return h; }
  function ibeta(a, b, x) { if (x <= 0) return 0; if (x >= 1) return 1; const bt = Math.exp(lgamma(a + b) - lgamma(a) - lgamma(b) + a * Math.log(x) + b * Math.log(1 - x));
    return x < (a + 1) / (a + b + 2) ? bt * betacf(a, b, x) / a : 1 - bt * betacf(b, a, 1 - x) / b; }
  function tcrit(df) { let lo = 0, hi = 1000; for (let i = 0; i < 100; i++) { const t = (lo + hi) / 2; ibeta(df / 2, 0.5, df / (df + t * t)) > 0.05 ? lo = t : hi = t; } return (lo + hi) / 2; }

  /* ---------- fitting ---------- */
  function stats(te, s, f, R, S0, extra, p) {
    const n = te.length, m = s.reduce((a, b) => a + b, 0) / n; let rss = 0, tss = 0; const res = [];
    for (let i = 0; i < n; i++) { const e = s[i] - f(te[i]); res.push(e); rss += e * e; tss += (s[i] - m) ** 2; }
    return Object.assign({ n, S0, R2: R * 1000, T2: 1 / R, r2: tss > 0 ? 1 - rss / tss : NaN, rss, rmse: Math.sqrt(rss / n), nrmse: Math.sqrt(rss / n) / S0, residuals: res, df: n - p }, extra);
  }
  function loglin(te, s) {
    const n = te.length; if (n < 2) return null; let mx = 0, my = 0; const y = s.map(Math.log);
    for (let i = 0; i < n; i++) { mx += te[i] / n; my += y[i] / n; } let sxy = 0, sxx = 0, syy = 0;
    for (let i = 0; i < n; i++) { sxy += (te[i] - mx) * (y[i] - my); sxx += (te[i] - mx) ** 2; syy += (y[i] - my) ** 2; }
    return { slope: sxy / sxx, icpt: my - sxy / sxx * mx, r2: syy > 0 ? sxy * sxy / sxx / syy : NaN, sxx, sse: Math.max(0, syy - sxy * sxy / sxx) };
  }
  function fitLogLinear(te, s) {
    const L = loglin(te, s); if (!L || te.length < 3 || !(L.slope < 0)) return null;
    const R = -L.slope, S0 = Math.exp(L.icpt), out = stats(te, s, t => S0 * Math.exp(-R * t), R, S0, {}, 2);
    out.r2 = L.r2; out.r2space = 'ln(signal)'; const se = Math.sqrt(L.sse / (te.length - 2) / L.sxx); return addCI(out, se);
  }
  function addCI(o, sePerMs) { const h = tcrit(o.df) * sePerMs * 1000; o.seR2 = sePerMs * 1000; o.ciR2 = [o.R2 - h, o.R2 + h]; o.relCI = h / o.R2; return o; }

  /* Two-parameter mono-exponential least squares. S0 is linear, so it is eliminated exactly and
     only R2* is iterated (Gauss-Newton on the projected problem, step limited to a factor of two).
     The Excel workbook runs the same iteration with worksheet formulas. */
  function sums(te, s, R) { let A = 0, B = 0, C = 0, D = 0, E = 0; for (let i = 0; i < te.length; i++) { const e = Math.exp(-R * te[i]), e2 = e * e; A += e2; B += te[i] * e2; C += te[i] * te[i] * e2; D += s[i] * e; E += s[i] * te[i] * e; } return { A, B, C, D, E }; }
  function fitMono(te, s) {
    const n = te.length; if (n < 3) return null; const L = loglin(te, s); let R = Math.min(5, Math.max(0.0005, -L.slope)), conv = false;
    for (let k = 0; k < 200; k++) { const q = sums(te, s, R), dR = -(q.E * q.A - q.D * q.B) * q.A / (q.D * (q.C * q.A - q.B * q.B)); const Rn = Math.min(5, 2 * R, Math.max(0.0001, 0.5 * R, R + dR));
      if (Math.abs(Rn - R) < 1e-12 * R) { R = Rn; conv = true; break; } R = Rn; }
    if (!conv || R <= 0.00011 || R >= 4.99) return null;
    const q = sums(te, s, R), S0 = q.D / q.A, out = stats(te, s, t => S0 * Math.exp(-R * t), R, S0, {}, 2);
    const se = Math.sqrt(out.rss / out.df / (S0 * S0 * (q.C - q.B * q.B / q.A))); return addCI(out, se);
  }
  /* S = S0 exp(-R TE) + C. For a trial R the pair (S0, C) is linear; R is found by golden-section search on a log grid. */
  function fitOffset(te, s) {
    const n = te.length; if (n < 5) return null; const ms = s.reduce((a, b) => a + b, 0) / n;
    const lin = R => { let mx = 0, xx = 0, xy = 0; const x = te.map(t => Math.exp(-R * t)); x.forEach(v => mx += v / n); for (let i = 0; i < n; i++) { xx += (x[i] - mx) ** 2; xy += (x[i] - mx) * (s[i] - ms); } let S0 = xy / xx, C = ms - S0 * mx;
      if (C < 0) { let a = 0, b = 0; for (let i = 0; i < n; i++) { a += x[i] * s[i]; b += x[i] * x[i]; } S0 = a / b; C = 0; } let r = 0; for (let i = 0; i < n; i++) r += (s[i] - S0 * x[i] - C) ** 2; return { S0, C, r }; };
    let best = [Infinity, 0]; const G = 160, u = i => Math.log(0.002) + i * Math.log(2500) / G; for (let i = 0; i <= G; i++) { const r = lin(Math.exp(u(i))).r; if (r < best[0]) best = [r, i]; }
    if (best[1] === 0 || best[1] === G) return null; let a = u(best[1] - 1), b = u(best[1] + 1); const g = 0.6180339887498949;
    for (let k = 0; k < 80; k++) { const c = b - g * (b - a), d = a + g * (b - a); lin(Math.exp(c)).r < lin(Math.exp(d)).r ? b = d : a = c; }
    const R = Math.exp((a + b) / 2), L = lin(R); if (!(L.S0 > 0)) return null;
    const out = stats(te, s, t => L.S0 * Math.exp(-R * t) + L.C, R, L.S0, { C: L.C }, 3);
    /* covariance from the 3-parameter Jacobian */
    const J = te.map(t => { const e = Math.exp(-R * t); return [e, -L.S0 * t * e, 1]; }), N = [[0, 0, 0], [0, 0, 0], [0, 0, 0]]; J.forEach(r => { for (let i = 0; i < 3; i++) for (let j = 0; j < 3; j++) N[i][j] += r[i] * r[j]; });
    const det = N[0][0] * (N[1][1] * N[2][2] - N[1][2] ** 2) - N[0][1] * (N[0][1] * N[2][2] - N[1][2] * N[0][2]) + N[0][2] * (N[0][1] * N[1][2] - N[1][1] * N[0][2]);
    const v = (N[0][0] * N[2][2] - N[0][2] ** 2) / det; return addCI(out, Math.sqrt(out.rss / out.df * v));
  }
  /* Noise-corrected (second moment of a Rician magnitude): S^2 = S0^2 exp(-2R TE) + c, fitted to squared signals. */
  function fitNoise(te, s) {
    const o = fitOffset(te, s.map(v => v * v)); if (!o) return null; const R = o.R2 / 2000, S0 = Math.sqrt(o.S0), c = o.C;
    const out = stats(te, s, t => Math.sqrt(S0 * S0 * Math.exp(-2 * R * t) + c), R, S0, { C: Math.sqrt(c), sigma: Math.sqrt(c / 2) }, 3); return addCI(out, o.seR2 / 2000);
  }

  /* Truncation rule from He 2008 (abstract) and He 2013, with one addition (noPlateau): the published rule was
     built to remove noise-floor echoes in the heart. Without a plateau it can strip a noisy but healthy decay
     down to three echoes, so a decay with no plateau and small residuals is kept whole. */
  function truncate(te, s, organ) {
    const N = te.length, min = QC.minFitEchoes.v, path = []; let full = fitMono(te, s);
    path.push({ n: N, fit: full });
    if (full && full.r2 > QC.heR2.v) return { fit: full, n: N, reason: 'All echoes accepted: R² is above 0.995.', path, met: true };
    if (full && organ === 'heart' && full.T2 > QC.heNormalT2.v) return { fit: full, n: N, reason: 'All echoes accepted: cardiac T2* is above 20 ms, so R² below 0.995 is tolerated.', path, met: true };
    if (full && full.nrmse < QC.noPlateau.v && !noiseFloor(te, s)) return { fit: full, n: N, reason: 'All echoes accepted: no plateau was found and one exponential fits every echo to within ' + (100 * QC.noPlateau.v) + '% of S0, so truncation has nothing to correct.', path, met: true };
    let n = N, f = full;
    while (n > min && !(f && f.r2 > QC.heR2.v)) { n--; f = fitMono(te.slice(0, n), s.slice(0, n)); path.push({ n, fit: f }); }
    if (!(f && f.r2 > QC.heR2.v)) return { fit: f, n, reason: 'R² never exceeded 0.995, even with only ' + n + ' echoes.', path, met: false };
    let stable = false;
    while (n > min) { const g = fitMono(te.slice(0, n - 1), s.slice(0, n - 1)); path.push({ n: n - 1, fit: g }); if (!g) break; const drop = (f.T2 - g.T2) / f.T2; n--; f = g; if (drop < QC.heStep.v) { stable = true; break; } }
    return { fit: f, n, met: stable, path, reason: stable ? 'Late echoes removed until R² exceeded 0.995 and removing one more changed T2* by less than 2.5%.' : 'Late echoes removed until R² exceeded 0.995, but T2* was still changing when only ' + n + ' echoes were left.' };
  }

  /* Plateau detector. Looks for a tail of at least 4 echoes, below 60% of the first signal, that decays
     less than one third as fast as the signal did before it. A high tail (above 25%) is ignored when one
     exponential already describes every echo to within 3% of S0. Reports the tail mean as the apparent floor.
     A plateau can be noise, but also vessels, fat or slowly decaying tissue: ROI means alone cannot tell. */
  function noiseFloor(te, s) {
    const N = te.length, whole = N >= 3 ? fitMono(te, s) : null, plain = whole && whole.nrmse < 0.03;
    for (let k = 1; k <= N - 4; k++) {
      const t = te.slice(k), y = s.slice(k), m = y.reduce((a, b) => a + b, 0) / y.length; if (m > 0.6 * s[0] || (plain && m > 0.25 * s[0])) continue;
      const early = -loglin(te.slice(0, k + 1), s.slice(0, k + 1)).slope, tail = -loglin(t, y).slope;
      if (early > 0 && tail < early / 3) { const sd = Math.sqrt(y.reduce((a, b) => a + (b - m) ** 2, 0) / (y.length - 1)); return { level: m, sd, from: k, te: te[k], count: y.length }; }
    }
    return null;
  }

  const F = (level, code, msg, fix) => ({ level, code, msg, fix });
  const RANK = { info: 0, caution: 1, unreliable: 2 };
  function worst(flags) { const r = Math.max(0, ...flags.map(f => RANK[f.level])); return ['acceptable', 'caution', 'unreliable'][r]; }

  /* Clean one ROI. Nothing is dropped silently: every excluded echo carries its reason. */
  function clean(teIn, sIn, excluded) {
    const flags = [], rows = teIn.map((t, i) => ({ i, te: t, s: sIn[i], use: true, why: '' }));
    rows.forEach(r => { if (excluded && excluded.has(r.i)) { r.use = false; r.why = 'Excluded by user'; } else if (!Number.isFinite(r.te)) { r.use = false; r.why = 'Echo time missing or not a number'; } else if (r.te <= 0) { r.use = false; r.why = 'Echo time must be greater than zero'; } else if (!Number.isFinite(r.s)) { r.use = false; r.why = 'Signal missing or not a number'; } else if (r.s <= 0) { r.use = false; r.why = 'Signal is zero or negative'; } });
    const seen = {}; let dup = false; rows.filter(r => Number.isFinite(r.te) && r.te > 0 && r.use).forEach(r => { if (seen[r.te]) dup = true; seen[r.te] = 1; });
    const bad = rows.filter(r => !r.use && r.why !== 'Excluded by user' && !(isBlank(r.te) && isBlank(r.s)));
    if (bad.length) flags.push(F('caution', 'invalid-rows', bad.length + (bad.length === 1 ? ' echo row' : ' echo rows') + ' could not be used: ' + bad.map(r => 'echo ' + (r.i + 1) + ' (' + r.why.toLowerCase() + ')').join(', ') + '.', 'Correct or re-export the values. Zero or negative signal cannot come from a magnitude image.'));
    if (dup) flags.push(F('unreliable', 'duplicate-te', 'The same echo time appears more than once.', 'Check that TE and signal columns were pasted in the right order and that two series were not merged.'));
    const ok = rows.filter(r => r.use), sorted = ok.slice().sort((a, b) => a.te - b.te);
    if (sorted.some((r, k) => r !== ok[k])) flags.push(F('info', 'te-order', 'Echo times were not in ascending order and were sorted for fitting.', ''));
    const mx = sorted.length ? sorted[sorted.length - 1].te : 0;
    if (mx && mx < 0.2) flags.push(F('unreliable', 'te-units', 'Echo times look like seconds, not milliseconds (largest is ' + mx + ').', 'Multiply echo times by 1000.'));
    if (mx > 200) flags.push(F('unreliable', 'te-units', 'Echo times look like microseconds or are far longer than any T2* protocol (largest is ' + mx + ').', 'Enter echo times in milliseconds.'));
    return { rows, sorted, flags };
  }
  const isBlank = v => v === null || v === undefined || Number.isNaN(v);

  /* Analyze one ROI. opt: organ, field, method ('truncation'|'all'|'loglinear'|'offset'|'noise'), excluded:Set */
  function analyzeRoi(teIn, sIn, opt) {
    const b = analyzeOne(teIn, sIn, opt), flags = b.flags, first = b.te[0];
    /* Removing early echoes can turn a severe case into a normal-looking one, so it is never silent. */
    const lead = b.rows.filter(r => r.te > 0 && !r.use && (first === undefined || r.te < first)).length, mine = b.rows.filter(r => /user/.test(r.why)).length;
    if (lead) flags.push(F(lead > 1 ? 'unreliable' : 'caution', 'early-missing', (lead === 1 ? 'The earliest echo is' : 'The ' + lead + ' earliest echoes are') + ' missing or excluded. Early echoes carry most of the information about high iron, so iron may be badly underestimated.', 'Restore the early echoes, or repeat the acquisition.'));
    if (mine) { const full = analyzeOne(teIn, sIn, Object.assign({}, opt, { excluded: null })), blocked = full.qc === 'unreliable' && (lead > 0 || mine > 1);
      flags.push(F(blocked ? 'unreliable' : 'caution', 'user-excluded', mine + (mine === 1 ? ' echo was' : ' echoes were') + ' excluded by hand.' + (full.fit ? ' With every echo, R2* is ' + full.fit.R2.toFixed(0) + ' s⁻¹ and quality is ' + full.qc + '.' : ''), blocked ? 'Removing several echoes from unreliable data cannot make it reliable. Repeat the acquisition or redraw the ROI.' : 'Record the reason for the exclusion.')); }
    b.qc = worst(flags); return b;
  }
  function analyzeOne(teIn, sIn, opt) {
    const c = clean(teIn, sIn, opt.excluded), flags = c.flags, te = c.sorted.map(r => r.te), s = c.sorted.map(r => r.s), N = te.length;
    const base = { rows: c.rows, te, s, N, flags, fit: null, alt: {}, floor: null };
    if (flags.some(f => f.code === 'te-units' || f.code === 'duplicate-te')) { base.qc = 'unreliable'; return base; }
    if (N < QC.minFitEchoes.v) { flags.push(F('unreliable', 'too-few', 'Only ' + N + ' usable echo' + (N === 1 ? '' : 'es') + '; at least 3 are needed to fit and 4 to report.', 'Enter more echoes or repeat the acquisition with more echoes.')); base.qc = 'unreliable'; return base; }
    const floor = base.floor = noiseFloor(te, s), tr = truncate(te, s, opt.organ);
    const all = { truncation: tr.fit, all: fitMono(te, s), offset: fitOffset(te, s), noise: fitNoise(te, s) };
    all.loglinear = fitLogLinear(te.slice(0, tr.n), s.slice(0, tr.n));
    base.alt = all; base.trunc = tr; base.fit = all[opt.method]; base.n = opt.method === 'truncation' || opt.method === 'loglinear' ? tr.n : N;
    base.reason = opt.method === 'truncation' || opt.method === 'loglinear' ? tr.reason : 'All valid echoes are used by this model.';
    c.sorted.forEach((r, k) => { r.used = k < base.n; if (!r.used) r.why = 'Removed by truncation (' + (floor && k >= floor.from ? 'at or near the noise floor' : 'late echo') + ')'; });
    const f = base.fit;
    if (!f) { flags.push(F('unreliable', 'no-fit', 'No physically meaningful decay could be fitted with this model.', s[N - 1] >= s[0] ? 'Signal does not fall with echo time. Check that TE and signal belong to the same ROI and series.' : 'Try another fitting model, or repeat the acquisition.')); base.qc = 'unreliable'; return base; }
    qcFit(base, f, opt, tr); base.qc = worst(flags); return base;
  }
  function qcFit(b, f, opt, tr) {
    const { te, s, flags, floor, n } = b, T = opt.field, trunc = opt.method === 'truncation' || opt.method === 'loglinear', plateauModel = opt.method === 'offset' || opt.method === 'noise', normalHeart = opt.organ === 'heart' && f.T2 > QC.heNormalT2.v;
    const usable = floor ? s.filter((v, i) => i < floor.from && v > QC.floorFactor.v * floor.level).length : null;
    b.usable = usable;
    if (floor) {
      if (usable < QC.minReportEchoes.v) flags.push(F('unreliable', 'noise-floor-early', 'Signal reaches an apparent floor (about ' + floor.level.toPrecision(3) + ') after only ' + usable + ' usable echo' + (usable === 1 ? '' : 'es') + ', so the decay is barely sampled.', (T >= 2.8 ? 'Repeat at 1.5 T if possible, or shorten' : 'Shorten') + ' the first TE and echo spacing to 1 ms or less, or use an ultrashort-TE sequence. Iron is probably high, but this dataset cannot say how high.'));
      else if (!plateauModel) { const inc = s.slice(0, n).filter((v, i) => v <= QC.floorFactor.v * floor.level || i >= floor.from).length; if (inc) flags.push(F('caution', 'noise-floor-included', inc + (inc === 1 ? ' echo in the fit lies' : ' echoes in the fit lie')+ ' within twice the apparent noise floor. This can lengthen T2* and underestimate iron.', 'Exclude those echoes by hand and compare, or compare with the offset model.')); }
    }
    if (n < QC.minReportEchoes.v) flags.push(F('unreliable', 'too-few', 'Only ' + n + ' echoes support the fit; at least 4 are needed to report.', 'Repeat with a shorter first TE and closer echo spacing.'));
    else if (n < QC.comfortableEchoes.v) flags.push(F('caution', 'few-echoes', 'Only ' + n + ' echoes support the fit.', 'Review the curve; closer echo spacing would help.'));
    if (trunc && !tr.met && n >= QC.minReportEchoes.v) flags.push(F('caution', 'truncation-unstable', tr.reason, 'Inspect the curve and the comparison of fitting models.'));
    const relax = normalHeart && f.nrmse < QC.nrmseCaution.v;
    if (f.r2 < QC.r2Unreliable.v && !relax) flags.push(F('unreliable', 'poor-fit', 'Poor fit: R² = ' + f.r2.toFixed(3) + '.', 'Check the ROI for vessels, motion or artifact, then repeat the measurement.'));
    else if (f.r2 < QC.r2Caution.v && !relax) flags.push(F('caution', 'fit-review', 'R² = ' + f.r2.toFixed(3) + ' is below 0.98.', 'Review the residual plot and ROI placement.'));
    else if (relax && f.r2 < QC.r2Caution.v) flags.push(F('info', 'slow-decay', 'R² = ' + f.r2.toFixed(3) + ' is low because the signal barely decays; residuals are only ' + (100 * f.nrmse).toFixed(1) + '% of S0. This does not undermine a normal T2*.', ''));
    if (f.nrmse > QC.nrmseUnreliable.v) flags.push(F('unreliable', 'residuals', 'Residual error is ' + (100 * f.nrmse).toFixed(1) + '% of S0.', 'Check for motion, fat or an ROI that moved between echoes.'));
    else if (f.nrmse > QC.nrmseCaution.v) flags.push(F('caution', 'residuals', 'Residual error is ' + (100 * f.nrmse).toFixed(1) + '% of S0.', 'Review the residual plot.'));
    if (f.relCI > QC.ciUnreliable.v) flags.push(F('unreliable', 'unstable', 'R2* is poorly determined: its 95% CI is ±' + (100 * f.relCI).toFixed(0) + '%.', 'More usable echoes or higher signal are needed.'));
    else if (f.relCI > QC.ciCaution.v) flags.push(F('caution', 'wide-ci', 'The 95% CI of R2* is ±' + (100 * f.relCI).toFixed(0) + '%.', 'Treat the grade as approximate.'));
    const k = te[0] / f.T2;
    if (k > QC.te1Unreliable.v) flags.push(F('unreliable', 'te1-long', 'The first echo (' + te[0] + ' ms) comes after more than two T2* periods; over 86% of the signal is already gone.', 'Use a first TE well below ' + f.T2.toFixed(1) + ' ms.'));
    else if (k > QC.te1Caution.v) flags.push(F('caution', 'te1-long', 'The first echo (' + te[0] + ' ms) is longer than the fitted T2* (' + f.T2.toFixed(2) + ' ms).', 'Shorten the first TE, or scan at 1.5 T.'));
    if (f.T2 > 2 * te[n - 1]) flags.push(F('info', 'te-short', 'T2* is more than twice the longest echo time used, so its exact value is imprecise. This mainly matters when T2* is near a threshold.', ''));
    if (T >= 2.8 && f.T2 < QC.t2min3T.v) flags.push(F('caution', 't2-limit-3t', 'T2* is below 2 ms at 3 T, where a published study could not measure it in several patients.', 'Confirm at 1.5 T.'));
    const up = []; for (let i = 1; i < n; i++) if (s[i] - s[i - 1] > 0.05 * s[0]) up.push(i + 1);
    if (up.length) flags.push(F('caution', 'nonmonotonic', 'Signal rises at echo ' + up.join(', ') + ' instead of decaying.', 'Possible motion, flow or fat-water interference. Check the ROI on every echo.'));
    if (n >= 3 && Math.abs(s[0] - s[1]) < 1e-9 * s[0] ) flags.push(F('caution', 'clipping', 'The first two signals are identical, which suggests clipping (saturation) or a copy error.', 'Check the image scaling and the exported values.'));
    if (n >= 6 && f.nrmse > 0.01) { const w = 2 * Math.PI * 0.217 * T / 1.5, m = f.residuals.slice(0, n), t = te.slice(0, n), cx = t.map((v, i) => Math.cos(w * v)), mc = cx.reduce((a, b) => a + b, 0) / n, mr = m.reduce((a, b) => a + b, 0) / n; let xy = 0, xx = 0, yy = 0; for (let i = 0; i < n; i++) { xy += (cx[i] - mc) * (m[i] - mr); xx += (cx[i] - mc) ** 2; yy += (m[i] - mr) ** 2; } const r = xy / Math.sqrt(xx * yy); if (r > 0.75) flags.push(F('caution', 'fat-water', 'Residuals follow the fat-water phase cycle (correlation ' + r.toFixed(2) + '), which suggests fat in the ROI.', 'Use a fat-corrected (complex) R2* map. Magnitude ROI values cannot be fat-corrected here.')); }
    const alt = [b.alt.truncation, b.alt.offset, b.alt.noise].filter(Boolean); if (alt.length > 1 && !normalHeart) { const v = alt.map(a => a.R2), d = (Math.max(...v) - Math.min(...v)) / f.R2; b.modelSpread = d; if (d > QC.modelDiff.v) flags.push(F('caution', 'model-dependence', 'Fitting models disagree on R2* by ' + (100 * d).toFixed(0) + '%.', 'See the model comparison. Report the method with the value.')); }
  }

  /* Analyze a whole examination: mean R2* over included ROIs, then iron, grade and overall QC. */
  function analyze(input) {
    const o = Object.assign({ method: 'truncation', conv: 'storey', excluded: [], roiOff: [] }, input), cal = o.cal || defaultCal(o.organ);
    const rois = o.rois.map((s, i) => { const r = analyzeRoi(o.te, s, { organ: o.organ, field: o.field, method: o.method, excluded: new Set(o.excluded[i] || []) }); r.on = !o.roiOff[i]; return r; });
    const act = rois.filter(r => r.on), flags = []; act.forEach(r => r.flags.forEach(f => flags.push(Object.assign({ roi: rois.indexOf(r) }, f))));
    if (!act.length) return finish({ rois, flags: [F('unreliable', 'no-roi', 'No ROI is included.', 'Include at least one ROI.')], qc: 'unreliable' }, null, o, cal);
    if (act.length < rois.length) flags.push(F('caution', 'roi-excluded', (rois.length - act.length) + ' ROI(s) excluded from the mean by the user.', 'Record the reason.'));
    const v = act.map(r => r.fit && r.fit.R2), ok = v.every(x => x > 0); let R2 = null, cv = null, ci = null, ciKind = 'fit';
    if (ok) { R2 = v.reduce((a, b) => a + b, 0) / v.length;
      if (v.length > 1) { const sd = Math.sqrt(v.reduce((a, b) => a + (b - R2) ** 2, 0) / (v.length - 1)); cv = sd / R2; if (cv > QC.roiCv.v) flags.push(F('caution', 'roi-spread', 'ROIs disagree: R2* varies by ' + (100 * cv).toFixed(0) + '% (coefficient of variation).', 'Recheck ROI placement. True patchy iron deposition is also possible.')); const between = tcrit(v.length - 1) * sd / Math.sqrt(v.length), within = Math.sqrt(act.reduce((a, r) => a + (r.fit.relCI * r.fit.R2) ** 2, 0)) / v.length, h = Math.max(between, within); ci = [R2 - h, R2 + h]; ciKind = between >= within ? 'between ROIs' : 'fits'; }
      else ci = act[0].fit.ciR2; }
    return finish({ rois, flags, cv, ciKind }, ok ? { R2, ci } : null, o, cal);
  }
  function analyzeDirect(o) {
    const R2 = o.kind === 'R2' ? o.value : 1000 / o.value, flags = [F('info', 'direct', 'Value typed in directly. Curve fitting and signal quality could not be checked.', '')];
    if (!(o.value > 0) || !Number.isFinite(R2)) return finish({ rois: [], flags: [F('unreliable', 'direct-invalid', 'Enter a T2* or R2* greater than zero.', '')] }, null, o, o.cal || defaultCal(o.organ));
    if (is3T(o.field) && 1000 / R2 < QC.t2min3T.v) flags.push(F('caution', 't2-limit-3t', 'T2* is below 2 ms at 3 T, where a published study could not measure it in several patients.', 'Confirm at 1.5 T.'));
    return finish({ rois: [], flags, direct: true }, { R2, ci: null }, Object.assign({ conv: 'storey' }, o), o.cal || defaultCal(o.organ));
  }
  function finish(r, m, o, cal) {
    r.organ = o.organ; r.field = o.field; r.cal = cal; r.conv = o.conv; r.method = r.direct ? 'direct' : o.method; r.version = VERSION;
    if (!m) { r.qc = 'unreliable'; r.grade = null; return r; }
    const flags = r.flags, liver = o.organ === 'liver', t2 = 1000 / m.R2; r.R2 = m.R2; r.T2 = t2; r.ciR2 = m.ci;
    if (t2 > (liver ? 60 : 80) || t2 < 0.3) flags.push(F('caution', 'unphysiological', 'T2* = ' + t2.toFixed(2) + ' ms is outside the usual tissue range.', 'Check units, field strength and ROI.'));
    const f3 = is3T(o.field), other = f3 ? to15(m.R2, o.organ, o.conv) : to3(m.R2, o.organ, o.conv); r.equiv = { field: f3 ? 1.5 : 3, R2: other, T2: 1000 / other, method: o.conv, valid: other > 0 };
    const mx = CONV[o.conv].max15 && CONV[o.conv].max15[o.organ], r15 = f3 ? other : m.R2; if (mx && r15 > mx) flags.push(F('caution', 'conversion-range', 'The field-strength conversion is being used beyond the range it was measured in.', 'Do not rely on the converted value.'));
    const conc = x => iron(x, o.organ, o.field, cal, o.conv).value, q = iron(m.R2, o.organ, o.field, cal, o.conv); r.conc = q.value; r.converted = q.converted; r.concR2used = q.r2used;
    if (m.ci) r.ciConc = [m.ci[0] > 0 ? conc(m.ci[0]) : null, conc(m.ci[1])].map(x => x !== null && Number.isFinite(x) ? Math.max(0, x) : null);
    const range = CAL[cal].range; if (range && r.conc > range[1]) flags.push(F('caution', 'calibration-range', 'LIC is above the highest value in the calibration study (' + range[1] + ' mg/g).', 'Report as "above ' + range[1] + ' mg/g".'));
    if (liver && f3 && r.conc > 26) flags.push(F('unreliable', 'liver-3t-max', 'LIC is above about 26 mg/g, the practical upper limit of R2* at 3 T.', 'Repeat at 1.5 T.'));
    if (liver && !f3 && r.conc > 40) flags.push(F('caution', 'liver-15t-max', 'LIC is above about 40 mg/g, the practical upper limit at 1.5 T.', 'Report as "above 40 mg/g".'));
    if (!liver && f3) flags.push(F('info', 'mic-3t', 'MIC at 3 T is an estimate: the only human tissue calibration was done at 1.5 T. The grade uses the measured 3 T T2*, not MIC.', ''));
    if (liver && f3 && q.converted) flags.push(F('info', 'lic-converted', 'LIC here goes through a 3 T to 1.5 T conversion measured in 14 patients or fewer. The direct 3 T calibration is shown for comparison.', ''));
    const g = x => liver ? gradeLiver(conc(x)) : gradeHeart(1000 / x, o.field), G = g(m.R2);
    if (liver) { r.cross = calOptions('liver', o.field).map(id => { const v = iron(m.R2, 'liver', o.field, id, o.conv).value; return { id, value: v, grade: gradeLiver(v) }; }); if (new Set(r.cross.map(c => c.grade.key)).size > 1) flags.push(F('caution', 'calibration-disagree', 'The two published calibrations put this value in different grades (' + r.cross.map(c => c.value.toFixed(1) + ' mg/g, ' + c.grade.name.toLowerCase()).join('; ') + ').', 'Quote LIC with its calibration, and keep the same one at follow-up.')); }
    if (m.ci && G) { const lo = m.ci[0] > 0 ? g(m.ci[0]) : null, hi = g(m.ci[1]); r.gradeRange = [lo, hi]; if (!lo || lo.key !== G.key || hi.key !== G.key) flags.push(F('caution', 'grade-uncertain', 'The uncertainty range crosses a grade boundary.', 'Describe the result as borderline between grades.')); }
    if (liver && cal === 'garbowski' && r.conc < 1.7) flags.push(F('info', 'extrapolated', 'This LIC is below the lowest biopsy value in the calibration study (1.7 mg/g). "Normal" is supported; the exact number is not.', ''));
    if (!liver && 1000 / (f3 ? other : m.R2) > 12.3) flags.push(F('info', 'extrapolated', 'MIC is extrapolated: the calibration hearts had T2* of 2.0 to 12.3 ms at 1.5 T.', ''));
    r.qc = worst(flags); if (r.direct && r.qc === 'acceptable') r.qc = 'notassessed'; r.provisionalGrade = G; r.grade = r.qc === 'unreliable' ? null : G; return r;
  }

  return { VERSION, QC, CAL, CONV, HEART_CUTS, LIC_GRADES, toT2, toR2, to15, to3, applyCal, iron, defaultCal, calOptions, gradeLiver, gradeHeart, tcrit, loglin, fitMono, fitLogLinear, fitOffset, fitNoise, truncate, noiseFloor, clean, analyzeRoi, analyze, analyzeDirect };
});
