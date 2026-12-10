# [SERA: Soft-Verified Efficient Repository Agents](https://arxiv.org/abs/2601.20789v1)

Ethan Shen, Danny Tormoen, Saurabh Shah, Ali Farhadi, Tim Dettmers. First submitted January 28, 2026. Archived as arXiv 2601.20789v1, 31 pages. [Versioned PDF](https://arxiv.org/pdf/2601.20789v1) · [Version record](https://arxiv.org/abs/2601.20789v1)

**Finding.** An 8B student trained on trajectories filtered by patch overlap reached 31.7% SWE-bench Verified at 32K context.

**Study and comparison.** Soft Verified Generation has a teacher produce a patch and describe the task, then independently try that description. Line-level recall between the patches supplies a cheap filter. SERA-8B at 32K context reached 31.7% ± 0.9% resolved using GLM-4.6 as teacher. The alternative GLM-4.5-Air teacher also produced 31.7% (Figure 2, PDF p. 3 and Table 1, p. 8).

**Limit and experiment implication.** Two similar patches can agree on an incorrect behavior, and different correct implementations can have low overlap. Teacher work and long context contribute to this result. For new architecture variants, use overlap as a deduplication or triage signal and reserve gradient, shape and quality checks for acceptance.
