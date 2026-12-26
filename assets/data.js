/* Bibliography, example datasets (all synthetic) and version history. */
(function () {
  const REFS = {
    garbowski2014: ['Garbowski MW, Carpenter JP, Smith G, et al.', 'Biopsy-based calibration of T2* magnetic resonance for estimation of liver iron concentration and comparison with R2 Ferriscan.', 'J Cardiovasc Magn Reson 2014;16:40', '10.1186/1532-429X-16-40'],
    carpenter2011: ['Carpenter JP, He T, Kirk P, et al.', 'On T2* magnetic resonance and cardiac iron.', 'Circulation 2011;123:1519–1528', '10.1161/CIRCULATIONAHA.110.007641'],
    storey2007: ['Storey P, Thompson AA, Carqueville CL, Wood JC, de Freitas RA, Rigsby CK.', 'R2* imaging of transfusional iron burden at 3T and comparison with 1.5T.', 'J Magn Reson Imaging 2007;25:540–547', '10.1002/jmri.20816'],
    alam2016: ['Alam MH, Auger D, McGill LA, et al.', 'Comparison of 3 T and 1.5 T for T2* magnetic resonance of tissue iron.', 'J Cardiovasc Magn Reson 2016;18:40', '10.1186/s12968-016-0259-9'],
    hernando2023: ['Hernando D, Zhao R, Yuan Q, et al.', 'Multicenter reproducibility of liver iron quantification with 1.5-T and 3.0-T MRI.', 'Radiology 2023;306(2):e213256', '10.1148/radiol.213256'],
    reeder2023: ['Reeder SB, Yokoo T, França M, et al.', 'Quantification of liver iron overload with MRI: review and guidelines from the ESGAR and SAR.', 'Radiology 2023;307(1):e221856', '10.1148/radiol.221856'],
    scmr2025: ['Kawel-Boehm N, et al.', 'Society for Cardiovascular Magnetic Resonance reference values (“normal values”) in cardiovascular magnetic resonance: 2025 update. Table 100.', 'J Cardiovasc Magn Reson 2025;27(1):101853', '10.1016/j.jocmr.2025.101853'],
    guo2009: ['Guo H, Au WY, Cheung JS, et al.', 'Myocardial T2 quantitation in patients with iron overload at 3 Tesla.', 'J Magn Reson Imaging 2009;30:394–400', '10.1002/jmri.21851'],
    he2008: ['He T, Smith GC, Mohiaddin RH, et al.', 'An non subjective method for myocardial T2* curve fitting in thalassemia (meeting abstract 304; title as published).', 'J Cardiovasc Magn Reson 2008;10(Suppl 1):A107', '10.1186/1532-429X-10-S1-A107'],
    he2013: ['He T, Zhang J, Carpenter JP, et al.', 'Automated truncation method for myocardial T2* measurement in thalassemia.', 'J Magn Reson Imaging 2013', '10.1002/jmri.23780'],
    henninger2020: ['Henninger B, Alustiza J, Garbowski M, Gandon Y.', 'Practical guide to quantification of hepatic iron with MRI.', 'Eur Radiol 2020;30:383–393', '10.1007/s00330-019-06380-9'],
    simchick2025: ['Simchick G, Zhao R, Yuan Q, et al.', 'Practical application of multivendor MRI-based R2* mapping for liver iron quantification at 1.5 T and 3.0 T.', 'J Magn Reson Imaging 2025 (published online 2024)', '10.1002/jmri.29401'],
    raya2010: ['Raya JG, Dietrich O, Horng A, et al.', 'T2 measurement in articular cartilage: impact of the fitting method on accuracy and precision at low SNR.', 'Magn Reson Med 2010;63:181–193', '10.1002/mrm.22178'],
    schulzmenger2020: ['Schulz-Menger J, Bluemke DA, Bremerich J, et al.', 'Standardized image interpretation and post-processing in cardiovascular magnetic resonance: 2020 update (SCMR).', 'J Cardiovasc Magn Reson 2020;22:19', '10.1186/s12968-020-00610-6'],
    taher2017: ['Taher AT, Saliba AN.', 'Iron overload in thalassemia: different organs at different rates.', 'Hematology Am Soc Hematol Educ Program 2017;2017:265–271', null],
    khadivi2021: ['Khadivi Heris H, Nejati B, Rezazadeh K, et al.', 'Evaluation of iron overload by cardiac and liver T2* in β-thalassemia: correlation with serum ferritin, heart function and liver enzymes.', 'J Cardiovasc Thorac Res 2021;13(1):54–60', '10.34172/jcvtr.2021.18'],
    seema2024: ['Seema R, Kawaljeet Singh C, Anjali V, et al.', 'Role of magnetic resonance imaging (MRI) in liver iron quantification in thalassemic (thalassemia major) patients.', 'Egypt Liver J 2024;14:26', '10.1186/s43066-024-00330-x'],
    tipirneni2025: ['Tipirneni-Sajja A, Shrestha U, Esparza J, et al.', 'State of the art quantification of liver iron with MRI: vendor implementation and available tools.', 'J Magn Reson Imaging 2025;61:1110–1132', '10.1002/jmri.29526']
  };
  const lin = (a, d, n) => Array.from({ length: n }, (_, i) => +(a + d * i).toFixed(2));
  /* Seeded Rician noise, so every visitor gets the same synthetic numbers. */
  function synth(te, T2, S0, sg, seed) { let a = seed; const u = () => { a = (a + 0x6D2B79F5) | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }, g = () => Math.sqrt(-2 * Math.log(1 - u())) * Math.cos(2 * Math.PI * u());
    return te.map(t => { let z = 0; for (let k = 0; k < 60; k++) z += Math.hypot(S0 * Math.exp(-t / T2) + sg * g(), sg * g()); return +(z / 60).toFixed(1); }); }
  const L3 = lin(0.7, 0.7, 16), H3 = lin(1.2, 0.98, 15), L15 = lin(0.93, 1.0, 16), H15 = lin(2.0, 2.28, 8);
  const ex = (id, name, organ, field, te, T, S0, sg, note) => ({ id, name, organ, field, te, rois: T.map((t, i) => synth(te, t, S0 * (1 - 0.06 * i), sg, 101 + 17 * i + id.length * 7)), note, truth: T, muscle: { 1: Math.round(S0 * 0.78 * Math.exp(-te[0] / 28)) } });
  const EXAMPLES = [
    Object.assign(ex('liver-3t-slices', 'Liver, 3 T: two slices, six ROIs', 'liver', 3, L3, [4.6, 4.9, 4.4, 4.7, 5.0, 4.5], 1200, 10, 'True T2* 4.4 to 5.0 ms.'), { muscle: { 7: 905, 9: 760 }, names: ['S7 A', 'S7 B', 'S7 C', 'S9 A', 'S9 B', 'S9 C'] }),
    ex('liver-3t-moderate', 'Liver, 3 T: moderate overload', 'liver', 3, L3, [2.15, 2.25, 2.1], 1200, 8, 'True T2* 2.15, 2.25 and 2.10 ms.'),
    ex('liver-3t-floor', 'Liver, 3 T: signal lost too early', 'liver', 3, lin(1.4, 1.05, 16), [1.0, 1.1, 0.95], 700, 22, 'True T2* about 1 ms with a first echo of 1.4 ms. The calculator should refuse to grade this.'),
    ex('liver-15t-normal', 'Liver, 1.5 T: normal', 'liver', 1.5, L15, [27, 28.5, 26], 800, 10, 'True T2* 27, 28.5 and 26 ms.'),
    ex('liver-15t-mild', 'Liver, 1.5 T: mild overload', 'liver', 1.5, L15, [6.2, 6.6, 6.0], 800, 12, 'True T2* 6.2, 6.6 and 6.0 ms.'),
    ex('heart-3t-normal', 'Heart, 3 T: normal', 'heart', 3, H3, [30], 1500, 18, 'True T2* 30 ms.'),
    ex('heart-3t-overload', 'Heart, 3 T: iron overload', 'heart', 3, H3, [8], 1500, 18, 'True T2* 8 ms.'),
    ex('heart-15t-severe', 'Heart, 1.5 T: severe overload', 'heart', 1.5, H15, [6.5], 1500, 20, 'True T2* 6.5 ms.'),
    ex('liver-3t-normal', 'Liver, 3 T: normal', 'liver', 3, L3, [14, 14.6, 13.5], 1200, 8, 'True T2* 14.0, 14.6 and 13.5 ms.'),
    ex('liver-3t-borderline', 'Liver, 3 T: borderline', 'liver', 3, L3, [6.9, 7.1, 6.7], 1200, 8, 'True T2* 6.9, 7.1 and 6.7 ms.'),
    ex('liver-15t-moderate', 'Liver, 1.5 T: moderate overload', 'liver', 1.5, lin(0.9, 0.9, 12), [3.1, 3.3, 3.0], 800, 8, 'True T2* 3.1, 3.3 and 3.0 ms.'),
    ex('liver-15t-severe', 'Liver, 1.5 T: severe overload', 'liver', 1.5, lin(0.8, 0.7, 14), [1.7, 1.75, 1.65], 1000, 5, 'True T2* 1.70, 1.75 and 1.65 ms, with a short first echo.'),
    ex('heart-15t-normal', 'Heart, 1.5 T: normal', 'heart', 1.5, H15, [32], 1500, 15, 'True T2* 32 ms.'),
    ex('heart-15t-overload', 'Heart, 1.5 T: iron overload', 'heart', 1.5, H15, [14], 1500, 15, 'True T2* 14 ms.'),
    ex('heart-3t-severe', 'Heart, 3 T: severe overload', 'heart', 3, H3, [4.2], 1500, 14, 'True T2* 4.2 ms.'),
    Object.assign(ex('liver-3t-vessel', 'Liver, 3 T: vessel inside the ROIs', 'liver', 3, L3, [2, 2, 2], 1200, 8, 'Liver with T2* 2 ms mixed with 20% vessel signal that decays slowly.'), { truth: null, rois: [0, 1, 2].map(k => { const a = synth(L3, 2 + .1 * k, 900 - 40 * k, 8, 311 + k), b = synth(L3, 25, 230, 3, 411 + k); return a.map((v, i) => +(v + b[i]).toFixed(1)); }) }),
    Object.assign(ex('heart-3t-motion', 'Heart, 3 T: two echoes spoiled by motion', 'heart', 3, H3, [16], 1500, 14, 'True T2* 16 ms, with echoes 4 and 5 lowered as if by motion.'), { truth: null, rois: [synth(H3, 16, 1500, 14, 517).map((v, i) => i === 3 || i === 4 ? +(v * .6).toFixed(1) : v)] }),
    { id: 'invalid', name: 'Liver, 3 T: faulty entries to find', organ: 'liver', field: 3, muscle: { 1: 700 }, te: [0.8, 1.6, 2.4, 2.4, 4.0, 4.8], rois: [[800, 610, 0, 380, 300, 235]], note: 'Contains a duplicate echo time and a zero signal.' }
  ];
  const HISTORY = [
    ['3.4.0', 'preview', 'User experience overhaul. Five-stage guided workflow (study configuration, measurement import, verification, quality control, results). Large organ and field-strength selection cards, three import methods (manual, file, photo), side-by-side OCR verification workspace, cell-level TE/ROI validation with colour coding, persistent study summary bar, responsive layout. All fitting models, calibrations, safety gates and report calculations are unchanged.'],
    ['3.3.0', '2026-12-25', 'Screenshot import. Reads the TE and ROI table from a JPEG or PNG picture inside the browser. Every value is shown beside the picture and must be confirmed before it can be used. Calculations and safety limits are unchanged.'],
    ['3.2.0', '2026-12-25', 'User Experience and Reporting Update. New name, FerroQuant Bharat. Opens empty, with sample data kept apart from real measurements. Organ and field strength must be chosen and confirmed before any calculation. Four guided steps with completion status, input templates, short guidance, one-page report and technical report. Safety fixes: heart map unit must be chosen and confirmed, unreadable map values block the result, muscle columns are not read as ROIs, deleted ROIs are remembered, and a muscle signal is never used for another slice. Fitting and calibration unchanged.'],
    ['3.1.1', '2026-12-25', 'Short and full reports in a standard radiology format, with all reference ranges and automatic liver or heart wording. Optional scanner, institution and radiologist fields. Blank fillable PDF templates. No change to any calculation.'],
    ['3.1.0', '2026-12-25', 'Research and Educational Use. New liver method, Auto 3.1 (recommended, experimental; tested in simulation only). Slices and ROI names, duplicate check, required image check with a muscle reference, separate R2* map workflow, clinical and technical reports. Earlier fitting methods kept. Heart calculations unchanged.'],
    ['2.0.0', '2026-12-24', 'Rebuilt and revalidated. New fitting engine with the complete published truncation rule, offset and noise-corrected models, confidence intervals, three-level quality control, direct 3 T liver calibration, measured-field 3 T cardiac grading, CSV and Excel import, exports, illustrated guides and automated tests.'],
    ['1.0.0', '2026-12-24', 'Withdrawn before release. Its example data and clinical check were not valid, its truncation rule was incomplete, and it graded 3 T hearts on converted instead of measured T2*.']
  ];
  /* From held-out family 14, 200,000 scans, liver numbers only (docs/v3/04-validation-report.md) */
  const VALID = [
    ['Median R2* error within ±10% at every T2*', '−7.7% to −1.2%', '−0.7% to +0.1%', 'Yes'],
    ['Reported results over 20% wrong: under 5% (clean / all scans)', '12.1% / 18.1%', '2.2% / 4.2%', 'Yes'],
    ['Same, labeled Acceptable: under 1% (clean / all scans)', '1.1% / 5.6%', '0.0% / 0.2%', 'Yes'],
    ['LIC of 3.2 mg/g or more shown as Normal: under 0.5%', '0.91%', '0.21%', 'Yes'],
    ['Good clean scans rejected: under 5%', '1.9%', '1.8%', 'Yes'],
    ['Range contains the truth: 90% or more (clean / all scans)', '53% / 46%', '99.8% / 94%', 'Yes'],
    ['Typical error at T2* of 5 ms or more, no worse than version 2.0.0', '0.9%', '0.7%', 'Yes']];
  const api = { REFS, EXAMPLES, HISTORY, VALID }; if (typeof module === 'object' && module.exports) module.exports = api; else window.IronData = api;
})();
