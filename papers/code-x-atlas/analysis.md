# [ATLAS: Automated Toolkit for Large-Scale Verified Code Synthesis](https://arxiv.org/abs/2512.10173v1)

Mantas Baksys, Stefan Zetzsche, Olivier Bouissou, Remi Delmas, Soonho Kong. First submitted December 11, 2025. Archived as arXiv 2512.10173v1, 9 pages. [Versioned PDF](https://arxiv.org/pdf/2512.10173v1) · [Version record](https://arxiv.org/abs/2512.10173v1)

**Finding.** Verified-program decomposition took a 7B coder from 7.5% to 39.0% pass@1 on DafnySynthesis.

**Study and comparison.** ATLAS uses a synthesis pipeline to generate and formally verify Dafny code. One verified program supplies several distinct supervised targets, including specifications, implementations, repairs and missing proof annotations. Table 1 (PDF p. 5) lists 19,385 examples. Figure 7 (p. 6) reports Qwen2.5-Coder-7B rising from 7.5% to 39.0% pass@1 and from 15.8% to 65.8% pass@5 on DafnySynthesis.

**Limit and experiment implication.** These tasks concern formal contracts in a restricted language. Verification depends on the strength of those contracts. Decompose a validated tensor-module edit into implementation, gradient check and repair examples. Keep all examples derived from the same parent edit in the same data split.
