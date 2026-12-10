# [GraphIR: Architecture-Level Search States for LLM-Guided Neural Architecture Evolution](https://arxiv.org/abs/2608.01633v1)

Zhen Liu, Wanqi Zhou, Shuanghao Bai, Yuhan Liu, Jinjun Wang, Jingwen Fu. First submitted 2026-08-03. Reviewed 2608.01633v1 dated 2026-08-03. [arXiv record](https://arxiv.org/abs/2608.01633v1) · [Versioned PDF](https://arxiv.org/pdf/2608.01633v1) · [Version license](http://arxiv.org/licenses/nonexclusive-distrib/1.0/)

**Method.** GraphIR adds an architecture-oriented representation of module interfaces and dependencies to the source code shown to an evolutionary coding agent. The authors test whether this improves reasoning about code and downstream architecture search.

**Finding.** On NAS-Dependency, mean diagnostic score was 0.5040 with GraphIR versus 0.4060 with code alone. In a separate experiment, an architecture evolved on depth-first search transferred to the other 29 CLRS tasks at 89.03% average accuracy versus 63.73% for OpenEvolve (Tables 1–2, p. 5).

**Limits.** The diagnostic comes from one CNN search setting. CLRS transfer concerns the discovered target architecture. It does not demonstrate a stronger coder checkpoint.

**Lab implication.** Serialize named inputs, outputs, tensor shapes and dependencies for the current module. Ablate this extra context against raw code with a matched prompt-token budget.
