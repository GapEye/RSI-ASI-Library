# [TLoRA: Task-aware Low Rank Adaptation of Large Language Models](https://arxiv.org/abs/2604.18124v1)

Weicheng Lin, Yi Zhang, Jiawei Dang, Liang-Jie Zhang. First submitted 2026-04-20. This note analyzes the archived v1. [Versioned PDF](https://arxiv.org/pdf/2604.18124v1) · [Versioned arXiv record](https://arxiv.org/abs/2604.18124v1) · [BY 4.0](https://creativecommons.org/licenses/by/4.0/)

**Method and evidence.** Shenzhen University’s TLoRA initializes the input-side factor using the weight matrix and task-activation covariance, freezes that factor and allocates layer ranks using sensitivity. For Llama-2-7B, TLoRA reports HumanEval 23.50 and MBPP 40.20, compared with 20.70 and 35.70 for regular LoRA. The reported trainable count is 171.71M averaged across three tasks, versus 319.81M for LoRA. [Table 3, p. 7](https://arxiv.org/pdf/2604.18124v1#page=7)

**Limit and lab test.** These code-generation tasks test standalone functions. Calibration uses task data and costs a decomposition before training. Compare TLoRA with a conventional LoRA at equal trainable count on a train-only calibration pool, then score architecture changes by independent execution.

The conference version appeared in the ACL 2026 main proceedings. [ACL Anthology](https://aclanthology.org/2026.acl-long.1348/) · [Authors’ implementation](https://github.com/Rambo-Yi/TLora)
