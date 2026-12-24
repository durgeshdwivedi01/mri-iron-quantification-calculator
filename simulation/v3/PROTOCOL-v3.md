# Simulation protocol, version 3 (Phase 3)

Written 24 December 2026, after development and **before** any of the data below were generated.
Frozen algorithm: `assets/liver-auto.js`, SHA-256 starting `007fea27f53ea6fd`. The website and the simulation run this same file.

**Acceptance criteria:** A1–A6 in `../PROTOCOL.md`, unchanged. A2 is judged both on clean scans and on all scans, contaminated included.

| Set | Seeds | Size | Use |
|---|---|---|---|
| Development | families 11 and 12, `make.js` | 80,000 | Choosing thresholds. Same population as Phase 2 |
| **Primary held-out** | family 13, `make.js` | 200,000 | Judged against A1–A6. Never seen before freezing. Generated once |
| **Stress set** | seed 2, `make2.js` / `gen2.c` | 100,000 | Different simulator and physics, clinical-style protocols, several faults at once. Reported separately; the algorithm was never tuned on it |
| Examination set | seed 3 | 3 or 6 ROIs per patient | Tests averaging and ROI exclusion |

Comparators on identical data: version 2.0.0, the Phase 2 prototype, exponential on all echoes, log-linear on all echoes, constant offset, second-moment.

If the algorithm changes after this point, the held-out set is spent: the change must be listed and a new family generated.

---

# Second freeze: Auto 3.1

Written after the independent review (`docs/v3/review/independent-review-1.md`) and **before** any data below were generated. Family 13 and stress seed 2 are spent: they are kept as history and not used as evidence for 3.1.
Frozen algorithm: `assets/liver-auto.js`, SHA-256 starting `4252ddd6ab45ac82`.

Changes were tuned only on families 11 and 12 and on development sets `severe` seed 21 and `clinical` seed 22 (`make2.js`). They are listed in `docs/v3/05-changes-after-review.md`.

**Acceptance criteria:** A1–A6, unchanged. Judged on Auto 3.1 using **liver numbers only**, exactly as before. Results with the new muscle reference are shown beside them.

| Set | Seed | Size | Use |
|---|---|---|---|
| **Primary held-out** | family 14 | 200,000 | Judged against A1–A6 |
| Stress | seed 4 | 100,000 | Different simulator, several faults |
| **Severe iron** | seed 5, mode `severe` | 100,000 | LIC about 15–60 mg/g, usually with a vessel remnant. Safety only |
| Clinical-style | seed 6, mode `clinical` | 100,000 | T2* 1.5–35 ms, 0–5% vessel, 0–1.5% variation per echo |
| Examinations | seed 7 | 12,000 patients | Averaging and ROI exclusion |

False normals are reported against **both** denominators: all high-iron scans, and high-iron scans that were given a result.
Simulated muscle: liver S0 ÷ muscle S0 is log-normal with median 1.25 and SD 0.3. The simulated reader always places the muscle ROI correctly, so this is a best case.

---

# Workflow check after the second review

`assets/liver-auto.js` is unchanged since the second freeze. The examination layer (`exam.js`) gained a stricter muscle limit of 0.7 for Normal and Borderline grades, chosen on development sets seed 21, 22 and families 11, 12. Tested once on new data: `make2.js` seed 8 `severe` and seed 9 `clinical`, 30,000 scans each, through `workflow_sim.js`.
