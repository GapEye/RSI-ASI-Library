# [CodeForge-MA: Execution-Verified Multi-Agent Learning with Language-Conditioned LoRA for Multilingual Code Generation](https://arxiv.org/abs/2610.05481v1)

Zhizhou Gu, Xianting Wu, Siyu Gu, Tian Zhang, Kejian Tong. First submitted October 4, 2026. Archived as arXiv 2610.05481v1, 8 pages. [Versioned PDF](https://arxiv.org/pdf/2610.05481v1) · [Version record](https://arxiv.org/abs/2610.05481v1)

**Finding.** On three code benchmarks the 1.8B model's mean pass@1 rose from 13.6% to 31.0%, with 28.4% after ablating execution-verified RL.

**Study and comparison.** The data pipeline assigns different generation, review, execution and curation roles. The paper combines filtered instruction data with execution feedback and adapter tuning. Table II (PDF p. 7) reports mean pass@1 across HumanEvalSynthesize, HumanEvalFixTests and MBPP for Qwen-1.8B, at 13.6% for the base, 21.9% with Evol-Instruct and 31.0% with the full system. The ablation omitting the data forge scored 21.9%.

**Limit and experiment implication.** The full result bundles changes to data, objectives and adapters. The paper's 70B column uses a composite score and cannot be read as the same small-model pass@1. Compare one training component at a time using exactly the same architecture prompts, grading harness and sampled completions.
