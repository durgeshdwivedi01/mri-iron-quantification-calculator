# Final pass, v3.2 (commit 1a5eb16)

**Verdict: release after fixing 1 and 2, each a few lines with a regression test.**

N1, N2 and the six minors no longer occur as reported. Unit and browser tests pass.

## Major
**1. Undo removes a high-iron ROI without a trace.**
- Steps: liver, corrected map, 1.5 T, R2*. Enter `80`, Add ROI, enter `700`, press Undo once, answer.
- Observed: **Borderline, Acceptable**, no flag. "Remove last ROI" on the same data blocks the result.
- Signal mode does the same, and did in 3.1.1. The new map Undo button extends it to maps.
- Cause: Undo restores the older `S.seen`.
- Fix: when `S.ds` is unchanged, merge the current `S.seen` into the restored one.

**2. Common muscle and blood headings are read as liver ROIs again.**
- Steps: three ROIs with T2* about 9.2, plus a fourth column (T2* 28), 1.5 T.
- `Skeletal muscle`, `Paravertebral muscle`, `Muscle TE1`, `LV blood` and `Blood pool` are averaged in: 3.37 Mild becomes 2.79 **Borderline**. Only ROI-spread and grade cautions appear.
- The previous commit skipped the two blood headings.
- Fix: add skeletal, paravertebral, pool, LV, RV and TE plus a number to the filler words. Also flag any ROI whose heading contains a tissue word but is still used.

## Minor
**3.** With map values present and the signal table empty, switching to Heart leaves three signal columns, not one.

## Checked and sound
- Map entry, Add and Remove stay locked until a unit is chosen. An organ change clears the unit and keeps the values.
- Map Undo restores cleared values and unit.
- Import notes reach the result, short report and CSV, do not leak into map results, and clear when the data are replaced.
- Sample exports are refused.
