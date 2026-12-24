# MRI iron calculator: findings before any change

> Historical document (Phases 1 and 2). It describes a prototype, not the released method. Released results: `04-validation-report.md`.

24 December 2026. Phases 1 and 2. Simulation only: **no phantom or patient validation**. The live website is unchanged.

## Decision needed

**Recommended:** replace the liver "truncated" default with a new "Auto" method, add image checks the numbers cannot do, and leave the heart calculation alone.

| | Version 2.0.0 | Prototype Auto |
|---|--:|--:|
| Severe-to-mild liver iron shown as Normal | 0.95% | **0.40%** |
| Reported results wrong by over 20%, clean data | 12.0% | **5.3%** |
| Wrong grade among reported results, clean data | 7.3% | **3.6%** |
| Error range contains the truth, clean data | 53% | **85%** |
| Scans given a result | 44% | 41% |

Results are from 200,000 random simulated scans that were not used for tuning. Many were deliberately poor (SNR down to 5, T2* down to 0.3 ms), so these rates are worse than a good clinical protocol would give.

![Accuracy and share of scans given a result](../../simulation/figures/accuracy_vs_t2star.png)

## Five findings

**1. The faults you described are real.** The noise floor started at echo 2 in 8 of 9 difficult liver ROIs. Your example was reproduced exactly: R² fell from 0.99579 to 0.99458 and the engine still said "stable". The signed 2.5% test is worded that way in the original cardiac abstract.

**2. No single model wins everywhere.** A plain exponential is best when there is no plateau. When there is one, a noise-aware model does best. Log-linear fitting on all echoes underestimates high iron badly. A free offset overestimates it.

**3. Some failures cannot be seen in the numbers.** If liver signal has vanished before the first echo, leftover vessel signal can look like a clean, normal curve. This caused 358 of the prototype's 471 false normals. **Only looking at the image can catch it.**

**4. Fat matters more at 3 T.** With 15% fat and T2* of 4 ms, magnitude fitting was about 11% low; with 30% fat, 19% low. Fat-corrected complex fitting was within 1%. It needs complex data that this calculator never receives.

**5. The first echo decides what is possible.** At SNR of 20 or more:

| First echo ÷ T2* | Prototype gives a result | Of those, within 20% |
|---|--:|--:|
| Under 0.1 | 93% | 100% |
| 0.1–0.25 | 90% | 100% |
| 0.25–0.5 | 74% | 99.7% |
| 0.5–0.75 | 50% | 99.7% |
| 0.75–1.0 | 28% | 99.5% |
| 1.0–1.5 | 12% | 99.2% |
| Over 1.5 | under 1% | – |

So a first echo of 1.2 ms works well down to a T2* of about 2.5 ms, and rarely below 1.2 ms.

## Scored against targets set in advance

| Target | Result | Met? |
|---|---|---|
| Median error within ±10% at every T2* | −1.1% to 0.0% | Yes |
| Over 20% wrong: under 5% of reported, clean | 5.3% | **No, narrowly** |
| Over 20% wrong: under 1% of "Acceptable", clean | 0.7% | Yes |
| Same, including contaminated scans | 11.8% and 4.2% | **No** |
| False normal under 0.5% | 0.40% | Yes |
| Well-sampled scans rejected: under 5% | 5.01% | **No, narrowly** |
| Error range contains truth 90% of the time | 85% clean, 74% all | **No** |
| No loss at T2* of 5 ms or more | 0.87% against 0.91% | Yes |

These are engineering targets, not clinical standards. The misses mean Auto must still be shown with cautions.

## Which fitting method?

Each cell: median error (%) / 90th percentile of error (%) / no fit (%). Development grid, 1,000 scans per condition.

| Model | T2* 0.7–1.5 ms, SNR 20–200 | T2* 2–4 ms, SNR 20–200 | T2* 6–30 ms, SNR 20–200 | T2* 2–4 ms, SNR 5–10 | T2* 6–30 ms, SNR 5–10 |
|---|---|---|---|---|---|
| Exponential, all echoes | -9.9 / 94 / 3 | -2.7 / 30 / 0 | -0.2 / 4 / 0 | -73.8 / 95 / 0 | -15.3 / 63 / 0 |
| Log-linear, all | -87.4 / 97 / 0 | -30.2 / 70 / 0 | -0.3 / 6 / 0 | -83.3 / 96 / 0 | -19.0 / 67 / 0 |
| Weighted log-linear | -70.2 / 92 / 0 | -7.3 / 54 / 0 | -0.2 / 4 / 0 | -75.1 / 95 / 0 | -16.2 / 63 / 0 |
| Truncated (2 × plateau) | -0.9 / 5 / 43 | -1.0 / 6 / 4 | -0.2 / 4 / 0 | -16.5 / 97 / 45 | -14.2 / 62 / 2 |
| Expert echoes, exponential | -3.8 / 35 / 16 | -1.7 / 15 / 0 | -0.2 / 4 / 0 | -35.4 / 95 / 5 | -14.8 / 62 / 0 |
| Expert echoes, log-linear | -17.1 / 81 / 16 | -10.1 / 32 / 0 | -0.3 / 6 / 0 | -43.6 / 96 / 5 | -18.3 / 65 / 0 |
| Constant offset | +16.3 / 54 / 1 | +5.3 / 25 / 0 | +0.6 / 11 / 0 | +50.4 / 97 / 0 | +21.5 / 98 / 0 |
| Second moment, free | +0.2 / 9 / 1 | +0.1 / 3 / 0 | +0.1 / 5 / 0 | +2.9 / 28 / 0 | +1.5 / 44 / 0 |
| Second moment, plateau fixed | +0.4 / 9 / 0 | +0.0 / 4 / 0 | -0.2 / 4 / 0 | +3.2 / 95 / 0 | -13.4 / 63 / 0 |
| First moment, plateau fixed | -0.3 / 9 / 0 | -0.3 / 4 / 0 | -0.2 / 4 / 0 | -1.2 / 95 / 0 | -13.4 / 63 / 0 |
| ADAPTS-like | -2.5 / 20 / 27 | -1.7 / 15 / 0 | -0.2 / 4 / 0 | -45.6 / 84 / 1 | -15.3 / 63 / 0 |
| He rule, corrected | -3.2 / 7 / 39 | -2.2 / 9 / 4 | -0.2 / 3 / 5 | -9.9 / 30 / 70 | -5.0 / 21 / 77 |

