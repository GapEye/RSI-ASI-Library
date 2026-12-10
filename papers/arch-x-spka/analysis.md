# [Structured Progressive Knowledge Activation for LLM-Driven Neural Architecture Search](https://arxiv.org/abs/2605.04057v3)

Zhen Liu, Yuhan Liu, Jinjun Wang, Wei Song, Jianyi Liu, Jingwen Fu. First submitted 2026-04-10. Reviewed 2605.04057v3 dated 2026-06-30. [arXiv record](https://arxiv.org/abs/2605.04057v3) · [Versioned PDF](https://arxiv.org/pdf/2605.04057v3) · [Version license](http://arxiv.org/licenses/nonexclusive-distrib/1.0/)

**Method.** SPARK alternates structured architecture edits that isolate the operator choice from the action applied to it. The search evaluates algorithmic generalization on CLRS graph tasks, where different structures can have similar parameter budgets.

**Finding.** Across a representative ten-task subset, mean out-of-distribution accuracy was 83.92% for SPARK, 72.58% for its one-iteration version and 68.30% for OpenEvolve. Average architecture MACs were 453K for SPARK versus 450K for the reference (Table 1, p. 6).

**Limits.** These are graph-algorithm tasks and the table covers a selected subset. Similar per-example MACs do not equalize total search cost across methods.

**Lab implication.** Require the proposer to identify one intended architectural change. Compare single-factor edits against free revisions with the same proposal and verification budgets.
