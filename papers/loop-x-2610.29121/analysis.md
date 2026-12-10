# [Recursive Self-Improvement on a Budget: Scoring Code Edits Before They Run](https://arxiv.org/abs/2610.29121v1)

Darzi, Erfan, Balija, Sree Bhargavi, He, Sheng. First submitted 2026/10/21. Reviewed 2610.29121v1, 9 pages. [Versioned PDF](https://arxiv.org/pdf/2610.29121v1)

**Finding.** A cheap predictor of which code diff to test yielded 87.0% held-out HumanEval+ with GPT-4o versus 84.2% for the parent-score ablation. For Sonnet the full predictor and HGM were 86.6% and 86.5%.

**Evidence.** Table 1, p. 6. The readout fits 96 calibration edits and is frozen. Twelve runs return the candidate selected on the steering split. Table 2 distinguishes first-step selection from the eventual returned node.

**Interpretation for the lab.** Fitting the predictor consumes evaluations, and the advantage depends on the proposer. Count calibration trials when testing whether a patch surrogate saves GPU-hours over random order.
