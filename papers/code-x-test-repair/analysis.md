# [An Iterative Test-and-Repair Framework for Competitive Code Generation](https://arxiv.org/abs/2604.05560v1)

Lingxiao Tang, Muyang Ye, Zhaoyang Chu, Xiaoxue Ren, Zhongxin Liu, Lingfeng Bao et al. First submitted April 7, 2026. Archived as arXiv 2604.05560v1, 12 pages. [Versioned PDF](https://arxiv.org/pdf/2604.05560v1) · [Version record](https://arxiv.org/abs/2604.05560v1)

**Finding.** A 7B fixer and test writer sharing weights scored 30.40% mean pass@1 over three contest benchmarks, versus 22.50% for CURE.

**Study and comparison.** FixAudit trains one coder to alternate between repairing a candidate from a failed test and producing new tests conditioned on the current implementation. On APPS, CodeContests and xCodeEval the mean pass@1 was 30.40% for the full procedure, 22.50% for CURE, and 11.93% for zero-shot Qwen2.5-Coder-7B (Table 1, PDF p. 7). These are scores for whole inference procedures, including repair.

**Limit and experiment implication.** The ability to repair with a supplied failed input and the ability to write a correct first patch are different. Score both independently. For architecture coding, construct train-only counterexamples for padding masks or cached decoding, then grade the final model on unseen shapes and sequence lengths.
