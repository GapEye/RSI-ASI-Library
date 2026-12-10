# [Recovering Wasted Compute in Autoresearch Agents](https://arxiv.org/abs/2608.10424v2)

Au Kwok Chun, Abhigyan Acherjee, Amrutha Rao, Zaiqian Chen, Kazem Meidani, C. Bayan Bruss, Micah Goldblum. First submitted 2026-08-11. Reviewed 2608.10424v2 dated 2026-10-26. [arXiv record](https://arxiv.org/abs/2608.10424v2) · [Versioned PDF](https://arxiv.org/pdf/2608.10424v2) · [Version license](http://creativecommons.org/licenses/by/4.0/)

**Method.** The authors diagnose where autonomous ML engineering agents waste an experiment budget and vary single components, including targeted debugging help and guidance about hyperparameters.

**Finding.** Across nine MLE-bench competitions and ten seeds, adding a debugging consultant raised AIDE’s valid submissions from 73/90 to 90/90 and golds from 22 to 38. For ML-Master, valid submissions stayed 90/90 while golds rose from 18 to 29 (Table 1, p. 7).

**Limits.** The same intervention can have different effects across harnesses. A consultant adds reasoning compute. A change in medals cannot by itself be attributed to learned proposer weights.

**Lab implication.** Split failures into invalid code, training failure and valid weak designs. Compare a second repair call to an extra independent draft at the same token budget.
