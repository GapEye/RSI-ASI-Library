# [On-Policy Self-Distillation for Reasoning Compression](https://arxiv.org/abs/2603.05433v1)

Hejian Sang, Yuanda Xu, Zhengze Zhou, Ran He, Zhipeng Wang, Jiachen Sun. First submitted 2026-03-05. This note analyzes the archived v1. [Versioned PDF](https://arxiv.org/pdf/2603.05433v1) · [Versioned arXiv record](https://arxiv.org/abs/2603.05433v1) · [BY 4.0](https://creativecommons.org/licenses/by/4.0/)

**Method and evidence.** The student generates traces normally. A teacher copy of the same model receives a concision instruction and scores tokens on those traces. In the archived v1’s 30K-budget evaluation, Qwen3-8B MATH-500 accuracy rises from 77.7 to 86.6 while mean generated length drops from 4,661 to 1,921 tokens. AIME 2025 accuracy instead falls from 62.5 to 57.1. Training used about 13,600 math prompts and eight H200s. [Table 2, p. 8](https://arxiv.org/pdf/2603.05433v1#page=8)

**Limit and lab test.** The math-only setting and 8B+ scale leave open whether compression removes necessary architecture-editing steps. A local analogue could distill shorter *passing* repair traces, with independent patch tests and a matched inference cap. Track both accuracy and emitted tokens so speed cannot mask a regression.
