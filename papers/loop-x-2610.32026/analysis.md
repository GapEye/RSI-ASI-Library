# [RSI-Opt: Recursive Self-Improvement Optimizer Agents For Model Training](https://arxiv.org/abs/2610.32026v1)

Lu, Binghang, Sun, Yige, Lin, Guang. First submitted 2026/10/23. Reviewed 2610.32026v1, 19 pages. [Versioned PDF](https://arxiv.org/pdf/2610.32026v1)

**Finding.** Evolving an optimizer playbook moved GPT-5.5’s held-out summary from −0.36 to +3.11 standardized units. For Opus 5.5 the held-out summary fell from +5.22 to +4.87.

**Evidence.** Table 3, p. 10. A meta-agent revises optimizer procedures across runs. Fresh-seed evaluation includes ML and differential-equation tasks. Each reported summary aggregates standardized metrics.

**Interpretation for the lab.** The standardization depends on each static baseline’s variance, and results are proposer-dependent. Retain raw loss by task, compare an adaptive recipe with a tuned fixed one, and repeat using another coder.
