# Liver Auto 3.1: simulation and validation report

24 December 2026, released with version 3.1 on 25 December 2026. **Simulation only.** No phantom, biopsy or patient validation; clinical validation is pending.

## Result
**All targets set before development are met on new data, using liver numbers alone.** None was relaxed.

| Target | Version 2.0.0 | Phase 2 prototype | **Auto 3.1** | Met |
|---|--:|--:|--:|---|
| A1. Median R2* error within ±10% at every T2* | −7.7 to −1.2% | −1.1 to −0.2% | **−0.7 to +0.1%** | Yes |
| A2. Over 20% wrong, reported, clean (under 5%) * | 12.1% | 5.4% | **2.2%** | Yes |
| A2. Same, all scans * | 18.1% | 11.8% | **4.2%** | Yes |
| A2. Over 20% wrong, "Acceptable", all scans (under 1%) * | 5.6% | 4.3% | **0.2%** | Yes |
| A3. LIC ≥ 3.2 shown as Normal (under 0.5%) | 0.91% | 0.38% | **0.21%** | Yes |
| A4. Good clean scans rejected (under 5%) * | 1.9% | 5.0% | **1.8%** | Yes |
| A5. Range holds the truth, clean / all (90% or more) * | 53 / 46% | 86 / 74% | **99.8 / 94%** | Yes |
| A6. Typical error, T2* ≥ 5 ms, no worse than 2.0.0 | 0.89% | 0.85% | **0.67%** | Yes |
| Scans given a result | 44% | 41% | 38% | – |

\* The four targets missed in Phase 2 (A2 has several parts). 200,000 random scans, half with a fault, many deliberately poor.

![Accuracy](figures/accuracy.png)

## Severe iron: the most important safety result
A3 looks low partly because most severe scans get no result. Among severe scans that **did** get one, liver numbers alone still read Normal in 8% (207 of 2,479) of the main set, and 53% of a harder set with small vessels in the ROI. **No rule using liver numbers alone fixed this**, because the liver signal is already gone.

The muscle reference does. 100,000 scans, LIC about 15–60 mg/g, usually with a vessel remnant:

![Severe iron](figures/severe.png)

| Of severe scans given a result | Version 2.0.0 | Auto 3.1, liver only | **With muscle signal** |
|---|--:|--:|--:|
| Main set: read Normal | 24.5% | 8.4% | **1.6%** |
| Severe set with vessels: read Normal | 86.3% | 53.3% | **4.5%** |

So the website **requires** the muscle signal before a Normal or Borderline grade, and withholds those grades if the fitted liver signal is under 70% of muscle.

**Complete website workflow, new data** (one ROI, all image questions answered "yes", correct muscle value):

| Set, 30,000 scans each | High iron read Normal | Well-sampled normal or borderline scans refused |
|---|--:|--:|
| Severe iron with vessels | 15 (1.3% of the 1,143 given a result) | – |
| Clinical-style | 0 | 6.7% |

**Limits of the muscle check**
- The simulated reader always places the muscle ROI correctly: a best case.
- The reviewer's harsher sets, with the 0.7 limit, still read Normal in 13% (13 of 98) of graded scans with 5–25% ordinary vessel, and **93% (294 of 315) with bright vessels**. With 0–5% vessel: 0 of 724. **Only looking at the image protects the patient here.**
- A wrong but plausible muscle value cannot be detected.
- The 0.5 and 0.7 limits are provisional. Coil shading, T1 weighting, muscle disease and rescaled images can shift the ratio.

## Poor acquisitions
| First echo ÷ T2* | Given a result | Of those, within 20% |
|---|--:|--:|
| Under 0.1 | 98% | 99.9% |
| 0.1–0.25 | 96% | 99.95% |
| 0.25–0.5 | 80% | 99.9% |
| 0.5–0.75 | 53% | 99.96% |
| 0.75–1.0 | 29% | 99.9% |
| 1.0–1.5 | 12% | 100% |
| Over 1.5 | 0.02% | – |

Clean scans, SNR 20 or more. With a good protocol (first echo up to 1.2 ms, spacing up to 1.1 ms, 12 or more echoes, SNR 30 or more), a result is given in 99% of scans at T2* over 2.5 ms, 89% at 1.5–2.5 ms, 62% at 1–1.5 ms, 19% at 0.6–1 ms and 1% below that.

