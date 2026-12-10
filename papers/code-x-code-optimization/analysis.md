# [Reinforcement Learning for Code Optimization](https://arxiv.org/abs/2607.25970v1)

Pierre Chambon, Kunhao Zheng, Juliette Decugis, Benoit Sagot, Gabriel Synnaeve. First submitted July 28, 2026. Archived as arXiv 2607.25970v1, 125 pages. [Versioned PDF](https://arxiv.org/pdf/2607.25970v1) · [Version record](https://arxiv.org/abs/2607.25970v1)

**Finding.** Ranking correct programs by measured speed increased 7B correctness-and-top-half-speed pass@1 from 18.0% to 31.3% on DMC-Optim.

**Study and comparison.** The authors add demanding cases, calibrate runtime measurement and test where speed enters the reward. Under standard correctness-only RL, 43.5% of Qwen2.5-7B completions passed correctness and 18.0% also ranked in the fastest half of human reference solutions. Training with the per-test top-30% reward yielded 46.2% and 31.3% on these same two endpoints (Table 2, PDF p. 12, 10k steps).

**Limit and experiment implication.** The percentiles rely on many timed human submissions per problem and do not directly transfer to GPU training. For a block edit, retain a correctness gate, time multiple repetitions under matched hardware conditions, and compare with a fixed reference block. Track the fraction both valid and faster.
