# [Follow the Features: SAE Feature-Guided Data-Efficient Instruction-Tuning of Large Language Models](https://arxiv.org/abs/2611.04085v1)

Ryan Swift, Konstantinos Psounis. First submitted 2026-11-02. This note analyzes the archived v1. [Versioned PDF](https://arxiv.org/pdf/2611.04085v1) · [Versioned arXiv record](https://arxiv.org/abs/2611.04085v1) · [BY 4.0](https://creativecommons.org/licenses/by/4.0/)

**Method and evidence.** Follow the Features ranks sparse autoencoder activations and selects a small set of prompts that express them. With 100 Alpaca examples at 256 tokens and Qwen3-8B, the paper’s combined score rises from 18.92 for full data to 20.51. The standalone leaderboard score falls from 42.58 to 41.17, and the competing GRAPE selector achieves a higher combined score of 22.61 in this setting. [Tables 1–2, p. 6](https://arxiv.org/pdf/2611.04085v1#page=6)

**Limit and lab test.** Short prompts and a harmonic mean of conversational win rate and general benchmarks give limited evidence on long code edits. Include a low-cost random and cluster-balanced subset first. If using learned features, publish each raw outcome in addition to any combined score.
