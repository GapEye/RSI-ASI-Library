# [Procedural Knowledge Is Not Low-Rank: Why LoRA Fails to Internalize Multi-Step Procedures](https://arxiv.org/abs/2607.21612v1)

Simon Dennis, Kevin Shabahang, Hao Guo, Rivaan Patil. First submitted 2026-05-23. This note analyzes the archived v1. [Versioned PDF](https://arxiv.org/pdf/2607.21612v1) · [Versioned arXiv record](https://arxiv.org/abs/2607.21612v1) · [BY 4.0](https://creativecommons.org/licenses/by/4.0/)

**Method and evidence.** The authors compare full tuning with all-linear-layer LoRA on branching customer-service workflows. On the 14-node travel task a 3.1B full tune scores 4.11 on judged task success. Ranks 16, 32, 64 and 128 score 2.50, 2.54, 2.44 and 2.10, respectively, across 200 conversations per condition. The full weight updates spread across many singular directions. The paper reports related gaps for two 8B tasks. [Tables 1–3, pp. 4–6](https://arxiv.org/pdf/2607.21612v1#page=4)

**Limit and lab test.** A model judge scores dialogue trajectories, and the adapter learning-rate schedule constrains interpretation. In module-editing tasks, use an executable measure of whether all required edits were made. Include a short full-tune control on a smaller backbone if high-rank LoRA plateaus.
