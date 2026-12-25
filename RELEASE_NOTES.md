# FerroQuant Bharat, version 3.2 — User Experience and Reporting Update

Research and educational use. Developed by Durgesh K. Dwivedi.

> **The liver method is experimental and has been tested in simulation only. Clinical validation is pending.** Not a medical device. Not for diagnosis or treatment decisions.

## Changed
- **New name:** FerroQuant Bharat. The web address and repository are unchanged.
- **Organ and field strength are required.** Neither is preselected. The user must confirm both before anything is calculated.
- **Shorter quality questions,** specific to the liver or the heart. The muscle signal has its own explanation and never appears for the heart.
- **Fitting method set from the organ and measurement type:** truncated monoexponential for the heart, Auto 3.1 (experimental) for liver ROI signals, no fitting for map values.
- **Research notice on every printed page** of every report.
- **Opens empty.** Sample data are in a separate "Explore sample data" mode, labeled "Simulated data — educational purposes only", with a watermark on every report. Leaving it clears all simulated values, answers and details.
- **Four steps** with completion status: study and scanner, measurements, image quality, results and report.
- **18 simulated liver and heart datasets** at 1.5 T and 3 T: normal to severe, faulty curves and entry errors.
- **Data entry:** type, upload or paste. Blank Excel and CSV templates. One heart ROI or three liver ROIs by default. A summary names missing, zero, repeated or unreadable values. Nothing is changed or filled in.
- **Organ and field strength** chosen first are kept for the first import. Importing over existing data asks for the field strength again.
- **Short guidance** on ROI placement, fitting methods, scanner software and 1.5 T conversion.
- **Generate Report** (one page) and **Technical Report**, with Copy, Print and Save as PDF. Optional ROI screenshots, processed on the device.
- **Reference ranges** beside the result, marked published or derived. One definition of every limit is now used everywhere.

## Safety fixes
Most of these problems were also in 3.1.1.
- **Map values: the unit has no default, is asked again when the organ changes, and must be confirmed for the heart.** In 3.1.1 the unit started as R2*. A T2* of 17 ms typed without changing it was reported as Normal instead of iron overload. **Check any heart result made from typed map values in 3.1.1 or earlier.**
- **Heart map values that cannot be read** now block the result. They were ignored.
- **An ROI deleted before the field strength was chosen, or removed with Undo,** is now remembered, so a high-iron ROI does not vanish unnoticed.
- **A column headed only with another tissue's name** (muscle, psoas, spleen, background and similar) is no longer read as a liver ROI. The result says so. Other names, such as an abbreviation, are still read as ROIs: check the table.
- **Muscle signal is never borrowed from another slice.** If any slice has one, every analyzed slice needs its own.
- **Simulated exports** cannot be loaded as measurements.
- **Study code, date and screenshots** are cleared when map values are replaced or the measurement type changes, so they cannot follow another patient's numbers.
- Values near a limit show enough decimals to agree with the grade.

## Unchanged
- `assets/engine.js` (heart, calibrations, legacy fits) and `assets/liver-auto.js` (liver Auto 3.1) are byte-for-byte the same.
- In 40,000 random simulated examinations, all 34,441 not affected by a rule change gave results identical to 3.1.1.
- The Excel workbook, still version 2.0.0.

## Roll back
Version 3.1.1 is at commit `9b87baa`. Version 2.0.0 is on branch `v2.0.0-backup`.

See [test summary](docs/v3/06-release-3.2-tests.md) and [known limitations](docs/limitations.md).

---

# Version 3.1 — Research and Educational Use

Released 25 December 2026. Developed by Durgesh K. Dwivedi.

> **The new liver method is experimental and has been tested in simulation only. Clinical validation is pending.** Not a medical device. Not for diagnosis or treatment decisions.

## Update 3.1.1 (25 December 2026)
- **Short and full reports** replace the clinical and technical reports. They use a standard radiology layout, list every reference range, and switch between liver and heart wording automatically.
- Optional scanner, institution and radiologist fields. Patient details stay in the browser and are kept out of file names.
- Blank fillable PDF templates in `templates/`.
- **No calculation changed.** `assets/engine.js` and `assets/liver-auto.js` are identical to 3.1.0.

## New in 3.1.0
- **Auto 3.1 liver fitting,** recommended but experimental. It finds a late plateau from the last echo backward, models it when the data support it, tests for common faults, and refuses a grade when the data are inadequate.
- **Slices and ROIs.** Up to 18 ROIs, each with a slice and ROI name. Duplicates must be confirmed. ROIs that were left out, unmeasurable or removed are disclosed.
- **Required image check,** including the mean **muscle signal on the first echo**. No Normal or Borderline liver grade from ROI signals is shown without it.
- **R2* or T2* map input,** separate from ROI signals. Fat- and noise-corrected maps use the Hernando calibration for that field strength.
- **Two reports.** A one-page clinical report and a detailed technical report, printable as PDF. The 1.5 T equivalent is optional and labeled as a converted estimate.
- Excel and CSV export with slices, ROIs and reasons.

## Unchanged
- **All heart calculations** (`assets/engine.js` is byte-for-byte version 2.0.0). The workflow around them is new: image check, duplicate check, and a reason for each ROI left out.
- **Earlier liver methods,** including the version 2.0.0 truncated fit, under *Fitting and calibration settings*.
- The Excel workbook, still version 2.0.0.
- Everything runs in the browser. No data are sent anywhere.

## Simulation results
200,000 new simulated scans, liver numbers only. Targets were set before development.

| | Version 2.0.0 | Auto 3.1 | Target |
|---|--:|--:|--:|
| Over 20% wrong, all reported scans | 18.1% | 4.2% | under 5% |
| Over 20% wrong, labeled Acceptable | 5.6% | 0.2% | under 1% |
| LIC of 3.2 mg/g or more shown as Normal | 0.91% | 0.21% | under 0.5% |
| Good clean scans rejected | 1.9% | 1.8% | under 5% |
| Range contains the true value | 46% | 94% | 90% or more |

In 100,000 severe scans, usually with a vessel in the ROI, 11.7% read Normal in version 2.0.0, 4.2% with Auto alone and 0.2% with the muscle signal.

Details: `docs/v3/04-validation-report.md`. Independent AI reviews: `docs/v3/review/`.

## Known limitations
- Large or bright vessels can still make severe iron look normal. **Only looking at the images prevents this.**
- Severe iron can be graded too low.
- About 7% of good normal or borderline scans get no grade.
- The muscle limits need phantom or volunteer data.

Full list: `docs/limitations.md`.

## Going back to version 2.0.0
Version 2.0.0 is kept unchanged in the branch **`v2.0.0-backup`**. To restore it on the website: *Settings > Pages > Build and deployment > Branch*, choose `v2.0.0-backup` and `/ (root)`, then *Save*.

Version 2.0.0 shows severe iron as Normal more often than 3.1. Use it only to repeat earlier results.

## Testing with patient data
- Use study codes, never names. Files are read in the browser and are not uploaded.
- **Never add patient data to this repository,** including in issues.
- Keep the technical report for each case, with the reference result, for the validation record.
