# Known limitations of version 3.2

**Status: research and educational use. The liver method is tested in simulation only. Clinical validation is pending.**

## Most important
1. **Large or bright vessels can still hide severe iron.** If liver signal has vanished before the first echo, vessels in the ROI can look like a normal liver. In the reviewer's hardest simulated set, 93% of the few results given were wrongly Normal. Look at the first echo, and keep ROIs away from vessels.
2. **Severe iron can be graded too low,** even when a grade is given (about 12% of graded severe scans in simulation).
3. **It refuses some good scans.** About 7% of well-sampled normal or borderline scans got no grade in simulation.
4. **A wrong but plausible muscle value cannot be detected.** The muscle limits (0.5, 0.7 and 4) are provisional. Coil shading, T1 weighting and muscle disease can shift them.
5. **An honest but mistaken answer** in the image check removes the main safeguard.

## Calibration
6. **Calibration error is not in the plausible range.** At 3 T, published routes can differ by about 30% in LIC.
7. **Auto is not the exact method behind the Garbowski calibration,** which used the first five echoes.
8. **Liver at 3 T from ROI signals** relies on a conversion from 14 patients (Storey). The Hernando calibration was built on fat- and noise-corrected maps.
9. **Heart iron at 3 T.** No human tissue calibration exists. MIC at 3 T is an estimate through conversion.
10. **LIC bands.** The 1.8 mg/g limit comes from one 1986 autopsy series.

## Signal
11. **Fat** cannot be corrected from ROI signals. Use a fat-corrected R2* map.
12. **Slow drift, several faults in one ROI, and uneven magnetic field** are often missed.
13. **The "plateau" is what the signal does.** It is not a measurement of noise.
14. Fibrosis, inflammation and fat can change R2* without a change in iron.

## Software
15. The Excel workbook still uses version 2.0.0.
16. Tested in Chrome. Not tested in Safari or Firefox.
17. **A repeated or wrong slice name** puts a muscle signal on the wrong slice. Check slice names after every import.
18. **Only the user can confirm a map unit.** T2* and R2* values overlap, so a wrong but confirmed unit is not always caught.
19. **ROI screenshots** are not read or checked. Remove patient names from the picture first.

## Validation still needed
- T2* phantom at each scanner and field strength.
- Normal volunteers: liver-to-muscle ratio on the local coil and protocol.
- Patients across the LIC range, against a fat-corrected R2* map, FerriScan or biopsy. Include severe iron.
- Two readers repeating ROIs and image checks.
- Count false-normal results separately for severe iron.
