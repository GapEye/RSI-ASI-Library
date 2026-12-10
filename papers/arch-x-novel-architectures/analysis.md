# [From Memorization to Creativity: LLM as a Designer of Novel Neural Architectures](https://arxiv.org/abs/2601.02997v2)

Waleed Khalid, Dmitry Ignatov, Radu Timofte. First submitted 2026-01-06. Reviewed 2601.02997v2 dated 2026-04-16. [arXiv record](https://arxiv.org/abs/2601.02997v2) · [Versioned PDF](https://arxiv.org/pdf/2601.02997v2) · [Version license](http://arxiv.org/licenses/nonexclusive-distrib/1.0/)

**Method.** The authors iteratively LoRA-tune DeepSeek-Coder-7B on existing architecture code plus selected self-generated executable models. Selection requires a validation threshold and low similarity to prior code. Later cycles adapt the sample count.

**Finding.** On CIFAR-10, mean first-epoch accuracy among valid models rose from 28.06% at cycle 1 to 50.99% at cycle 18 and ended at 49.48% at cycle 22. Validity moved from 44.0% to 59.1% to 41.8% at the same checkpoints (Table 3, p. 4).

**Limits.** More rounds and a growing training pool do not establish monotonic improvement. The changing generation budget affects best-of-N comparisons. A first-epoch metric can favor architectures that learn quickly and then plateau.

**Lab implication.** Freeze the number of proposals per generation and report validity alongside scores conditional on validity. Compare a second self-training pass to replaying the same amount of first-round data.
