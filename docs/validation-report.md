# Validation report

> This report covers **version 2.0.0**: the heart calculation, the legacy liver fit and the Excel workbook, all still included. For the liver method in version 3.1, see `v3/04-validation-report.md`.

Version 2.0.0, 2026-12-24.

**In short:** the arithmetic is verified. The safety checks catch most, but not all, bad data in simulation. The tool is **not clinically validated**.

Version 1.0.0's report is withdrawn. Its example data were not real or properly synthetic, its "expected" values were partly wrong, and the website's code had not been run.

## 1. Published numbers

| Check | Published | Calculated |
|---|--:|--:|
| LIC at T2* 5 ms (Garbowski) | 6.24 | 6.25 |
| MIC at T2* 10 ms (Carpenter) | 2.7 | 2.71 |
| MIC at T2* 20 ms (Carpenter) | about 1.1 | 1.16 |
| Garbowski, T2* form against R2* form at 300 s⁻¹ | 0.029 × R2*^1.014 | within 1% (published constant has 2 figures) |
| Carpenter, T2* form against R2* form at 300 s⁻¹ | 0.00985 × R2*^1.22 | within 0.2% |

## 2. Automated tests

24 tests, all passing (`tests/engine.test.js`): noise-free recovery for T2* 0.8–45 ms in every model, conversions, t quantiles, all grade boundaries, faulty input, unit errors, quality flags, file import and export.

## 3. Simulation

21,600 simulated examinations: five protocols, two noise levels, T2* 0.8–35 ms, one ROI of 40 pixels, Rician noise. Reproduce with `node tests/simulate.js 300`.

| Outcome | Count |
|---|--:|
| Acceptable | 6,350 |
| Caution | 7,740 |
| Unreliable, no grade | 7,510 |
| **Acceptable with R2* wrong by more than 20%** | **0** |
| Grades shown | 14,090 |
| Wrong grade shown | 1,574 |

Every wrong grade occurred when the true value sat within about 2% of a grade boundary. With weak signal these errors were not random: noise pushes R2* down, so results lean toward the milder grade. For a 3 T liver with T2* 5 ms at SNR 15, 92–93% of graded scans read one grade too mild. Most, but not all, of these carried a caution.

**Contaminated ROIs.** Part of the signal was given a slow decay, as from vessels:

| Slow component | SNR | Scans | R2* wrong by >20% | Of those, called Acceptable |
|---|--:|--:|--:|--:|
| None | 15 | 1200 | 0 | 0 |
| None | 40 | 1200 | 0 | 0 |
| 10% at T2* 25 ms | 15 | 1200 | 354 | 1 |
| 10% at T2* 25 ms | 40 | 1200 | 356 | 0 |
| 20% at T2* 20 ms | 15 | 1200 | 764 | 7 |
| 20% at T2* 20 ms | 40 | 1200 | 721 | 0 |
| 30% at T2* 15 ms | 15 | 1200 | 792 | 14 |
| 30% at T2* 15 ms | 40 | 1200 | 729 | 0 |

All 22 misses came from weak signal (SNR 15). A clean but weak scan is also often marked Caution; that is the price of this check. Fat was tested only by the independent reviewer.

**The scatter range is not a true 95% interval.** From one ROI it contained the true R2* in 59–100% of cases at SNR 40, but only 11–96% at SNR 15.

The quality thresholds were tuned with this same simulation, so it shows consistency, not independent proof. It does not model motion or multi-coil noise.

## 4. Workbook against website

122 datasets (8 examples, 106 random, 2 with missing early echoes, 6 anonymized clinical examinations held privately) were run through both, across fitting methods, conversions and calibrations.

- Largest relative difference in R2*, iron or interval: 2 × 10⁻¹².
- Quality status and grade matched, apart from the model-disagreement and fat checks, which exist only on the website. The workbook therefore says "Passed basic checks", never "Acceptable".
- In one very noisy dataset the workbook's 16 iterations did not converge. It showed no number. Both rated it unreliable.

## 5. Clinical examinations

