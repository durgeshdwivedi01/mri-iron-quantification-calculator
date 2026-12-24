# Phase 1a. Literature review

24 December 2026. "Full" = read in full or as an open-access full text. "Abstract" = abstract or publisher record only.

## Equations checked
| Item | Published form | In code | Source read |
|---|---|---|---|
| R2* | 1000 / T2* (ms) | Same | Definition |
| Garbowski LIC, 1.5 T, liver, biopsy | 31.94 × T2*^−1.014 (95% CI of constant 27.8–36.7) | Same | Full (PDF) |
| Storey, 3 T and 1.5 T | Liver R2*(3) = 2.00·R2*(1.5) − 11. Heart = 1.88·R2*(1.5) − 15 | Same, inverted correctly | Full |
| Carpenter MIC, 1.5 T, 12 explanted hearts | 45.0 × T2*^−1.22 | Same | Full |
| Hernando, liver, confounder-corrected R2* | 1.5 T: −0.16 + 0.02603·R2*. 2.89 T: −0.03 + 0.01400·R2*. 3.0 T: −0.03 + 0.01349·R2* | Same | Abstract |
| ESGAR/SAR grades, LIC | <1.8, 1.8–3.2, 3.2–7, 7–15, >15 mg/g | Same | Full |
| SCMR 2025 heart, T2* | 1.5 T: 20 and 10 ms. 3 T: 12 and 5.5 ms | Same | Table (earlier search) |

Henninger 2020 adds a 3 T conversion: LIC (µmol/g) = 0.314·R2* − 0.96. At R2* = 500 s⁻¹ the three published 3 T routes give:

| Route | LIC (mg/g) |
|---|--:|
| Hernando 3.0 T, direct | 6.7 |
| Garbowski after Storey | 8.0 |
| Henninger 3 T (÷18) | 8.7 |

**So calibration choice alone moves LIC by up to about 30%.** One calibration must be named in every report and kept at follow-up.

## Which organ was each method made for?
| Method | Developed in | Status in liver |
|---|---|---|
| Truncation with R² > 0.995 and a 2.5% step (He 2008, 2013) | **Heart, 1.5 T, 8 echoes** | Not validated. Used by analogy |
| Truncation in Garbowski and Storey | Liver | Yes, but by reader judgment or about twice noise, not the He rule |
| Constant offset | Liver (Ghugre 2006) | Used, but overestimates R2* at low SNR |
| First- and second-moment noise correction (Raya 2010; Feng 2013) | General; applied to iron-loaded liver | Validated against simulation and phantoms, not biopsy |
| ADAPTS: offset, then drop echoes beyond 4.5 × T2*, noise model if few remain (2016) | Both | Phantom and patient comparison |
| Complex fat- and noise-corrected fit | Liver | Preferred by ESGAR/SAR |

**The signed 2.5% rule is in the source.** The He abstract says to stop when T2* "is shortened by less than 2.5%". Read literally, a T2* that gets longer also passes. The paper does not discuss this.

## What the sources agree on
- Magnitude noise makes iron look lower, more so at high iron. Options: complex fit, baseline model, or truncation (ESGAR/SAR).
- First echo under 1 ms and spacing under 1 ms for high iron; 6–12 echoes (ESGAR/SAR). Henninger: 1 ms or less at 1.5 T, halved at 3 T, 12 or more echoes.
- **Check that liver signal is present on the first two echoes** before trusting R2* (Henninger).
- Report LIC, not R2* alone, and cite the method and calibration (ESGAR/SAR, Henninger).

## Where sources differ
- **Best magnitude model.** Henninger calls truncation "very accurate" and offset "very robust". An ultrashort-TE study (PMC6768432) found the offset model overestimated by up to about 10% at SNR 25, and noise subtraction best.
- **ROIs.** Henninger: two or three ROIs of 2–3 cm². ESGAR/SAR: more and larger, for example one per segment. No single number is required.
- **Grades.** Henninger uses six bands with a 2 mg/g cut-off; ESGAR/SAR uses five with 1.8. The calculator uses ESGAR/SAR.

## Not verified
Hernando's supplement (Table S2), the full text of He 2013, and the full text of Feng 2013 were not accessible.

## References
1. Storey P et al. JMRI 2007;25:540–547. doi:10.1002/jmri.20816
2. Carpenter JP et al. Circulation 2011;123:1519–1528. doi:10.1161/CIRCULATIONAHA.110.007641
3. Garbowski MW et al. JCMR 2014;16:40. doi:10.1186/1532-429X-16-40
4. He T et al. JMRI 2013;37:479–483. doi:10.1002/jmri.23780. Abstract: JCMR 2008;10(Suppl 1):A107
5. Henninger B et al. Eur Radiol 2020;30:383–393. doi:10.1007/s00330-019-06380-9
6. Hernando D et al. Radiology 2023;306(2):e213256. doi:10.1148/radiol.213256
7. Reeder SB et al. Radiology 2023;307(1):e221856. doi:10.1148/radiol.221856
8. Complex R2* fitting with fat correction: PMC3893831
9. ADAPTS T2* algorithm with uncertainty: PMC4791092
10. Fitting models for R2*-based liver iron: PMC6768432
11. Averaging decay curves, low SNR liver R2*: Sci Rep 2017, s41598-017-05683-5 (cites Ghugre 2006, Raya 2010, Feng 2013)
12. Hamilton G et al. Liver fat spectrum. NMR Biomed 2011. PMC3860876
13. Kawel-Boehm N et al. SCMR reference values 2025. doi:10.1016/j.jocmr.2025.101853
14. Simchick G et al. Multivendor R2* mapping. JMRI 2025. doi:10.1002/jmri.29401. Upper limits of agreement, s⁻¹: 1.5 T GE 500, Philips 375, Siemens 330; 3 T GE 700, Philips 800 (abstract read)
15. Raya JG et al. Fitting method at low SNR. Magn Reson Med 2010;63:181–193. doi:10.1002/mrm.22178 (abstract read)
