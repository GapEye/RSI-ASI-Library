# [RRSI: Regularized Recursive Self-Improvement of Agent Harnesses](https://arxiv.org/abs/2609.24972v3)

Xia, Peng, Han, Rujun, Wang, Zifeng and colleagues. First submitted 2026/09/21. Reviewed 2609.24972v3, 27 pages. [Versioned PDF](https://arxiv.org/pdf/2609.24972v3)

**Finding.** Across three out-of-distribution workspace benchmarks, RRSI averaged 43.6 versus 40.3 for unregularized evolution while using 2.42 million versus 3.80 million policy tokens per trial.

**Evidence.** Table 2, p. 9. The table averages JobBench, GDPval and APEX-Agents. The proposer limits bundled edits as the search proceeds. A critic checks for benchmark-specific changes and a pruning step removes low-value or costly modifications.

**Interpretation for the lab.** The mean combines three workspace tasks and the policy-token measure excludes the cost of evolving the harness. Archive the simple one-change patches separately and charge both proposal tokens and review cost when comparing against an unconstrained coder.
