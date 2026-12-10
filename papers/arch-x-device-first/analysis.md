# [Device-First Feedback: Toward Mobile-Native LLM-Driven Neural Architecture Search](https://arxiv.org/abs/2608.00078v1)

Saif U Din, Muhammad Ahsan Hussain, Radu Timofte, Dmitry Ignatov. First submitted 2026-07-29. Reviewed 2608.00078v1 dated 2026-07-29. [arXiv record](https://arxiv.org/abs/2608.00078v1) · [Versioned PDF](https://arxiv.org/pdf/2608.00078v1) · [Version license](http://arxiv.org/licenses/nonexclusive-distrib/1.0/)

**Method.** The authors QLoRA-tune a generator of CNN code. A proposed model must run on a GPU, export to INT8 and satisfy a composite on-device score before its example can be admitted to future tuning. The same protocol was tested on two datasets and one Samsung tablet.

**Finding.** On CIFAR-10, peak mobile score reached 25.6 times the initial value at cycle 1. On CIFAR-100 the best score remained the cycle-0 value across cycles 0–6 (Table 2, p. 5).

**Limits.** Twenty proposals per cycle and one search seed on one device limit the estimate. The 25.6× is a composite deployment score, not a latency reduction. Later GPU accuracy improvements could fail the device gate.

**Lab implication.** Define a minimum quality floor in addition to a measured GB10 latency budget. Log how many useful training examples survive each gate and whether a second generation runs out of examples.
