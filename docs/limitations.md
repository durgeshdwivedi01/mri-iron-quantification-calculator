# Unresolved limits and validation still needed

1. **No clinical validation.** The tool has not been compared with biopsy, with cleared software, or with a reference scanner protocol.
2. **Heart iron at 3 T.** No human tissue calibration exists. MIC at 3 T is an estimate through conversion.
3. **Liver iron at 3 T from magnitude ROIs.** The default route uses a conversion from 14 patients (Storey). The direct 3 T calibration (Hernando) was built on fat- and noise-corrected maps. They can differ by about 20%.
4. **Truncation outside its origin.** The published rule was developed for the heart at 1.5 T. Use in the liver and at 3 T is an extension, as is the added "no plateau" exception.
5. **Noise.** It cannot be measured from ROI means. The apparent floor may be noise, vessels, fat or motion.
6. **Fat and vessels.** Cannot be corrected from magnitude ROI values, and are not always detected.
7. **Provisional thresholds.** Most quality limits were chosen for this tool. They need testing on local data.
8. **The scatter range** shows random error only. With weak signal it often misses the true value, and it leaves out calibration uncertainty.
9. **LIC bands.** The 1.8 mg/g limit comes from one 1986 autopsy series. Bands were set for chelation decisions.
10. **Other tissue changes.** Fibrosis, inflammation and fat can alter R2*.

## Suggested next steps

- Scan a T2* phantom at each site and field strength.
- Compare with a cleared method in at least 30 patients across the LIC range.
- Repeat ROIs with two readers and report agreement.
- Collect noise-only images or multi-channel noise data so the floor can be measured.
