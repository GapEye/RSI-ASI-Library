# [SDO: Structure-Aware Data Organization for Efficient LLM Post-Training](https://arxiv.org/abs/2607.27273v1)

Jinliang Gao, Ning Yang, Hai Wang, Baili Xiao, Pin Lyu. First submitted 2026-07-29. This note analyzes the archived v1. [Versioned PDF](https://arxiv.org/pdf/2607.27273v1) · [Versioned arXiv record](https://arxiv.org/abs/2607.27273v1) · [arXiv distribution license](https://arxiv.org/licenses/nonexclusive-distrib/1.0/)

**Method and evidence.** This Chinese Academy of Sciences / National University of Defense Technology study forms batches from neighboring frozen embeddings and discounts examples that have already received high exposure. On GSM8K with GRPO, mean accuracy rises from 76.24% to 78.09% at the mid-run comparison and from 82.41% to 82.89% at the end. In the SFT setting the final UltraFeedback loss is essentially unchanged at 1.096 versus 1.095. [Table 1, p. 6, and Table 4, p. 7](https://arxiv.org/pdf/2607.27273v1#page=6)

**Limit and lab test.** The benefit depends on when the run is scored and the training objective. For a short repair SFT run try grouping examples by architecture operation with an exposure cap, log all scores at fixed token checkpoints and retain shuffled batches as a control.
