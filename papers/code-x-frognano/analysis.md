# [FrogNano: Training a 4B Coding Agent via Online Task Synthesis](https://arxiv.org/abs/2609.07925v1)

Minseon Kim, Zhengyan Shi, Emiliano Penaloza, Christopher Cui, Roger Creus Castanyer, Maryam Hashemzadeh et al. First submitted September 7, 2026. Archived as arXiv 2609.07925v1, 37 pages. [Versioned PDF](https://arxiv.org/pdf/2609.07925v1) · [Version record](https://arxiv.org/abs/2609.07925v1)

**Finding.** Five 300-task online synthesis rounds raised a 4B agent's SWE-bench Verified solve rate from 43.0% to 61.5%.

**Study and comparison.** TaskPilot uses current-policy attempts to select synthetic repository tasks of learnable difficulty. Starting at 43.0%, the five RL checkpoints reached 49.1%, 53.1%, 56.9%, 59.1% and 61.5% using the Leaf harness (Section 5.1, PDF p. 9). The harness itself had a large independent effect in an earlier comparison, where switching interfaces raised Qwen3.5-4B from 8.3% to 37.2% (p. 3).

**Limit and experiment implication.** The evaluation allows up to 150 steps and 131k context. A model that fits comfortably in memory can still require costly rollouts. Test short single-module patch tasks first. Give the frozen generator the same task budget and harness, then measure valid candidate yield from both the initial and updated checkpoints.
