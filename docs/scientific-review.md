# Scientific review

Scope: liver and heart iron from multi-echo gradient-echo MRI at 1.5 T and 3 T, using ROI signal values. Sources were read in full where available, otherwise from the publisher's abstract or PubMed Central.

## Decisions

| Question | Decision | Reason |
|---|---|---|
| Default liver calibration | Garbowski 2014 | Biopsy-based; magnitude images and truncated fitting, like this tool |
| Default route at 3 T | Storey 2007 conversion, then Garbowski | Storey also used truncated magnitude fitting. Small sample, so Hernando is always shown beside it |
| Heart iron | Carpenter 2011 | The only human tissue calibration |
| Heart grade at 3 T | SCMR 2025 bands on measured 3 T T2* | Avoids an unnecessary conversion |
| Liver grade | ESGAR/SAR 2023 LIC bands | Current consensus. It gives no T2* or R2* cutoffs |
| Default fit, heart and legacy liver | Truncated exponential | Matches the calibration studies |
| Default liver fit since 3.1 | Auto 3.1, experimental | See `v3/01-literature-review.md` to `v3/05-changes-after-review.md` |
| Model choice by highest R² | Rejected | Extra parameters raise R² even when wrong |

## Calibrations and conversions

| Source | Equation | Field | Region | Acquisition | Fit | Population | Range | Limits |
|---|---|---|---|---|---|---|---|---|
| Garbowski 2014 | LIC = 31.94 × T2*^−1.014 | 1.5 T | Liver, 3 ROIs | Multi-echo GRE, one breath-hold, TE 0.93–16.0 ms | Truncated exponential | 50 biopsies, 25 transfused patients | Biopsy LIC 1.7–42.3 mg/g | One center. Normal LIC (under 1.7) is extrapolated. 95% CI of constant 27.8–36.7, exponent 0.91–1.118 |
| Hernando 2023 | LIC = −0.16 + 0.02603 R2* (1.5 T); −0.03 + 0.01400 R2* (2.89 T); −0.03 + 0.01349 R2* (3.0 T) | As stated | Liver | Multi-echo GRE R2* maps | Fat- and noise-corrected complex fit | 207 people, 4 centers, 3 vendors | Not confirmed from the abstract | Reference was an R2 MRI method, not biopsy |
| Carpenter 2011 | MIC = 45.0 × T2*^−1.22 | 1.5 T | Whole heart, 18 ROIs per slice | Multi-echo GRE, explanted hearts, 37 °C | Exponential | 12 hearts | Mean heart T2* 2.0–12.3 ms | Fixed tissue. Mostly severe iron, so values above about 12 ms are extrapolated |
| Storey 2007 | Liver R2*(3) = 2.00 R2*(1.5) − 11; heart R2*(3) = 1.88 R2*(1.5) − 15 | Both | Liver, septum | Multi-echo GRE | Truncated exponential, cut at about twice noise | 20 controls, 14 patients; outliers excluded | Liver to 1400 s⁻¹, heart to 346 s⁻¹ at 1.5 T | Preliminary, small |
| Alam 2016 | Liver R2*(3) = 2.051 R2*(1.5) − 25.426; heart (white blood) R2*(3) = 1.942 R2*(1.5) − 13.33 | Both | Liver, septum | Multi-echo GRE | Truncated exponential | 104 patients, 20 volunteers | | Weaker at short T2*. The black-blood heart equation (1.944, −18.12) is not used here |

## Fitting methods

| Method | Compatible with | Verdict |
|---|---|---|
| Exponential, all echoes | Low iron | Underestimates iron once echoes reach the floor |
| Log-linear | None of the calibrations used here | Over-weights weak late echoes. Kept for comparison |
| Truncated exponential | Garbowski, Storey, Alam | Default |
| Offset | None used here | Sensitivity check. Overestimated R2* by 10–40% in simulation at T2* 1–2 ms |
| Noise-corrected (second moment) | None used here | Sensitivity check. Exact only for single-channel Rician noise |
| Fat-corrected complex | Hernando | Not possible from magnitude ROI values |

**Truncation rule.** Published (He 2008, 2013): accept all echoes if R² exceeds 0.995. Otherwise drop the last echo until it does, then keep dropping until T2* shortens by less than 2.5%. Accept a cardiac T2* above 20 ms regardless. **Added here:** if there is no plateau and RMSE is under 3% of S₀, keep all echoes. Without this, the rule cut noisy normal livers down to three echoes.

**Noise floor.** A tail of at least four echoes, below 60% of the first signal, that decays less than one third as fast as the signal before it. This is a provisional detector.

