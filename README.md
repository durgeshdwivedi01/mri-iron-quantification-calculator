# MRI iron quantification calculator

Estimates liver and heart iron from multi-echo T2* MRI at 1.5 T and 3 T. It says when the data are not good enough to answer.

**Website:** https://durgeshdwivedi01.github.io/mri-iron-quantification-calculator/

**Version 3.1 — Research and Educational Use.** The liver method (Auto 3.1) is experimental and tested in simulation only. **Clinical validation is pending.** See the [release notes](RELEASE_NOTES.md) and [known limitations](docs/limitations.md).

> **Research and education only.** Not a medical device. No regulatory clearance. Not for diagnosis or treatment decisions.

## What it does

- Fits echo signals from up to 18 ROIs in several slices, or takes R2* or T2* map values.
- Requires an image check, including a muscle reference, before any liver grade of Normal or Borderline.
- Reads pasted Excel cells, `.csv` (including Philips ROI exports) and `.xlsx`.
- Reports T2*, R2*, LIC or MIC, a plausible range, and a published grade.
- Gives no grade when data or images are not good enough, and explains why and what to do.
- Makes a short report and a full report, for liver or heart, to save as PDF. Blank fillable templates are in `templates/`.
- Shows how much the answer depends on the fitting model and the calibration.
- Runs entirely in the browser. The page's security policy blocks all outgoing connections.

## What is in here

| Path | Contents |
|---|---|
| `index.html`, `assets/` | The website. No build step, no third-party code |
| `assets/engine.js` | Version 2.0.0 engine: heart, conversions, calibrations, legacy liver fit |
| `assets/liver-auto.js` | Liver Auto fitting and its thresholds |
| `assets/exam.js` | Slices, ROIs, image check, averaging, report wording |
| `MRI_Iron_Quantification_Calculator.xlsx` | Workbook in plain formulas, no macros. **Still version 2.0.0** |
| `docs/scientific-review.md` | Evidence, equations, choices and rejected alternatives |
| `docs/validation-report.md` | Validation of version 2.0.0 (heart, legacy fit, workbook) |
| `docs/v3/` | Version 3: literature review, audit, simulation, validation, independent reviews |
| `docs/user-manual.md` | Short manual |
| `docs/limitations.md` | Known limitations |
| `RELEASE_NOTES.md` | What changed, results, rollback |
| `examples/` | Synthetic datasets |
| `templates/` | Blank fillable PDF report templates |
| `tests/`, `tools/` | Tests, simulation, workbook builder |

## Run it

Open `index.html` in a current browser. No installation is needed.

## Test it

```
node --test tests/*.test.js               # calculations, needs Node 20 or later
node tests/simulate.js 300                # simulation study
python tests/ui_check.py                  # browser test, needs playwright
python tests/excel_parity.py              # workbook against website, needs openpyxl and LibreOffice
```

## Rebuild the workbook

```
node tools/export_examples.js > examples.json
python tools/build_workbook.py MRI_Iron_Quantification_Calculator.xlsx examples.json
```

Then open it once in Excel or LibreOffice and save, so the results are stored.

## Go back to version 2.0.0

The branch `v2.0.0-backup` holds the unchanged earlier version. Steps are in the [release notes](RELEASE_NOTES.md).

## Deploy

GitHub Pages: Settings > Pages > Deploy from a branch > `main`, `/ (root)`.

## Never commit patient data

Do not add clinical images, ROI exports or names to this repository, including in issues.

## License

MIT. The equations and thresholds belong to the cited publications; please cite them.
