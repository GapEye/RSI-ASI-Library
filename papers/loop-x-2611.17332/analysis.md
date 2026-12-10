# [ArchSpace: Recording, Reviewing, and Referencing LLM Architecture Research](https://arxiv.org/abs/2611.17332v2)

Wang, Jie, Zhu, Tong, Kuang, Jiahao and colleagues. First submitted 2026/11/12. Reviewed 2611.17332v2, 36 pages. [Versioned PDF](https://arxiv.org/pdf/2611.17332v2)

**Finding.** ArchSpace’s two architecture scaling laws averaged 0.32% absolute percentage error on four extrapolation runs beyond the largest swept compute budget.

**Evidence.** Table 4, p. 8. Frozen coefficients predicted loss for Qwen3.5 and OLMo3 ladders, including two models above their swept size range. Tables 1–3 document the fitted terms and in-sweep errors.

**Interpretation for the lab.** An accurate curve for two tuned baselines does not validate a new sequence mixer. Calibrate our proxy by comparing several controls and candidates at two sizes before extrapolating a winner.
