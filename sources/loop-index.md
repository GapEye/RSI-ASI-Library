# Recursive improvement, proxy measurements and training systems

- **[Self-Improvement Memory Enables Continual Recursive Self-Improvement](../papers/loop-x-2611.18856/analysis.md).** Retaining a history of why an edit was tried gave a +2.36-point mean advantage over keeping just the evolved coding harness across ten paired continuations.

- **[MetaRSI / RSI2: A Meta-Recursive Self-Improving System for Recursive Self-Improving Systems Themselves](../papers/loop-x-2609.06396/analysis.md).** Scheduling data, harness and weight updates gained 10.9 points over a frozen system, but only 3.6 points over the strongest fixed composition on four sealed benchmarks.

- **[Recursive self-improvement of AI research agents](../papers/loop-x-2609.26457/analysis.md).** AIDE² retained seven successive improvements to its research agent over eight days and measured transfer on four external benchmark suites.

- **[RRSI: Regularized Recursive Self-Improvement of Agent Harnesses](../papers/loop-x-2609.24972/analysis.md).** Across three out-of-distribution workspace benchmarks, RRSI averaged 43.6 versus 40.3 for unregularized evolution while using 2.42 million versus 3.80 million policy tokens per trial.

- **[HELIX: Model-Harness Co-evolution for Recursive Self-Improvement](../papers/loop-x-2608.13951/analysis.md).** A 200-slot HELIX sibling evaluation yielded 438 supervised, preference and critic/filter records. Multiple rows can come from the same verified behavior.

- **[Meta$^n$: Recursive Self-Improvement through Emergent Depth](../papers/loop-x-2608.24735/analysis.md).** On CO-Bench with Gemma 4 31B, archive-best Metaⁿ scored 0.851, its best chain 0.782, and OpenEvolve 0.814 across three seeds.

- **[Trustworthy Recursive Self-Improvement with Statistical Guarantees](../papers/loop-x-2611.10787/analysis.md).** Across the evaluated settings the authors report inferior updates among accepted updates falling from 45.59% with greedy selection to 2.78% with statistical gating.

- **[Third Eye: Beyond Immediate Gains in Recursive Self-Improvement](../papers/loop-x-2611.12988/analysis.md).** In the balanced Qwen3-4B/Llama-3.2-3B comparison another update reduced utility by 1.78 points, with a simultaneous 95% interval of 0.68–2.88.

- **[RSI-Opt: Recursive Self-Improvement Optimizer Agents For Model Training](../papers/loop-x-2610.32026/analysis.md).** Evolving an optimizer playbook moved GPT-5.5’s held-out summary from −0.36 to +3.11 standardized units. For Opus 5.5 the held-out summary fell from +5.22 to +4.87.

- **[Experience-Handoff Reinforcement Learning for Recursive Self-Improvement](../papers/loop-x-2611.16409/analysis.md).** At equal training compute with three actor episodes, the 0.6B model scored 0.987 on MBPP using ACE-RL and 0.820 using GRPO in the same harness.

- **[RSIGym: A Flexible Environment for Recursive Self-Improvement](../papers/loop-x-2610.10310/analysis.md).** Under a $500 service cap per benchmark, the best joint RSIGym run moved SWE-bench Verified from 17.67% to 50.33%. The development and final evaluations reused tasks.

- **[Self-WSP: Can Language Models Improve Themselves Through Weight-Space Programming?](../papers/loop-x-2611.28833/analysis.md).** A 0.8B model reached 62.2% test accuracy on GSM8K from 11.8% through constrained self-edits. Random search sometimes produced comparable improvements.

- **[Language Models Can Rewrite Their Own Weights](../papers/loop-x-2611.21885/analysis.md).** A 27B model’s own weight rewrite gained 6.6 points on 490 held-out problems in the second protocol. It submitted three edits across eight sessions.

- **[Recursive Self-Improvement on a Budget: Scoring Code Edits Before They Run](../papers/loop-x-2610.29121/analysis.md).** A cheap predictor of which code diff to test yielded 87.0% held-out HumanEval+ with GPT-4o versus 84.2% for the parent-score ablation. For Sonnet the full predictor and HGM were 86.6% and 86.5%.

- **[ArchSpace: Recording, Reviewing, and Referencing LLM Architecture Research](../papers/loop-x-2611.17332/analysis.md).** ArchSpace’s two architecture scaling laws averaged 0.32% absolute percentage error on four extrapolation runs beyond the largest swept compute budget.

- **[Forecasting Downstream Performance of LLMs With Proxy Metrics](../papers/loop-x-2605.18607/analysis.md).** Proxies built from token statistics on expert traces achieved mean rank correlation 0.81 with downstream model performance, compared with 0.36 for FineWeb cross-entropy.

- **[Small-Scale Experiments: Are We There Yet?](../papers/loop-x-2608.11859/analysis.md).** Fitting scaling laws at 4M–34M parameters required careful hyperparameter tuning. The study validated at 67M–134M and tested at 268M; small experiments recovered the larger-scale preference for pre-normalization.

- **[Do Frontier Model Ingredients Add Up? A Replicated Factorial Study of Small Language Models](../papers/loop-x-2611.24540/analysis.md).** Across five component switches, mixture-of-experts, Muon and a hybrid mixer produced the largest gains. A budget-matched attention gate had little average effect.

- **[PostTrainBench: Can LLM Agents Automate LLM Post-Training?](../papers/loop-x-2603.08640/analysis.md).** The best agent’s weighted PostTrainBench score was 23.2% versus 51.1% for official instruction-tuned checkpoints under the study’s evaluation.

- **[FT-Dojo: Towards Autonomous LLM Fine-Tuning with Language Agents](../papers/loop-x-2603.01712/analysis.md).** FT-Agent led the baseline comparisons on 10 of 13 fine-tuning tasks across five domains.

- **[Athanor: An Agent-Native System for Autonomous Post-Training Research](../papers/loop-x-2610.21055/analysis.md).** On the final held-out suite, four agents post-training Qwen3-4B-Base reached 48.2 against 47.9 for the vendor instruct model; under the shorter campaign protocol the scores were 46.7 and 48.0.

- **[InfraRSI: Harnessing Recursive Self-Improvement for Training Infrastructure](../papers/loop-x-2611.11558/analysis.md).** Across four training workloads InfraRSI reports mean model FLOPs utilization rising from 17.4% to 30.0%. The 2.75× best speedup was for Gemma MoE on eight H200s.

- **[Linear Attention Architectures: Mechanisms, Trade-offs, and Cross-Layer Routing](../papers/loop-x-2607.07953/analysis.md).** At 350M parameters and 15B tokens, a hybrid Kimi Delta Attention model using Muon reached loss 2.273 at 70.9% of the throughput of the fastest entry. Pure Gated DeltaNet/AdamW was fastest with loss 2.433.

- **[Making Self-Play Generalize for LLM Recursive Self-Improvement](../papers/loop-x-2612.09570/analysis.md).** After five rounds on Qwen3-8B, optimizing a generalization reward reached 62.80% on the five-benchmark math average, versus 55.66% for pass-rate-based R-Zero and 45.83% at initialization.
