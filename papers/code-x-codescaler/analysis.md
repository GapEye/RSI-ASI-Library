# [CodeScaler: Scaling Code LLM Training and Test-Time Inference via Execution-Free Reward Models](https://arxiv.org/abs/2602.17684v1)

Xiao Zhu, Xinyu Zhou, Boyu Zhu, Hanxu Hu, Mingzhe Du, Haotian Zhang et al. First submitted February 4, 2026. Archived as arXiv 2602.17684v1, 27 pages. [Versioned PDF](https://arxiv.org/pdf/2602.17684v1) · [Version record](https://arxiv.org/abs/2602.17684v1)

**Finding.** On five code benchmarks a learned reward trained an 8B base model to 36.82 average, versus 35.00 with binary execution rewards.

**Study and comparison.** CodeScaler learns preferences from verified programs, then scores generated code during RL without executing every rollout. On the DeepCoder training set Qwen3-8B-Base averaged 25.10 before RL, 35.00 with binary execution rewards and 36.82 with CodeScaler. Within that average, MBPP was 75.90 with CodeScaler versus 76.01 with execution (Table 1, PDF p. 6, Avg@8).

**Limit and experiment implication.** The reward model inherits supervision from earlier verified code, and benchmark-level differences vary. A local analogue would rank expensive architecture candidates for measurement. Record rank correlation with real short-training results on independent candidates before allocating compute by that score.
