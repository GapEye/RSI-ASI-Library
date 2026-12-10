# [Training Versatile Coding Agents in Synthetic Environments](https://arxiv.org/abs/2512.12216v1)

Yiqi Zhu, Apurva Gandhi, Graham Neubig. First submitted December 13, 2025. Archived as arXiv 2512.12216v1, 37 pages. [Versioned PDF](https://arxiv.org/pdf/2512.12216v1) · [Version record](https://arxiv.org/abs/2512.12216v1)

**Finding.** 704 synthetic trajectories took a 7B coder from 1.8% to 17.0% resolved on SWE-bench Verified.

**Study and comparison.** SWE-Playground constructs synthetic software projects and derives distinct training tasks for repair, test generation and feature implementation. On SWE-bench Verified, Qwen2.5-Coder-7B rose from 1.8% to 17.0% resolved, and empty patches fell from 45.8% to 6.4%, after training on 704 mixed trajectories. The R2E-Gym-7B comparator reached 19.0% using 3.3k examples (Table 1, PDF p. 6).

**Limit and experiment implication.** The environments and traces are synthetic, so this measures transfer from generated work into software engineering, not autonomous improvement of a research model. Generate small architecture projects with executable requirements and measure whether the student starts producing applicable, correct diffs on an independently authored repository.
