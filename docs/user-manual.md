# User manual

1. **Choose organ and field strength.** Some Siemens "3 T" scanners run at 2.89 T; choose that if so.
2. **Enter data.** Copy cells from Excel and paste into the first echo-time cell, or open a `.csv` or `.xlsx` file. The first column is echo time in ms, and each further column is one ROI.
3. **Look at the curve.** Filled points were used. Open points were not. Click a point to exclude or restore it. *Undo* reverses any change.
4. **Read the quality banner first.**

| Banner | Meaning |
|---|---|
| Acceptable | No check raised a concern |
| Caution | Usable after review. Read the notes |
| Quality not assessed | You typed in a T2* or R2* value, so nothing could be checked |
| Unreliable | No grade. The gray number is exploratory and must not be reported |

5. **Check the comparisons.** *Compare fitting models* and *both published liver calibrations* show how firm the number is.
6. **Save.** Download a report, print, or export to Excel or CSV.

## Common red flags

| Message | Usual cause | What to do |
|---|---|---|
| Signal reaches an apparent floor early | High iron with a late first echo | Rescan with first echo and spacing under 1 ms, or at 1.5 T |
| Only 3 echoes support the fit | Same | Same |
| Duplicate echo times | Two series pasted together | Export again |
| Echo times look like seconds | Units | Convert to ms |
| ROIs disagree | Vessel, edge or motion in one ROI | Redraw; if real, report the range |

## Excel workbook

Edit yellow cells only. Clear a signal to exclude that echo. Set an ROI to *No* to leave it out. The workbook says "Passed basic checks" instead of "Acceptable", because the model comparison and fat check are on the website only. Confirm important results there.

## Follow-up scans

Keep scanner, field strength, protocol, fitting method and calibration the same, and quote all of them with the number.
