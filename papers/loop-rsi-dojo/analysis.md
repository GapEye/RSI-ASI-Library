# [Training LLM Agents to Automate LLM Post-Training with RSI-Dojo](https://arxiv.org/abs/2611.03698v2)

**Shuzheng Gao and colleagues.** First submitted October 29, 2026. Reviewed v2, November 9. [arXiv record](https://arxiv.org/abs/2611.03698v2) · [Versioned PDF](https://arxiv.org/pdf/2611.03698v2) · [Project](https://shuzhenggao.github.io/rsidojo/) · [Training data](https://huggingface.co/datasets/szgao/RSI-Dojo)

**Training signal.** The authors constructed 281 executable training environments. They filtered frontier-model sessions for sound procedure and improvement of the target model. Splitting 324 retained sessions yielded 1,240 trajectories for supervised tuning (pp. 4–6). This is a two-model experiment. The scientist is trained to improve a separate target checkpoint.

**Result.** On PostTrainBench, training the 9B scientist raised its score from 7.72 to 16.46. It produced a successful training run in 24 of 28 settings, up from 10, and improved the submitted target in 15 settings, up from one. The 35B-A3B scientist rose from 13.08 to 29.95. On the Lite ablation the larger model scored 53.29 with both filters, 30.66 with behavior filtering alone and 26.13 with outcome filtering alone (Tables 1–3, pp. 7–8).

**Interpretation.** A good architecture-coding demonstration should contain a reproducible patch, a valid training run and evidence for the change. The aggregate benchmark floors regressions at the base score. Record signed deltas locally. The training data came from stronger teachers, the smallest scientist was 9B, and skill at post-training leaves open skill at structural design. The local 1.5B adaptation needs its own baseline.
