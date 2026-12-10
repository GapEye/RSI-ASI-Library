# [AutoResearch at Production Scale: Failure Modes and a Multi-Agent Framework](https://arxiv.org/abs/2609.30541v1)

Aparajith Chandran, Juwon Kim, Saurav Jha, Pablo Castells, Florian Hottier. First submitted 2026-09-24. Reviewed 2609.30541v1 dated 2026-09-24. [arXiv record](https://arxiv.org/abs/2609.30541v1) · [Versioned PDF](https://arxiv.org/pdf/2609.30541v1) · [Version license](http://arxiv.org/licenses/nonexclusive-distrib/1.0/)

**Method.** Two production recommendation teams applied iterative modification of training code and documented failure modes over twelve weeks. A researcher, code fixer and critic shared experiment records, with human guidance in one of the systems.

**Finding.** In System A the best Recall@6 reached 6.90%, versus 3.79% for the hand-tuned baseline and 5.48% for the researcher-plus-fixer configuration without the critic (pp. 6–7, Fig. 2 and staged comparison).

**Limits.** This is a production case study. The campaigns differ in accumulated experience and the systems use proprietary data. A peak observed over repeated proposals is an optimistic estimate of expected gain.

**Lab implication.** Reserve an untouched confirmation split. For architecture search, capture a baseline rerun alongside the winning patch and compare any critic-assisted loop to the same number of extra attempts.
