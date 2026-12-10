# [What Does Multi-Harness RL Learn? Credit Assignment and Portability in Coding Agents](https://arxiv.org/abs/2609.04518v1)

Chenqian Le, Jiayi Cheng, Qijia He, Runhao Li, Yinghao Li, Xupeng Chen. First submitted September 3, 2026. Archived as arXiv 2609.04518v1, 21 pages. [Versioned PDF](https://arxiv.org/pdf/2609.04518v1) · [Version record](https://arxiv.org/abs/2609.04518v1)

**Finding.** Switching the evaluation harness moved the 8B agent's mean solve rate across 2.14%–9.27%, dwarfing the difference between two GRPO grouping rules.

**Study and comparison.** From the same Qwen3-8B supervised warm start, the authors replayed identical task/harness records and grouped rewards either within each interface or across interfaces for the same task. Across 24,000 source-harness evaluations, mean solve rates ranged from 2.14% to 9.27% by interface. On a held-out harness the pooled cross-minus-within difference over three seeds was 0.16 points with a 95% interval of −0.41 to +0.72 (Figures 2–3, PDF pp. 5–6).

**Limit and experiment implication.** The absolute solve rates are low and the main experiment reuses logged trajectories. Fix patch format, tool access and budget for the primary comparison. Add a second interface as a transfer test if improvements appear specific to one harness.
