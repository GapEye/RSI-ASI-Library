# [A-Train: Agentic End-to-End Optimization for Efficient ML Training](https://arxiv.org/abs/2611.35680v1)

Hao (Mark) Chen, Jiakun Fan, Dongsheng Yang, Neiwen Ling, Yufa Zhou, Yuxuan Xia, Hongxiang Fan and Qing Xiao. First submitted and reviewed as v1, 26 November 2026. [arXiv record](https://arxiv.org/abs/2611.35680v1) · [Archived paper](paper.pdf) · [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)

**Question and method.** Can a coding agent produce a reusable trainer that reaches a reference quality level sooner? Claude Code edits the learning algorithm and systems implementation over roughly 20 agent-hours per search. The evaluator controls recipe refitting and hides validation examples and traces. It compares excess loss to the same original reference at every step so that small allowed regressions cannot accumulate (pp. 3–6, Appendix A.1).

**Finding.** On the held-out code dataset for Qwen3-1.7B on an 80 GB HBM3 GPU, the optimized trainer finished in 229 s. Tuned PyTorch took 3,224 s and tuned torchtitan took 803 s, or 14.10× and 3.51× respectively (pp. 7–8, Fig. 4). The paper attributes the result in part to packing and fewer steps after recipe refitting. Benchmarking throughput alone would miss both effects. Across six searches, verification consumed 99 GPU-hours and 12 CPU-hours (Fig. 9, p. 12).

**Limits.** GPU speedups depend on hardware, data distribution, packing and baseline. An attempted transfer to a 32 GB GPU hit an out-of-memory error, and transferring to a hybrid model exposed state leakage when packing (Fig. 7, p. 9). These results measure target model loss and trainer efficiency. A held-out correctness benchmark is needed to establish coding skill in the proposer. The paper gives implementation detail in Appendix A, but the arXiv record does not identify a project repository.

**Lab implication.** Record time to a prespecified target and total compute spent finding the patch. Anchor comparisons to the same immutable baseline. Test packed versus separate examples for equivalent outputs and gradients with variable lengths. Rebuild and remeasure selected changes on GB10 before extrapolating to a B300 run.
