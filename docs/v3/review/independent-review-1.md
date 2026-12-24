# Independent review of development version 3

24 December 2026. AI reviewer that did not write the code. Simulation and code review only; no phantom, patient or human-expert check. No patient data were used.

## Verdict

**Not ready to deploy.** The fit arithmetic, the scoring and the heart calculation are correct. The new Auto method is clearly better than version 2.0.0. But two paths still print "Liver iron is within the normal range" for severe iron, and both can be fixed in code:

1. **Severe iron with a small vessel remnant (C1).** Liver signal is gone before the first echo, the rest is nearly flat, and a rule meant for healthy livers lets it through.
2. **Wrong unit in the R2\* map workflow (C2).** A T2\* of 2.5 ms entered as R2\* gives "Normal, LIC about -0.1 mg/g".

A1-A6 are met as written. They do not show that severe iron is safe: in the held-out set, 8.4% of severe scans that got a result were shown as Normal.

## Findings

| ID | Severity | What | Evidence and input | Suggested fix |
|---|---|---|---|---|
| C1 | Critical | Severe iron shown as Normal. `lowNoise` (liver-auto.js line 123) waives the "upper limit over 50%" block when scatter is under 1% of the first signal. A dead liver with vessels meets that condition | Input A below: true LIC 51.3, shown 0.29, "Normal". In 12,000 severe scans with 0-5% vessels, 92 of 881 graded scans read Normal; 89 of the 92 used the waiver. With it off: 3 of 792. In the held-out set, 136 of 221 false normals used it | Do not waive for a Normal grade unless the upper limit is also Normal. Make implausibly long T2\* unreliable. Removing the waiver outright is not enough: held-out rejection of well-sampled scans would rise from 3.0% to 10.2% |
| C2 | Critical | Map unit error gives Normal. T2\* over 60 ms is only a caution, and negative LIC is printed | Map, corrected, 1.5 T, `kind:'R2'`, value 2.5: Normal, LIC -0.09. Same for `kind:'T2'`, value 400, and when `kind` is missing (liver then assumes R2\*, heart assumes T2\*) | Block impossible values, require `kind`, never print LIC below 0 |
| M1 | Major | Switching off a high-iron ROI by hand does not block the exam | 1.5 T, TE 1.2-12.2 ms: ROI 1 T2\* 20 ms, ROI 2 T2\* 1.1 ms (LIC 29). Both on: blocked. ROI 2 off, no reason: "Normal", LIC 1.5, caution | Apply the lost-high-ROI rule to ROIs switched off; require a reason |
| M2 | Major | A failed high-iron ROI blocks only for `plateau-early` or `te1-long`. The commonest failure, `uncertain`, does not | Input B: third ROI has true LIC 16.3, exam reads "Normal", LIC 1.5. Graded in 154 of 3,858 such exams | Block if a failed ROI's best value or upper limit is well above the mean of the rest |
| M3 | Major | Calibration is not checked against field or organ (also in live `engine.js`) | 1.5 T corrected map, R2\* 300, `cal:'hernando30'`: "Acceptable, Mild", 4.0. Correct is 7.65, Moderate. `cal:'carpenter'` is accepted for liver | Reject any calibration not in `calOptions(organ, field)` |
| M4 | Major | Heart: an ROI confirmed as duplicate is still averaged | T2\* 8.6 and 13 ms: 10.33 ms, Iron overload. First ROI entered twice and confirmed duplicate: 9.68 ms, **Severe** | Remove it, as the liver code does |
| M5 | Major | Headline safety rates are diluted. A3 divides by all high-iron scans, most of which got no result | Held-out: 0.19% as written, but 0.81% of reported LIC of 3.2 or more, and **8.4% of reported severe scans (199 of 2,370)** | Publish both denominators |
| M6 | Major | The stress set cannot support a severe-iron claim. Its lowest T2\* is 0.7 ms | Zero false normals in stress; but 191 of 221 held-out false normals had T2\* under 0.7 ms | Add T2\* 0.25-0.7 ms with vessels, or state the limit |
| M7 | Major | "Acceptable" is weak for contaminated ROIs. `accFault` allows a hidden error of up to 50% | "Acceptable" and over 20% wrong, held-out: vessels 6.1%, field gradient 6.0%. Stress: mixed faults 10.3%. The 1% target is met only because half the scans are clean. Input C: Acceptable, Normal, true LIC 59.5 | Lower `accFault`, or always tie "Acceptable" to confirmed ROI placement; report A2 by fault type |
| M8 | Major | The "95%" range is not a 95% range | Clean: 99.8-100% (too wide). My severe set: 63%. Severe with vessels: 3%, nearly all too low | Call it a "plausible range", and say it excludes vessels |
| M9 | Major | A4 fails with realistic echo-to-echo variation, which neither simulator models for ordinary scans | Well-sampled scans rejected: 2.0% clean, 2.8% with mild tissue variation, **7.6%** with 0-1.5% random variation per echo | Add it to the simulator; report as a limit |
| m1 | Minor | Plateau cap of 80 x scatter matches the simulator's largest case (16 coils, 200 pixels gives about 79), not a physical limit | 32 coils, 400 pixels, clean, SNR 60: false `high-plateau` in 17 of 300. At 900 pixels and SNR 40, 225 of 250 | Reword the message; scale by ROI size and coils if known |
| m2 | Minor | Fault tests react to rounding error in near-perfect data | Noise-free, T2\* 3 ms, 6 or more echoes: `slow-part` caution, 0% change | Apply a minimum variance in `probes` |
| m3 | Minor | Duplicate rules: too strict for maps, too loose for signals | Two map ROIs of 45 block the exam. A copy rounded to integers, or scaled by 1.1, is missed | Skip single values; compare within rounding and scale |
| m4 | Minor | Duplicate key is not unique | Three ROIs named "1/1": one "distinct" answer clears all three pairs, including a true copy | Use row index in the key |
| m5 | Minor | "Duplicate" is accepted when only the names match | Same name, T2\* 20 and 3 ms, answered "duplicate": the high ROI is dropped and the result is Normal | Offer "rename" when values differ |
| m6 | Minor | Muscle check "unsure" still allows Normal | T2\* 20 ms, `muscle:'unsure'`: Normal with caution | Withhold Normal until answered |
| m7 | Minor | "Simulated reader" (221 false normals cut to 7) uses the true T2\* and noise, so it is a perfect reader | tables.py, `bright` | Call it a best case |
| m8 | Minor | Area weighting is not used in the ROI scatter term | exam.js line 127 | Use a weighted standard error |
| m9 | Minor | Direct `auto()` calls do not sort echoes | Reversed input gives false flags. The exam layer sorts, so users are not exposed | Sort or refuse inside `auto()` |