Six anonymized examinations at 3 T (three livers, three hearts) were analyzed. All three hearts graded normal. All three livers reached an apparent floor after two or fewer clearly usable echoes and were correctly refused a grade. No reference standard was available, so **accuracy in patients is unknown**. Values are not published here.

## 6. Browser tests

Chromium: examples, paste, file import, exports and re-import, undo, point exclusion, hostile text, all pages, 375 px phone width. No console errors and no outside requests.

## 7. Independent review

A separate AI agent (Claude) that had not written the code reviewed it on 24 December 2026. It was not a human expert review. It wrote its own SciPy implementation, compared 400 datasets, checked the text against the papers, and tried to break the quality checks.

**Its first verdict was "not ready".** The arithmetic agreed: iron and mean R2* within 3 × 10⁻⁶, and all 393 comparable grades. It found these problems, all addressed before release:

| Finding | Severity | Action |
|---|---|---|
| Excluding early echoes by hand could turn a severe case into "Acceptable, Normal" | Critical | Exclusions always flagged; missing early echoes and rescue attempts block the grade |
| Import could drop a first echo without a signal, and misread "1,306.2" | Critical | Kept and reported; quotes and thousands separators handled; ambiguous numbers refused |
| Slowly decaying tissue in the ROI could pass as Acceptable | Major | Model-disagreement limit cut from 20% to 10%; remaining gap stated beside every result |
| Workbook lacks the model-disagreement check | Major | Status renamed "Passed basic checks", with a permanent notice |
| 95% interval too narrow | Major | Renamed "fit scatter"; coverage published |
| Test text resembled scanner data | Major | Replaced with invented numbers |
| Typed-in values shown as Acceptable | Major | Now "Quality not assessed" |
| Wrong field strength cannot be detected | Minor | Field must be chosen after importing data |
| Several statements too strong or lacking support | Minor | Corrected |

The fixes were checked with new tests, not by a second independent review. The reviewer could not reach the SCMR table, the He 2008 abstract or the Hernando equations; those were checked by the author's own source searches.

## 8. Not tested

Biopsy or cleared-software comparison, phantoms, reader agreement, Safari and Firefox, and Microsoft Excel itself (formulas were calculated in LibreOffice).

## Simulation detail

### Liver 3 T, TE1 1.4, spacing 1.05, 16 echoes

| SNR | True T2* (ms) | True grade | Acceptable | Caution | Unreliable | Median R2* error | Wrong grade shown | Scatter range contains truth |
|--:|--:|---|--:|--:|--:|--:|--:|--:|
| 15 | 0.8 | Severe overload | 0 | 0 | 300 | -63% | 0 of 0 | – |
| 15 | 1.2 | Moderate overload | 0 | 0 | 300 | -23.9% | 0 of 0 | – |
| 15 | 1.6 | Moderate overload | 0 | 0 | 300 | -9.9% | 0 of 0 | – |
| 15 | 2 | Moderate overload | 0 | 0 | 300 | -5.2% | 0 of 0 | – |
| 15 | 3 | Mild overload | 0 | 0 | 300 | -5.4% | 0 of 0 | – |
| 15 | 5 | Mild overload | 0 | 297 | 3 | -6.3% | 274 of 297 | 29% |
| 15 | 8 | Borderline | 0 | 300 | 0 | -3.8% | 0 of 300 | 33% |
| 15 | 14 | Normal | 228 | 72 | 0 | -1.6% | 0 of 300 | 80% |
| 40 | 0.8 | Severe overload | 0 | 0 | 300 | -21.4% | 0 of 0 | – |
| 40 | 1.2 | Moderate overload | 0 | 0 | 300 | -3.9% | 0 of 0 | – |
| 40 | 1.6 | Moderate overload | 0 | 0 | 300 | -3.5% | 0 of 0 | – |
| 40 | 2 | Moderate overload | 0 | 0 | 300 | -3.8% | 0 of 0 | – |
| 40 | 3 | Mild overload | 0 | 300 | 0 | -3.7% | 0 of 300 | 95% |
| 40 | 5 | Mild overload | 0 | 300 | 0 | -1.6% | 61 of 300 | 59% |
| 40 | 8 | Borderline | 0 | 300 | 0 | -0.5% | 0 of 300 | 84% |
| 40 | 14 | Normal | 297 | 3 | 0 | -0.2% | 0 of 300 | 94% |

