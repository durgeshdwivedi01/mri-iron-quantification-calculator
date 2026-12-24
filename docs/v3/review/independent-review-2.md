# Independent review 2: Auto 3.1 and the new interface

24 December 2026. AI reviewer that did not write the code. Simulation, code and browser testing only; no phantom, patient or human-expert check. No patient data were used.

## Verdict

**Not ready to deploy yet, but close.** The fitting and examination code are much safer: 14 of 20 old findings are fixed, the other 6 partly, and A1-A6 pass on fresh data. Three things remain:

1. **Undo can put one patient's data under another scan's organ and field, with the image check already ticked (N1).** This gave a Normal grade for true LIC 3.3 without any dishonest answer. It is a small fix and must be made before release.
2. **The image check is not asked again when signals are replaced or slices are added (N2).**
3. **The muscle check now carries most of the safety, and it can be fooled (N3, N4).** It works well for small vessel remnants. It fails for larger or bright vessels, or if the muscle value is too low.

## Status of the first review

| ID | Status | Evidence, using the original inputs |
|---|---|---|
| C1 severe iron read as Normal | **Partly fixed** | Input A is now blocked (`too-long`), and by `below-muscle` with muscle 400. My severe set with 0-5% vessels: 20 false normals without muscle, 0 with. With 5-25% vessels some remain (see N3) |
| C2 map unit error | **Fixed**, with a gap | R2\* 2.5 and T2\* 400 are blocked; missing unit is refused; LIC is never negative. Gap: N5 |
| M1 high ROI switched off | **Fixed** | Blocked with or without a reason. Deleting the ROI still works (N6) |
| M2 failed high ROI | **Fixed** | Input B is blocked (`high-roi-lost`) |
| M3 calibration mismatch | **Fixed** | `hernando30` at 1.5 T and `carpenter` for liver are refused |
| M4 heart duplicate averaged | **Fixed** | 10.33 ms with the duplicate confirmed, the same as two ROIs |
| M5 diluted rate | **Partly fixed** | The new scripts give both denominators. The website table still shows only the diluted one, for version 3.0 |
| M6 no very short T2\* | **Fixed** | New severe set: 100,000 scans, T2\* down to 0.13 ms |
| M7 weak "Acceptable" | **Partly fixed** | Over 20% wrong among Acceptable, held-out: vessels 6.1% to 1.4%, field gradient 6.0% to 2.3%. Stress, mixed faults: 10.3% to 3.6%. Input C is no longer Acceptable |
| M8 "95%" range | **Partly fixed** | Renamed in results and reports. The validation table and one FAQ answer still say "95% range" |
| M9 echo-to-echo variation | **Fixed** | Well-sampled scans rejected: 7.6% before, 3.4% now |
| m1 plateau cap | **Partly fixed** | Message reworded. 32 coils: still flagged in 14 of 250 (400 pixels) and 210 of 250 (900 pixels) |
| m2 noise-free cautions | **Fixed** | No false `slow-part` or `outlier`. 3 of 18 noise-free cases keep a fair `fault-possible` caution: T2\* 30 ms with only 5-8 echoes |
| m3 duplicate rules | **Fixed** | Two map ROIs of 45 pass; rounded and x1.1 copies are found. Side effect: 48 of 4,000 unrelated pairs with signals of 200 or less were called duplicates. The user can answer "keep both" |
| m4, m5 duplicate names | **Fixed** | Each pair has its own key; same name must be renamed |
| m6 muscle "unsure" | **Fixed** | Normal is withheld |
| m7 perfect reader | **Partly fixed** | The protocol now says "best case"; the website does not mention it |
| m8 area weights | **Fixed** | Weighted formula is correct |
| m9 echo order | **Fixed** | Reversed input gives the same result |

## New findings

