# Independent review 3: interface and examination fixes (3.1.1)

24 December 2026. AI reviewer that did not write the code. Short round: browser, code and simulation only. No patient data, no web calls. No phantom, patient or human-expert check.

## Verdict

**The critical Undo fault is fixed, and I found no new way to reuse old answers or an old report.** I would fix R1 to R3 before release: each can put a wrong label or a wrong Normal in a report without a dishonest answer about the images. All are small changes outside `liver-auto.js`.

The main remaining risk is medical, not software: **large or bright vessels over a liver whose signal has vanished can still read Normal.** Numbers alone cannot remove it.

`liver-auto.js` (hash `4252ddd6ab45ac82`) and `engine.js` are unchanged, so the held-out results still apply to the fit. They do not include the new 0.7, 4 and 7 mg/g rules.

## Status of N1-N14

| ID | Status | Evidence |
|---|---|---|
| N1 Undo | **Fixed** | Case A returns to 1.5 T, case B to liver. Answers are cleared and no grade is shown |
| N2 stale answers | **Fixed** | Typing, adding an ROI or slice, and map edits all clear answers. A new slice gets a muscle box |
| N3 larger vessels | **Partly fixed** | Table below. Better for ordinary vessels, almost no change for bright blood |
| N4 low muscle value | **Partly fixed** | Input C: 130 and 0.25 now block. **90, 60, 25 and 18 still give Normal** (ratios 0.77 to 3.8) |
| N5 LIC map as R2\* | **Fixed as far as numbers allow** | The unit question is required and a caution is shown |
| N6 removed high ROI | **Partly fixed** | "Remove last ROI" now blocks. Three ways around it remain (R2) |
| N7 dropped limitations | **Fixed** | Input D: the motion warning is in the clinical report |
| N8 stale report | **Fixed** | The report is empty after any change, including through `#report` and browser Back |
| N9 coil shading | **Not changed; new cost** | The 0.7 rule now refuses some good scans (see below) |
| N10 wide range | **Fixed** | The 4-echo case is Indeterminate |
| N11 synthetic label | **Partly fixed** | Examples are labeled, but the label can now be wrong (R1) |
| N12 rounding | **Fixed** | 1.7999 shows as 1.800 and 1.754 as 1.75 |
| N13 muscle from another slice | **Fixed** | Treated as missing |
| N14 website and tests | **Fixed** | Table is for 3.1, both reports are present, all test files run (54 of 54 pass) |

## New findings

| ID | Severity | What | Input | Suggested fix |
|---|---|---|---|---|
| R1 | Major | The synthetic label follows the wrong data | **a.** Open the page (it starts with an example), choose map values, 1.5 T, corrected, type 20, answer: the clinical report of a typed value says "**Synthetic example. Not a patient.**" **b.** Load "Liver, 1.5 T: normal", then "Add another slice from file": three synthetic ROIs and one real ROI are averaged to Normal, with **no** label. The example's muscle value is kept too | Track the source for each ROI and for the map. Refuse to add real data to an example |
| R2 | Major | A high ROI can still disappear | ROI A T2\* 20 ms, B T2\* 1.2 ms, 1.5 T (blocked). **a.** Empty B's signals: Normal, with a caution. Then remove it: Normal, and no record. **b.** Choose Heart, remove B, choose Liver: Normal, no record. **c.** Map 80 and 700: empty the 700 and remove the row: "Acceptable, Borderline", no record | Record an ROI when it is first measured, and also when it is emptied or removed under any organ |
| R3 | Major | Study code, date and sequence stay when new data are loaded | Patient A, code PATIENT-A, date 2026-01-05. Paste patient B and answer: B's report carries **PATIENT-A**. Undo does not restore these fields either | Clear them on new data, and include them in Undo |
| R4 | Minor | Map rows stay when new signals are loaded | Map value 45, then paste another patient's signals, then return to the map: 45 is still there, and the technical report says "Pasted data". The image check must be answered again | Clear map rows on new data |
| R5 | Minor | Swapping slice names moves the muscle values | Slices 1 (muscle 800) and 2 (muscle 240), names swapped: 800 now belongs to the other slice. It was blocked here because the ratio became implausible | Clear muscle values when a slice is renamed |

## Trying to break the state handling

I ran 4 random sessions of up to 90 steps: Undo, paste, edit, rename, add and remove ROIs, slices and echoes, clear, field, organ, map and signal switching. I answered every image check and opened the report whenever possible.

- 159 steps changed the data or settings. **Answers survived in 0.**
- 75 clinical reports were opened. **A stale report remained in 0.**

Example switching and file import were tested by hand only.

## Vessel sets through `exam.js`

New seed, 12,000 scans per row, all image questions answered "yes". "Good muscle" uses the project's own assumption (median ratio 1.25). False normals are a share of high-iron scans given a grade.

| Set | Scans graded | False normal, good muscle | False normal, muscle 30% too low |
|---|--:|--:|--:|
| Clean | 66.9% | 0 of 3,970 | – |
| Clinical, 0-5% vessel | 62.9% | 0 of 3,643 | – |
| Severe, 0-5% vessel | 6.0% | **0 of 724** | 0 of 721 |
| Severe, 5-25% vessel | 0.8% | **13.3%** (13 of 98) | 42.6% (63 of 148) |
| Severe, 5-25% bright vessel | 2.6% | **93.3%** (294 of 315) | 96.4% (569 of 590) |

- As a share of **all** high-iron scans, good muscle: 0.1% for ordinary vessels and 2.5% for bright vessels.
- Last round these shares of graded scans were 46% and 95%. The seeds differ, so compare them only roughly.
- None of these false normals was labeled Acceptable.
- Cost: well-sampled scans refused were 2.0% (clean) and 4.9% (clinical). In review 2 they were 0.8% and 3.5%. Most of the increase is the 0.7 muscle rule. The clinical figure is now close to the 5% limit, and shading would raise it.
- In the clinical set, 17% of severe scans that got a grade were graded below severe.

## Residual risk

1. **Vessels over lost liver signal.** Only a careful look at the first echo protects the patient. The page now says this beside the result.
2. **A plausible but wrong muscle value** cannot be recognized.
3. **An honest but mistaken "yes"** to an image question removes the main safeguard.
4. **Severe iron may be graded too low,** even when a grade is given.
5. **Everything here is simulation.** Muscle ratios, vessel brightness and coil shading need phantom or volunteer data before clinical use.

Not checked: Safari, Firefox and real clinical exports. The SCMR 2025 limits, the 375 and 800 s-1 map limits and the He rule remain unverified by me.
