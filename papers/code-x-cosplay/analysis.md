# [CoSPlay: Cooperative Self-Play at Test-Time with Self-Generated Code and Unit Test](https://arxiv.org/abs/2605.23491v1)

Zhangyi Hu, Chenhui Liu, Tian Huang, Jindong Li, Yang Yang, Jiemin Wu et al. First submitted May 22, 2026. Archived as arXiv 2605.23491v1, 66 pages. [Versioned PDF](https://arxiv.org/pdf/2605.23491v1) · [Version record](https://arxiv.org/abs/2605.23491v1)

**Finding.** On the authors’ pooled coding benchmarks, inference-only code/test co-refinement raised 7B best-of-16 selection accuracy from 22.1% to 33.2%.

**Study and comparison.** The frozen model proposes several implementations and unit tests. It uses their execution matrix to repair or replace weak candidates and breaks ties using agreement on outputs. Table 1 (PDF p. 6) reports Qwen2.5-7B-Instruct's dataset-weighted best-of-16 accuracy rising from 22.1% to 33.2%, with generated-test accuracy rising from 14.6% to 78.3%.

**Limit and experiment implication.** Both processes consume inference tokens, and mutual agreement can preserve a shared mistake. Compare a tuned solver against this frozen-model style of selection at an equal sampling budget. Preserve external reference tests for final scoring.
