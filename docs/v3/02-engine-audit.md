# Phase 1b. Audit of version 2.0.0

The live site was not changed. Line numbers refer to `assets/engine.js`.

## Confirmed faults
| # | Fault | Evidence | Effect | Severity |
|---|---|---|---|---|
| 1 | Plateau search starts at the first echo and takes the first tail that passes (l.177) | In 9 difficult liver ROIs it began at **echo 2 in 8** and echo 3 in 1. Level was 1.0–1.8 times the median of the late echoes | Decaying echoes inflate the "floor", so usable echoes are undercounted | High |
| 2 | Truncation accepts any T2* change below +2.5%, including increases (l.169) | Signed `drop < 0.025` | Can stop on a wrong-way change | High |
| 3 | No re-check after the last echo is removed (l.169) | The reported example was reproduced: 4 echoes R² **0.99579**, 3 echoes **0.99458**, reported "stable" | A worse fit replaces a better one | High |
| 4 | Truncation may go down to 3 echoes | Same example. Quality control then blocks it, so no wrong grade was shown | Discards useful data | Medium |
| 5 | A signal already gone at the first echo can look like flat, slow decay | Simulation: 0.95% of scans with LIC of 3.2 or more were shown as Normal | False reassurance | **Critical** |
| 6 | Displayed scatter range is too narrow | Contains the truth in 53% of clean reported scans, not 95% | Overconfidence (already disclosed on the site) | High |
| 7 | In Liver mode, R² under 0.90 is always "Unreliable" | Healthy, slowly decaying data can fail | Needless rejection | Medium |
| 8 | Page starts on Liver and does not force an organ choice after import | A heart scan was processed as liver today | Wrong organ, wrong unit | High |
| 9 | No slices, no duplicate check | One slice photographed twice could be entered as two | Double counting | Medium |
| 10 | Log-linear is only offered on truncated echoes | – | Missing option | Low |
| 11 | No separate clinical and technical reports; the 1.5 T equivalent is always shown | – | Confusing for clinicians | Medium |
| 12 | 2.89 T uses the 3.0 T Storey conversion | No published 2.89 T version found | Small, undisclosed approximation | Low |

## Confirmed correct
Unit conversion, Garbowski, Storey (direction and constants), Carpenter, Hernando, grade boundaries, and grading 3 T hearts on measured T2*. The least-squares fits agree with SciPy. No Philips-derived threshold is mixed into the grades.

## Regression case (16 echoes, 1.20–15.16 ms, three ROIs, 3 T)
| | Expected | Version 2.0.0 and prototype |
|---|--:|--:|
| T2*, nonlinear | 12.667 ms | 12.667 |
| R2*, nonlinear | 78.947 s⁻¹ | 78.947 |
| LIC, nonlinear | 1.375 mg/g | 1.375 |
| T2*, log-linear | 12.526 ms | 12.526 |
| R2*, log-linear | 79.831 s⁻¹ | 79.831 |
| LIC, log-linear | 1.389 mg/g | 1.389 |
| Echoes kept per ROI | 16 | 16 |
