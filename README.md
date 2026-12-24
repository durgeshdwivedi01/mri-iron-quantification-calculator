# MRI iron quantification calculator

Estimates liver and heart iron from multi-echo T2* MRI at 1.5 T and 3 T. It says when the data are not good enough to answer.

**Website:** https://durgeshdwivedi01.github.io/mri-iron-quantification-calculator/

> **Research and education only.** Not a medical device. No regulatory clearance. Not for diagnosis or treatment decisions.

## What it does

- Fits echo signals (up to 6 ROIs), or takes a T2* or R2* value you already have.
- Reads pasted Excel cells, `.csv` (including Philips ROI exports) and `.xlsx`.
- Reports T2*, R2*, LIC or MIC, the random scatter of the fit, and a published grade.
- Rates every fit Acceptable, Caution or Unreliable. Unreliable results get no grade, and the page explains why and what to do.
- Shows how much the answer depends on the fitting model and the calibration.
- Runs entirely in the browser. The page's security policy blocks all outgoing connections.

## What is in here

| Path | Contents |
|---|---|
| `index.html`, `assets/` | The website. No build step, no third-party code |
| `assets/engine.js` | All calculations and thresholds in one file |
| `MRI_Iron_Quantification_Calculator.xlsx` | Workbook with the same fit in plain formulas, no macros |
| `docs/scientific-review.md` | Evidence, equations, choices and rejected alternatives |
| `docs/validation-report.md` | What was tested, results, and what was not tested |
| `docs/user-manual.md` | Short manual |
| `docs/limitations.md` | Unresolved scientific limits |
| `examples/` | Synthetic datasets |
| `tests/`, `tools/` | Tests, simulation, workbook builder |

## Run it

Open `index.html` in a current browser. No installation is needed.

## Test it

```
node --test tests/engine.test.js          # calculations, needs Node 20 or later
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

## Deploy

GitHub Pages: Settings > Pages > Deploy from a branch > `main`, `/ (root)`.

## Never commit patient data

Do not add clinical images, ROI exports or names to this repository, including in issues.

## License

MIT. The equations and thresholds belong to the cited publications; please cite them.
