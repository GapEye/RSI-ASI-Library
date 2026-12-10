# [Co-Evolving Policy and Reward for Code Generation: A Mechanistic Study of Single-Adapter Drift](https://arxiv.org/abs/2610.26416v1)

Amarsaikhan Batjargal, Noriko Tomuro. First submitted October 19, 2026. Archived as arXiv 2610.26416v1, 7 pages. [Versioned PDF](https://arxiv.org/pdf/2610.26416v1) · [Version record](https://arxiv.org/abs/2610.26416v1)

**Finding.** On a 3B coder, multi-objective rollout recycling produced about 34× the reference-policy divergence of execution-only GRPO at iteration five.

**Study and comparison.** The experiment assigns a single Qwen2.5-Coder-3B-Instruct adapter both coding and auxiliary reflection/evaluation updates derived from rollouts. At iteration five the measured KL divergence was 0.0822 for recycling versus 0.0024 for execution-only training. Supervised sequence length contracted and held-out HumanEval gains did not persist as training success rose (PDF pp. 5–6, Figure 3).

**Limit and experiment implication.** The mixture heavily weights reflection, and the authors describe evaluation counts too small for confident fine-grained comparisons. Log policy divergence, response length and held-out family accuracy each round. Include a solver-only adapter so shorter completions or higher training rewards cannot masquerade as broader coding gains.
