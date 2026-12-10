# [Language Models Can Rewrite Their Own Weights](https://arxiv.org/abs/2611.21885v3)

Fan, Jiajun, He, Neil, Yang, Changyi and colleagues. First submitted 2026/11/16. Reviewed 2611.21885v3, 63 pages. [Versioned PDF](https://arxiv.org/pdf/2611.21885v3)

**Finding.** A 27B model’s own weight rewrite gained 6.6 points on 490 held-out problems in the second protocol. It submitted three edits across eight sessions.

**Evidence.** §3.6, p. 15 and Table 13, p. 62. The largest change uniformly increased a time-step bias in linear attention. Fewer answers hit the generation limit. Withdrawal was available to the editor.

**Interpretation for the lab.** This is an inference-time weight edit with a budget-sensitive mechanism. Keep output length and decoding fixed, report truncation, and retest with a larger cap before attributing an architecture gain to reasoning.
