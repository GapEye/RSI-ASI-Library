# [OPTScientist: Multi-Agent Discovery of Typed Optimizer Programs for Transformer Pretraining](https://arxiv.org/abs/2607.20486v1)

Zhongzheng Li, Tiancan Feng, Wenhao Li, Qingsong Ran, Shikun Feng, Xiaoyuan Zhang, Yue Wang, Xiaoguang Zhao. First submitted 2026-06-02. Reviewed 2607.20486v1 dated 2026-06-02. [arXiv record](https://arxiv.org/abs/2607.20486v1) · [Versioned PDF](https://arxiv.org/pdf/2607.20486v1) · [Version license](http://creativecommons.org/licenses/by/4.0/)

**Method.** OPTScientist uses multiple LLM roles to propose typed optimizer programs and screens candidates with short language-model runs before evaluating survivors in a native nanochat training configuration.

**Finding.** For a 1.099B model trained for 3,000 steps (about 3.15B tokens), RS-MR achieved validation BPB 0.798375 versus 0.802949 for Muon. Its optimizer state used 1,913.21 MB versus 1,905.76 MB (Table 1, p. 8).

**Limits.** The small reported difference is for one training recipe and does not establish transfer to other architectures or devices. Optimizer changes can confound apparent gains from architecture edits.

**Lab implication.** Lock the optimizer in the first architecture comparison. In a separate extension, test a typed optimizer edit against Muon under matched token and time budgets with independent seeds.
