# [Delta-Based Neural Architecture Search: LLM Fine-Tuning via Code Diffs](https://arxiv.org/abs/2605.04903v1)

Santosh Premi Adhikari, Radu Timofte, Dmitry Ignatov. First submitted 2026-05-06. Reviewed 2605.04903v1 dated 2026-05-06. [arXiv record](https://arxiv.org/abs/2605.04903v1) · [Versioned PDF](https://arxiv.org/pdf/2605.04903v1) · [Version license](http://creativecommons.org/licenses/by/4.0/)

**Method.** Three 7B-class models learn to emit compact unified diffs on existing vision architectures. The pipeline iterates LoRA training, candidate generation, execution, short training and novelty filtering on six datasets. Each proposer generates 1,100 candidates over 22 cycles.

**Finding.** Valid generations reached 75.3% with DeepSeek-Coder, 72.1% with Qwen2.5-Coder and 66.6% with Mistral. On CIFAR-10 the best Qwen delta scored 80.6% first-epoch validation accuracy (Table 3, p. 6).

**Limits.** The 50.6% full-generation reference comes from a different study and candidate mix. Of 60 selected designs, only 43 completed 50 epochs. Qwen’s proxy-to-long-run Spearman correlation was 0.635 on 15 finishers, with two datasets represented (Table 16, p. 18).

**Lab implication.** Randomize diff versus full-file targets for the same base, parent modules, tokens and trials. Count rejected diffs and measure learned generation on unseen parent code. Sample weak and strong candidates for longer evaluation.
