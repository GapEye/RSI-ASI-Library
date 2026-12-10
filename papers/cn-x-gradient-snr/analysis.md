# [Uncertainty-Aware Gradient Signal-to-Noise Data Selection for Instruction Tuning](https://arxiv.org/abs/2601.13697v1)

Zhihang Yuan, Chengyu Yue, Long Huang, Litu Ou, Lei Shi. First submitted 2026-01-20. This note analyzes the archived v1. [Versioned PDF](https://arxiv.org/pdf/2601.13697v1) · [Versioned arXiv record](https://arxiv.org/abs/2601.13697v1) · [arXiv distribution license](https://arxiv.org/licenses/nonexclusive-distrib/1.0/)

**Method and evidence.** This Alibaba Cloud / University of Edinburgh study uses a GPT-2 proxy with multiple LoRA adapters to estimate signal and disagreement in per-example gradients. On 10% of Alpaca with Llama-2-13B LoRA, the authors’ pairwise winning score is 1.20 versus 0.99 for random selection and 1.00 for all data. In a separate full-tune human evaluation, the 10%-data model won 44, tied 19 and lost 37 of 100 Alpaca comparisons against full data. [Table 1 and §5.3, p. 7](https://arxiv.org/pdf/2601.13697v1#page=7)

**Limit and lab test.** The winning score is a normalized preference statistic rather than an executable task pass rate. A small-code analogue can rank traces by gradient agreement, then compare against selecting for verifier success and architectural diversity on equal tokens. Track the cost of fitting the proxy.
