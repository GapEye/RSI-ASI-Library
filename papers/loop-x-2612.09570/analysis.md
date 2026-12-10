# [Making Self-Play Generalize for LLM Recursive Self-Improvement](https://arxiv.org/abs/2612.09570v1)

Duan, Xiaoxian. First submitted 2026/12/06. Reviewed 2612.09570v1, 16 pages. [Versioned PDF](https://arxiv.org/pdf/2612.09570v1)

**Finding.** After five rounds on Qwen3-8B, optimizing a generalization reward reached 62.80% on the five-benchmark math average, versus 55.66% for pass-rate-based R-Zero and 45.83% at initialization.

**Evidence.** Table 1, p. 6. The proposer receives a signal from probability changes on a frontier probe set. The paper also explores code-guided math and longer runs; both method and round count affect those comparisons.

**Interpretation for the lab.** Once probes shape the curriculum they are training resources. Test an analogous patch curriculum on a third, sealed architecture family set and charge probe forward passes to the search.
