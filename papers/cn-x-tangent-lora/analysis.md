# [Rank-Efficient LoRA via Joint Tangent-Space Optimization under Isotropic Curvature](https://arxiv.org/abs/2609.12123v1)

Zihan Zhu, Zhehang Du, Xuyang Chen, Tim Tsz-Kit Lau, Jiayuan Wu, X. Y. Han, Qi Long, Weijie Su. First submitted 2026-09-10. This note analyzes the archived v1. [Versioned PDF](https://arxiv.org/pdf/2609.12123v1) · [Versioned arXiv record](https://arxiv.org/abs/2609.12123v1) · [BY 4.0](https://creativecommons.org/licenses/by/4.0/)

**Method and evidence.** Iso-LoRA chooses the two factor updates jointly so that the resulting low-rank weight change uses more independent directions. At rank 16, Llama-3.2-3B’s five-shot GSM8K exact match was 42.53% with Iso-LoRA, 38.49% with Muon and 37.38% with AdamW, averaged over three seeds. On the 0.5B Qwen2.5-Instruct model the corresponding scores were 40.90%, 40.21% and 39.43%. [Table 1(c), p. 22, and Figures 1–2, pp. 6–7](https://arxiv.org/pdf/2609.12123v1#page=22)

**Limit and lab test.** The effect varies by model and the outcome is math accuracy. The theory concerns one update in a stylized gradient model. For a coder, record the singular-value spectrum of adapter updates and compare optimizers at the same rank, learning-rate search budget and number of training tokens.
