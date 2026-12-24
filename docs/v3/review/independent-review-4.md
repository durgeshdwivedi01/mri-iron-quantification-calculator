# Independent review 4: version 3.1 release candidate

25 December 2026. AI reviewer that did not write the code. Browser (Chrome), code and simulation only. No patient data, no web calls. No phantom, patient or human-expert check.

## Verdict

**Yes, release as a research preview, after fixing one blocker (P1).** It is a small fix in `app.js`. R1-R5 are fixed, every exported number I checked is right, and the random tests found no old answers, old reports, wrong labels or hidden high ROIs.

This is not a clinical clearance. Severe iron hidden by vessels can still read Normal, so testing with patient data needs a reference result and someone checking the first echo.

**Before going live, also confirm that the branch `v2.0.0-backup` exists.** This copy has no Git history, so I could not check it.

## Status of R1-R5, original inputs

| ID | Status | Evidence |
|---|---|---|
| R1 synthetic label | **Fixed** | A typed map value has no synthetic label. Adding a real slice to an example is refused |
| R2 vanishing high ROI | **Fixed** | All three routes (emptied cells, Heart selected, map row) now block and name the ROI |
| R3 study code carried over | **Fixed for opened files and full pastes** | Patient B's report shows "Not entered"; Undo brings A's code back. Gap: P1 |
| R4 old map rows | **Fixed** | Rows are empty after new data |
| R5 slice rename | **Fixed** | Muscle values and answers are cleared |

## New findings

| ID | Severity | What | Input | Suggested fix |
|---|---|---|---|---|
| P1 | **Major, blocker** | Pasting a column of signals over old ones keeps the previous **muscle value** and **study code**. Typing clears the muscle value; pasting does not | 1.5 T, one ROI, muscle 800, code PATIENT-A. Paste 12 new signals into the first signal cell. The image answers clear, but muscle stays 800 and the code stays PATIENT-A. Answer the questions: graded Normal, and the report says PATIENT-A | Clear muscle on any paste into the table. Clear or question the study details when most signals of an ROI change |
| P2 | Minor | The targets table does not show the cost of the finished website | Good scans rejected is given as 1.8%, "met". That is for the fit alone. The project's own test of the full website refuses 6.7% of well-sampled normal or borderline scans. The release notes say so; the Validation page does not | Add one line under the table |
| P3 | Minor | The user manual says any changed setting requires the image check again | Changing method, calibration or muscle value keeps the answers. That is reasonable, but the text is wrong | Say "data, names, organ, field or map type" |
| P4 | Minor | Fitting method and calibration carry over to the next patient | Choose log-linear and Hernando, paste a new patient: both stay. The report names them | Reset to Auto and the default calibration on new data |
| P5 | Minor | European thousands ("1.306,2") are dropped without a message | Semicolon file with values over 1,000: 8 of 12 signals become blank | Read them, or name them in the import message |
| P6 | Minor | Excel formulas never calculated are read as 0 | Workbook made by a script, not saved in Excel: all signals 0. The checks flag zeros | Treat an empty value as missing and say so |
| P7 | Minor | SD columns are imported as ROIs | Headers `TE, A mean, A SD, B mean, B SD`: 4 ROIs, with renamed letters | Skip columns whose header contains "SD" |
| P8 | Minor | An unlimited upper range is blank in the ROI sheet of the export (from reading the code). The Result sheet writes "no upper limit" | `n(Infinity)` in `rows()` | Use the same words |
| P9 | Minor | Signals with a decimal comma and three decimals ("783,541") are refused as ambiguous, and the message is misleading | Semicolon file, TE `1,2`, signals like `783,541`: "No rows with an echo time and a signal were found". Nothing wrong is read | In a semicolon file, a comma can only be a decimal sign: accept it, or explain the refusal |
| P10 | Minor | The validation report is behind the release | It says I could not verify map limits of 375 and 800. The site now uses 330 and 700. It also says the last interface fixes were not re-checked | Update both sentences |

## Verified

**Calculations.** I recomputed 6,000 random exams from the published equations in separate code: 4,000 liver and 2,000 heart; ROI signals and map values; 1.5, 2.89 and 3 T; both conversions; all calibrations; equal and area weights.
- **0 mismatches** in mean R2\*, LIC or MIC, field conversion, grade and default calibration.
- **Heart:** 20,000 more exams and 20,000 direct values equal `engine.js`. In the 6,000 set, 4 heart exams had identical numbers but no grade, because two similar ROIs were questioned as duplicates.
- `liver-auto.js` and `engine.js` hashes are unchanged.

**Import.**
- Read correctly: semicolon with decimal comma (1 decimal), tabs, tabs with decimal comma, quoted thousands with a decimal, blank cells, missing first echo, "S8 A" and "Slice 8 ROI A" headers, echo-number column, Philips-style rows, title rows, spaces, and a two-sheet Excel file with some numbers stored as text.
- 20 columns: the first 18 are read, with a message.
- "1,306" without decimals is refused, with a message.
- Echo times in seconds are read as they are; the calculation layer blocks them.
- Files without data give a clear message and keep the current table.

**Add another slice.** Equal echo times are added. Shifted, fewer or reversed echo times are refused, with a message.

**Exports.** 8 cases: liver at 3 T with and without the 1.5 T option, liver at 1.5 T, missing first echo, 4 echoes, heart, liver map, heart map.
- Opened with openpyxl, every number checked matched the calculator to 6 digits.
- CSV and Excel hold the same content.

**Reports.**
- T2\*, iron value, range and grade match the screen in all 8 cases.
- The 1.5 T equivalent appears only when ticked, and is not offered at 1.5 T.
- The downloaded page has the same text and no scripts.
- The clinical report prints on 1 page, also with many limitations. The technical report took 5 pages with four ROIs.

**Random sessions.** 8 sessions of up to 80 steps, now with example switching, file import, adding slices and planted high ROIs. 304 steps changed something and 349 clinical reports were opened.

| Problem looked for | Found |
|---|--:|
| Image answers that survived a change | 0 |
| Old report still visible | 0 |
| Removed high ROI not disclosed | 0 |
| Wrong synthetic label | 0 |
| Report grade, organ or field different from the calculator | 0 |
| JavaScript errors | 0 |

These sessions did not include pasting part of a table, which is how P1 was missed there. I found it by hand.

**Project tests.** 54 of 54 pass, and the browser test passes.

**Texts.** The research-use label, simulation-only status and pending validation are clear on the page, in reports, exports, notes and README. Limitations are stated honestly, including the 93% false-normal rate in my hardest set. Apart from P2, P3 and P10, I found no false or inconsistent claim.

## Residual risks for testing with patients

1. **Vessels over lost liver signal can still read Normal.** In my last test: 13% of graded severe scans with ordinary vessels, 93% with bright vessels.
2. **A wrong but plausible muscle value, or an honest mistake in the image check, is not detected.**
3. **Severe iron may be graded too low.**
4. **Calibration at 3 T:** published routes differ by up to about 30%.
5. **Study details stay if a new patient is typed over an old one.** Use "Open file", a full paste, or "Clear all" between patients.
6. Compare every case with FerriScan, biopsy or a corrected R2\* map, and count false normals in severe cases separately.

## Not verified

Safari and Firefox, Microsoft Excel itself, real scanner exports, SCMR 2025 heart limits, the He rule at source, the Simchick map limits (330 and 700 are taken as given), the backup branch, and the live site.
