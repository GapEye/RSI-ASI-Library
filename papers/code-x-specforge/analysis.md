# [SpecForge: Recursive Self-Improvement for Coding Agents via Behavioral Specifications](https://arxiv.org/abs/2610.15708v1)

Yutong Cheng, Haifeng Chen, Peng Gao, Wei Cheng. First submitted October 11, 2026. Archived as arXiv 2610.15708v1, 45 pages. [Versioned PDF](https://arxiv.org/pdf/2610.15708v1) · [Version record](https://arxiv.org/abs/2610.15708v1)

**Finding.** A frozen Claude model reached 94.9% DevEval+ solve rate after refining behavioral specifications for up to 50 rollouts.

**Study and comparison.** SpecForge varies the descriptions of interdependent program entities. It prioritizes callees, branches on different failures and retains competing specification sets. Under the paper's 50-rollout setup, DevEval+ solve rate was 88.9% with Qwen3-235B-A22B and 94.9% with Claude-4.5-Sonnet (Table 1, PDF p. 7). The changed artifact is the specification text. The paper separately tests translation and feature implementation (Figure 4, p. 8).

**Limit and experiment implication.** An agent repeatedly sees target-task feedback, and all evaluated generators are substantially more capable than a small local coder. Freeze interface descriptions when measuring a weight update, then test specification refinement as a separate arm with matched attempts.