| ID | Severity | What | Evidence and input | Suggested fix |
|---|---|---|---|---|
| N1 | **Critical** | Undo restores signals and answers but not organ, field or input type, which are not in the saved state (`app.js`, `S`). The old "I confirm" tick then applies to the new setting | **A.** 1.5 T liver, TE 1.2-12.2 ms, T2\* 9.5 ms, all questions answered: Mild, LIC 3.3. Paste a second patient, choose 3 T, press Undo: the first patient's data at 3 T, check "complete", **Normal, LIC 1.8**, report available. **B.** 3 T liver answered; paste heart data, choose heart and 1.5 T, Undo: liver data reported as **"Acceptable, Myocardial iron overload"** | Save and restore organ, field and mode, and clear all answers on every Undo |
| N2 | Major | The image check stays complete after the data change | Answer for one ROI, then type new signals over it: T2\* 20 ms Normal becomes T2\* 9 ms Mild, no new check. "Add ROI" and "Add slice" with new data also keep it, and no muscle box appears for the new slice. Map rows: 45 changed to 600, still complete | Clear answers whenever a signal, map value, ROI or slice changes. Redraw the muscle boxes |
| N3 | Major | The muscle check misses larger or bright vessels | Tables below. Severe with 5-25% vessels: 46% of results given still read Normal; with bright blood, 95% | Say this plainly beside the result and in the report. Add a caution for ratios of 0.5 to about 0.9, since normal liver should be near or above 1 |
| N4 | Major | A muscle value that is too low passes unnoticed. There is no upper limit on the liver-to-muscle ratio | Input C, true LIC 59.5: muscle 250 blocks, but **130, 25 and 0.25 all give Normal** | Block or query ratios above about 3 |
| N5 | Major | Map values in mg/g (an LIC map) typed as R2\* read Normal | 1.5 T, corrected, R2\* = 20: "**Acceptable, Normal**, LIC 0.4". The same happens with T2\* = 30 | Ask for the unit shown on the map; warn for R2\* of 17-60 |
| N6 | Major | Removing or blanking a high ROI hides it | ROI A T2\* 20 ms, B T2\* 1.2 ms: blocked. Press "Remove last ROI": Normal. The technical report does not mention it. Blanking a map value does the same | Keep a "removed ROIs" line in the result and both reports |
| N7 | Major | The clinical report lists only 6 limitations, and image problems come last, so they are dropped | Input D: motion answered "no". The screen shows the motion warning; the clinical report does not | Put image findings first, and never drop any silently |
| N8 | Major | An old report can contradict the screen | Open the clinical report, go back, change the data until it is blocked, then use the browser's Back button or `#report`: the old "Normal" report is shown and can be printed | Rebuild or clear the report when data change |
| N9 | Minor | Without shading correction, the muscle check could reject good scans | If signal near the spine coil is up to about 3 times higher, 6.6-7.0% of well-sampled scans are blocked by muscle alone. With even signal: 0-0.1% | Ask for intensity-corrected images, or muscle at a similar depth |
| N10 | Minor | "Normal" can appear while the plausible range reaches severe | 1.5 T, first 4 echoes of a T2\* 20 ms decay: Normal, "range runs from normal to severe overload" | Withhold Normal if the range reaches 7 mg/g |
| N11 | Minor | Clinical report of an example does not say the data are synthetic, even with a study code entered | Example "Liver, 1.5 T: normal", code PT-7 | Print "Synthetic example" |
| N12 | Minor | "Normal, LIC about 1.8" while the legend says normal is below 1.8 | N1 case A | Show two decimals near a limit |
| N13 | Minor | Muscle entered for an unrelated slice is accepted by the calculation layer | ROI on slice 1, muscle only for slice 7: Normal. The page filters this | Accept only slices in use |
| N14 | Minor | The website validation table is for version 3.0 and spent data. `05-changes-after-review.md` and `04-validation-report.md` are cited but absent from this copy. Automated tests run only `engine.test.js`, not `liver.test.js` | `data.js`, `tests.yml` | Update before release |

**Input D (N7):** 3 T, method "Nonlinear exponential, all valid echoes", TE 1.2 to 8.2 ms, step 1, muscle 900, motion "no". ROI signals:
- A `793.7,643.4,524.5,430.3,352.2,291.6,239.2,195.7`
- B `725.4,555.3,430.9,334.2,257.5,198.2,157.7,123.5`
- C `601,401.1,268,179.7,126,94.6,75.9,67.3`
- D `721.5,562.3,427.7,328,252.1,194.5,149.6,116`

Inputs A, B and C are in the first review.

## Is "liver at least half of muscle" reasonable?

Yes as a floor, no as proof. For a standard gradient echo with typical T1 values and a 20-degree flip angle, I calculate a normal liver-to-muscle ratio of about 1.1-1.5, so 0.5 leaves a good margin. Iron shortens T1, which raises it further. The weak point is blood:

| Repetition time | Fresh blood ÷ muscle | Vessel share that alone reaches 0.5 |
|---|--:|--:|
| 25 ms | 3.4-4.4 | 12-15% |
| 120 ms | 1.5-1.7 | 30-34% |
| 200 ms | 1.3-1.4 | 36-39% |

These are my estimates, not measurements. The project's simulation assumes a median ratio of 1.25 with modest spread and correct placement. At that setting 0.5 is about 3 standard deviations away, so its low false-rejection rate is built in.

## My simulation: new seeds, 12,000 scans per row

"Good muscle" uses the project's own assumption. "Low muscle" means the muscle reading is 30% too low.

False normals, as a share of high-iron scans given a result:

