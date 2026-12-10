# [Solving Without Stopping: On-Policy Distillation at Small Scale](https://arxiv.org/abs/2609.37326v1)

Hongyang Li, Yiming Zhu, Xiao Li, Caesar Wu, Said Mammar, Pascal Bouvry. First submitted 2026-09-29. This note analyzes the archived v1. [Versioned PDF](https://arxiv.org/pdf/2609.37326v1) · [Versioned arXiv record](https://arxiv.org/abs/2609.37326v1) · [arXiv distribution license](https://arxiv.org/licenses/nonexclusive-distrib/1.0/)

**Method and evidence.** The authors distill Qwen3-8B’s token probabilities on student-generated continuations into 0.6B, 1.7B and 4B students. On three math benchmarks in non-thinking mode, lenient single-attempt accuracy for 0.6B rises from 4.8% to 32.8%, below the 51.2% reachable with many samples before training. In thinking mode, small students often continue writing after reaching an answer. [Table 1, p. 5, and Table 2, p. 8](https://arxiv.org/pdf/2609.37326v1#page=5)

**Limit and lab test.** The ceiling observation is empirical over three benchmarks with variable numbers of samples, and lenient answer extraction can hide formatting failures. For a coding student log parseable final patches, test-passing patches per attempt, and success over multiple draws. Count a timed-out trace without a patch as a failed attempt.