### Inputs
- **A (C1):** 3 T, TE = 1.378 + 1.2 x i, 16 echoes. `60.52,59.85,58.83,57.94,57.93,56.38,57.47,55.39,54.87,54.98,54.51,54.43,52.59,52.77,53.22,51.6`. True T2\* 0.31 ms, 1% vessel. Shown: T2\* 121 ms, R2\* range 7-54.
- **B (M2):** 1.5 T, TE `1.412,2.48,3.549,4.617,5.686,6.754`. Two ROIs with T2\* 20 and 21 ms, plus `517.9,280.8,172.8,109.8,71.7,62.5` (true T2\* 1.94 ms).
- **C (M7):** 3 T, TE = 1.327 + 1.089 x i, 16 echoes. `65.49,62.86,60.3,57.94,55.69,53.33,50.87,49.42,46.97,45.14,43.32,41.56,39.84,38.49,36.5,35.6`. True T2\* 0.28 ms, 17% vessel. Shown 0.74, Acceptable. Numbers alone cannot catch this one.

All assume the image questions were answered "yes". An honest "no" to "is liver visible?" blocks the grade.

## My simulation
Own generator (`rgen.c`): complex noise per coil, 1-32 coils, correlated pixels, integer pixels, uneven iron, vessels of 18-45 ms. 20,000 scans per row, fat 6,000.

| Set | Given a result | Over 20% wrong, of those | False normal, of all LIC 3.2 or more | False normal, of those given a result | Range holds truth | Well-sampled rejected |
|---|--:|--:|--:|--:|--:|--:|
| Clean | 66.9% | 0.05% | 0 | 0 | 100% | 2.0% |
| Clinical, 0-5% vessel, echo variation | 61.6% | 0.23% | 0.02% (2) | 0.03% | 92.5% | 7.6% |
| Same, no echo variation | 64.1% | 0.17% | 0 | 0 | 92.5% | 2.8% |
| Severe, LIC 15-60, 0-5% vessel | 6.6% | 12.2% | 0.80% (159) | **12.0%** | 62.9% | 10.4% |
| Severe, 5-25% vessel | 5.1% | 87.0% | 4.37% (873) | **85.1%** | 3.2% | 79.4% |
| Inadequate: late first echo, 4-8 echoes, low SNR | 6.3% | 49.4% | 2.51% (502) | **40.1%** | 55.8% | 29.6% |
| Fat 5-35%, 3 T | 16.7% | 5.5% | 0 | 0 | 99.6% | 72.7% |

