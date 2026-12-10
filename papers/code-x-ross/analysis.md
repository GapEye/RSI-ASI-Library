# [ROSS: Relearning from Self-Generated Rollouts through Selective Supervision](https://arxiv.org/abs/2609.35954v1)

Zhiwei Zhang, Huayu Deng, Fei Zhao, Jiayan Fu, Bin Liang, Kam-Fai Wong et al. First submitted September 28, 2026. Archived as arXiv 2609.35954v1, 21 pages. [Versioned PDF](https://arxiv.org/pdf/2609.35954v1) · [Version record](https://arxiv.org/abs/2609.35954v1)

**Finding.** Selective offline reuse of historical agent rollouts improved a 35B-total MoE from 64.2% to 68.4% on SWE-bench Verified.

**Study and comparison.** ROSS keeps old trajectories as context but applies loss only to selected generated continuations. Starting from the same Qwen3.6-35B-A3B agent, supervised learning on positive rollouts reached 65.2% on SWE-bench Verified, while the selective method reached 68.4% from 64.2% upstream (Table 2, PDF p. 7). The additional stage used saved interactions and required no fresh policy samples.

**Limit and experiment implication.** The evaluation starts from an already trained agent with a valuable archive. Its marginal training cost omits the cost that produced the history. Save candidates, check outputs and checkpoint provenance during round one so a later trial can compare whole-trajectory versus selected-action training without rerunning target models.
