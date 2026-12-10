# [CoEvo-RSI](https://arxiv.org/abs/2612.06756v1)

**Junde Wu and colleagues.** First submitted December 4, 2026. Reviewed v1. [arXiv record](https://arxiv.org/abs/2612.06756v1) · [Versioned PDF](https://arxiv.org/pdf/2612.06756v1)

**Design.** The authors alternate model post-training and changes to an agent’s execution harness. They allocate examples using evidence about which component could benefit. The main comparison spans 40 rounds with Qwen3.5-35B-A3B. Swapping the initial/final model and harness exposes the contribution of each component (Appendix R, Table 23, p. 39).

**Result.** On Terminal-Bench 2 the four combinations score 23.8 (both initial), 34.2 (updated weights), 27.9 (updated harness) and 44.6 (both updated). The interaction is +6.3 points in-domain and +0.7 on transfer from Terminal-Bench 2 to SWE-bench Pro. On SWE-bench Pro, the round-40 difference against HELIX-A was +3.1 points, with a repository-clustered 95% interval of +0.9 to +5.3 (Table 8, p. 25).

**Limits and local use.** Matched rollout caps can hide different execution costs. Table 7 (p. 24) reports 2,440 H100 GPU-hours for one full Terminal-Bench 2 run. The 89-task Terminal-Bench comparison against a hindsight replay of the allocation schedule has an interval spanning zero (p. 25). These are authors’ preprint results. Keep our harness fixed while measuring weight improvements. If it later changes, cross old/new weights with old/new harnesses on the same unseen tasks and report all four cells.
