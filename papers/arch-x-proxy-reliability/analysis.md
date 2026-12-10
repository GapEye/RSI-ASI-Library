# [Convergence Theory for Iterative LLM-Based Neural Architecture Search: A Parametric Cross-Entropy Framework with Closed-Form Proxy Reliability](https://arxiv.org/abs/2605.30103v1)

Santosh Premi Adhikari, Radu Timofte, Dmitry Ignatov. First submitted 2026-05-28. Reviewed 2605.30103v1 dated 2026-05-28. [arXiv record](https://arxiv.org/abs/2605.30103v1) · [Versioned PDF](https://arxiv.org/pdf/2605.30103v1) · [Version license](http://creativecommons.org/licenses/by/4.0/)

**Method.** The paper models an iterative architecture generator as a parametric cross-entropy process and analyzes how variability across architectures and proxy noise affect rank reliability. It compares these predictions to the same selected designs used in Delta-Based NAS.

**Finding.** Among completed top designs, observed Spearman correlations for one versus 50 training epochs were 0.926 for Mistral (16), 0.635 for Qwen (15) and 0.495 for DeepSeek (12). The Gaussian model underpredicts Qwen’s observed association (Table 1 and discussion, p. 6).

**Limits.** This is a theoretical analysis plus a reanalysis of the Delta-Based NAS cohort, not an independent empirical replication. Mixing datasets broadens the performance range and can strengthen a pooled correlation.

**Lab implication.** Measure within-family rank correlation at two training budgets. Include a random sample in each family and bootstrap uncertainty by candidate, retaining timeouts as outcomes.
