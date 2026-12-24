# User manual

1. **Study and scan.** Enter a patient name or study code, the date and the scanner if you wish. They stay on your device and are never part of a file name. Then choose ROI signals or map values, organ and field strength. Some Siemens "3 T" scanners run at 2.89 T.
2. **Measurements.** Paste cells from Excel, or open a `.csv` or `.xlsx` file. The first column is echo time in ms, then one column per ROI. Check that every ROI has the right slice and ROI name. *Add another slice from file* joins a second slice from the same series.
3. **Image check (required).** Look at the images, answer each question, and enter the **mean muscle signal on the first echo**: one ROI in back muscle, on the same slice, with the same image scaling. Normal and Borderline liver grades are not shown without it.
4. **Read the quality banner first.**

| Banner | Meaning |
|---|---|
| Image check needed | No grade yet. Finish step 3 |
| Acceptable | No check raised a concern |
| Caution | Usable after review. Read the notes |
| Indeterminate | No grade. The gray number must not be reported. **It never means normal** |

5. **Reports.** *Short report* holds the technique, findings, all reference ranges and the impression. *Full report* adds all data, fits, checks and comparisons. Titles and wording follow the organ and field strength you chose. Press *Save as PDF or print*, then choose *Save as PDF* as the printer. Tick the box in step 4 to add the converted 1.5 T values to the short report. Blank fillable templates are on the Help page. **Remove the patient name before sharing a report outside your hospital.**

If you change data, slice or ROI names, organ, field strength or map type, or press Undo, the image check must be answered again. **Use *Open file*, a full paste or *Clear all* between patients.** New data also reset the fitting method, calibration and muscle values, and normally the study details. The last line of the image check names the organ, field strength **and patient name or code**: read it before ticking.

## Which input?
| You have | Use | Primary calibration |
|---|---|---|
| Mean ROI signal at each echo | ROI signals | Garbowski (with Storey at 3 T) |
| A fat- and noise-corrected R2* map | Map values, "Fat- and noise-corrected" | Hernando for that field |
| Any other map or typed value | Map values, "Other" or "Not sure" | Garbowski, with a caution |

## Common messages
| Message | Usual cause | What to do |
|---|---|---|
| Few echoes above the plateau | High iron, late first echo | Rescan with first echo and spacing of 1 ms or less, or at 1.5 T |
| Fitted signal far below muscle | Liver signal lost before the first echo | Same. Iron may be very high |
| Liver many times brighter than muscle | Wrong muscle value | Same slice, first echo, same scaling |
| Part of the signal decays slowly | Vessel, fat or patchy iron | Redraw the ROI |
| ROIs share identical values | Copied column | Answer whether it is a duplicate |

## Excel workbook
The workbook still uses version 2.0.0. It has no Auto method, slices or muscle check.

## Follow-up scans
Keep scanner, field strength, protocol, fitting method and calibration the same, and quote them with the number.
