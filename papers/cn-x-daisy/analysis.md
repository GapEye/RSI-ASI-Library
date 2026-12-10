# [DAiSy: Online Data Selection by Adaptive Utility Estimation for LLM Pretraining](https://arxiv.org/abs/2611.32294v1)

Simin Fan, Martin Jaggi. First submitted 2026-11-24. This note analyzes the archived v1. [Versioned PDF](https://arxiv.org/pdf/2611.32294v1) · [Versioned arXiv record](https://arxiv.org/abs/2611.32294v1) · [arXiv distribution license](https://arxiv.org/licenses/nonexclusive-distrib/1.0/)

**Method and evidence.** DAiSy uses a linear predictor of gradient-based data utility over frozen document embeddings. It refreshes the predictor using gradients available from regular training steps. For 124M pretraining on H200, the candidate-pool setting λ=4 takes 0.1183 s/step and peaks at 21.2 GiB, versus 0.1012 s/step and 16.2 GiB for uniform training. At this setting it improves downstream loss over uniform selection in the paper’s benchmark-targeted run. [Table 1, p. 8, and Table 4, p. 21](https://arxiv.org/pdf/2611.32294v1#page=21)

**Limit and lab test.** These are pretraining corpus results. A selector’s development targets can create leakage if final tasks are used as utility anchors. Fit a simple selector using training-only patch features, compare against frozen similarity scores and count selector time in the budget.
