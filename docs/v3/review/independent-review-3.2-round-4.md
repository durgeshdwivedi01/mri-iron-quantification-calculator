# Round 4, v3.2 (commit 9de5e94)

**Verdict: release after fixing 1, with a regression test. The rest can follow.**

Unit tests (62) and the browser test pass. engine.js and liver-auto.js are unchanged. The two major third-round problems no longer occur.

## Major
**1. One patient's screenshots and study details stay on the next patient's map values.**
- Steps: Heart, map, 1.5 T, T2*. Enter `30`, code PT-A, a date and one screenshot. Overtype the value with `8`, confirm, answer, Technical Report.
- Observed: **Severe** for the new value, under PT-A, with the first patient's screenshot in the report.
- A liver map with two ROIs, overtyped from about 400 to 45 s⁻¹, gives Normal under PT-A, screenshot still attached. With three ROIs everything is cleared.
- Switching from ROI signals to map values also keeps both.
- The line beside the report button names the code and date, but never the screenshots.
- Cause: `other()` ignores fewer than three values, and a mode change resets `snap` (app.js:67).
- Fix: with one or two values, clear when none survives. Clear on a mode change too. Add the image count to the line beside the button.

## Minor
**2.** The FAQ's "Five steps" omits the confirmation.
**3.** The test summary links to `independent-review-3.2-round-4.md`, which was not in this commit. Add it, and recheck "all critical and major problems found are fixed" after fixing 1.

## Specification
Sections 1, 3, 4, 6, 7 and 8: nothing else found missing. For section 8, I could not verify offline that the cited paper supports "noise-floor correction" for StarQuant. Check it, or say only "monoexponential fitting".

## Checked and sound
- No result, report or export without organ, field, map unit and confirmation, even when disabled buttons are forced.
- Editing a cell, slice name, organ or field, removing an ROI, adding an echo and Undo all clear the confirmation.
- Organ unset: import, add and remove slice, map mode, Undo, Clear, sample mode and Back all behave.
- A high-iron ROI deleted while unconfirmed still blocks the liver result, with organ unset, liver or heart, and in map mode.
- Heart shows no muscle block and defaults to truncated fitting with Carpenter. Liver returns to Auto with Garbowski. Heart reports never mention muscle or Auto.
- The notice is on every printed page, A4 and Letter, short and technical, for all 18 samples. Short reports fit one page, including an 18-ROI case.
- Limitations include the low-end extrapolation and conversion notes.
- New name and notice are in the footer, exports and PDF templates.

Not checked: Safari, Firefox, the live site, and Back with Chrome's back/forward cache.