## Conflicting evidence

- **T2* bands for the liver.** Published T2* cutoffs differ between papers because they rest on different calibrations. This tool grades on LIC instead.
- **Heart at 3 T.** SCMR 2025 gives 12 and 5.5 ms. Storey conversion of 20 and 10 ms gives 12.7 and 5.8 ms. SCMR values are used.
- **Three or four heart grades.** SCMR has three. Some papers split 10–20 ms into mild and moderate. The split is not applied.
- **Storey or Alam.** Alam is larger. Storey is the default because its iron range is reported and its fitting matches. The choice changes LIC by a few percent at most above mild overload.

## Existing online calculator

https://www.isodense.com/ic/ documents the Garbowski, Carpenter and Storey equations and the He truncation rule. It accepts no result if the rule is not met, but its page does not describe specific error messages. It says the truncation rule was developed for the heart and applied to the liver for lack of liver data. As read for this review, its page writes the 3 T correction with minus signs, (R2* − 11) / 2, while the published relation requires plus signs to go from 3 T to 1.5 T. This may be only a labeling slip on the page; its results were not tested here. No code was copied.

## References

1. Garbowski MW, Carpenter JP, Smith G, et al. Biopsy-based calibration of T2* magnetic resonance for estimation of liver iron concentration and comparison with R2 Ferriscan. *J Cardiovasc Magn Reson 2014;16:40*. https://doi.org/10.1186/1532-429X-16-40
2. Carpenter JP, He T, Kirk P, et al. On T2* magnetic resonance and cardiac iron. *Circulation 2011;123:1519–1528*. https://doi.org/10.1161/CIRCULATIONAHA.110.007641
3. Storey P, Thompson AA, Carqueville CL, Wood JC, de Freitas RA, Rigsby CK. R2* imaging of transfusional iron burden at 3T and comparison with 1.5T. *J Magn Reson Imaging 2007;25:540–547*. https://doi.org/10.1002/jmri.20816
4. Alam MH, Auger D, McGill LA, et al. Comparison of 3 T and 1.5 T for T2* magnetic resonance of tissue iron. *J Cardiovasc Magn Reson 2016;18:40*. https://doi.org/10.1186/s12968-016-0259-9
5. Hernando D, Zhao R, Yuan Q, et al. Multicenter reproducibility of liver iron quantification with 1.5-T and 3.0-T MRI. *Radiology 2023;306(2):e213256*. https://doi.org/10.1148/radiol.213256
6. Reeder SB, Yokoo T, França M, et al. Quantification of liver iron overload with MRI: review and guidelines from the ESGAR and SAR. *Radiology 2023;307(1):e221856*. https://doi.org/10.1148/radiol.221856
7. Kawel-Boehm N, et al. Society for Cardiovascular Magnetic Resonance reference values (“normal values”) in cardiovascular magnetic resonance: 2025 update. Table 100. *J Cardiovasc Magn Reson 2025;27(1):101853*. https://doi.org/10.1016/j.jocmr.2025.101853
8. Guo H, Au WY, Cheung JS, et al. Myocardial T2 quantitation in patients with iron overload at 3 Tesla. *J Magn Reson Imaging 2009;30:394–400*. https://doi.org/10.1002/jmri.21851
9. He T, Smith GC, Mohiaddin RH, et al. An non subjective method for myocardial T2* curve fitting in thalassemia (meeting abstract 304; title as published). *J Cardiovasc Magn Reson 2008;10(Suppl 1):A107*. https://doi.org/10.1186/1532-429X-10-S1-A107
10. He T, Zhang J, Carpenter JP, et al. Automated truncation method for myocardial T2* measurement in thalassemia. *J Magn Reson Imaging 2013*. https://doi.org/10.1002/jmri.23780
11. Taher AT, Saliba AN. Iron overload in thalassemia: different organs at different rates. *Hematology Am Soc Hematol Educ Program 2017;2017:265–271*.
12. Khadivi Heris H, Nejati B, Rezazadeh K, et al. Evaluation of iron overload by cardiac and liver T2* in β-thalassemia: correlation with serum ferritin, heart function and liver enzymes. *J Cardiovasc Thorac Res 2021;13(1):54–60*. https://doi.org/10.34172/jcvtr.2021.18
13. Seema R, Kawaljeet Singh C, Anjali V, et al. Role of magnetic resonance imaging (MRI) in liver iron quantification in thalassemic (thalassemia major) patients. *Egypt Liver J 2024;14:26*. https://doi.org/10.1186/s43066-024-00330-x
