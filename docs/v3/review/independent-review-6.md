# Independent review 6: final check

25 December 2026. AI reviewer that did not write the code. Chrome and synthetic data only.

**Verdict: not exactly as it stands. Yes, release as a research preview, once one condition is added (T1).** No further review round is needed if the T1 input below then shows a disabled button.

| S1 route | Result |
|---|---|
| a. Paste A over the start example, code A, open file B | **Fixed.** Code A is still in the box, but the line names it, the tick is cleared and the report is closed |
| b. Map 45, code A, then file B | **Fixed**, same |
| c. Map 45, code A, then 600 | **Fixed**, same |
| d. File A, paste B, code B, Undo | **Fixed.** Code A returns with A's data; tick cleared |
| Code changed after ticking | Tick cleared, report closed |

**T1. Major, one-line fix: an Indeterminate clinical report skips the confirmation.** The button is disabled only for "Image check needed". Unreliable data have a different status, so the report opens with an unconfirmed code.
- Input: route a, but file B is a severe scan (T2\* 1.1 ms, plateau 40, 1.5 T). The tick is **not** set, yet the clinical report opens for B's data with **study code A**. It gives no grade ("Indeterminate").
- Fix: also disable the clinical report button while the confirmation box is not ticked.

**T2. Minor:** the confirmation line does not show the examination date or sequence, so an old date can stay beside a new code. Technical reports and exports can be opened without the tick; the technical report does say "confirmed: No".

**Random sessions:** 2 sessions, 71 changes, 83 clinical reports. **0** with a code not shown in a freshly ticked line, and 0 old answers, stale reports, hidden high ROIs, wrong labels or JavaScript errors. The script answered every check before opening a report, so it could not find T1; I found that by hand.

55 of 55 project tests pass. `liver-auto.js`, `engine.js`, `exam.js` and `io.js` are unchanged. The medical limits in review 4 still apply, and clinical validation is pending.