![Six models against true T2*](../../simulation/figures/models_vs_t2star.png)

- **"Second moment"** fits S = √(A² + P²), where A is the decaying signal and P the plateau.
- **Caution:** the simulated noise follows almost the same formula, which favors this model. Real plateaus also contain vessels and motion. That is why Auto compares it with truncation and warns when they disagree.
- **"Expert echoes"** imitates a careful reader who stops where the plateau begins.

![Error distributions](../../simulation/figures/error_distributions.png)

## Proposed liver method

1. **Look for a plateau from the last echo backward**, so early echoes cannot enter it. Call it an "apparent plateau", not noise.
2. **No plateau:** plain nonlinear exponential, all valid echoes.
3. **Plateau:** second-moment fit with the plateau level fixed, checked against truncation at twice the plateau.
4. **Corrected truncation** stays as a manual option: absolute change, re-check of R² after each removal, never below four echoes.
5. **No grade** when fewer than four echoes exceed twice the plateau, the first echo is later than 1.5 × T2*, models disagree by over 25%, or the signal barely changes.
6. **Error range** includes the disagreement between models.

**Is four echoes the right minimum?** With three, the noise-aware error stayed under 8% in nine of ten scans; truncation reached 14%. Relaxing the rule would add about 2% more results. I suggest **keeping four**, because the simulation is kinder than real data.

## Heart
Not re-tuned, and not separately scored. The proposal is to leave heart results exactly as they are.

## Image checks to add
The user would confirm, before a grade is shown:
- Liver is clearly visible on the first two echoes, and not as dark as background.
- Liver is not much darker than nearby muscle on the first echo.
- Organ and field strength, chosen again for each new dataset.

An optional background-noise value would also help at low SNR.

## Combining ROIs and slices
Bias / 90th percentile of LIC error (%), T2* 6 ms:

| Situation | Mean R2* | Median R2* | Mean T2* | Average signal, then fit |
|---|--:|--:|--:|--:|
| Similar ROIs | −1 / 2 | −1 / 3 | −1 / 2 | −1 / 2 |
| Truly patchy iron | **−2 / 2** | −1 / 13 | −4 / 12 | −4 / 11 |
| One ROI on a vessel | −15 / 15 | **−3 / 5** | −20 / 20 | −18 / 18 |

**Proposal:** fit each ROI alone, remove invalid ROIs with a stated reason, then take the equal-weighted mean of R2*. Show the median beside it as a warning sign for a stray ROI.

## Limits no fit can fix
| Problem | Effect in simulation |
|---|---|
| 20% vessel in the ROI | R2* about 27% low |
| Field unevenness of 20 Hz across a pixel, T2* 25 ms | R2* about 25% high |
| Clipped (saturated) early echoes | Up to 61% error. **The prototype handles this worse than version 2.0.0** and needs a clipping check |
| Gain change between echoes | Same weakness; needs a check |

![Echo time heatmap](../../simulation/figures/te_heatmap.png)
![Bias against SNR](../../simulation/figures/bias_vs_snr.png)
![Bland-Altman](../../simulation/figures/bland_altman_lic.png)
![Confusion matrices](../../simulation/figures/confusion.png)

## Calibration
At R2* of 500 s⁻¹ and 3 T, three published routes give 6.7 (Hernando), 8.0 (Garbowski after Storey) and 8.7 mg/g (Henninger). That spread is larger than most fitting errors. Proposal: one named primary calibration per report, others in the technical report only. Use Hernando as primary only for fat- and noise-corrected R2* maps.

## How this was tested
- 2.8 million development scans (2,797 conditions × 1,000) and 200,000 held-out scans, simulated pixel by pixel.
- Rician and noncentral chi noise matched theory within about 0.3%.
- Four main fitting models matched SciPy on 300 curves (largest difference 4 in a million).
- Field strength changes only fat behavior and LIC conversion in this simulation.
- "Truth" is the R2* used to create the data. **Calibration error is not tested.**
- The held-out set was used once. Fixes made after this need a new one.
- No independent reviewer has checked this phase yet. That is planned before release.

## Still open
- Clinical and phantom validation.
- Error ranges remain too narrow.
- Hernando's supplement and the full He 2013 and Feng 2013 papers were not accessible.
- Several simulated conditions (complex data, ROI combination) used smaller runs of 200 to 2,000.
