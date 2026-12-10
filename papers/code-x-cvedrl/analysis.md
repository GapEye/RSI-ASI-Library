# [CVeDRL: An Efficient Code Verifier via Difficulty-aware Reinforcement Learning](https://arxiv.org/abs/2601.22803v1)

Ji Shi, Peiming Guo, Meishan Zhang, Miao Zhang, Xuebo Liu, Min Zhang et al. First submitted January 30, 2026. Archived as arXiv 2601.22803v1, 17 pages. [Versioned PDF](https://arxiv.org/pdf/2601.22803v1) · [Version record](https://arxiv.org/abs/2601.22803v1)

**Finding.** On MBPP+, a trained 0.6B test writer produced suites that passed reference code 83.68% of the time, versus 40.29% for the 0.6B backbone.

**Study and comparison.** CVeDRL trains a Qwen3-0.6B test generator with separate signals for valid syntax, functional agreement, and coverage of difficult branches. On MBPP+ the direct test-suite pass rate rose from 40.29% to 83.68% and branch coverage from 90.12% to 97.37%. Using its tests to select Llama3-8B code on the same benchmark yielded 66.79 versus 51.01 with the original Qwen3-0.6B verifier (Tables 1–2, PDF p. 7).

**Limit and experiment implication.** Passing a reference program is necessary for a test to be valid, but does not show it can reject a plausible wrong implementation. Evaluate a learned test writer on deliberately incorrect mask, shape and gradient implementations before using its outputs as training labels.
