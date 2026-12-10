# [Toward Autonomous Long-Horizon Engineering for ML Research](https://arxiv.org/abs/2604.13018v2)

Guoxin Chen and colleagues. First submitted 2026-04-14. Reviewed 2604.13018v2 dated 2026-05-26. [arXiv record](https://arxiv.org/abs/2604.13018v2) · [Versioned PDF](https://arxiv.org/pdf/2604.13018v2) · [Version license](http://creativecommons.org/licenses/by/4.0/)

**Method.** AiScientist uses a shared filesystem protocol for plans, code, experiment records and conclusions so that roles can coordinate long-horizon ML research. Matched comparisons use the same Gemini or GLM backbone with simpler harnesses.

**Finding.** On full PaperBench the reported gain over the strongest matched baseline was 9.92 points with Gemini-3-Flash and 11.15 with GLM-5 (Table 1 and §4.2, p. 7). Appendix Table 3 documents what each role writes and reads.

**Limits.** PaperBench scores research reproduction using a grading rubric. Gains can arise from persistent records, role separation or resource allocation together, without learning new proposer weights.

**Lab implication.** Keep each patch, parent, verifier output and checkpoint in an experiment ledger. Compare a frozen coder with and without this history before crediting an adapter with across-round learning.
