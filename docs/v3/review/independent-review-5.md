# Independent review 5: last check before deployment

25 December 2026. AI reviewer that did not write the code. Chrome, code and synthetic data only. No patient data, no web calls.

## Verdict

**No, not yet: one blocker (S1).** One patient's study code can still appear on another patient's report, by four routes. The iron values are right and the image check is asked again each time, but the report carries the wrong identity. The fix is small. Everything else passed. If S1 is fixed as suggested and its four inputs pass, I see no other reason to wait.

`liver-auto.js` and `engine.js` are unchanged.

## Status

| ID | Status | Evidence, original inputs |
|---|---|---|
| P1 paste over signals | **Fixed** | Muscle and code are both empty after the paste |
| P2, P3, P10 texts | **Fixed** | Page, manual and validation report corrected. One manual sentence is not yet true because of S1 |
| P4 method and calibration carried over | **Fixed** | Back to Auto and Garbowski |
| P5 "1.306,2" | **Fixed** | 12 of 12 signals read |
| P6 uncalculated formulas | **Fixed** | Refused with a clear message; the table is kept |
| P7 SD columns | **Fixed** | Skipped, with a message |
| P8 "no upper limit" in ROI sheet | **Fixed** | By reading the code; not reproduced in a file |
| P9 "783,541" in semicolon files | **Fixed** | 12 of 12 signals read |

## New finding

**S1. Major, blocker: study code A on patient B.**

| Route | Input | Result |
|---|---|---|
| a. Start page | Open the page, paste patient A's signals over the example, enter code A, then open file B | B's data with code **A** |
| b. Map, then file | Map value 45, code A, switch to ROI signals, open file B | B's data with code **A** |
| c. Map value replaced | Map value 45, code A, type 600 for patient B | Clinical report for 600 with code **A** |
| d. Undo | File A, code A; paste B's signals over; code B; Undo | A's data with code **B** |

**Why:**
- a and b: `loaded()` keeps the details while the source text still says "synthetic".
- c: `other()` does nothing with fewer than 3 numbers.
- d: Undo restores details only for a different file, and it also clears the comparison.

**Suggested fix:** show the study code in the confirmation line: "I confirm this is the **liver**, scanned at **1.5 T**, study code **A**". That tick is already cleared by every data change and by Undo, so all four routes are covered, and entering the code first still works. Clear the tick when the code changes. Also restore the details on every Undo.

**S2. Minor: details cleared for the same patient.** Removing 2 of 3 ROIs, or switching from signals to map and back, clears them. This is the safe direction. With the fix above, automatic clearing could be relaxed.

## What worked in the study-detail logic

- Code typed before opening the first file is kept, and cleared at the next file.
- Code typed before typing data by hand is kept.
- Typing over 12 signals one by one clears it at the 7th.
- One corrected number, or removing 1 of 3 ROIs, keeps it.
- File A, file B, Undo brings back A's code. Choosing an example clears it.

## Other checks repeated

- **Random sessions:** 4 sessions with partial pastes and codes added, 127 changes, 148 reports. **0** old answers, stale reports, hidden high ROIs, wrong labels, report mismatches, kept muscle values or JavaScript errors. The sessions did not check whose code was shown; I tested that by hand.
- **Import:** 20 text files and 2 Excel files behaved as expected.
- **Add another slice:** equal echo times are added; different, fewer or reversed ones are refused.
- **Export:** 8 cases, 0 number differences. CSV and Excel agree. Reports and saved pages match the screen.
- **Project tests:** 55 of 55 pass, and the browser test passes.

## Remaining risks

As in review 4: vessels over lost liver signal can still read Normal, a plausible wrong muscle value is not detected, and severe iron may be graded too low. Clinical validation is pending. I did not check the backup branch or the live site myself.
