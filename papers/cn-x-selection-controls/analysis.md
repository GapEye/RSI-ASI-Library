# [A Critical Look at Targeted Instruction Selection: Disentangling What Matters (and What Doesn't)](https://arxiv.org/abs/2602.14696v1)

Nihal V. Nayak, Paula Rodriguez-Diaz, Neha Hulkund, Sara Beery, David Alvarez-Melis. First submitted 2026-02-16. This note analyzes the archived v1. [Versioned PDF](https://arxiv.org/pdf/2602.14696v1) · [Versioned arXiv record](https://arxiv.org/abs/2602.14696v1) · [arXiv distribution license](https://arxiv.org/licenses/nonexclusive-distrib/1.0/)

**Method and evidence.** The authors decouple how instructions are represented from how a subset is chosen. On Llama-2-7B they compare subset sizes from 500 to 10,000 at fixed selection algorithm and report downstream results across three seeds. Gradient representations with greedy round-robin selection generally perform well in small budgets. The gradient variant with the best results varies by task, and random selection is competitive on Codex at larger budgets. [Figures 4–5, p. 5, and Table 2, p. 15](https://arxiv.org/pdf/2602.14696v1#page=5)

**Limit and lab test.** Results assume a representative query set for steering selection. Use one development pool to choose examples and a disjoint final architecture-family test. Sweep two training-set sizes before investing in gradient-based ranking. [Authors’ code](https://github.com/dcml-lab/targeted-instruction-selection)
