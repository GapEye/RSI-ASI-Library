# [Navigating LLM Valley: From AdamW to Memory-Efficient and Matrix-Based Optimizers](https://arxiv.org/abs/2605.09176v1)

Aditya Ranganath. First submitted 2026-05-09. This note analyzes the archived v1. [Versioned PDF](https://arxiv.org/pdf/2605.09176v1) · [Versioned arXiv record](https://arxiv.org/abs/2605.09176v1) · [BY 4.0](https://creativecommons.org/licenses/by/4.0/)

**Method and evidence.** This survey separates optimizer state, parameter copies, gradients and training-system overhead. Its simplified mixed-precision, unsharded AdamW accounting reaches 16 bytes per trained parameter, including 4 bytes each for the first and second moments. The comparison identifies which state disappears under factorized moments, low-bit states, and projection-based updates. [Table 1, p. 6, and optimizer taxonomy, Table 2, p. 13](https://arxiv.org/pdf/2605.09176v1#page=6)

**Limit and lab test.** The accounting is a model, not a hardware measurement. Activation storage, quantized frozen weights, master copies and allocator behavior depend on the implementation. For the feasibility pilot use an itemized estimate and then capture actual peak memory and tokens per second separately for adapter-only and full tuning.
