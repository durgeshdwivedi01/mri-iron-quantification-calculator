# User manual, version 3.2

**New here?** Choose *Explore sample data* and pick a simulated dataset. Then choose *Analyze MRI measurements*, which clears the sample.

1. **Study and scanner.** Choose organ, field strength and measurement type (marked *). For the liver, a fat- and noise-corrected R2* map is preferred when you have one. Some Siemens "3 T" scanners run at 2.89 T. Study details are optional. Use an anonymized study code where possible.
2. **Enter MRI measurements.** Type them, upload a `.csv` or `.xlsx` file, or paste from Excel. One row per echo: echo time in ms, then one column per ROI. Blank templates are under *How to prepare your Excel or CSV file*. Read the summary below the table: it names missing, zero, repeated or unreadable values. Nothing is corrected for you. **Then tick the confirmation of organ and field strength.** Results are calculated after that.
3. **Verify image quality.** Look at the images and answer each question. For the liver, enter the **mean paraspinal muscle signal at the first echo** for each slice: same slice, same image scaling. Normal and Borderline liver grades are not shown without it.
4. **Review results and generate report.** Read the measurement quality first.

| Measurement quality | Meaning |
|---|---|
| Quality checks needed | No grade yet. Complete step 3 |
| Acceptable | No check raised a concern. Not proof that the value is right |
| Caution | Usable after review. Read the notes |
| Indeterminate | No grade. The gray number must not be reported. **It never means normal** |

**Generate Report** makes one page. **Technical Report** adds every ROI, curve, residual, excluded echo and comparison, and your ROI screenshots. Then use *Copy Report*, *Print* or *Save as PDF*. **Remove patient details before sharing a report outside your hospital.**

Changing data, slice or ROI names, organ, field strength or map type, or pressing Undo, clears the confirmation and quality answers. **Use *Clear all* between patients.** Importing over existing data clears the study code, date and field strength.

## Which input?
| You have | Use | Primary calibration |
|---|---|---|
| Mean ROI signal at each echo | ROI signal intensities | Garbowski (with Storey at 3 T) |
| A fat- and noise-corrected R2* map | R2*/T2* map values, "Fat- and noise-corrected" | Hernando for that field |
| Any other map or typed value | R2*/T2* map values, "Other" or "Not sure" | Garbowski, with a caution |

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
