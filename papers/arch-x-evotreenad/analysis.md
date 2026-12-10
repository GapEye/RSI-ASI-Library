# [EvoTreeNAD: Genealogy-Guided Evolution for LLM-Driven Neural Architecture Discovery](https://arxiv.org/abs/2609.29016v1)

Lishan Yu, Derek Jiu, Qizhen Lan, Xiaoqian Jiang. First submitted 2026-09-24. Reviewed 2609.29016v1 dated 2026-09-24. [arXiv record](https://arxiv.org/abs/2609.29016v1) · [Versioned PDF](https://arxiv.org/pdf/2609.29016v1) · [Version license](http://creativecommons.org/licenses/by/4.0/)

**Method.** An idea agent proposes a change and a coding agent implements it. The search retains a tree of designs and scores a lineage using the upper tail of its descendants’ rewards, so the next parent need not be the current best individual.

**Finding.** Across three 100-iteration CIFAR-10 runs, mean best full-training accuracy was 97.25% for lineage selection, 96.77% for greedy continuation, 96.71% for repeated direct generation and 96.32% for family-mean selection (Table 2, p. 8).

**Limits.** These are best-of-three promoted candidates per run. Three searches on image classification give a narrow estimate of the benefit. The search strategy changes while the coding agent stays fixed.

**Lab implication.** Keep ancestry and failed edits. Compare greedy promotion to lineage-based promotion using identical candidate slots and independent final seeds.
