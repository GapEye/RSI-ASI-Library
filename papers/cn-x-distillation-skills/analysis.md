# [On-Policy Distillation Teaches New Skills but Not New Knowledge](https://arxiv.org/abs/2610.09639v1)

Yixuan Tang, Yi Yang. First submitted 2026-10-07. This note analyzes the archived v1. [Versioned PDF](https://arxiv.org/pdf/2610.09639v1) · [Versioned arXiv record](https://arxiv.org/abs/2610.09639v1) · [BY 4.0](https://creativecommons.org/licenses/by/4.0/)

**Method and evidence.** The authors use lookup tables and compositional reasoning structures to distinguish learning new values from learning to combine existing ones. With reverse-KL on-policy distillation on real tasks, the initial student’s greedy Math-2026 score of 17.41% becomes 23.88% with the reasoning teacher. With the knowledge teacher, factual QA moves from 11.25% to 9.64% even though that teacher scores 84.55%. Changing KL direction in the controlled study changes the transfer pattern. [Figure 3, p. 7, and Table 2, p. 9](https://arxiv.org/pdf/2610.09639v1#page=9)

**Limit and lab test.** The teacher construction and exact-match scores delimit these findings. Split architecture-edit tasks into applying known PyTorch primitives and learning a genuinely unfamiliar API. Include supervised demonstrations for the latter and score each subset separately.
