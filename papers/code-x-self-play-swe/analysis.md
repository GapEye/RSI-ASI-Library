# [Toward Training Superintelligent Software Agents through Self-Play SWE-RL](https://arxiv.org/abs/2512.18552v1)

Yuxiang Wei, Zhiqing Sun, Emily McMilin, Jonas Gehring, David Zhang, Gabriel Synnaeve et al. First submitted December 21, 2025. Archived as arXiv 2512.18552v1, 22 pages. [Versioned PDF](https://arxiv.org/pdf/2512.18552v1) · [Version record](https://arxiv.org/abs/2512.18552v1)

**Finding.** A shared 32B agent gained 10.4 and 7.8 percentage points on SWE-bench Verified and Pro through repository self-play.

**Study and comparison.** The same CWM-sft policy constructs tasks and attempts repairs in executable repositories. A test patch defines what counts as a fix. Figure 8 (PDF p. 8) reports gains of 10.4 points on Verified and 7.8 on Pro over initialization. The joint training trajectory also exceeds the human-task RL comparison. Figure 9 separates joint training from training on either role in isolation.

**Limit and experiment implication.** The study starts with an already capable 32B agent, trains on H100s, and uses unusually long contexts. For small-model work, use a fixed pool of mathematical tensor changes and measure how many usable tasks the proposer and solver each supply before training the two roles together.
