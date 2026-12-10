# [TACO: Ternary Absolute-max Column-wise One-sparse Optimizer for LLM Fine-Tuning](https://arxiv.org/abs/2610.02199v1)

Jichao Jiang, Cristian McGee, El Houcine Bergou, Hanqin Cai, Aritra Dutta. First submitted 2026-10-01. This note analyzes the archived v1. [Versioned PDF](https://arxiv.org/pdf/2610.02199v1) · [Versioned arXiv record](https://arxiv.org/abs/2610.02199v1) · [BY 4.0](https://creativecommons.org/licenses/by/4.0/)

**Method and evidence.** TACO selects a signed, high-magnitude coordinate per column for the update and keeps a small low-precision state. On OPT-13B fine-tuning the paper reports 0.16 GB persistent optimizer state versus 27.7 GB for AdamW8bit, while peak training memory fell from 80.6 to 27.5 GB. Its experiments include short downstream classification tasks. [Figures 3–4, p. 8, and Table 4, p. 22](https://arxiv.org/pdf/2610.02199v1#page=22)

**Limit and lab test.** The persistent-state reduction does not yield the same factor in end-to-end memory. Sequence length and kernel support may dominate a long code-editing run. If full tuning becomes the comparator, benchmark on identical sequence lengths, logging peak unified memory, throughput and compile/test success.