| Set | No muscle | Good muscle | Low muscle |
|---|--:|--:|--:|
| Clean | 0 | 0 | 0 |
| Clinical, 0-5% vessel | 0 | 0 | 0 |
| Severe, 0-5% vessel | 2.5% (20) | 0 | 0 |
| Severe, 5-25% vessel | 82% (460) | **46% (86)** | 69% (224) |
| Severe, 5-25% bright vessel | 97% (913) | **95% (545)** | 97% (806) |
| Technically inadequate | 27% (169) | 13% (73) | 22% (130) |

- Results given with no muscle value: clean 67.7%, clinical 64.3%, severe 4.7-7.8%, inadequate 5.3%.
- Well-sampled rejection: clean 0.7%, clinical 3.4%.
- Range holds the truth: clean 99.9%, clinical 93.0%, severe with 0-5% vessels 72%.
- "Acceptable" false normals: 0 in every set except bright vessels (4).
- In the 0-5% vessel set, 17-19% of severe results were still graded below severe.

All rows assume a reader who answers "yes" to every image question.

## Verified numbers

- **Freeze.** File hash starts `4252ddd6ab45ac82`, as stated. The log shows the freeze commit at 23:22:23 and data files from 23:22:23.57 to 23:28:54. That order is right, but it is the project's own record.
- **Data reproduce.** I rebuilt the first 20,000 held-out scans byte for byte. Frozen code matched all 200,000 stored v3 results, and 20,000 of 20,000 in the severe and clinical sets. Muscle results matched in the first 20,000 of each.
- **Criteria** and `gen.c` are unchanged since the first review. My own scoring matched all 36 stored held-out values.

| Held-out, 200,000 | Target | v2.0.0 | v3.1 | v3.1 + muscle |
|---|--:|--:|--:|--:|
| A1 worst median bias, clean | within 10% | -7.7% | -0.7% | -0.7% |
| A2 over 20% wrong, clean / all | under 5% | 12.1 / 18.1% | 2.2 / 4.2% | 2.1 / 4.0% |
| A2 same, Acceptable, clean / all | under 1% | 1.1 / 5.6% | 0 / 0.16% | 0 / 0.14% |
| A3 false normal, all high-iron scans | under 0.5% | 0.91% | 0.21% | 0.06% |
| A4 false rejection | under 5% | 1.9% | 1.8% | 1.8% |
| A5 range holds truth, clean / all | 90% or more | 53 / 46% | 99.8 / 94.2% | 99.8 / 94.4% |
| A6 median error | no worse than v2 + 1 point | 0.89% | 0.67% | 0.67% |

All six pass for v3.1. On all scans, v2 bias at T2\* 0.3-1 ms is -98%.

| False normals | v2.0.0 | v3.1 | v3.1 + muscle |
|---|--:|--:|--:|
| Held-out: of high-iron scans given a result | 3.9% | 0.89% | 0.27% |
| Held-out: of severe scans given a result | 24.5% | 8.4% | 1.6% (36 of 2,306) |
| Severe set: of all scans | 11.7% | 4.2% | 0.17% |
| Severe set: of scans given a result | 86% | **53%** | **4.5%** (170 of 3,798) |
| Clinical set | 0 | 0 | 0 |

**Without the muscle value, 3.1 is not safe for severe iron.** In the severe set with muscle, 14% of results were still graded below severe.

- **Heart.** 20,000 random exams and 20,000 direct values: every number identical to `engine.js` 2.0.0, which is unchanged. Grades also match when each omitted ROI has a reason. Without a reason the grade is now withheld (1,063 of 20,000 random exams). That is a second change besides duplicates and should be stated.
- **Tests.** Browser check passes; 24 of 24 engine tests and 25 of 25 liver tests pass.
- **Equations.** Alam 2016 is now confirmed: heart 1.942 and -13.33, liver 2.051 and -25.426 ([paper](https://link.springer.com/content/pdf/10.1186/s12968-016-0259-9.pdf)). The ESGAR/SAR bands and the practical limits of 40 mg/g at 1.5 T and 26 mg/g at 3 T are confirmed ([paper](https://pmc.ncbi.nlm.nih.gov/articles/PMC10068892)). That paper lists muscle reference variability as a weakness of liver-to-muscle methods, for example with muscle loss or fatty muscle.

## Not verified

- SCMR 2025 heart limits (12 and 5.5 ms at 3 T): I found no readable table within the web allowance.
- Map limits of 375 and 800 s-1.
- The He truncation rule at source.
- Real muscle and blood ratios on real scanners. This needs phantom or volunteer data.
- Safari, Firefox and real clinical exports. The examination simulation (seed 7) was not re-run.
