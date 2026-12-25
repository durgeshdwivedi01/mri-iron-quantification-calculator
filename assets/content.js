/* Tables and text built from the same constants the engine uses, so page and calculation cannot drift apart. */
(function () {
  'use strict';
  const E = IronEngine, X = IronExam, LA = LiverAuto, D = IronData, $ = i => document.getElementById(i), f = (v, d = 1) => v.toFixed(d);
  const R = k => `<a href="#ref-${k}">${D.REFS[k][0].split(' ')[0]} ${D.REFS[k][2].match(/(19|20)\d\d/)[0]}</a>`, tbl = (h, r) => `<thead><tr>${h.map(x => `<th>${x}</th>`).join('')}</tr></thead><tbody>${r.map(x => `<tr>${x.map(c => `<td>${c}</td>`).join('')}</tr>`).join('')}</tbody>`;
  const sup = s => s.replace(/\^(−[\d.]+)/g, '<sup>$1</sup>'), COL = { normal: '#2f9e6e', borderline: '#a8b545', mild: '#e0a030', moderate: '#d06a2c', severe: '#9c2a1c' }; window.IronColors = COL; window.IronSup = sup;
  $('il1').innerHTML = IronIllus.liverGood; $('il2').innerHTML = IronIllus.liverBad; $('il3').innerHTML = IronIllus.heartGood; $('il4').innerHTML = IronIllus.heartBad;
  if ($('shotIllus')) $('shotIllus').innerHTML = IronIllus.shotBad + IronIllus.shotGood;

  $('acq').innerHTML = tbl(['', 'Liver, 1.5 T', 'Liver, 3 T', 'Heart, 1.5 T', 'Heart, 3 T'], [
    ['<b>Essential</b>', '', '', '', ''],
    ['Sequence', 'Multi-echo gradient echo, all echoes at one TR in one breath-hold', 'Same', 'ECG-gated multi-echo gradient echo, one breath-hold, dark blood preferred ' + R('scmr2025'), 'Same; careful shimming over the heart'],
    ['First echo', 'Under 1 ms ' + R('reeder2023'), 'Under 1 ms; as short as possible ' + R('reeder2023'), 'About 2 ms ' + R('scmr2025'), 'As short as possible; 1.6–2.0 ms used in ' + R('storey2007')],
    ['Echo spacing', 'Under 1 ms ' + R('reeder2023'), 'Under 1 ms ' + R('reeder2023'), 'About 2.3 ms (8 equal echoes, 2–18 ms) ' + R('scmr2025'), 'About 1.4 ms used in ' + R('storey2007')],
    ['Number of echoes', '6–12 ' + R('reeder2023') + '; more is fine', '6–12 ' + R('reeder2023') + '; more is fine', '8 ' + R('scmr2025'), '8 or more'],
    ['Slice', 'Axial, center of liver', 'Same', 'Mid-ventricular short axis', 'Same'],
    ['<b>Suggested</b>', '', '', '', ''],
    ['Longest echo', 'About 16 ms ' + R('garbowski2014'), 'About 10–16 ms', 'About 18 ms', 'About 12–18 ms'],
    ['Flip angle', '20° ' + R('alam2016'), '20° ' + R('storey2007'), '35° ' + R('alam2016'), '20° ' + R('storey2007')],
    ['TR', '200 ms, single slice ' + R('alam2016'), 'About 20 ms ' + R('storey2007'), '20 ms ' + R('alam2016'), 'About 13 ms ' + R('storey2007')],
    ['Slice thickness', '10 mm ' + R('alam2016'), '10 mm', '10 mm ' + R('alam2016'), '10 mm'],
    ['Matrix', '128 × 128 ' + R('alam2016'), '128 × 128 ' + R('storey2007'), '128 × 256 ' + R('alam2016'), '192 × 160 ' + R('storey2007')],
    ['Coverage', 'One slice minimum; whole liver if using a 3D R2* map', 'Same', 'One slice', 'One slice']
  ]);

  const t2g = L => Math.pow(L / 31.94, 1 / -1.014), cuts = [1.8, 3.2, 7, 15], names = E.LIC_GRADES, band = (g, n) => `<div class="band" style="--c:${COL[g]}">${n}</div>`;
  const rng = (a, i, d) => i === 0 ? '&lt; ' + f(a[0], d) : i === a.length ? '&gt; ' + f(a[i - 1], d) : f(a[i - 1], d) + '–' + f(a[i], d), rngDown = (a, i, d) => i === 0 ? '&gt; ' + f(a[0], d) : i === a.length ? '&lt; ' + f(a[i - 1], d) : f(a[i], d) + '–' + f(a[i - 1], d);
  /* One definition of every published band, used by the calculator, the tables and the reports. A value on a limit goes to the higher iron band, except LIC 15.0, which is moderate; heart limits belong to the middle band. */
  const LB = [['normal', 'Normal', '<1.8'], ['borderline', 'Borderline', '1.8 to <3.2'], ['mild', 'Mild', '3.2 to <7'], ['moderate', 'Moderate', '7 to 15'], ['severe', 'Severe', '>15']], HB = fl => { const [a, b] = E.HEART_CUTS[fl >= 2.8 ? 3 : 1.5]; return [['normal', 'Normal', '>' + a], ['moderate', 'Iron overload', b + ' to ' + a], ['severe', 'Severe', '<' + b]]; };
  window.IronBands = (organ, fl) => organ === 'heart' ? HB(fl) : LB;
  const inv = (L, fl, cal, conv) => { let lo = 1, hi = 20000; for (let i = 0; i < 80; i++) { const m = (lo + hi) / 2; E.iron(m, 'liver', fl, cal, conv).value < L ? lo = m : hi = m; } return lo; };
  window.IronRangeTable = (r) => { const hl = k => r.grade && r.grade.key === k ? ' class="on"' : '', B = window.IronBands(r.organ, r.field); if (r.organ === 'heart') { const c = E.HEART_CUTS[r.field >= 2.8 ? 3 : 1.5].map(x => 1000 / x); return `<table class="rt"><thead><tr><th>Grade</th><th>T2* at ${r.field >= 2.8 ? '3' : '1.5'} T (ms)<br><small>published</small></th><th>R2* (s⁻¹)<br><small>1000 ÷ T2*</small></th></tr></thead><tbody>${B.map((b, i) => `<tr${hl(b[0])}><td>${band(b[0], b[1])}</td><td>${b[2]}</td><td>${rng(c, i, 0)}</td></tr>`).join('')}</tbody></table><p class="note">SCMR 2025. The 3 T limits were adapted from 1.5 T.</p>`; }
    const c = cuts.map(L => inv(L, r.field, r.cal, r.conv)); return `<table class="rt"><thead><tr><th>Grade</th><th>LIC (mg/g dry)<br><small>published</small></th><th>R2* at ${r.field} T (s⁻¹)<br><small>derived here</small></th><th>T2* at ${r.field} T (ms)<br><small>derived here</small></th></tr></thead><tbody>${B.map((b, i) => `<tr${hl(b[0])}><td>${band(b[0], b[1])}</td><td>${b[2]}</td><td>${rng(c, i, 0)}</td><td>${rngDown(c.map(x => 1000 / x), i, 1)}</td></tr>`).join('')}</tbody></table><p class="note">LIC limits: ESGAR/SAR 2023, the same at every field strength. R2* and T2* limits are calculated with ${E.CAL[r.cal].label}${r.converted ? ' and ' + E.CONV[r.conv].label : ''}. They are not published thresholds.</p>`; };
  const r15 = cuts.map(c => 1000 / t2g(c)), r3 = r15.map(r => E.to3(r, 'liver', 'storey')), h15 = cuts.map(c => (c + 0.16) / 0.02603), h3 = cuts.map(c => (c + 0.03) / 0.01349);
  const liv = (r, h) => tbl(['Grade', 'LIC (mg/g dry weight)<br>published', 'T2* (ms)<br>derived, Garbowski', 'R2* (s⁻¹)<br>derived, Garbowski', 'R2* (s⁻¹)<br>derived, Hernando'], names.map((g, i) => [band(g.key, g.name), LB[i][2], rngDown(r.map(x => 1000 / x), i, 1), rng(r, i, 0), rng(h, i, 0)]));
  const hrt = a => tbl(['Grade', 'T2* (ms)<br>published', 'R2* (s⁻¹)<br>reciprocal'], [['normal', 'Normal'], ['moderate', 'Iron overload'], ['severe', 'Severe iron overload']].map(([k, n], i) => [band(k, n), HB(a[0] === 12 ? 3 : 1.5)[i][2], rng(a.map(x => 1000 / x), i, 0)]));
  $('ranges').innerHTML = `<h3>Liver, 1.5 T</h3><div class="scroll"><table>${liv(r15, h15)}</table></div><h3>Liver, 3 T</h3><div class="scroll"><table>${liv(r3, h3)}</table></div>
  <p class="note">LIC bands: ${R('reeder2023')}. They apply at any field strength because they are iron concentrations, not relaxation times. The guideline gives no T2* or R2* cutoffs. Those columns are back-calculated here with ${R('garbowski2014')} (and ${R('storey2007')} at 3 T) or ${R('hernando2023')}, and are not independently validated.</p>
  <p>The "normal" limit of 1.8 mg/g traces back to a single 1986 autopsy series of 40 people, so values near it deserve caution (<a href="https://www.ncbi.nlm.nih.gov/pmc/articles/PMC11969382/">review of LIC thresholds</a>). The bands were set for managing chelation, and "mild" (3.2–7) is roughly the range usually targeted during treatment.</p>
  <p class="note">Values exactly on a limit: LIC 1.8, 3.2 and 7 go to the higher grade, and 15.0 is moderate. Heart T2* of 20 and 10 ms (12 and 5.5 ms at 3 T) count as iron overload. Derived columns are rounded.</p>
  <div class="cols"><div><h3>Heart, 1.5 T</h3><table>${hrt([20, 10])}</table></div><div><h3>Heart, 3 T</h3><table>${hrt([12, 5.5])}</table></div></div>
  <p class="note">Heart bands: ${R('scmr2025')}, Table 100. The 3 T bands were adapted from 1.5 T. This source has three grades. Some papers, such as ${R('khadivi2021')}, split 10–20 ms at 1.5 T into mild (15–20) and moderate (10–15); that split is not applied here.</p>`;

  $('eqs').innerHTML = tbl(['Step', 'Equation', 'Field', 'How it was derived', 'Known limits'], [
    ['Liver iron ' + R('garbowski2014'), sup(E.CAL.garbowski.eq), '1.5 T', '50 biopsies in 25 patients; first echo 0.93 ms, last 16 ms; magnitude images, truncated fit', 'Transfused patients at one center; data reach about 42 mg/g'],
    ['Liver iron ' + R('hernando2023'), E.CAL.hernando15.eq + '<br>' + E.CAL.hernando30.eq + '<br>' + E.CAL.hernando289.eq, '1.5, 3.0 and 2.89 T', '207 people, four centers, three vendors; reference was an R2 MRI method at 1.5 T', 'Fat- and noise-corrected R2* maps; not magnitude ROI fitting'],
    ['Heart iron ' + R('carpenter2011'), sup(E.CAL.carpenter.eq), '1.5 T', '12 explanted hearts at 37 °C, chemical iron assay', 'Formalin-fixed, mostly severely loaded hearts'],
    ['3 T to 1.5 T ' + R('storey2007'), 'Liver: R2*(1.5) = (R2*(3) + 11) / 2.00<br>Heart: R2*(1.5) = (R2*(3) + 15) / 1.88', '3 T → 1.5 T', '20 controls and 14 patients scanned at both fields; magnitude images, truncated fit', 'Small sample, outliers excluded; called preliminary by its authors'],
    ['3 T to 1.5 T ' + R('alam2016'), 'Liver: R2*(1.5) = (R2*(3) + 25.426) / 2.051<br>Heart: R2*(1.5) = (R2*(3) + 13.33) / 1.942', '3 T → 1.5 T', '104 patients and 20 volunteers; truncated fit; heart equation is for white-blood imaging', 'Less reliable at short T2*']
  ]);
  $('fits').innerHTML = tbl(['Liver method', 'Equation', 'Use for', 'Limits', 'Validation status', 'Do not use if'], Object.values(X.METHODS).map(m => ['<b>' + m.name + '</b>', m.eq, m.use, m.limit, m.status, m.avoid]));
  $('qct').innerHTML = tbl(['Liver check', 'Value', 'Basis'], Object.values(LA.K).concat(Object.values(X.X)).map(q => [q.text, typeof q.v === 'object' ? Object.entries(q.v).map(([k, v]) => v + ' at ' + k + ' T').join(', ') : q.v, q === X.X.mapMax ? R('simchick2025') + ', lowest vendor limit' : 'Provisional, set by simulation']));
  $('qch').innerHTML = tbl(['Heart and legacy check (version 2.0.0, unchanged)', 'Value', 'Basis'], Object.values(E.QC).map(q => [q.text, q.v, q.basis === 'published' ? R(q.src) : 'Provisional']));

  $('val').innerHTML = `<div class="warnline"><b>Clinical validation is pending.</b> The liver Auto 3.1 method has been tested in simulation only. No phantom, biopsy or patient outcome data have been used.</div>
    <h3 style="margin-top:0">Simulation: 200,000 new scans the method had never seen</h3><div class="scroll"><table>${tbl(['Target, set before testing', 'Version 2.0.0', 'Auto 3.1', 'Met'], D.VALID)}</table></div>
    <p class="note">These are engineering targets for the fitting method alone, not clinical standards. The complete website, with its muscle and range checks, refused 6.7% of well-sampled normal or borderline scans in a separate test. Many scans were made deliberately poor, so results are given for only about 38% of them.</p>
    <h3>Severe iron with a small vessel in the ROI: 100,000 scans</h3><div class="scroll"><table>${tbl(['', 'Version 2.0.0', 'Auto 3.1, liver numbers only', 'Auto 3.1 with muscle signal'], [['Wrongly shown as Normal', '11.7%', '4.2%', '<b>0.2%</b>'], ['Correctly shown as Severe', '1.3%', '3.3%', '3.3%'], ['No grade given', '86%', '92%', '96%']])}</table></div><p>This is why the muscle signal is required before a Normal or Borderline grade. The simulation assumes a correct muscle ROI, so this is a best case. An independent reviewer showed that larger or bright vessels can still fool it.</p>
    <h3>Independent review</h3><p>A separate AI agent that did not write the code reviewed the method, equations, simulations and interface, with its own fitting code and simulator. This is not a human expert review.</p><h3>Not tested</h3><ul><li>Phantoms, biopsy, FerriScan or cleared software.</li><li>Calibration error. The simulated "truth" is R2*, not iron.</li><li>Reader agreement and other scanners.</li><li>Safari and Firefox.</li></ul>
    <p><a href="https://github.com/durgeshdwivedi01/mri-iron-quantification-calculator/blob/main/docs/v3/04-validation-report.md">Full validation report</a>, <a href="https://github.com/durgeshdwivedi01/mri-iron-quantification-calculator/tree/main/docs/v3/review">reviewer reports</a> and <a href="https://github.com/durgeshdwivedi01/mri-iron-quantification-calculator/blob/main/RELEASE_NOTES.md">release notes</a> on GitHub.</p>`;

  const faq = [
    ['Can it read a screenshot of my ROI table?', 'Yes. In step 2, choose "Import ROI screenshot". Two independent readers read the printed echo times and ROI signals on your device. Where they differ, the cell is highlighted. The values are shown beside the picture. Compare the table with the picture, correct what is wrong, tick the confirmation, and choose "Use these values". Nothing is calculated before that. It does not read graphs or images, and it does not guess values that are hidden or cut off. If a long table needs scrolling, add one picture for each part.'],
    ['How do I take a picture it can read well?', 'A direct screenshot works best. If you must use a phone, hold it straight in front of the screen, fill the picture with the table, and keep it sharp. The digits 6, 8 and 9 look alike in a blurred photo, so compare them first.'],
    ['Why does it refuse to give a grade?', 'The data or the image check cannot support one. The usual reason is that signal is lost after two or three echoes, so many iron levels fit equally well. Fast signal loss can itself mean high iron, so "indeterminate" never means normal. Follow the fix beside each red note.'],
    ['Why must I answer questions about the images?', 'Some failures cannot be seen in the numbers. If liver signal has vanished before the first echo, vessel signal can look like a clean, normal curve. In simulation this caused most of the remaining false-normal results.'],
    ['How are ROIs and slices combined?', 'Each ROI is fitted alone. R2* is then averaged with equal weight across all measurable ROIs. An ROI that decayed too fast to measure blocks the result, because averaging the rest would underestimate iron.'],
    ['When should I use a map instead of ROI signals?', 'Use a fat- and noise-corrected R2* map if your scanner makes one, above all when the liver is fatty. ROI signals cannot be corrected for fat.'],
    ['Does the Excel workbook use the new method?', 'No. The workbook still uses version 2.0.0.'],
    ['My result differs from another calculator. Why?', 'The most common reasons are a different number of echoes used, log-linear instead of exponential fitting, and a different 3 T step. The model comparison and calibration comparison show how much each choice matters for your data.'],
    ['Is a high R² proof of a good measurement?', 'No. Three points can give an R² of 0.998 with almost no information about R2*. Look at the plausible range and the number of usable echoes too.'],
    ['My normal heart scan has an R² of 0.94. Is it bad?', 'Not necessarily. When the signal barely falls there is little change to explain, so R² drops even with small errors. The calculator uses residual error instead in that case.'],
    ['How does it compare with the isodense.com calculator?', 'That tool documents the same equations (Garbowski, Carpenter, Storey) and the same published truncation rule, and says no result is accepted when the rule is not met. This one explains why a result failed, reports uncertainty, compares methods and calibrations, and publishes its code and tests. No code was copied.'],
    ['Can I use a 2.89 T scanner?', 'Yes. Choose 2.89 T so that the matching Hernando calibration is used. The Storey and Alam conversions treat it as 3 T.'],
    ['Does it work offline?', 'Yes. Download the repository and open index.html.'],
    ['Which units does LIC use?', 'Milligrams of iron per gram of dry liver. Multiply by 17.9 for µmol/g.']
  ];
  $('faq').innerHTML = '<h3>Questions</h3>' + faq.map(([q, a]) => `<details><summary>${q}</summary><p>${a}</p></details>`).join('');
  $('refs').innerHTML = Object.entries(D.REFS).map(([k, r]) => `<li id="ref-${k}">${r[0]} ${r[1]} <i>${r[2]}</i>.${r[3] ? ` <a href="https://doi.org/${r[3]}">doi:${r[3]}</a>` : ''}</li>`).join('');
  $('keyrefs').innerHTML = ['reeder2023', 'hernando2023', 'garbowski2014', 'carpenter2011', 'storey2007', 'schulzmenger2020'].map(k => { const r = D.REFS[k]; return `<li>${r[0]} ${r[1]} <i>${r[2]}</i>. <a href="https://doi.org/${r[3]}">doi:${r[3]}</a></li>`; }).join('');
  $('hist').innerHTML = tbl(['Version', 'Date', 'Changes'], D.HISTORY); $('ver').textContent = 'Version 3.3 (liver Auto 3.1, heart engine ' + E.VERSION + ').';
})();
