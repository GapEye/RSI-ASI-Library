# [Yet Even Less Is Even Better For Agentic, Reasoning, and Coding LLMs](https://arxiv.org/abs/2604.00824v1)

Yang Ye, Jingyuan Tan, Tianyue Jiang, Ruizhe Ye, Qiankun He, Jiarui Yang et al. First submitted April 1, 2026. Archived as arXiv 2604.00824v1, 17 pages. [Versioned PDF](https://arxiv.org/pdf/2604.00824v1) · [Version record](https://arxiv.org/abs/2604.00824v1)

**Finding.** Selective trajectory supervision lifted Qwen3-Coder-30B-A3B from 26.6% to 43.4% on SWE-bench Verified, versus 34.4% for rejection fine-tuning.

**Study and comparison.** STITCH selects decision-relevant segments from successful repository trajectories and masks the remainder during supervised training. The Python corpus used 752 curated trajectories. With the same mini-SWE-agent interface, the baseline, rejection-trained and STITCH models resolved 26.6%, 34.4% and 43.4% respectively (Table 1, PDF p. 11).

**Limit and experiment implication.** All models are at least 30B total parameters. The relative increase of 63.16% in the abstract corresponds to 16.8 percentage points for this arm. Compare action-only and whole-trajectory losses on the same accepted architecture edits, matching the number of trained tokens as well as the examples.
