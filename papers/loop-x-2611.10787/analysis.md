# [Trustworthy Recursive Self-Improvement with Statistical Guarantees](https://arxiv.org/abs/2611.10787v1)

Gao, Zihe, Qi, Zhengling, Cui, Yifan. First submitted 2026/11/07. Reviewed 2611.10787v1, 44 pages. [Versioned PDF](https://arxiv.org/pdf/2611.10787v1)

**Finding.** Across the evaluated settings the authors report inferior updates among accepted updates falling from 45.59% with greedy selection to 2.78% with statistical gating.

**Evidence.** The authors report the six-setting average on pp. 1–2 and the per-setting measures in Table 1, p. 8. TRUST uses an online sequence of noninferiority tests when accepting harness changes. Stricter gates also forgo gains in some settings. On DeepSeek/DROP the greedy final gain exceeds TRUST’s.

**Interpretation for the lab.** Its guarantees depend on assumptions about the evaluation data. Never use the untouched final test as a reusable gate. Allocate selection batches in advance and record every rejected update as part of search cost.
