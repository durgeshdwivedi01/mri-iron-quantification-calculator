# Re-review, v3.2 (commit b2373f2)

**Verdict: release after fixing N1 and N2; both look small.** C1 and M1–M6 no longer occur as first reported, but M2 and M4 have gaps. Unit and browser tests pass.

## Major
**N1. A high-iron map ROI deleted before the unit is chosen leaves no trace.** The C1 fix opened this, because the unit now starts blank.
- Steps: liver map, 1.5 T, corrected map, unit blank. Enter `80`, add ROI, enter `700`, remove last ROI, choose R2*, answer.
- Observed: **Borderline, Acceptable**, no flag. With the unit chosen first, it is blocked (`high-roi-removed`).
- Fix: record removed values without a unit, or lock map entry until one is chosen.

**N2. The tissue filter can drop a real liver ROI and lower the grade.** New in this commit.
- Steps: import ROIs with T2* 20, 21 and 3 ms at 1.5 T, the third headed `Lateral (no vessel)`.
- Observed: **Normal**, LIC 1.49. Headed `ROI C`, the same data give Mild, 4.47.
- Only the import message and table summary name the column. No result flag or short report does.
- Fix: skip only headers that are just a tissue name (plus slice or "ROI"), and flag skipped columns in the result.

## Minor
1. **M4 is incomplete.** `Muscles`, `Psoas` and `Erector spinae` are still averaged in: 3.37 Mild becomes 2.79 Borderline.
2. **The unit survives an organ switch.** Liver map on R2*, then Heart: still R2*. T2* `17` gives Normal with a unit caution if the user confirms the unit.
3. **False refusal.** A notes sheet saying "Protocol optimised with simulated data" gets the whole workbook refused as a sample export.
4. **No Undo in map mode.** After Clear all, the button and the message about it are both hidden.
5. **Import notes** stay after another column is pasted over the data. An overflowing paste replaces an earlier "NOT read" note. Notes are missing from the short report and CSV.
6. **CSV** still gives R² of fit as 1 where the screen shows 0.9999.

## Claims to correct
- Release notes: a muscle column "is no longer read" (Minor 1), and the heart unit "has no default" (Minor 2).
- Test summary: critical and major findings "are fixed" is not yet true (N1, Minor 1).
- I did not rerun the 40,000-examination comparison.

## Checked and sound
- Heart map: a blank unit gives no result. Unreadable values and T2* above 100 ms block. The unit question is on screen and in the technical report.
- The unit is blank after Clear and sample mode, and Undo restores it.
- The M3 case is withheld. Sample Excel and CSV exports are refused.
- Back starts clean (tested without Chrome's back/forward cache).
- Values near limits agree with the grade on screen and in reports.
- The X key and the muscle number error work.
- Late imports stay out of sample mode, and real data survive 61 sample selections.
