# Version 3.2: test summary

Baseline: version 3.1.1. All data here are simulated, except the regression case, which is not published.

| Test | Result |
|---|---|
| `assets/engine.js` and `assets/liver-auto.js` | Byte-for-byte identical to 3.1.1 |
| Unit tests | 62 of 62 pass (55 earlier, 7 new) |
| Workbook against website, version 2.0.0 methods | 123 of 123 cases agree |
| 16-echo legacy liver regression case | T2* 12.667 ms, R2* 78.947 s⁻¹, LIC 1.375 mg/g. Matches. No grade is shown without the muscle signal |
| 3.2 against 3.1.1, 40,000 random simulated examinations | 34,441 not affected by a rule change: all identical |
| Same, muscle signal on some slices only (4,319) | Graded by 3.1.1: 649. By 3.2: 2, where the simulated muscle value was negative, so none counted as entered |
| Same, heart map values (1,240) | Graded by 3.1.1: 450. By 3.2: 288, because the unit must now be confirmed |
| Grades given by 3.2 that 3.1.1 withheld or graded differently | 0 of 40,000 |
| Browser test | Passes. No console errors, no outside requests |

The regression case checks arithmetic. It does not validate the Auto method.

## Covered by the browser test
Empty start; sample and real data kept apart; clearing of simulated values, answers and details, including through Undo; default ROI counts; same result when typed, pasted, or read from CSV and Excel; slices; duplicates; missing, zero, repeated and unreadable values; image checks; withheld grades; watermark; reports and exports; screenshots; reference ranges; field-strength entry; 375-pixel width; no network requests.

## Independent review
A separate AI agent that did not write the code reviewed the release candidate: [report](review/independent-review-3.2.md). It found 1 critical, 6 major and 11 minor problems. A [second round](review/independent-review-3.2-round-2.md) found 2 more major and 6 minor problems, and a [third](review/independent-review-3.2-round-3.md) 2 major and 1 minor. A [fourth](review/independent-review-3.2-round-4.md) checked the final refinements and found 1 major and 2 minor problems. That fix was checked by tests, not by a fifth round. All critical and major problems found are fixed, each with a regression test. This is not a human expert review.

## Safety rules and validation
Fitting did not change, so the simulation results in [04](04-validation-report.md) still apply to it. The safety changes only withheld grades in 40,000 fresh random examinations. They never added a grade or changed a number. A new accuracy study was therefore not run.

## Not tested
Phantoms, patients, other readers, Safari, Firefox and screen readers.
