# [AIRS-Bench: a Suite of Tasks for Frontier AI Research Science Agents](https://arxiv.org/abs/2602.06855v3)

Alisia Lupidi and colleagues. First submitted 2026-02-06. Reviewed 2602.06855v3 dated 2026-02-16. [arXiv record](https://arxiv.org/abs/2602.06855v3) · [Versioned PDF](https://arxiv.org/pdf/2602.06855v3) · [Version license](http://creativecommons.org/licenses/by-nc-sa/4.0/)

**Method.** AIRS-Bench expresses research tasks as a problem, dataset, evaluation metric and isolated scoring code. It benchmarks one-shot, greedy and ReAct scaffolds against published human research results across disparate tasks.

**Finding.** The greedy gpt-oss-20b configuration received median Elo 1116 versus 789 for the one-shot configuration using the same backbone. The human reference was 1674 (Fig. 11, p. 15).

**Limits.** Elo is relative to opponents and a heterogeneous set of tasks. Greedy and one-shot modes use different experiment opportunities. A scaffold difference cannot be read as a checkpoint gain.

**Lab implication.** Mirror the separation of task specification and isolated scorer. Use both first-attempt success and best of a fixed number of attempts when comparing coder checkpoints.
