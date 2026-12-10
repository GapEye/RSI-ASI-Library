# [Kozuchi Agent: A Language-Agnostic Open-Weight Agent for Software Repair](https://arxiv.org/abs/2608.15579v1)

Mehdi Bahrami, Kosaku Kimura, Satoshi Munakata, Satoshi Nakashima, Yu Ishikawa, Kosuke Maeda et al. First submitted August 16, 2026. Archived as arXiv 2608.15579v1, 13 pages. [Versioned PDF](https://arxiv.org/pdf/2608.15579v1) · [Version record](https://arxiv.org/abs/2608.15579v1)

**Finding.** At eight attempts a frozen 27B agent produced a successful patch for 81.6% of tasks, while its selector submitted successful patches for 74.8%.

**Study and comparison.** Kozuchi uses a phased repository-repair harness and combines evidence across candidate patches. On 500 SWE-bench Verified instances, the mean across individual Qwen3.5-27B runs was 67.7%, eight-attempt oracle coverage was 408/500, and the official selected result was 374/500. The 34-instance difference isolates potential value in choosing candidates already present (Table 4, PDF p. 7).

**Limit and experiment implication.** The comparison changes inference work and introduces a selection stage with fixed model weights. Track oracle success and actual selected success separately when comparing architecture coders. A small gap points toward generation as the next bottleneck. A large gap justifies improving validation first.
