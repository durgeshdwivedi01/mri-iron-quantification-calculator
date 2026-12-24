# Simulation protocol

Written before any candidate algorithm was tuned or any held-out data were generated (24 December 2026).

## Question
Which way of fitting ROI-mean magnitude signals gives trustworthy liver R2* and LIC, and when should no answer be given?

## Data generation (C, pixel level)
Each pixel: s(TE) = [W + F·Σ a_p·exp(i2πf_p·TE)]·exp(−R2*·TE)·exp(i2πψTE)·D(TE).
Complex Gaussian noise (SD σ per real/imaginary part) is added in each of L channels. Magnitude = root sum of squares, giving Rician (L=1) or noncentral chi (L>1) data.
The ROI signal is the mean of pixel magnitudes. SNR = S0/σ for one pixel. Fat: six peaks, Hamilton 2011.
Without fat, the signal does not depend on field strength, so field enters only through LIC conversion and grading. With fat, fields are simulated separately.

## Sets
- **Development (grid):** used to choose thresholds. Seed family 1.
- **Held-out (random):** all parameters drawn from continuous distributions, plus contamination. Seed family 2. Generated and analyzed once, after the candidate was frozen.

## Truth
R2* used to generate the data. LIC truth = that R2* passed through the same calibration. This isolates fitting error; calibration error is NOT tested.

## Acceptance criteria (engineering targets for this tool, not clinical standards)
| # | Criterion | Target | Why |
|---|---|---|---|
| A1 | Median R2* bias among reported results, per T2* stratum | within ±10% | Below the calibration's own 95% interval on its constant (about ±14%, Garbowski 2014) |
| A2 | Reported results with R2* error over 20% | under 5% overall; under 1% if labeled Acceptable | 20% moves LIC by up to about one grade near a boundary |
| A3 | False normal: true LIC 3.2 mg/g or more, reported below 1.8 | under 0.5% of all such scans | Worst clinical error |
| A4 | False rejection when well sampled (5 or more echoes above 3 × plateau, SNR 20 or more, no contamination) | under 5% | Avoids needless rescans |
| A5 | 95% interval contains truth, reported results | 90% or more | Honest uncertainty |
| A6 | No loss against version 2.0.0 for T2* of 5 ms or more, well sampled | median absolute error not more than 1 percentage point worse | Protect what works |
Failing a criterion is reported, not hidden.

## Repetitions
1000 per grid condition. Held-out: at least 200,000 independent examinations.
