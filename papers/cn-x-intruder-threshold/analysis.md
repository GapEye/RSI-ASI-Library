# [The Intruder Threshold: A Spectral Law for LoRA Fine-Tuning](https://arxiv.org/abs/2607.23711v1)

Peng Xie. First submitted 2026-07-26. This note analyzes the archived v1. [Versioned PDF](https://arxiv.org/pdf/2607.23711v1) · [Versioned arXiv record](https://arxiv.org/abs/2607.23711v1) · [arXiv distribution license](https://arxiv.org/licenses/nonexclusive-distrib/1.0/)

**Method and evidence.** The author predicts when an adapter update produces a new leading singular vector poorly aligned with pretrained weight directions. Across 18 adapters and 9,840 layer scans, the primary threshold prediction landed within a factor of two on 82.2% of scans. The pooled rank correlation is 0.661 and varies by family. Increasing adapter strength past predicted thresholds coincides with worsening WikiText-2 perplexity in the intervention study. [Table 1 and Figure 2, pp. 6–7](https://arxiv.org/pdf/2607.23711v1#page=6)

**Limit and lab test.** A per-layer spectral indicator can flag unusual updates, but the forgetting measurement is language-model perplexity and the alternative definitions of spectral edge matter. In a multi-round coder run, retain a fixed regression suite and compare its measured changes with spectral outliers before using this indicator for checkpoint choice.
