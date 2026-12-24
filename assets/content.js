/* Tables and text built from the same constants the engine uses, so page and calculation cannot drift apart. */
(function () {
  'use strict';
  const E = IronEngine, D = IronData, $ = i => document.getElementById(i), f = (v, d = 1) => v.toFixed(d);
  const R = k => `<a href="#ref-${k}">${D.REFS[k][0].split(' ')[0]} ${D.REFS[k][2].match(/(19|20)\d\d/)[0]}</a>`, tbl = (h, r) => `<thead><tr>${h.map(x => `<th>${x}</th>`).join('')}</tr></thead><tbody>${r.map(x => `<tr>${x.map(c => `<td>${c}</td>`).join('')}</tr>`).join('')}</tbody>`;
  const sup = s => s.replace(/\^(−[\d.]+)/g, '<sup>$1</sup>'), COL = { normal: '#2f9e6e', borderline: '#a8b545', mild: '#e0a030', moderate: '#d06a2c', severe: '#9c2a1c' }; window.IronColors = COL; window.IronSup = sup;
  $('il1').innerHTML = IronIllus.liverGood; $('il2').innerHTML = IronIllus.liverBad; $('il3').innerHTML = IronIllus.heartGood; $('il4').innerHTML = IronIllus.heartBad;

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
  const r15 = cuts.map(c => 1000 / t2g(c)), r3 = r15.map(r => E.to3(r, 'liver', 'storey')), h15 = cuts.map(c => (c + 0.16) / 0.02603), h3 = cuts.map(c => (c + 0.03) / 0.01349);
  const liv = (r, h) => tbl(['Grade', 'LIC (mg/g dry weight)<br>published', 'T2* (ms)<br>derived, Garbowski', 'R2* (s⁻¹)<br>derived, Garbowski', 'R2* (s⁻¹)<br>derived, Hernando'], names.map((g, i) => [band(g.key, g.name), rng(cuts, i, 1), rngDown(r.map(x => 1000 / x), i, 1), rng(r, i, 0), rng(h, i, 0)]));
  const hrt = a => tbl(['Grade', 'T2* (ms)<br>published', 'R2* (s⁻¹)<br>reciprocal'], [['normal', 'Normal'], ['moderate', 'Iron overload'], ['severe', 'Severe iron overload']].map(([k, n], i) => [band(k, n), rngDown(a, i, a[1] % 1 ? 1 : 0), rng(a.map(x => 1000 / x), i, 0)]));
  $('ranges').innerHTML = `<h3>Liver, 1.5 T</h3><div class="scroll"><table>${liv(r15, h15)}</table></div><h3>Liver, 3 T</h3><div class="scroll"><table>${liv(r3, h3)}</table></div>
  <p class="note">LIC bands: ${R('reeder2023')}. They apply at any field strength because they are iron concentrations, not relaxation times. The guideline gives no T2* or R2* cutoffs. Those columns are back-calculated here with ${R('garbowski2014')} (and ${R('storey2007')} at 3 T) or ${R('hernando2023')}, and are not independently validated.</p>
  <p>The "normal" limit of 1.8 mg/g traces back to a single 1986 autopsy series of 40 people, so values near it deserve caution (<a href="https://www.ncbi.nlm.nih.gov/pmc/articles/PMC11969382/">review of LIC thresholds</a>). The bands were set for managing chelation, and "mild" (3.2–7) is roughly the range usually targeted during treatment.</p>
  <div class="cols"><div><h3>Heart, 1.5 T</h3><table>${hrt([20, 10])}</table></div><div><h3>Heart, 3 T</h3><table>${hrt([12, 5.5])}</table></div></div>
  <p class="note">Heart bands: ${R('scmr2025')}, Table 100. The 3 T bands were adapted from 1.5 T. This source has three grades. Some papers, such as ${R('khadivi2021')}, split 10–20 ms at 1.5 T into mild (15–20) and moderate (10–15); that split is not applied here.</p>`;

  $('eqs').innerHTML = tbl(['Step', 'Equation', 'Field', 'How it was derived', 'Known limits'], [
    ['Liver iron ' + R('garbowski2014'), sup(E.CAL.garbowski.eq), '1.5 T', '50 biopsies in 25 patients; first echo 0.93 ms, last 16 ms; magnitude images, truncated fit', 'Transfused patients at one center; data reach about 42 mg/g'],
    ['Liver iron ' + R('hernando2023'), E.CAL.hernando15.eq + '<br>' + E.CAL.hernando30.eq + '<br>' + E.CAL.hernando289.eq, '1.5, 3.0 and 2.89 T', '207 people, four centers, three vendors; reference was an R2 MRI method at 1.5 T', 'Fat- and noise-corrected R2* maps; not magnitude ROI fitting'],
    ['Heart iron ' + R('carpenter2011'), sup(E.CAL.carpenter.eq), '1.5 T', '12 explanted hearts at 37 °C, chemical iron assay', 'Formalin-fixed, mostly severely loaded hearts'],
    ['3 T to 1.5 T ' + R('storey2007'), 'Liver: R2*(1.5) = (R2*(3) + 11) / 2.00<br>Heart: R2*(1.5) = (R2*(3) + 15) / 1.88', '3 T → 1.5 T', '20 controls and 14 patients scanned at both fields; magnitude images, truncated fit', 'Small sample, outliers excluded; called preliminary by its authors'],
    ['3 T to 1.5 T ' + R('alam2016'), 'Liver: R2*(1.5) = (R2*(3) + 25.426) / 2.051<br>Heart: R2*(1.5) = (R2*(3) + 13.33) / 1.942', '3 T → 1.5 T', '104 patients and 20 volunteers; truncated fit; heart equation is for white-blood imaging', 'Less reliable at short T2*']
  ]);
  $('fits').innerHTML = tbl(['Model', 'What it does', 'When to use it'], [
    ['<b>Truncated exponential</b> (default)', 'Least-squares fit of S = S₀·exp(−TE·R2*). Drops the last echo until R² exceeds 0.995, then until T2* changes by less than 2.5% ' + R('he2008') + ', ' + R('he2013') + '. Kept whole if there is no plateau and residuals are under 3% (added here).', 'Matches the Garbowski, Storey and Alam studies.'],
    ['Exponential, all echoes', 'Same fit without truncation.', 'Low iron. With high iron it underestimates.'],
    ['Log-linear', 'Straight line through ln(signal).', 'For comparison with older spreadsheets. It gives weak, noisy late echoes too much weight.'],
    ['Exponential plus offset', 'Adds a constant C for the plateau.', 'A check when a plateau is present. Can overestimate R2*: in simulation by 10–40% when T2* was 1–2 ms.'],
    ['Noise-corrected', 'Fits squared signal with a noise term, the second moment of Rician noise.', 'A check for single-channel magnitude data. Only approximate for multi-coil images.'],
    ['Fat-corrected', 'Not offered.', 'Needs complex (magnitude and phase) images. Use the scanner\'s R2* map, then enter R2* directly.']
  ]);
  $('qct').innerHTML = tbl(['Check', 'Value', 'Basis'], Object.values(E.QC).map(q => [q.text, q.v, q.basis === 'published' ? R(q.src) : 'Provisional']));

  $('val').innerHTML = `<div class="warnline"><b>Not clinically validated.</b> The arithmetic is verified. The safety checks catch most, but not all, bad data in simulation. Accuracy in patients has not been measured.</div><div class="scroll"><table>${tbl(['Test', 'Result'], [
    ['Published worked values (Garbowski, Carpenter)', 'Reproduced to the precision printed'],
    ['Automated tests of fitting, conversions, grade boundaries, faulty input and file handling', '24 of 24 pass'],
    ['21,600 simulated scans of clean tissue: marked Acceptable but R2* wrong by more than 20%', '<b>0</b>'],
    ['Same simulation: no grade given because data were unreliable', '7,510 (mostly severe iron with a late first echo, by design)'],
    ['Same simulation: wrong grade shown', '1,574 of 14,090, all where the true value lay within about 2% of a grade boundary; weak signal leans toward the milder grade'],
    ['7,200 simulated scans with slowly decaying tissue mixed in: R2* wrong by more than 20% but marked Acceptable', '22 of 3,716'],
    ['Independent review by a separate AI agent, with its own fitting code', 'Arithmetic agreed on 400 datasets. It found 13 problems, two critical, all addressed before release'],
    ['Excel workbook against this page, 122 datasets', 'Same numbers to 11 or more significant figures'],
    ['Six anonymized 3 T examinations', 'Hearts gradable; livers refused because signal reached the floor after two or fewer clear echoes. No reference standard available']])}</table></div>
    <h3>Not tested</h3><ul><li>Agreement with biopsy, FerriScan or any cleared software.</li><li>Phantoms, reader agreement, or other scanners.</li><li>Images with fat, motion or multi-coil noise, beyond the warnings described in Methods.</li><li>Safari, Firefox and Microsoft Excel itself (formulas were checked in LibreOffice).</li></ul>
    <p>Full report, simulation tables and test code: <a href="https://github.com/durgeshdwivedi01/mri-iron-quantification-calculator/blob/main/docs/validation-report.md">validation report on GitHub</a>.</p>`;

  const faq = [
    ['Why does it refuse to give a grade?', 'The data cannot support one. The usual reason is that the signal falls to the noise floor after two or three echoes, so many different iron levels would fit equally well. The number shown in gray is exploratory. Follow the suggested fix beside each red flag, usually a shorter first echo or a scan at 1.5 T.'],
    ['My result differs from another calculator. Why?', 'The most common reasons are a different number of echoes used, log-linear instead of exponential fitting, and a different 3 T step. The model comparison and calibration comparison show how much each choice matters for your data.'],
    ['Is a high R² proof of a good measurement?', 'No. Three points can give an R² of 0.998 with almost no information about R2*. Look at the scatter range and the number of usable echoes as well.'],
    ['My normal heart scan has an R² of 0.94. Is it bad?', 'Not necessarily. When the signal barely falls there is little change to explain, so R² drops even with small errors. The calculator uses residual error instead in that case.'],
    ['How does it compare with the isodense.com calculator?', 'That tool documents the same equations (Garbowski, Carpenter, Storey) and the same published truncation rule, and says no result is accepted when the rule is not met. This one explains why a result failed, reports uncertainty, compares models and calibrations, and publishes its code and tests. No code was copied.'],
    ['Can I use a 2.89 T scanner?', 'Yes. Choose 2.89 T so that the matching Hernando calibration is used. The Storey and Alam conversions treat it as 3 T.'],
    ['Does it work offline?', 'Yes. Download the repository and open index.html.'],
    ['Which units does LIC use?', 'Milligrams of iron per gram of dry liver. Multiply by 17.9 for µmol/g.']
  ];
  $('faq').innerHTML = '<h3>Questions</h3>' + faq.map(([q, a]) => `<details><summary>${q}</summary><p>${a}</p></details>`).join('');
  $('refs').innerHTML = Object.entries(D.REFS).map(([k, r]) => `<li id="ref-${k}">${r[0]} ${r[1]} <i>${r[2]}</i>.${r[3] ? ` <a href="https://doi.org/${r[3]}">doi:${r[3]}</a>` : ''}</li>`).join('');
  $('hist').innerHTML = tbl(['Version', 'Date', 'Changes'], D.HISTORY); $('ver').textContent = 'Version ' + E.VERSION;
})();