## Against other fitting methods
Clean scans, SNR 20 or more, **before any quality rule**. Each cell: median error / share over 20% wrong.

| Method | T2* 0.7–1.5 ms | 1.5–3 | 3–6 | 6–15 | 15–50 |
|---|--:|--:|--:|--:|--:|
| Exponential, all echoes | −38 / 64% | −10 / 35% | −3 / 16% | −1 / 4% | −0.5 / 0.4% |
| Log-linear, all echoes | −89 / 95% | −55 / 75% | −11 / 40% | −2 / 9% | −0.5 / 0.6% |
| Constant offset | +30 / 67% | +13 / 35% | +5 / 16% | +2 / 8% | +1 / 17% |
| Noise-corrected, free plateau | +0.2 / 7% | +0.1 / 0.2% | 0 / 0.3% | +0.1 / 2% | +0.4 / 10% |
| Version 2.0.0 truncated | −16 / 45% | −5 / 11% | −3 / 3% | −1 / 1% | −0.5 / 0.4% |
| **Auto 3.1** | **+0.2 / 7%** | **0 / 0.6%** | **−0.2 / 0.5%** | **−0.4 / 0.2%** | **−0.4 / 0.4%** |

Auto is as good as the noise-corrected model at high iron and the plain exponential at low iron. No single older method does both.

## Remaining weak spots
Reported results over 20% wrong, by fault:

![Faults](figures/faults.png)

- **Vessels (19%, or 17% with muscle) and uneven magnetic field (14%)** are only partly detectable.
- **Several faults in one ROI (16%) and slow drift between echoes (14%)**, in the stress set.
- **More normal scans are refused** than in version 2.0.0 in this poor-quality mix. In the clinical-style set, 87% get a result against 86%.
- **The plausible range is wide** on clean scans, and holds the truth in only 38% of reported results in the severe set (79% with muscle).

## Other test sets
| Set | Given a result | Over 20% wrong | Good scans rejected | High iron shown Normal |
|---|--:|--:|--:|--:|
| Stress: other simulator, several faults (100,000) | 64% | 2.7% | 0.7% | 0 |
| Clinical-style: 0–5% vessel, echo variation (100,000) | 87% | 0.1% | 3.5% | 0 |

**Averaging ROIs** (12,000 simulated patients). Mean R2* of separately fitted ROIs was best overall: 90% of patients within 2.4% for uniform or patchy livers, against 11–13% for the median or mean T2* in patchy livers. Dropping the fast-decaying ROIs without warning would have read iron about 13% too low, so the calculator refuses instead.

## Other checks
- Normal 16-echo regression case: T2* 12.667 ms, R2* 78.947 s⁻¹, LIC 1.375 mg/g, all 16 echoes. Log-linear: 12.526, 79.831, 1.389. Exact match.
- Difficult liver curves: the plateau now starts later in 8 of 9 ROIs (echoes 3 to 7) and sits within about 5% of the late-echo median. In one ROI the signal truly reaches it at echo 2. The R² 0.99579 → 0.99458 case no longer counts as stable.
- Heart numbers: identical to version 2.0.0. The workflow around them changed: confirmed duplicates are not averaged, an omitted ROI needs a reason, and the image check is required.
- Automated tests: 55 of 55. Browser test: passes, with no outside requests.

## More figures
![Bias against SNR](figures/bias_vs_snr.png)
![Confusion matrices](figures/confusion.png)
![Bland-Altman](figures/bland_altman.png)

## Independent review
A separate AI agent that did not write the code reviewed the work in six rounds, with its own fitting code, scoring and simulator (`review/`). **It is not a human expert review.**
- It confirmed the arithmetic, all scores, the freeze, and the Garbowski, Storey, Carpenter, Hernando and Alam equations.
- It recomputed 6,000 random examinations through the finished calculator: no mismatch in mean R2*, LIC, MIC, conversion or grade.
- It found 53 problems over six rounds, 3 of them critical. All were fixed or are listed as limits.
- It could not verify the SCMR heart limits or the He rule at source.

## Not tested
- **Calibration.** "Truth" is the simulated R2*, not iron. Garbowski's calibration used only the first five echoes, so Auto is not the exact method it was built with.
- Phantoms, biopsy, readers, other scanners, Safari and Firefox.
- The Excel workbook still uses version 2.0.0.
