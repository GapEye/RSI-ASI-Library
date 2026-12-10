# [Agent^2 RL-Bench: Can LLM Agents Engineer Agentic RL Post-Training?](https://arxiv.org/abs/2604.10547v3)

Wanyi Chen and colleagues. First submitted 2026-04-12. Reviewed 2604.10547v3 dated 2026-11-19. [arXiv record](https://arxiv.org/abs/2604.10547v3) · [Versioned PDF](https://arxiv.org/pdf/2604.10547v3) · [Version license](http://creativecommons.org/licenses/by-nc-sa/4.0/)

**Method.** Agent² RL-Bench asks a coding agent to actually train and submit a model on six tasks ranging from static rewards to interactive online RL. The benchmark distinguishes the driver LLM, coding harness and target model being trained.

**Finding.** With a 12-hour budget and a Qwen2.5-7B-Instruct target, GPT-5.4 under OpenCode delivered a mean six-task improvement of +4.05 percentage points. Under OpenHands the same driver achieved −3.31 points (Table 2, p. 6, means over four runs).

**Limits.** The metric averages unlike tasks. Individual runs may use different optimization methods, and success can depend on the interaction between scaffolding and driver.

**Lab implication.** Give the frozen baseline and tuned proposer identical tools and retry limits. Score a trained target artifact independently, then also test proposer checkpoint skill directly.
