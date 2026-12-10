# [Can LLMs Beat Classical Hyperparameter Optimization Algorithms? A Study on autoresearch](https://arxiv.org/abs/2603.24647v5)

Fabio Ferreira, Lucca Wobbe, Arjun Krishnakumar, Frank Hutter and Arber Zela. First submitted 25 March 2026. Reviewed v5, 17 April 2026. [arXiv record](https://arxiv.org/abs/2603.24647v5) · [Archived paper](https://arxiv.org/pdf/2603.24647v5) · [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) · [Authors’ benchmark and results](https://github.com/ferreirafabio/autoresearch-automl)

**Question and method.** Does a small language model add value when classical search already optimizes a small LM? A trial trains a roughly 50M-parameter model for five minutes on an H200. Each method receives 24 cumulative training hours per seed across three seeds. Fourteen hyperparameters can be varied in the fixed space. Centaur gives the LLM the CMA-ES proposal, mean, step size, covariance and trial history on 30% of turns. CMA-ES updates from all evaluated trials (pp. 3–5, Algorithm 1).

**Finding.** Mean best validation bits per byte (lower is better) was 0.9766 ± 0.0008 for Centaur with Qwen3.5-0.8B, 0.9768 ± 0.0019 for TPE and 0.9785 ± 0.0036 for CMA-ES. With the same 0.8B model editing unrestricted code, the result was 0.9910 ± 0.0001. The 27B code editor reached 0.9814 ± 0.0046 (Table 3, p. 6). The small hybrid’s mean advantage over TPE is just 0.0002 BPB.

**Limits.** This is a single training objective and one hardware class. The budget excludes LLM inference. Repeated selection uses validation BPB and three seeds give limited precision. Qwen acts as a frozen proposer. These results motivate testing structured support and an independent score for novel code.

**Lab implication.** For an architecture experiment, include a conventional sampler over the same supported dimensions plus a frozen-coder control. Fix hyperparameters outside the editable module. Charge proposal time, training time and failed runs to the recorded budget. Report hidden-test patch correctness separately from the best candidate’s loss.
