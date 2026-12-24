# Changes after the independent review

The first frozen version (Auto 3.0) met every target, but an independent AI reviewer showed that severe iron could still be graded Normal. All of its findings were accepted. Reviewer text: `review/independent-review-1.md`.

| Finding | Change |
|---|---|
| **C1.** Severe iron with a vessel remnant read Normal | **New muscle reference.** If the fitted liver signal at TE 0 is under half the muscle signal on the first echo, the result is blocked. The muscle signal is required before a Normal or Borderline grade. Fitted T2* over 60 ms is blocked |
| **C2.** Unit error in map values read Normal | R2* below 17 or above 3000 s⁻¹ is refused. The unit must be stated. LIC is never negative |
| M1. A high ROI could be switched off | Blocks the result. Every ROI left out needs a reason |
| M2. Some failed high ROIs did not block | Any unmeasurable ROI that reads 1.3 times the rest, or has lost signal, blocks the result |
| M3. Calibration not checked against field | Mismatches are refused |
| M4. Heart duplicate still averaged | Confirmed duplicates are removed. Heart engine itself unchanged |
| M5. False normals diluted by the denominator | Both denominators reported |
| M6. No very severe iron in the stress set | New severe set, T2* from 0.12 to 2.1 ms |
| M7. "Acceptable" too weak for contaminated ROIs | Allowance for a hidden fault halved. Results also reported by fault |
| M8. "95% range" is not one | Renamed "plausible range". It does not cover vessels or calibration |
| M9. Echo-to-echo variation raised rejection | Added to the simulator. The noise limit was eased from 1.0% to 1.25% of the first signal |
| m1–m6, m8, m9 | Reworded plateau message; minimum variance in fault tests; duplicate rules; "not sure" about muscle withholds Normal; weighted scatter; echoes sorted |
| m7. Simulated reader is perfect | Stated as a best case |

**Found while fixing:** a faint plateau, too weak to model, could look like a signal step. Fault tests now allow for one. Rejection of good clean scans fell from 3.0% to 1.8%.

Because the algorithm changed, all earlier test data were retired and new sets were generated after a second freeze.

## Second review
The reviewer re-ran every finding, confirmed the freeze and all scores, and tested the interface. All 14 new findings were accepted. The fitting file did not change, so the test data stay valid. Text: `review/independent-review-2.md`.

| Finding | Change |
|---|---|
| **N1 (critical).** Undo kept the wrong organ and field with the image check ticked | Undo restores all settings and clears the answers |
| N2. Answers survived data changes | Any change of data, names, organ, field or map settings clears them |
| N3. Larger vessels fooled the muscle check | Normal and Borderline need a ratio of at least 0.7; the limit is stated beside results |
| N4. Muscle value too low | A ratio above 4 blocks the result |
| N5. Iron map typed as R2* | New unit question, and a caution under 60 s⁻¹ |
| N6. Removing a high ROI hid it | Removed ROIs stay on record; a high one blocks |
| N7. Clinical report dropped limitations | All are listed, image findings first |
| N8. Old report could reappear | Reports are cleared when anything changes |
| N9–N14 | Low grade withheld if the range reaches 7 mg/g; synthetic label; extra digits at grade limits; muscle only from slices in use; page tables updated; all tests run automatically |

## Third review
The reviewer confirmed the Undo fix and found no stale answers or reports in 159 random data changes. Text: `review/independent-review-3.md`. Its new points were fixed, and confirmed in round four.

| Finding | Change |
|---|---|
| R1. Synthetic label on real data, or missing | Source tracked for map and signals; real slices cannot be added to an example |
| R2. A high ROI could still vanish | Every measured liver ROI is recorded; emptying or deleting it under any setting is reported, and a high one blocks |
| R3. Study code of the previous patient stayed | Cleared with new data, and restored by Undo |
| R4, R5. Old map rows; swapped slice names | Map rows cleared with new data; muscle values cleared when a slice is renamed |
| N3 remainder: bright vessels | Image questions now ask about liver tissue **between the vessels**. Numbers cannot solve this |
| N4 remainder: a wrong but plausible muscle value | Cannot be detected. Stated as a limit |

## Fourth review (release candidate)
Verdict: release as a research preview after fixing P1. Text: `review/independent-review-4.md`.

| Finding | Change |
|---|---|
| **P1 (blocker).** Pasting over old signals kept the muscle value and study code | Muscle values are cleared on any paste. Study details are cleared when more than half of the numbers change |
| P2, P3, P10. Texts | Corrected |
| P4. Method and calibration carried over | Reset with new data |
| P5, P6, P7, P9. Import of European numbers, uncalculated Excel formulas and SD columns | Read, skipped or explained in the import message |
| P8. Unlimited range blank in one export sheet | Written as "no upper limit" |

## Fifth review (last check)
The reviewer confirmed all fixes above and found one more blocker. Text: `review/independent-review-5.md`.

| Finding | Change |
|---|---|
| **S1 (blocker).** In four unusual sequences, one patient's study code could appear on another's report | Fixed as the reviewer suggested: the confirmation names the study code and is cleared whenever data or the code change. Undo restores the matching details. All four sequences are automated tests |
| S2. Details sometimes cleared for the same patient | Kept: it is the safe direction |

## Sixth review (confirmation)
Verdict: release as a research preview once T1 is fixed; no further round needed. Text: `review/independent-review-6.md`.

| Finding | Change |
|---|---|
| **T1.** An indeterminate clinical report could open without the confirmation | The clinical report needs the confirmation in every case. The reviewer's input is an automated test |
| T2. Examination date not shown in the confirmation | Date added; exports state whether the study was confirmed |
