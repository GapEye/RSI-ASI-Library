# [Recursive Self-Editing](https://arxiv.org/abs/2611.29513v1)

**Linghua Zhang and Yunhe Li.** First submitted November 22, 2026. Reviewed v1. [arXiv record](https://arxiv.org/abs/2611.29513v1) · [Versioned PDF](https://arxiv.org/pdf/2611.29513v1)

**What changed.** Qwen3.8-27B inspects its own successes, failures and activations on math problems, writes low-rank tensor edits, and inherits the best edit with positive paired improvement on a 500-problem selection set. Eight candidates compete per generation. A separate set of 500 problems measures transfer. Seven model replicas and a tool GPU supported the run (Algorithm 1, p. 7, Appendix B).

**Result.** Four edits were accepted in five generations. Mean accuracy over four samples rose from 76.30% to 77.75% on the separate test set. The fraction solved at least once in four attempts rose from 82.60% to 84.80%, or 11 more problems out of 500. The selection-set gain was 2.50 points. Round five retained its parent (Table 2, p. 8).

**What remains open.** One model and one math distribution support a narrow inheritance result. Using a common gate each round gives the search repeated opportunities to select noise. The paper does not compare the original and improved editors on the *same fresh target* at equal cost. In our trial, give both editors the same unmodified target decoder, edit budget and unseen tasks. An advantage there would measure improved editing ability. Direct weight editing at 27B is a separate, higher-cost research question.