### Liver 3 T, TE1 0.7, spacing 0.7, 16 echoes

| SNR | True T2* (ms) | True grade | Acceptable | Caution | Unreliable | Median R2* error | Wrong grade shown | Scatter range contains truth |
|--:|--:|---|--:|--:|--:|--:|--:|--:|
| 15 | 0.8 | Severe overload | 0 | 0 | 300 | -14.9% | 0 of 0 | – |
| 15 | 1.2 | Moderate overload | 0 | 0 | 300 | -5.1% | 0 of 0 | – |
| 15 | 1.6 | Moderate overload | 0 | 0 | 300 | -4.3% | 0 of 0 | – |
| 15 | 2 | Moderate overload | 0 | 0 | 300 | -4.9% | 0 of 0 | – |
| 15 | 3 | Mild overload | 0 | 297 | 3 | -5.7% | 0 of 297 | 39% |
| 15 | 5 | Mild overload | 44 | 256 | 0 | -4.1% | 279 of 300 | 29% |
| 15 | 8 | Borderline | 0 | 300 | 0 | -1.8% | 0 of 300 | 72% |
| 15 | 14 | Normal | 206 | 94 | 0 | -1.1% | 0 of 300 | 93% |
| 40 | 0.8 | Severe overload | 0 | 0 | 300 | -3.4% | 0 of 0 | – |
| 40 | 1.2 | Moderate overload | 0 | 0 | 300 | -3.4% | 0 of 0 | – |
| 40 | 1.6 | Moderate overload | 0 | 0 | 300 | -3.5% | 0 of 0 | – |
| 40 | 2 | Moderate overload | 0 | 300 | 0 | -3.6% | 0 of 300 | 99% |
| 40 | 3 | Mild overload | 278 | 22 | 0 | -1.8% | 0 of 300 | 66% |
| 40 | 5 | Mild overload | 0 | 300 | 0 | -0.6% | 0 of 300 | 82% |
| 40 | 8 | Borderline | 0 | 300 | 0 | -0.3% | 0 of 300 | 94% |
| 40 | 14 | Normal | 266 | 34 | 0 | -0.2% | 0 of 300 | 97% |

### Liver 1.5 T, TE1 0.9, spacing 1.0, 16 echoes

| SNR | True T2* (ms) | True grade | Acceptable | Caution | Unreliable | Median R2* error | Wrong grade shown | Scatter range contains truth |
|--:|--:|---|--:|--:|--:|--:|--:|--:|
| 15 | 0.8 | Severe overload | 0 | 0 | 300 | -33.2% | 0 of 0 | – |
| 15 | 1.2 | Severe overload | 0 | 0 | 300 | -11% | 0 of 0 | – |
| 15 | 2 | Severe overload | 0 | 0 | 300 | -4.1% | 0 of 0 | – |
| 15 | 3 | Moderate overload | 0 | 2 | 298 | -5.2% | 0 of 2 | 50% |
| 15 | 5 | Mild overload | 0 | 299 | 1 | -6.6% | 0 of 299 | 20% |
| 15 | 10 | Borderline | 232 | 68 | 0 | -2.3% | 0 of 300 | 62% |
| 15 | 25 | Normal | 178 | 122 | 0 | -0.8% | 0 of 300 | 93% |
| 40 | 0.8 | Severe overload | 0 | 0 | 300 | -6.9% | 0 of 0 | – |
| 40 | 1.2 | Severe overload | 0 | 0 | 300 | -3.1% | 0 of 0 | – |
| 40 | 2 | Severe overload | 0 | 0 | 300 | -3.4% | 0 of 0 | – |
| 40 | 3 | Moderate overload | 0 | 300 | 0 | -3.5% | 0 of 300 | 99% |
| 40 | 5 | Mild overload | 300 | 0 | 0 | -1.1% | 0 of 300 | 64% |
| 40 | 10 | Borderline | 300 | 0 | 0 | -0.3% | 0 of 300 | 92% |
| 40 | 25 | Normal | 258 | 42 | 0 | -0.1% | 0 of 300 | 95% |