False normals labeled Acceptable: 0 clinical, 0 severe, 5 severe with vessels, 2 inadequate.

## Verified as correct
- **Frozen file.** Hash starts `007fea27f53ea6fd`, as stated. Re-running it matched the stored result in 6,000 of 6,000 scans.
- **Scores.** My own code reproduced all 39 headline values checked for v2, prototype and v3 (0 differences), and the stress set. v3: A2 1.86% clean, 3.83% all, 0.009% and 0.595% Acceptable; A3 0.186%; A4 3.0%; A5 99.8% and 94.1%; A6 0.67% against 0.91%. No criterion was relaxed. A1 was scored on clean scans only, which the protocol does not say; on all scans it still passes (worst -0.8%).
- **No leakage.** Families 1, 2, 3, 11, 12 and 13 share one random cycle but start at least 191 million draws apart; each uses under 4 million. Noise seeds do not overlap.
- **Noise physics** in `gen.c` is right for Rician and noncentral chi data. Limits: clipping acts on the ROI mean, which makes it too easy to detect (`gen2.c` does it per pixel), and pixels are independent.
- **Fits against SciPy.** Exponential, 2,382 scans: largest R difference 1.4e-6. Plateau model, 2,274 scans: 99% within 3e-7; one differed at equal cost and was already Unreliable. My starts never found a lower cost.
- **Numerics.** Student t values match SciPy. Results are unchanged for signal scales 1e-6 to 1e5 (1 label change in 6,000). 4-60 echoes, constant, rising, tiny, huge and NaN inputs: no crash, no NaN.
- **Heart.** 20,000 random exams and 20,000 direct values: identical to `engine.js` 2.0.0 in number, quality and grade.
- **Quality logic.** Manual methods bypassed Auto flags in 0 of 11,690 tries. Excluding one of the first three echoes rescued 0 of 4,000 blocked scans. Open image checks and unsettled duplicates blocked the grade.
- **Population.** Harsher than practice: 38% of held-out scans have SNR under 20, and 19% have a first echo beyond 1.5 T2\*. Rates are not clinical rates.

## Equations
| Item | Result |
|---|---|
| Garbowski 2014 | Confirmed: 31.94, -1.014, constant CI 27.8-36.7, LIC 1.7-42.3, 25 patients, 1.5 T ([paper](https://pmc.ncbi.nlm.nih.gov/articles/PMC4064805)). It fitted only the first 5 echoes, so all-echo Auto is not the method calibrated |
| Storey 2007 | Confirmed: liver 2.00 and -11, heart 1.88 and -15, 1.5 T to 3 T; limits 1400 and 346 ([paper](https://pmc.ncbi.nlm.nih.gov/articles/PMC2884049)). Code inverts it correctly |
| Carpenter 2011 | Confirmed: 45.0, -1.22, 12 hearts, 1.5 T, T2\* 2.0-12.3 ms ([paper](https://pmc.ncbi.nlm.nih.gov/articles/PMC3435874)) |
| Hernando 2023 | All three equations confirmed ([abstract](https://www.pubmed.gov/36194113/)). Its reference was R2-based MRI, not biopsy; reports should say so |
| Alam 2016 | Slopes agree with the reported 94% (heart) and 105% (liver) rises ([paper](https://pmc.ncbi.nlm.nih.gov/articles/PMC4938967/)). **Intercepts not verified** |

## Could not verify
- Map limits of 375 (1.5 T) and 800 (3 T) s-1: the source page was not readable.
- ESGAR/SAR grade limits, SCMR 2025 heart limits, the 26 and 40 mg/g practical limits, and the He truncation rule: not checked, as the web allowance was used up.
- That the freeze came before the data: this copy has no version history, and its file times are copy times.
- The new exam layer in a browser: `index.html`, `app.js` and the tests do not yet use `exam.js` or `liver-auto.js`.
- `exam_sim.js` results were read, not re-run.
