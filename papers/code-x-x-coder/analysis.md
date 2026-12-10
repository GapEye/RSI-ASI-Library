# [X-Coder: Advancing Competitive Programming with Fully Synthetic Tasks, Solutions, and Tests](https://arxiv.org/abs/2601.06953v1)

Jie Wu, Haoling Li, Xin Zhang, Jiani Guo, Jane Luo, Steven Liu et al. First submitted January 11, 2026. Archived as arXiv 2601.06953v1, 43 pages. [Versioned PDF](https://arxiv.org/pdf/2601.06953v1) · [Version record](https://arxiv.org/abs/2601.06953v1)

**Finding.** The 7B X-Coder rose from 53.5 to 55.8 LiveCodeBench v6 avg@8 after RL on 40k synthetic tasks following synthetic SFT.

**Study and comparison.** SynthSmith creates contest problems by recombining features, then supplies synthetic solutions and tests. The Qwen2.5 7B arm used 200k SFT records and 40k RL tasks. Its v5 and v6 avg@8 scores were 60.3 and 53.5 after SFT and 62.9 and 55.8 after RL (Table 1, PDF p. 5). Use the same metric across the two rows. Some external comparators in that table use different sampling protocols.

**Limit and experiment implication.** This is synthetic-data scaling with externally constructed data. It neither measures iterative improvement of the generator nor isolates a Spark-scale recipe. For a pilot, combine two known architecture features per task and evaluate unseen combinations with fixed tests before increasing data volume.