### Heart 3 T, TE1 1.2, spacing 0.98, 15 echoes

| SNR | True T2* (ms) | True grade | Acceptable | Caution | Unreliable | Median R2* error | Wrong grade shown | Scatter range contains truth |
|--:|--:|---|--:|--:|--:|--:|--:|--:|
| 15 | 2.5 | Severe iron overload | 0 | 0 | 300 | -4.8% | 0 of 0 | – |
| 15 | 4 | Severe iron overload | 0 | 295 | 5 | -5.6% | 0 of 295 | 44% |
| 15 | 5.5 | Iron overload | 9 | 291 | 0 | -6.5% | 0 of 300 | 11% |
| 15 | 8 | Iron overload | 212 | 88 | 0 | -3% | 0 of 300 | 56% |
| 15 | 12 | Iron overload | 39 | 261 | 0 | -1.6% | 258 of 300 | 84% |
| 15 | 20 | Normal | 274 | 26 | 0 | -0.9% | 0 of 300 | 92% |
| 15 | 33 | Normal | 299 | 1 | 0 | -0.6% | 0 of 300 | 96% |
| 40 | 2.5 | Severe iron overload | 0 | 300 | 0 | -3.7% | 0 of 300 | 96% |
| 40 | 4 | Severe iron overload | 290 | 10 | 0 | -2.1% | 0 of 300 | 61% |
| 40 | 5.5 | Iron overload | 78 | 222 | 0 | -0.9% | 17 of 300 | 74% |
| 40 | 8 | Iron overload | 300 | 0 | 0 | -0.4% | 0 of 300 | 87% |
| 40 | 12 | Iron overload | 21 | 279 | 0 | -0.2% | 199 of 300 | 93% |
| 40 | 20 | Normal | 283 | 17 | 0 | -0.1% | 0 of 300 | 94% |
| 40 | 33 | Normal | 300 | 0 | 0 | -0.1% | 0 of 300 | 93% |

### Heart 1.5 T, TE1 2, spacing 2.29, 8 echoes

| SNR | True T2* (ms) | True grade | Acceptable | Caution | Unreliable | Median R2* error | Wrong grade shown | Scatter range contains truth |
|--:|--:|---|--:|--:|--:|--:|--:|--:|
| 15 | 4 | Severe iron overload | 0 | 0 | 300 | -3.9% | 0 of 0 | – |
| 15 | 7 | Severe iron overload | 42 | 258 | 0 | -6.3% | 0 of 300 | 61% |
| 15 | 10 | Iron overload | 55 | 245 | 0 | -3.1% | 11 of 300 | 77% |
| 15 | 15 | Iron overload | 193 | 107 | 0 | -1.7% | 0 of 300 | 88% |
| 15 | 20 | Iron overload | 25 | 275 | 0 | -1.3% | 216 of 300 | 92% |
| 15 | 35 | Normal | 297 | 3 | 0 | -0.8% | 0 of 300 | 94% |
| 40 | 4 | Severe iron overload | 116 | 184 | 0 | -3.7% | 0 of 300 | 100% |
| 40 | 7 | Severe iron overload | 300 | 0 | 0 | -0.8% | 0 of 300 | 89% |
| 40 | 10 | Iron overload | 27 | 273 | 0 | -0.4% | 83 of 300 | 91% |
| 40 | 15 | Iron overload | 288 | 12 | 0 | -0.2% | 0 of 300 | 96% |
| 40 | 20 | Iron overload | 15 | 285 | 0 | -0.2% | 176 of 300 | 95% |
| 40 | 35 | Normal | 300 | 0 | 0 | -0.1% | 0 of 300 | 95% |
