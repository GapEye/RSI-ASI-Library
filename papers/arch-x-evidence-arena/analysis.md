# [AutoResearch Arena: An Evidence-Linked Benchmark for Auto-research Agents](https://arxiv.org/abs/2612.10395v1)

Jianbiao He, Dawei Wang, Ruofeng Yang, Haoyuan Hu, Mengru Wang, Haifeng Bai, Lei Yang, Linyi Yang. First submitted 2026-12-07. Reviewed 2612.10395v1 dated 2026-12-07. [arXiv record](https://arxiv.org/abs/2612.10395v1) · [Versioned PDF](https://arxiv.org/pdf/2612.10395v1) · [Version license](http://creativecommons.org/licenses/by-nc-sa/4.0/)

**Method.** The December AutoResearch Arena records artifacts, execution logs and the supporting evidence for research claims across five tasks, four from scratch and one with starter code. Native frameworks retain their own workflows.

**Finding.** Of 140 framework/model/task conditions, 125 yielded valid task scores. An audit identified a reported sensitivity claim without supporting data and an estimator change with no logged retest (abstract, p. 1, and §4.3 onward).

**Limits.** The authors explicitly permit different budgets, retry limits and software versions in the completion-oriented protocol (§4.3, p. 8). This makes it a model for auditing evidence but limits direct efficiency comparisons.

**Lab implication.** Hash the evaluated patch and reject results that name a different artifact. Store a run record for every metric and require a fresh final evaluation after any change.
