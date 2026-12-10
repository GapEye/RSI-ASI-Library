# [Entropy-Aware On-Policy Distillation of Language Models](https://arxiv.org/abs/2603.07079v1)

Woogyeol Jin, Taywon Min, Yongjin Yang, Swanand Ravindra Kadhe, Yi Zhou, Dennis Wei, Nathalie Baracaldo, Kimin Lee. First submitted 2026-03-07. This note analyzes the archived v1. [Versioned PDF](https://arxiv.org/pdf/2603.07079v1) · [Versioned arXiv record](https://arxiv.org/abs/2603.07079v1) · [arXiv distribution license](https://arxiv.org/licenses/nonexclusive-distrib/1.0/)

**Method and evidence.** The authors add a forward-KL term where teacher uncertainty is high to preserve multiple plausible next tokens on student trajectories. Across six math benchmarks the reported average pass@8 gains over the paper’s baseline on-policy comparison are 1.37, 2.39 and 5.05 points for Qwen3 0.6B, 1.7B and 4B, respectively. The token-distribution analysis examines where this additional supervision changes diversity. [Table 2 and Figure 2, p. 6](https://arxiv.org/pdf/2603.07079v1#page=6)

**Limit and lab test.** Access to teacher probabilities is required, and pass@8 gives the student eight chances. An architecture task may admit several correct implementations. Compare diverse versus duplicate passing patches as well as first-draw correctness at the same sampling temperature and token budget.
