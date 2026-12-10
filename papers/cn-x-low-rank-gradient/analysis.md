# [Optimal low-rank stochastic gradient estimation for LLM training](https://arxiv.org/abs/2603.20632v1)

Zehao Li, Tao Ren, Zishi Zhang, Xi Chen, Yijie Peng. First submitted 2026-03-21. This note analyzes the archived v1. [Versioned PDF](https://arxiv.org/pdf/2603.20632v1) · [Versioned arXiv record](https://arxiv.org/abs/2603.20632v1) · [arXiv distribution license](https://arxiv.org/licenses/nonexclusive-distrib/1.0/)

**Method and evidence.** The Peking University / NYU study derives an unbiased randomized low-rank gradient estimator and evaluates the memory tradeoff of its projection strategy. On RoBERTa-large, reported peak GPU memory was 3.83 GB for LowRank-LR, 5.49 GB for the unprojected LR estimator, and 16.7 GB for full backpropagation. The paper also tests autoregressive pretraining at 20M, 60M and 100M. [Table 2, p. 32](https://arxiv.org/pdf/2603.20632v1#page=32)

**Limit and lab test.** Encoder fine-tuning memory and tiny decoder pretraining are different operating points. The estimator introduces variance and update-frequency choices. A 20M child offers a local test of whether a cheaper gradient gives the same ranking among competing architecture edits under a fixed token budget.
