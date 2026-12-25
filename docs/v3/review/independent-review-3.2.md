# Independent review, version 3.2 (commit 81c1b33)

Every finding was run in Chrome (Playwright) or Node. "Old" = also present in 3.1.1.

## Critical

**C1. An overloaded heart is reported Normal if the default map unit is left unchanged (code unchanged from 3.1.1).**
Heart, 1.5 T, map values; leave "Values are" on R2* (default); type T2* `17`; answer Yes to all; Generate Report.
- Observed: T2* 58.8 ms, **Normal**, no warning. `8` and `12` also give Normal, with only "T2* = 125 ms is outside the usual tissue range". At 3 T, `5`, `8` and `11` give Normal.
- Expected: ask for the unit, no default. The liver map has a unit question; the heart has none.
- index.html `#dkind`; exam.js `CHECKS.heart`.

## Major

**M1. Heart map: an unreadable or zero ROI value is silently ignored (code unchanged from 3.1.1).**
Heart map, T2*, ROI A `30`, ROI B `5.o` (or `0`, or `1,005`).
- Observed: Normal, no flag. The report says "two septal regions".
- Expected: blocked or disclosed. The liver map does disclose it.
- exam.js `meanMap`.

**M2. A high-iron ROI removed before field strength is chosen leaves no trace (old).**
Paste ROI A (T2* 20) and ROI B (T2* 1.2 with a floor); remove the last ROI; choose 1.5 T; answer.
- Observed: Normal. With field chosen first: blocked, `high-roi-removed`.
- `record()` needs a result, and there is none without a field. Importing over existing data clears the field, so this order is common.
- app.js `record`/`keep`.

**M3. The new muscle rule can be more permissive, contrary to the documentation.**
Slice 1: two ROIs, T2* about 4, S0 about 300. Slice 2: one ROI, left out with a reason. Muscle 900 on slice 2 only, 1.5 T.
- 3.1.1: refused (`below-muscle`). 3.2: **Moderate, reportable** (`muscle-missing` caution only).
- Cause: `zones` counts only included ROIs, so "some slices missing" becomes "all missing".
- Test document says the change can "never add" a grade. A random run of 6,000 examinations found no case, so it is rare.
- Fix: withhold when any slice has a muscle value and an included slice has none. exam.js `zones`/`part`.

**M4. A column headed "Muscle" is imported as a liver ROI.**
Three ROIs with T2* about 9.2 plus a `Muscle` column (T2* 28), 1.5 T.
- Observed: LIC 3.37 Mild becomes 2.79 **Borderline**; report says "four hepatic parenchymal regions". Only ROI-spread cautions appear.
- The page now asks users to measure muscle, so this file is likely.
- io.js `parseRows`/`roiName`.

**M5. Back navigation can leave the controls and the state disagreeing.**
Tested without Chrome's back/forward cache, using about:blank then Back.
- From sample mode: "Explore sample data" is highlighted and 3 T shown, but the real-data table is active and no dataset list appears.
- From real mode: field and "PT-A" are restored, but the confirmation says "field strength still to be chosen, with no patient or study code entered" and its box is disabled. Typing 8 echoes does not clear it. Heart also gives "Cannot calculate".
- No wrong report obtained. Reload is clean.
- Fix: re-initialize on `pageshow`, or `autocomplete="off"`.

**M6. A simulated export can be re-imported as real data.**
Sample "Liver, 3 T: normal"; Export Excel; switch to real; upload it; choose 3 T; answer.
- Observed: Normal report with no simulated label or watermark. The file says SIMULATED DATA on its first sheet, but the importer reads sheet 3, which has no marker.
- Fix: mark every sheet and refuse or label on import. app.js `rows()`, io.js `readXlsx`.

## Minor

1. **Import during a mode switch.** With file reading delayed 0.7 s by my test, real data loaded into sample mode. Recheck `S.demo` after the `await` in `load()`.
2. **Real data set aside.** No message says Undo restores them. After 61 sample selections Undo is disabled and they are lost. Scanner, institution and radiologist are not restored; details typed without data are lost.
3. **Large paste into the grid.** 50 rows become 40, and 22 columns become 18, without a message.
4. **Unread rows.** For two stacked blocks the import says 12 rows "were NOT read", but no result flag or report mentions it.
5. **Rounding.** Heart T2* 9.97 shows "10.0 ms, Severe"; 20.04 shows "20.0 ms, Normal". LIC 1.796 is "1.80" in the technical table with grade Normal. R2 0.9999 in the report text is 1.0000 in the ROI table and 1 in CSV.
6. **Muscle typed as "1,200"** is treated as missing, with no error.
7. **Images with no study code** stay attached when signals are pasted over in place. Confirmation is reset and names the image.
8. **Saved web page from file://** loses all styling, including the watermark. Text labels remain. Correct over http.
9. **Short PDF templates** have no 2.89 T option.
10. **Leaving out an echo** by clicking the chart is explained only in a hover tooltip and has no keyboard route.
11. Five info buttons share the name "What is this?".

## Specification
No section is absent. Partial: section 6/7 (muscle rule, M3); section 2 (separation, M5, M6); section 5 (silent loss, Minor 3).

## Checked and sound
- 59 of 59 unit tests, browser test, workbook parity 123 of 123; engine.js and liver-auto.js unchanged.
- Empty start; sample values, answers and details cleared; Undo does not return simulated data to real mode.
- Sample reports: label and watermark, including all 7 technical PDF pages.
- Short report: one page on A4 and Letter for all 18 samples and an 18-ROI case.
- Study code on import and Undo; late images dropped after import and Undo.
- Empty columns, chart mapping, duplicates dialog, templates, semicolon and decimal-comma files.
- Grade limits agree in engine, scale, tables, reports and PDF templates. 2.89 T wording correct.
- 375 px: no overflow. Info buttons work with Enter, Space and Escape.

## Not checked
Safari, Firefox, screen readers, the live site, literature values against the papers.

## Verdict
**Release after fixing C1 and M1 to M6**, with a regression test for each. The minor items can follow.
