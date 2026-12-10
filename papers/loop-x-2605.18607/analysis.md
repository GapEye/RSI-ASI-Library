# [Forecasting Downstream Performance of LLMs With Proxy Metrics](https://arxiv.org/abs/2605.18607v1)

Patel, Arkil, Reddy, Siva, Mosbach, Marius and colleagues. First submitted 2026/05/18. Reviewed 2605.18607v1, 31 pages. [Versioned PDF](https://arxiv.org/pdf/2605.18607v1)

**Finding.** Proxies built from token statistics on expert traces achieved mean rank correlation 0.81 with downstream model performance, compared with 0.36 for FineWeb cross-entropy.

**Evidence.** Table 2, p. 6. The authors learn the ranking across tasks and validate by withholding task pairs. A sparse proxy combining three inputs reached 0.78. They also examine corpus ranking and training-time extrapolation.

**Interpretation for the lab.** Causal-design correctness may have a different relation to expert-token probability. Test rank agreement against executed architecture tasks on disjoint data before using a cheaper surrogate to reject proposals.
