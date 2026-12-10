# Using small language models to build better models

**Round 1 · December 9, 2026 · 100 papers.** The literature review motivated verifier-filtered fine-tuning of a 1.5B coder on small, executable changes to PyTorch decoders. There is direct evidence that 7B coders can learn to emit architecture diffs, and separate evidence that execution feedback can improve a 0.6B coder on a single consumer GPU. The untested intersection is whether a 1.5B coder learns to write *better decoder architectures* across unseen modules at a lower total cost. [Delta-Based NAS](papers/arch-x-delta-nas/analysis.md) · [Small-model verification RL](papers/code-small-rlvr/analysis.md)

**Lab update · December 10, 2026.** On the pilot’s single-expression repairs, verified self-training improved greedy accuracy by 10.7 points over frozen, with a 95% paired interval of 0.0 to 25.5. The 128 final prompts contained 16 distinct repairs. Four sampled attempts improved by 12.5 points (interval 1.3 to 25.5). The revised plan tests the nine released adapters on fresh repair lineages before target-model search or a recursive training handoff. [Pilot report](https://github.com/GapEye/rsi-architecture-experiments/blob/361865d852a5295aa06f57dd576ec19358f1b76e/results/E1-results.md) · [Revised experiments](EXPERIMENTS.md)

## Theta, architecture coding and the next editor

**Theta edits the weights of an existing operation.** Weight Space Labs trained a conditional autoencoder on 50,000 curated checkpoints. The lab’s Spark experiments froze the 200M decoder, optimized a latent representation and exported the decoded weights into an ordinary CNN. Our 1.5B coder edits source code and can change which operation a target computes. Held-out behavior, retention and cost give the two approaches a common test. Whether the *editor* improves is a further question about its performance on fresh recipients. [Theta release](https://weightspacelabs.ai/theta/) · [Pinned 200M checkpoint](https://huggingface.co/weightspacelabs/theta-200M/tree/1ca50ef01360affdefa2f704371f9d51ba7291d8) · [E1 results](https://github.com/GapEye/rsi-architecture-experiments/blob/361865d852a5295aa06f57dd576ec19358f1b76e/results/E1-results.md)

| What the four GB10 nodes tested | Measured result | What it tells us |
| --- | --- | --- |
| Time to 66% validation accuracy on a 14,666-weight CIFAR-10 CNN | Across three seeds, median time and update count were 41.11 s and 3,200 updates for Theta, versus 14.97 s and 6,600 updates for tuned Adam. | Theta made updates more productive. Decoder overhead reversed the ranking on elapsed time. [Calibration](https://github.com/GapEye/theta-spark-experiments/blob/a4cb530508ec01fdbe9452326fe766508e0d01cd/RESULTS.md) |
| Editing the last convolution for low contrast | Across eight fresh parents, Theta gained 11.86 accuracy points over the intact parent, 1.45 over direct editing (95% paired interval 0.48 to 2.43), and 0.24 over a fixed random decoder (−1.06 to 1.54). Clean accuracy changed by −1.00 points (−1.35 to −0.64). | The targeted edit worked. The study missed its learned-decoder and clean-retention criteria. In the secondary sibling-transfer test, direct weight differences transferred more gain than latent differences, 2.87 versus 1.75 points. [Confirmation](https://github.com/GapEye/theta-spark-experiments/blob/a4cb530508ec01fdbe9452326fe766508e0d01cd/results/confirmation/report/summary.md) |
| Distilling a single ResNet teacher into small and wide CNNs | At equal updates, **continuous Theta** beat standard direct distillation by 5.26 and 10.93 points. Given the **tuned hybrid’s** student-process time, direct training scored 63.95% versus 55.87% on small and 75.19% versus 57.07% on wide. | Switching from hard labels to teacher targets added 1.76 and 3.78 points more in Theta coordinates than in direct coordinates. The exporter produced the same dense architecture in each arm. These timings exclude the shared teacher, cache and recipe search. [Factorial controls and timings](https://github.com/GapEye/theta-distillation-lab/blob/05ee284e4cc23d34425047fb90cee03aab0e2686/report/analysis.md) |
| Replacing the original teacher with its student | Across four lineages, fresh students scored 51.45% with their predecessor and 51.42% with the original teacher. The paired difference was +0.03 points (−1.42 to +1.48). Continuing the parent’s weights with the original teacher reached 61.21%, up 5.46 points from the parent. | Extra training of the inherited weights accounted for a substantial gain. Changing the source of supervision showed no measurable advantage on fresh siblings. Predecessor agreement rose from 66.46% to 73.40% in that comparison. [Teacher handoff](https://github.com/GapEye/theta-distillation-lab/blob/05ee284e4cc23d34425047fb90cee03aab0e2686/report/loop-analysis.md) |

**A constrained search can work even when the learned representation adds little.** In Self-WSP, a restricted edit grammar produced large gains and random search sometimes matched the learned proposer. In Centaur, the small-model hybrid and a conventional TPE sampler nearly tied. Our E1 result also concentrated on a few edits. First-patch successes across the three verified adapters covered only three of 16 distinct repairs. Each study asks how much the learned component adds *after* the choice of edit space. For Theta, the linear random decoder changes the geometry and norm constraint as well as the weights. A sharper attribution test randomizes weights in the same decoder, anchors every arm at the same starting function, and matches the editable block, latent norm constraint and tuning budget. [Self-WSP](papers/loop-x-2611.28833/analysis.md) · [Centaur](papers/arch-centaur/analysis.md) · [Theta controls](https://github.com/GapEye/theta-distillation-lab/blob/05ee284e4cc23d34425047fb90cee03aab0e2686/RESULTS.md)

**The budget can change which design wins.** Delta-Based NAS reported a 0.635 correlation between short- and long-run rankings among 15 completing Qwen designs. A-Train evaluated elapsed time to a fixed quality target. Theta adds a local example where the unit of cost changes the preferred method. The promising small-lab use case is an expensive *new* teacher query or model evaluation. At the same target quality and retention, record elapsed non-query work and distinct uncached calls for both methods. Theta pays off only when the cost of the avoided calls exceeds its extra work. The distillation study reused a cache, so its step savings alone cannot establish that payoff. Keep the same distinction between cheap candidate screening and confirmed target loss in E2. [Delta-Based NAS](papers/arch-x-delta-nas/analysis.md) · [A-Train](papers/arch-atrain/analysis.md) · [Distillation protocol](https://github.com/GapEye/theta-distillation-lab/blob/05ee284e4cc23d34425047fb90cee03aab0e2686/PROTOCOL.md)

**A handoff needs a fresh recipient and an independent measure of correctness.** SELFWRITE measured gains from inheriting selected edits. Third Eye found that another update could reduce utility. The Theta handoff illustrates why agreement is an inadequate score for a successor. On the wide CNN, students using continuous Theta distillation matched the teacher’s wrong class on 42.56% of its errors, versus 36.50% with direct distillation. The library’s on-policy distillation study also found that transfer depended on the skill being measured. For the 128-repair coder replication, keep the nine adapters frozen and use executable checks to count newly corrected, newly broken and persistently failing repairs. For E3, give parent and successor teachers the same prompts and budget, train identically initialized recipients on their data, and compare against continued-parent, no-update and replay controls. Score against independent truth before measuring another handoff. [SELFWRITE](papers/loop-selfwrite/analysis.md) · [Third Eye](papers/loop-x-2611.12988/analysis.md) · [Skill transfer under distillation](papers/cn-x-distillation-skills/analysis.md) · [Teacher-error diagnostics](https://github.com/GapEye/theta-distillation-lab/blob/05ee284e4cc23d34425047fb90cee03aab0e2686/report/diagnostics.md) · [Coder replication and E3](EXPERIMENTS.md)

**Theta edit-selection design.** Test whether frozen weight embeddings can cheaply rank a fixed menu of edits for a fresh recipient and requested behavior. Give the same candidate list and evaluation budget to rankings from Theta embeddings, simple per-layer statistics, the best fixed recipe and a random ordering. Reserve whole recipient lineages and behavior families for testing. Measure verified, retention-preserving edits per evaluator call and per total GPU-hour. Count each recipient–behavior pair once and charge calibration, failed trials and feature extraction. Score a random sample of low-ranked edits to measure missed winners. If the selector earns back its cost, compare learning from its new outcomes with equal-cost replay, then test the resulting selector on fresh recipients. This gives the small lab a decision point before attempting multi-window language-model editing or booking a rack. [Scoring Code Edits Before They Run](papers/loop-x-2610.29121/analysis.md) · [Lab’s Theta research brief](https://github.com/GapEye/theta-distillation-lab/blob/05ee284e4cc23d34425047fb90cee03aab0e2686/THETA.md)

**Spark result, December 10, 2026.** On eight fresh CNN parents crossed with noise and downsampling, Theta embeddings verified 2/16 requests, layer statistics 1/16, the training-selected fixed order 3/16 and seeded random order 4/16. Each could try three edits. Their respective rates were 0.043, 0.022, 0.068 and 0.089 verified edits per deployment evaluator call, counting independent confirmations. Including calibration and setup, they delivered 12.84, 7.54, 23.15 and 89.37 verified edits per GB10-hour. A separate run using only the top fixed recipe verified 2/16 in 20 deployment calls, or 0.100 per call and 15.53 per all-in GB10-hour. All primary verified edits addressed noise. The Theta–random deployment rate difference was −0.046 edits per call (paired 95% parent-bootstrap interval −0.116 to +0.002). These data cover the sampled eight lineages and two held-out image transformations. [Primary results](https://github.com/GapEye/theta-spark-experiments/blob/afc74f98518ea0fc6030a897e873eec1248211df/selection/results/RESULTS.md) · [Single fixed recipe](https://github.com/GapEye/theta-spark-experiments/blob/afc74f98518ea0fc6030a897e873eec1248211df/selection/results/ONE-FIXED.md)

**Experiment decision.** Keep seeded random order and the best single fixed recipe as controls for future selectors. Of Theta's 43 validation attempts, 28 met the target-gain threshold but lost too much clean accuracy. Sampling two of the six lowest-ranked actions per brief found three verified actions in 32 draws, including a solution for one of the 14 requests Theta missed. The next small-hardware test should ask whether a cheap training-side estimate of clean retention can improve verified edits per call on new recipients. Defer the proposed recursive handoff and larger-model transfer until a selector improves end-to-end throughput on fresh data. [Low-ranked audit](https://github.com/GapEye/theta-spark-experiments/blob/afc74f98518ea0fc6030a897e873eec1248211df/selection/results/LOW-RANK.md)

## What determines the first experiment

**Use patches small enough to grade and targets large enough to matter.** Delta-Based NAS reported 72.1% valid generations for its Qwen-based 7B coder, and a first-epoch to 50-epoch rank correlation of 0.635 among 15 completing Qwen designs. In ASI-Evolve, 105 candidates beat the intermediate DeltaNet baseline and five were taken to final scale. In Centaur the small constrained proposer and classical TPE nearly tied. Test a frozen coder and a non-model sampler at the same budget, and always retrain the finalist. [Delta-Based NAS](papers/arch-x-delta-nas/analysis.md) · [ASI-Evolve](papers/cn-asi-evolve/analysis.md) · [Centaur](papers/arch-centaur/analysis.md)

**Pay for execution feedback only if it beats cheaper supervision.** In Propose, Solve, Verify, adaptive verified tasks improved a 3B model on held-out formal code. In SSD, ungraded self-distillation alone improved a 4B coder. The studies differ in tasks, verifier strength and sampling budget. Our comparison takes verified and unfiltered examples from the same proposal pool, matches training tokens, and measures changes to code correctness on unseen families. [PSV](papers/code-psv/analysis.md) · [SSD](papers/code-ssd/analysis.md) · [Training-data diversity](papers/cn-x-verilog-diversity/analysis.md)

**Separate skill in the weights from skill in the harness.** FrogNano’s authors report that even changing the tool interface materially changed performance before further training. CoEvo-RSI’s old/new model and harness swaps show a measurable interaction. Freeze prompts, tools, retries and output limits. Measure first-draft performance and equal-budget repair in their own right. [FrogNano](papers/code-x-frognano/analysis.md) · [CoEvo-RSI](papers/loop-coevo-rsi/analysis.md)

**Make the next generation earn its cost.** SELFWRITE found small held-out gains after repeated weight edits. Third Eye found that another update could erase initial gains. Compare G0 and G1 on *the same new target*. Also give two identical recipient checkpoints data produced by the two editors. This tests whether the successor has become better at improving a model. A rising selected-checkpoint curve cannot answer that alone. [SELFWRITE](papers/loop-selfwrite/analysis.md) · [Third Eye](papers/loop-x-2611.12988/analysis.md)

**Measure what a small lab pays.** Count generation, testing, search, failed jobs, training and confirmation. A GB10 kernel win may touch only a few percent of runtime. A candidate that wins at fixed tokens may lose at fixed time. Publish both and keep failed candidates in the record. [Kernel Forge](papers/code-kernel-forge/analysis.md) · [A-Train](papers/arch-atrain/analysis.md) · [Training-system tuning](papers/loop-x-2611.11558/analysis.md)

## How to read the evidence

The 100 entries below each give one result and link to an individual analysis with methods, evidence location, limits and a proposed lab use. Scores are reported by the authors, across different datasets, task sizes and sampling budgets. A percentage of tasks solved on the first try, a best-of-many candidate score and a target network’s validation loss answer different questions. Within-paper comparisons are the appropriate basis for interpreting each number.

[Experiment plan and advancement criteria](EXPERIMENTS.md) · [Hugging Face checkpoints and community recipes](MODELS-AND-METHODS.md) · [Chinese sources and English translations](sources/chinese-scan.md) · [Search window and selection](sources/search.md) · [Version and checksum catalog](sources/catalog.tsv)

## Sixteen papers behind the initial design

1. **[AIRA-Compose and AIRA-Design](papers/arch-aira/analysis.md).** At 1B parameters and 37.5B tokens a stretched AIRAformer-D achieved validation loss 2.734 versus 2.815 for the Llama baseline. Architecture search on a smaller model can yield a larger winner, although the confirmation itself was expensive.

2. **[A-Train](papers/arch-atrain/analysis.md).** On its 1.7B Qwen workload the study reports 229 seconds to its target quality, compared with 803 seconds for torchtitan and 3,224 for the tuned TRL SFTTrainer reference. Time to a matched quality threshold is the transferable metric; these times are hardware-specific.

3. **[Centaur and open-ended autoresearch](papers/arch-centaur/analysis.md).** For the 0.8B proposer, constrained search obtained 0.9766 BPB and TPE 0.9768, while unrestricted editing obtained 0.9910. A cheap conventional sampler is an essential comparator when asking whether the coder adds value.

4. **[SandMLE](papers/arch-sandmle/analysis.md).** An 8B agent advanced from 3/22 to 5/22 medals and from 72.7% to 90.9% valid submissions after RL on top of SFT. Executability and top-end performance are distinct outcomes.

5. **[ASI-Evolve](papers/cn-asi-evolve/analysis.md).** After 1,773 search rounds, five designs reached 1.3B/100B-token confirmation. The best overall design beat DeltaNet by 0.97 points overall and 0.25 on the held-out average. A different model won the held-out comparison.

6. **[Socratic-SWE](papers/cn-socratic-swe/analysis.md).** SWE-bench Verified went from 42.6% to 50.4% for a 9B solver, versus 47.0% for the strongest same-budget baseline. Using the 9B model itself to extract skills reached 49.8%.

7. **[RSIBench-Data](papers/cn-rsibench-data/analysis.md).** Of 23 searches that continued after their peak, 18 finished below it. The final evaluation reused tasks seen during selection, strengthening the case for a separate confirmation pool.

8. **[Propose, Solve, Verify](papers/code-psv/analysis.md).** A 3B coder reached 25.25% on held-out MBPP-Verified with adaptive tasks, against 10.99% with iterative training on fixed tasks. Its separate 9.6× headline uses test-time access to the target specifications.

9. **[Simple Self-Distillation](papers/code-ssd/analysis.md).** Ungraded training on self-generated answers raised 4B LiveCodeBench-v6 pass@1 from 34.0% to 41.5%. Beat this cheap control before paying for online verifier RL.

10. **[Small-model verification RL](papers/code-small-rlvr/analysis.md).** Training a 0.6B coder with unit-only GSPO on one RTX 3090 raised sampled MBPP pass@1 from 27.3% to 41.2%. In a separate greedy HumanEval+ test the same recipe fell from 38.4% to 32.3% and 36.6% across two retraining seeds. Unit-only GRPO scored 39.6% on both seeds.

11. **[SWE-Growth](papers/code-swe-growth/analysis.md).** Across two teacher-guided rounds, the warm-started coder improved from 28.5 to 31.7 on SWE-bench Pro and from 13.8 to 17.2 on TerminalBench. The student-only comparison was weaker, and rollout cost was substantial.

12. **[Kernel Forge](papers/code-kernel-forge/analysis.md).** A GB10 softmax kernel ran 2.827× faster than eager, but occupied 5.93% of captured time. Holding other work fixed implies only about 1.04× for that captured region. Measure the whole workload.

13. **[Tasklets](papers/eval-tasklets/analysis.md).** The ordinary Transformer scored 1.00 on multi-query recall and 0.01 on modular addition, whereas the LSTM scored 0 and 1.00. A single synthetic task can reverse which architecture looks better.

14. **[SELFWRITE](papers/loop-selfwrite/analysis.md).** A 27B math model accepted four weight edits in five generations. Held-out avg@4 rose 1.45 points. Whether the successor edits a fresh target more effectively than its ancestor remains open.

15. **[RSI-Dojo](papers/loop-rsi-dojo/analysis.md).** Training the 9B research agent on filtered post-training trajectories raised its PostTrainBench score from 7.72 to 16.46. It improved the submitted target in 15 of 28 settings, up from one.

16. **[CoEvo-RSI](papers/loop-coevo-rsi/analysis.md).** Terminal-Bench 2 scored 23.8 with the original system, 34.2 after changing weights alone, 27.9 after changing the harness alone, and 44.6 with both. One 40-round run cost 2,440 H100 GPU-hours.

## Architecture search and research engineering

17. **[Delta-Based Neural Architecture Search: LLM Fine-Tuning via Code Diffs](papers/arch-x-delta-nas/analysis.md).** Valid generations reached 75.3% with DeepSeek-Coder, 72.1% with Qwen2.5-Coder and 66.6% with Mistral. On CIFAR-10 the best Qwen delta scored 80.6% first-epoch validation accuracy (Table 3, p. 6). [Paper](https://arxiv.org/abs/2605.04903v1)

18. **[EvoTreeNAD: Genealogy-Guided Evolution for LLM-Driven Neural Architecture Discovery](papers/arch-x-evotreenad/analysis.md).** Across three 100-iteration CIFAR-10 runs, mean best full-training accuracy was 97.25% for lineage selection, 96.77% for greedy continuation, 96.71% for repeated direct generation and 96.32% for family-mean selection (Table 2, p. 8). [Paper](https://arxiv.org/abs/2609.29016v1)

19. **[Agentic Neural Architecture Search](papers/arch-x-agentic-nas/analysis.md).** On CIFARTile the test error fell from 69.64% for the first design to 57.23% with recipe tuning alone and 11.20% with joint architecture and recipe search, both at 160 evaluations. On Language the recipe-only result was better on the reported metric (Table 4, p. 7). [Paper](https://arxiv.org/abs/2607.07984v2)

20. **[LLM as a Tool, Not an Agent: Code-Mined Tree Transformations for Neural Architecture Search](papers/arch-x-code-mined-nas/analysis.md).** In a one-epoch ImageNet-100 ablation starting from MobileNetV3, direct code generation reached 28.62% accuracy. Basic tree transformations reached 33.44%, and the full setup with repeated modules and hierarchical Thompson sampling reached 40.78% (Table 2, p. 8). [Paper](https://arxiv.org/abs/2604.16555v2)

21. **[Structured Progressive Knowledge Activation for LLM-Driven Neural Architecture Search](papers/arch-x-spka/analysis.md).** Across a representative ten-task subset, mean out-of-distribution accuracy was 83.92% for SPARK, 72.58% for its one-iteration version and 68.30% for OpenEvolve. Average architecture MACs were 453K for SPARK versus 450K for the reference (Table 1, p. 6). [Paper](https://arxiv.org/abs/2605.04057v3)

22. **[Towards Code-Oriented LM Embeddings for Surrogate-Assisted Neural Architecture Search](papers/arch-x-surrogate/analysis.md).** With CodeLlama-Python-7B and 2,553 labeled einspace designs, PyTorch source yielded average Kendall’s tau of 0.817 versus 0.804 for a derivation-tree string. At 14 examples the scores were 0.508 and 0.493 (Table 5, p. 6). [Paper](https://arxiv.org/abs/2605.15649v1)

23. **[Device-First Feedback: Toward Mobile-Native LLM-Driven Neural Architecture Search](papers/arch-x-device-first/analysis.md).** On CIFAR-10, peak mobile score reached 25.6 times the initial value at cycle 1. On CIFAR-100 the best score remained the cycle-0 value across cycles 0–6 (Table 2, p. 5). [Paper](https://arxiv.org/abs/2608.00078v1)

24. **[From Memorization to Creativity: LLM as a Designer of Novel Neural Architectures](papers/arch-x-novel-architectures/analysis.md).** On CIFAR-10, mean first-epoch accuracy among valid models rose from 28.06% at cycle 1 to 50.99% at cycle 18 and ended at 49.48% at cycle 22. Validity moved from 44.0% to 59.1% to 41.8% at the same checkpoints (Table 3, p. 4). [Paper](https://arxiv.org/abs/2601.02997v2)

25. **[GraphIR: Architecture-Level Search States for LLM-Guided Neural Architecture Evolution](papers/arch-x-graphir/analysis.md).** On NAS-Dependency, mean diagnostic score was 0.5040 with GraphIR versus 0.4060 with code alone. In a separate experiment, an architecture evolved on depth-first search transferred to the other 29 CLRS tasks at 89.03% average accuracy versus 63.73% for OpenEvolve (Tables 1–2, p. 5). [Paper](https://arxiv.org/abs/2608.01633v1)

26. **[Auto-Research Arena: Benchmarking and Advancing Auto-Research in Language Modeling](papers/arch-x-auto-research-arena/analysis.md).** A sequential search baseline ranked second by aggregate Elo under both Opus 5 and GPT-6. The top-ranked harness differed by driver. Table 2 also gives the number of budgeted experiments and raw objective values (p. 6). [Paper](https://arxiv.org/abs/2610.35866v2)

27. **[Convergence Theory for Iterative LLM-Based Neural Architecture Search: A Parametric Cross-Entropy Framework with Closed-Form Proxy Reliability](papers/arch-x-proxy-reliability/analysis.md).** Among completed top designs, observed Spearman correlations for one versus 50 training epochs were 0.926 for Mistral (16), 0.635 for Qwen (15) and 0.495 for DeepSeek (12). The Gaussian model underpredicts Qwen’s observed association (Table 1 and discussion, p. 6). [Paper](https://arxiv.org/abs/2605.30103v1)

28. **[OPTScientist: Multi-Agent Discovery of Typed Optimizer Programs for Transformer Pretraining](papers/arch-x-optscientist/analysis.md).** For a 1.099B model trained for 3,000 steps (about 3.15B tokens), RS-MR achieved validation BPB 0.798375 versus 0.802949 for Muon. Its optimizer state used 1,913.21 MB versus 1,905.76 MB (Table 1, p. 8). [Paper](https://arxiv.org/abs/2607.20486v1)

29. **[Recovering Wasted Compute in Autoresearch Agents](papers/arch-x-recovering-compute/analysis.md).** Across nine MLE-bench competitions and ten seeds, adding a debugging consultant raised AIDE’s valid submissions from 73/90 to 90/90 and golds from 22 to 38. For ML-Master, valid submissions stayed 90/90 while golds rose from 18 to 29 (Table 1, p. 7). [Paper](https://arxiv.org/abs/2608.10424v2)

30. **[Agent^2 RL-Bench: Can LLM Agents Engineer Agentic RL Post-Training?](papers/arch-x-agent2/analysis.md).** With a 12-hour budget and a Qwen2.5-7B-Instruct target, GPT-5.4 under OpenCode delivered a mean six-task improvement of +4.05 percentage points. Under OpenHands the same driver achieved −3.31 points (Table 2, p. 6, means over four runs). [Paper](https://arxiv.org/abs/2604.10547v3)

31. **[Toward Autonomous Long-Horizon Engineering for ML Research](papers/arch-x-aiscientist/analysis.md).** On full PaperBench the reported gain over the strongest matched baseline was 9.92 points with Gemini-3-Flash and 11.15 with GLM-5 (Table 1 and §4.2, p. 7). Appendix Table 3 documents what each role writes and reads. [Paper](https://arxiv.org/abs/2604.13018v2)

32. **[MLEvolve: A Self-Evolving Framework for Automated Machine Learning Algorithm Discovery](papers/arch-x-mlevolve/analysis.md).** In the 12-hour setting using Gemini-3.1-Pro-preview, the reported any-medal rate was 65.3 ± 0.8% on the full 75-task MLE-Bench, with 100% valid submissions (Table 1, p. 10, three runs). Component ablations on 22 easier tasks appear in Table 3 (p. 11). [Paper](https://arxiv.org/abs/2606.06473v2)

33. **[AIRS-Bench: a Suite of Tasks for Frontier AI Research Science Agents](papers/arch-x-airs-bench/analysis.md).** The greedy gpt-oss-20b configuration received median Elo 1116 versus 789 for the one-shot configuration using the same backbone. The human reference was 1674 (Fig. 11, p. 15). [Paper](https://arxiv.org/abs/2602.06855v3)

34. **[LLMForge: Multi-Backend Hardware-Aware Neural Architecture Search with Infinite-Head Attention for Edge Language Models](papers/arch-x-llmforge/analysis.md).** Across eight model–accelerator settings, the median modeled energy saving against uniform scaling was 8.4% at matched supernet validation loss. Physical H100 decode measurements showed 4.0–8.9% energy reductions depending on setting (§3, Figs. 5–6 and Table 1, pp. 6–7). [Paper](https://arxiv.org/abs/2605.17653v2)

35. **[AutoResearch Arena: An Evidence-Linked Benchmark for Auto-research Agents](papers/arch-x-evidence-arena/analysis.md).** Of 140 framework/model/task conditions, 125 yielded valid task scores. An audit identified a reported sensitivity claim without supporting data and an estimator change with no logged retest (abstract, p. 1, and §4.3 onward). [Paper](https://arxiv.org/abs/2612.10395v1)

36. **[AutoResearch at Production Scale: Failure Modes and a Multi-Agent Framework](papers/arch-x-production/analysis.md).** In System A the best Recall@6 reached 6.90%, versus 3.79% for the hand-tuned baseline and 5.48% for the researcher-plus-fixer configuration without the critic (pp. 6–7, Fig. 2 and staged comparison). [Paper](https://arxiv.org/abs/2609.30541v1)

## Code generation, self-training and verification

37. **Toward Training Superintelligent Software Agents through Self-Play SWE-RL** — A shared 32B agent gained 10.4 and 7.8 percentage points on SWE-bench Verified and Pro through repository self-play. [Paper analysis](papers/code-x-self-play-swe/analysis.md)

38. **CVeDRL: An Efficient Code Verifier via Difficulty-aware Reinforcement Learning** — On MBPP+, a trained 0.6B test writer produced suites that passed reference code 83.68% of the time, versus 40.29% for the 0.6B backbone. [Paper analysis](papers/code-x-cvedrl/analysis.md)

39. **CoSPlay: Cooperative Self-Play at Test-Time with Self-Generated Code and Unit Test** — On the authors’ pooled coding benchmarks, inference-only code/test co-refinement raised 7B best-of-16 selection accuracy from 22.1% to 33.2%. [Paper analysis](papers/code-x-cosplay/analysis.md)

40. **SpecForge: Recursive Self-Improvement for Coding Agents via Behavioral Specifications** — A frozen Claude model reached 94.9% DevEval+ solve rate after refining behavioral specifications for up to 50 rollouts. [Paper analysis](papers/code-x-specforge/analysis.md)

41. **Training Versatile Coding Agents in Synthetic Environments** — 704 synthetic trajectories took a 7B coder from 1.8% to 17.0% resolved on SWE-bench Verified. [Paper analysis](papers/code-x-synthetic-envs/analysis.md)

42. **Verified Experience and Shared Skills for Safe, Speedy, Self-Evolving Coding Agents** — Verified repair memories added 10.6 and 12.0 percentage points over a frozen agent without memory at equal 24- and 48-call limits. [Paper analysis](papers/code-x-shared-skills/analysis.md)

43. **Yet Even Less Is Even Better For Agentic, Reasoning, and Coding LLMs** — Selective trajectory supervision lifted Qwen3-Coder-30B-A3B from 26.6% to 43.4% on SWE-bench Verified, versus 34.4% for rejection fine-tuning. [Paper analysis](papers/code-x-less-data/analysis.md)

44. **SERA: Soft-Verified Efficient Repository Agents** — An 8B student trained on trajectories filtered by patch overlap reached 31.7% SWE-bench Verified at 32K context. [Paper analysis](papers/code-x-sera/analysis.md)

45. **Kozuchi Agent: A Language-Agnostic Open-Weight Agent for Software Repair** — At eight attempts a frozen 27B agent produced a successful patch for 81.6% of tasks, while its selector submitted successful patches for 74.8%. [Paper analysis](papers/code-x-kozuchi/analysis.md)

46. **CodeScaler: Scaling Code LLM Training and Test-Time Inference via Execution-Free Reward Models** — On five code benchmarks a learned reward trained an 8B base model to 36.82 average, versus 35.00 with binary execution rewards. [Paper analysis](papers/code-x-codescaler/analysis.md)

47. **An Iterative Test-and-Repair Framework for Competitive Code Generation** — A 7B fixer and test writer sharing weights scored 30.40% mean pass@1 over three contest benchmarks, versus 22.50% for CURE. [Paper analysis](papers/code-x-test-repair/analysis.md)

48. **Reinforcement Learning for Code Optimization** — Ranking correct programs by measured speed increased 7B correctness-and-top-half-speed pass@1 from 18.0% to 31.3% on DMC-Optim. [Paper analysis](papers/code-x-code-optimization/analysis.md)

49. **ATLAS: Automated Toolkit for Large-Scale Verified Code Synthesis** — Verified-program decomposition took a 7B coder from 7.5% to 39.0% pass@1 on DafnySynthesis. [Paper analysis](papers/code-x-atlas/analysis.md)

50. **When the Reward Suite Is Leaky: A Preregistered Causal Contrast of Natural Verifier False Positives in RLVR** — Many rewards on disputed MBPP cases accepted genuinely wrong programs, yet stricter training tests changed average held-out capability by little in the registered comparison. [Paper analysis](papers/code-x-verifier-errors/analysis.md)

51. **X-Coder: Advancing Competitive Programming with Fully Synthetic Tasks, Solutions, and Tests** — The 7B X-Coder rose from 53.5 to 55.8 LiveCodeBench v6 avg@8 after RL on 40k synthetic tasks following synthetic SFT. [Paper analysis](papers/code-x-x-coder/analysis.md)

52. **Co-Evolving Policy and Reward for Code Generation: A Mechanistic Study of Single-Adapter Drift** — On a 3B coder, multi-objective rollout recycling produced about 34× the reference-policy divergence of execution-only GRPO at iteration five. [Paper analysis](papers/code-x-adapter-drift/analysis.md)

53. **FrogNano: Training a 4B Coding Agent via Online Task Synthesis** — Five 300-task online synthesis rounds raised a 4B agent's SWE-bench Verified solve rate from 43.0% to 61.5%. [Paper analysis](papers/code-x-frognano/analysis.md)

54. **What Does Multi-Harness RL Learn? Credit Assignment and Portability in Coding Agents** — Switching the evaluation harness moved the 8B agent's mean solve rate across 2.14%–9.27%, dwarfing the difference between two GRPO grouping rules. [Paper analysis](papers/code-x-multi-harness/analysis.md)

55. **ROSS: Relearning from Self-Generated Rollouts through Selective Supervision** — Selective offline reuse of historical agent rollouts improved a 35B-total MoE from 64.2% to 68.4% on SWE-bench Verified. [Paper analysis](papers/code-x-ross/analysis.md)

56. **CodeForge-MA: Execution-Verified Multi-Agent Learning with Language-Conditioned LoRA for Multilingual Code Generation** — On three code benchmarks the 1.8B model's mean pass@1 rose from 13.6% to 31.0%, with 28.4% after ablating execution-verified RL. [Paper analysis](papers/code-x-codeforge-ma/analysis.md)

## Data, adaptation and efficient optimization

57. A rank-16 optimizer change moved 3B GSM8K exact match from 37.38% with AdamW to 42.53% with Iso-LoRA. [Rank-Efficient LoRA via Joint Tangent-Space Optimization under Isotropic Curvature](papers/cn-x-tangent-lora/analysis.md)

58. TLoRA improved both HumanEval and MBPP on Llama-2-7B with roughly half the average number of trainable parameters. [TLoRA: Task-aware Low Rank Adaptation of Large Language Models](papers/cn-x-task-lora/analysis.md)

59. A rank increase helped MNLI much more than CIFAR-100, giving a reason to test rank jointly with the task distribution. [A Fine-Grained Analysis of the LoRA Fine-Tuning Landscape with Implications for Data Selection](papers/cn-x-lora-landscape/analysis.md)

60. In a 3.1B branching workflow, raising LoRA rank from 32 to 128 failed to close a large gap to full tuning. [Procedural Knowledge Is Not Low-Rank: Why LoRA Fails to Internalize Multi-Step Procedures](papers/cn-x-procedural-rank/analysis.md)

61. A layerwise spectral threshold predicted the onset of large update directions to within a factor of two on 82.2% of scans. [The Intruder Threshold: A Spectral Law for LoRA Fine-Tuning](papers/cn-x-intruder-threshold/analysis.md)

62. The structured update saved memory and step time at 6.89B but lost total step time at 257M. [Monarch-Muon: Structure-Aware Muon for Fast and Memory-Efficient Pretraining](papers/cn-x-monarch-muon/analysis.md)

63. Two FP32 Adam moments alone cost 8 bytes per trained parameter in the survey’s unsharded accounting. [Navigating LLM Valley: From AdamW to Memory-Efficient and Matrix-Based Optimizers](papers/cn-x-optimizer-valley/analysis.md)

64. At 1.3B, Clean approached SOAP’s validation perplexity with about one-third of its optimizer state. [Clean: Second-order LLM Training at Linear Memory Cost via Nyström Sketching](papers/cn-x-clean-optimizer/analysis.md)

65. TACO’s OPT-13B result separates a 174-fold reduction in optimizer state from a 2.9-fold reduction in total peak memory. [TACO: Ternary Absolute-max Column-wise One-sparse Optimizer for LLM Fine-Tuning](papers/cn-x-taco/analysis.md)

66. A randomized low-rank estimator fit a RoBERTa-large fine-tune in 3.83 GB versus 16.7 GB for full backpropagation. [Optimal low-rank stochastic gradient estimation for LLM training](papers/cn-x-low-rank-gradient/analysis.md)

67. A 0.6B student gained substantially on single-attempt math while remaining below its own pre-distillation multi-sample reach in the tested setting. [Solving Without Stopping: On-Policy Distillation at Small Scale](papers/cn-x-small-on-policy/analysis.md)

68. Self-distillation for brevity cut Qwen3-8B’s MATH-500 output length by 58.8%, with a simultaneous AIME 2025 regression. [On-Policy Self-Distillation for Reasoning Compression](papers/cn-x-compressed-distillation/analysis.md)

69. Reverse-KL distillation improved composition in the measured setup but transferred little of a strong teacher’s new factual knowledge. [On-Policy Distillation Teaches New Skills but Not New Knowledge](papers/cn-x-distillation-skills/analysis.md)

70. The entropy-sensitive distillation objective improved pass@8 most at 4B in this three-size math study. [Entropy-Aware On-Policy Distillation of Language Models](papers/cn-x-entropy-distillation/analysis.md)

71. Learning a cheap utility predictor still raised 124M step time by 17% at λ=4, so token savings alone overstate efficiency. [DAiSy: Online Data Selection by Adaptive Utility Estimation for LLM Pretraining](papers/cn-x-daisy/analysis.md)

72. At 100 examples, feature selection beat full-data training on one combined metric while losing on its general benchmark component. [Follow the Features: SAE Feature-Guided Data-Efficient Instruction-Tuning of Large Language Models](papers/cn-x-follow-features/analysis.md)

73. An uncertainty-aware proxy beat random sampling on a 10% instruction-tuning subset, while human preference gains were modest. [Uncertainty-Aware Gradient Signal-to-Noise Data Selection for Instruction Tuning](papers/cn-x-gradient-snr/analysis.md)

74. The value of targeted selection shrank with increasing budget on some tasks, including a code benchmark where random selection became competitive. [A Critical Look at Targeted Instruction Selection: Disentangling What Matters (and What Doesn't)](papers/cn-x-selection-controls/analysis.md)

75. Functional checks plus structural diversity raised CodeLlama-7B ResBench pass@1 by 10.72 points, with a mixed result on a second benchmark. [Quality over Quantity: Diversity-Aware Data Selection for Efficient Verilog Code Generation](papers/cn-x-verilog-diversity/analysis.md)

76. Organizing batches improved middle-of-run GRPO accuracy more than final accuracy, with little final loss difference under SFT. [SDO: Structure-Aware Data Organization for Efficient LLM Post-Training](papers/cn-x-structured-batches/analysis.md)

## Recursive improvement, proxy measurements and training systems

77. **[Self-Improvement Memory Enables Continual Recursive Self-Improvement](papers/loop-x-2611.18856/analysis.md).** Retaining a history of why an edit was tried gave a +2.36-point mean advantage over keeping just the evolved coding harness across ten paired continuations.

78. **[MetaRSI / RSI2: A Meta-Recursive Self-Improving System for Recursive Self-Improving Systems Themselves](papers/loop-x-2609.06396/analysis.md).** Scheduling data, harness and weight updates gained 10.9 points over a frozen system, but only 3.6 points over the strongest fixed composition on four sealed benchmarks.

79. **[Recursive self-improvement of AI research agents](papers/loop-x-2609.26457/analysis.md).** AIDE² retained seven successive improvements to its research agent over eight days and measured transfer on four external benchmark suites.

80. **[RRSI: Regularized Recursive Self-Improvement of Agent Harnesses](papers/loop-x-2609.24972/analysis.md).** Across three out-of-distribution workspace benchmarks, RRSI averaged 43.6 versus 40.3 for unregularized evolution while using 2.42 million versus 3.80 million policy tokens per trial.

81. **[HELIX: Model-Harness Co-evolution for Recursive Self-Improvement](papers/loop-x-2608.13951/analysis.md).** A 200-slot HELIX sibling evaluation yielded 438 supervised, preference and critic/filter records. Multiple rows can come from the same verified behavior.

82. **[Meta$^n$: Recursive Self-Improvement through Emergent Depth](papers/loop-x-2608.24735/analysis.md).** On CO-Bench with Gemma 4 31B, archive-best Metaⁿ scored 0.851, its best chain 0.782, and OpenEvolve 0.814 across three seeds.

83. **[Trustworthy Recursive Self-Improvement with Statistical Guarantees](papers/loop-x-2611.10787/analysis.md).** Across the evaluated settings the authors report inferior updates among accepted updates falling from 45.59% with greedy selection to 2.78% with statistical gating.

84. **[Third Eye: Beyond Immediate Gains in Recursive Self-Improvement](papers/loop-x-2611.12988/analysis.md).** In the balanced Qwen3-4B/Llama-3.2-3B comparison another update reduced utility by 1.78 points, with a simultaneous 95% interval of 0.68–2.88.

85. **[RSI-Opt: Recursive Self-Improvement Optimizer Agents For Model Training](papers/loop-x-2610.32026/analysis.md).** Evolving an optimizer playbook moved GPT-5.5’s held-out summary from −0.36 to +3.11 standardized units. For Opus 5.5 the held-out summary fell from +5.22 to +4.87.

86. **[Experience-Handoff Reinforcement Learning for Recursive Self-Improvement](papers/loop-x-2611.16409/analysis.md).** At equal training compute with three actor episodes, the 0.6B model scored 0.987 on MBPP using ACE-RL and 0.820 using GRPO in the same harness.

87. **[RSIGym: A Flexible Environment for Recursive Self-Improvement](papers/loop-x-2610.10310/analysis.md).** Under a $500 service cap per benchmark, the best joint RSIGym run moved SWE-bench Verified from 17.67% to 50.33%. The development and final evaluations reused tasks.

88. **[Self-WSP: Can Language Models Improve Themselves Through Weight-Space Programming?](papers/loop-x-2611.28833/analysis.md).** A 0.8B model reached 62.2% test accuracy on GSM8K from 11.8% through constrained self-edits. Random search sometimes produced comparable improvements.

89. **[Language Models Can Rewrite Their Own Weights](papers/loop-x-2611.21885/analysis.md).** A 27B model’s own weight rewrite gained 6.6 points on 490 held-out problems in the second protocol. It submitted three edits across eight sessions.

90. **[Recursive Self-Improvement on a Budget: Scoring Code Edits Before They Run](papers/loop-x-2610.29121/analysis.md).** A cheap predictor of which code diff to test yielded 87.0% held-out HumanEval+ with GPT-4o versus 84.2% for the parent-score ablation. For Sonnet the full predictor and HGM were 86.6% and 86.5%.

91. **[ArchSpace: Recording, Reviewing, and Referencing LLM Architecture Research](papers/loop-x-2611.17332/analysis.md).** ArchSpace’s two architecture scaling laws averaged 0.32% absolute percentage error on four extrapolation runs beyond the largest swept compute budget.

92. **[Forecasting Downstream Performance of LLMs With Proxy Metrics](papers/loop-x-2605.18607/analysis.md).** Proxies built from token statistics on expert traces achieved mean rank correlation 0.81 with downstream model performance, compared with 0.36 for FineWeb cross-entropy.

93. **[Small-Scale Experiments: Are We There Yet?](papers/loop-x-2608.11859/analysis.md).** Fitting scaling laws at 4M–34M parameters required careful hyperparameter tuning. The study validated at 67M–134M and tested at 268M; small experiments recovered the larger-scale preference for pre-normalization.

94. **[Do Frontier Model Ingredients Add Up? A Replicated Factorial Study of Small Language Models](papers/loop-x-2611.24540/analysis.md).** Across five component switches, mixture-of-experts, Muon and a hybrid mixer produced the largest gains. A budget-matched attention gate had little average effect.

95. **[PostTrainBench: Can LLM Agents Automate LLM Post-Training?](papers/loop-x-2603.08640/analysis.md).** The best agent’s weighted PostTrainBench score was 23.2% versus 51.1% for official instruction-tuned checkpoints under the study’s evaluation.

96. **[FT-Dojo: Towards Autonomous LLM Fine-Tuning with Language Agents](papers/loop-x-2603.01712/analysis.md).** FT-Agent led the baseline comparisons on 10 of 13 fine-tuning tasks across five domains.

97. **[Athanor: An Agent-Native System for Autonomous Post-Training Research](papers/loop-x-2610.21055/analysis.md).** On the final held-out suite, four agents post-training Qwen3-4B-Base reached 48.2 against 47.9 for the vendor instruct model; under the shorter campaign protocol the scores were 46.7 and 48.0.

98. **[InfraRSI: Harnessing Recursive Self-Improvement for Training Infrastructure](papers/loop-x-2611.11558/analysis.md).** Across four training workloads InfraRSI reports mean model FLOPs utilization rising from 17.4% to 30.0%. The 2.75× best speedup was for Gemma MoE on eight H200s.

99. **[Linear Attention Architectures: Mechanisms, Trade-offs, and Cross-Layer Routing](papers/loop-x-2607.07953/analysis.md).** At 350M parameters and 15B tokens, a hybrid Kimi Delta Attention model using Muon reached loss 2.273 at 70.9% of the throughput of the fastest entry. Pure Gated DeltaNet/AdamW was fastest with loss 2.433.

100. **[Making Self-Play Generalize for LLM Recursive Self-Improvement](papers/loop-x-2612.09570/analysis.md).** After five rounds on Qwen3-8B, optimizing a generalization reward reached 62.80% on the five-benchmark math average, versus 55.66% for pass-rate-based R-Zero and 45.83% at initialization.
