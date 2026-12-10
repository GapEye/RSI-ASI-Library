# [Experience-Handoff Reinforcement Learning for Recursive Self-Improvement](https://arxiv.org/abs/2611.16409v1)

Kim, Doyoung, Jeon, Byeongguk, Zhang, Kailin and colleagues. First submitted 2026/11/12. Reviewed 2611.16409v1, 47 pages. [Versioned PDF](https://arxiv.org/pdf/2611.16409v1)

**Finding.** At equal training compute with three actor episodes, the 0.6B model scored 0.987 on MBPP using ACE-RL and 0.820 using GRPO in the same harness.

**Evidence.** Table 2, p. 7. The same model learns to act, reflect and curate a task-local playbook, using later rollouts to score what was handed off. On the 4B MiniSWEBench setting its mean was 0.340 versus 0.260.

**Interpretation for the lab.** These are multi-episode rewards. They do not predict first-draft quality. Compare the ability to repair a failed architecture patch in three attempts alongside the identical checkpoint’s first attempt.
