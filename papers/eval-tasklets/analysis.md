# [Tasklets](https://arxiv.org/abs/2611.27607v1)

**Zayd M. K. Zuhri, Munachiso S. Nwadike, Kentaro Inui and Alham Fikri Aji.** First submitted November 20, 2026. Reviewed v1. [arXiv record](https://arxiv.org/abs/2611.27607v1) · [Versioned PDF](https://arxiv.org/pdf/2611.27607v1) · [Authors’ implementation](https://github.com/zaydzuhri/flame/tree/tasklets)

**Question.** Which computations can a sequence mixer learn under a small, controlled training budget? The authors compare 24 architectures on 16 synthetic tasks. They fit a model for each task, sweep three learning rates and select by validation loss. Figure 2 reports accuracy on 3,000 held-out examples per task. Most tasks require the entire answer sequence to match. Three use token-level accuracy (§4.2, p. 8).

**Result.** The ordinary Transformer scores 1.00 on multi-query recall and 0.01 on modular addition. The LSTM scores 0 and 1.00 respectively (Fig. 2, p. 7). A patch judged solely by recall could discard a working state-tracking mechanism. The models have roughly 150k–200k parameters. A run averaged seven minutes on an RTX 4090. The 1,152-run grid consumed about 134 GPU-hours (p. 8).

**Limits and local use.** Every synthetic test uses the training format. A model with short-sequence recall can still have poor language loss, slower kernels or poor length generalization. Use one recall probe and one state-tracking probe as diagnostics, keep their scores separate, and choose learning rates on development examples. Confirm any gain on text and on fresh seeds. Record GB10 time directly.
