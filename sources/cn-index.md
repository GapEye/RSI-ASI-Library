# Small-model training methods

Twenty in-window papers cover adapter capacity, optimizer state, distillation and data selection. Results below come from the version-1 manuscripts archived in this library. A published accelerator measurement or math result is a starting point for an architecture-editing experiment. Each analysis specifies a corresponding test and a limitation.

## Low-rank adaptation

- A rank-16 optimizer change moved 3B GSM8K exact match from 37.38% with AdamW to 42.53% with Iso-LoRA. [Rank-Efficient LoRA via Joint Tangent-Space Optimization under Isotropic Curvature](../papers/cn-x-tangent-lora/analysis.md)

- TLoRA improved both HumanEval and MBPP on Llama-2-7B with roughly half the average number of trainable parameters. [TLoRA: Task-aware Low Rank Adaptation of Large Language Models](../papers/cn-x-task-lora/analysis.md)

- A rank increase helped MNLI much more than CIFAR-100, giving a reason to test rank jointly with the task distribution. [A Fine-Grained Analysis of the LoRA Fine-Tuning Landscape with Implications for Data Selection](../papers/cn-x-lora-landscape/analysis.md)

- In a 3.1B branching workflow, raising LoRA rank from 32 to 128 failed to close a large gap to full tuning. [Procedural Knowledge Is Not Low-Rank: Why LoRA Fails to Internalize Multi-Step Procedures](../papers/cn-x-procedural-rank/analysis.md)

- A layerwise spectral threshold predicted the onset of large update directions to within a factor of two on 82.2% of scans. [The Intruder Threshold: A Spectral Law for LoRA Fine-Tuning](../papers/cn-x-intruder-threshold/analysis.md)

## Optimizer memory and training speed

- The structured update saved memory and step time at 6.89B but lost total step time at 257M. [Monarch-Muon: Structure-Aware Muon for Fast and Memory-Efficient Pretraining](../papers/cn-x-monarch-muon/analysis.md)

- Two FP32 Adam moments alone cost 8 bytes per trained parameter in the survey’s unsharded accounting. [Navigating LLM Valley: From AdamW to Memory-Efficient and Matrix-Based Optimizers](../papers/cn-x-optimizer-valley/analysis.md)

- At 1.3B, Clean approached SOAP’s validation perplexity with about one-third of its optimizer state. [Clean: Second-order LLM Training at Linear Memory Cost via Nyström Sketching](../papers/cn-x-clean-optimizer/analysis.md)

- TACO’s OPT-13B result separates a 174-fold reduction in optimizer state from a 2.9-fold reduction in total peak memory. [TACO: Ternary Absolute-max Column-wise One-sparse Optimizer for LLM Fine-Tuning](../papers/cn-x-taco/analysis.md)

- A randomized low-rank estimator fit a RoBERTa-large fine-tune in 3.83 GB versus 16.7 GB for full backpropagation. [Optimal low-rank stochastic gradient estimation for LLM training](../papers/cn-x-low-rank-gradient/analysis.md)

## Distillation

- A 0.6B student gained substantially on single-attempt math while remaining below its own pre-distillation multi-sample reach in the tested setting. [Solving Without Stopping: On-Policy Distillation at Small Scale](../papers/cn-x-small-on-policy/analysis.md)

- Self-distillation for brevity cut Qwen3-8B’s MATH-500 output length by 58.8%, with a simultaneous AIME 2025 regression. [On-Policy Self-Distillation for Reasoning Compression](../papers/cn-x-compressed-distillation/analysis.md)

- Reverse-KL distillation improved composition in the measured setup but transferred little of a strong teacher’s new factual knowledge. [On-Policy Distillation Teaches New Skills but Not New Knowledge](../papers/cn-x-distillation-skills/analysis.md)

- The entropy-sensitive distillation objective improved pass@8 most at 4B in this three-size math study. [Entropy-Aware On-Policy Distillation of Language Models](../papers/cn-x-entropy-distillation/analysis.md)

## Data selection and batch construction

- Learning a cheap utility predictor still raised 124M step time by 17% at λ=4, so token savings alone overstate efficiency. [DAiSy: Online Data Selection by Adaptive Utility Estimation for LLM Pretraining](../papers/cn-x-daisy/analysis.md)

- At 100 examples, feature selection beat full-data training on one combined metric while losing on its general benchmark component. [Follow the Features: SAE Feature-Guided Data-Efficient Instruction-Tuning of Large Language Models](../papers/cn-x-follow-features/analysis.md)

- An uncertainty-aware proxy beat random sampling on a 10% instruction-tuning subset, while human preference gains were modest. [Uncertainty-Aware Gradient Signal-to-Noise Data Selection for Instruction Tuning](../papers/cn-x-gradient-snr/analysis.md)

- The value of targeted selection shrank with increasing budget on some tasks, including a code benchmark where random selection became competitive. [A Critical Look at Targeted Instruction Selection: Disentangling What Matters (and What Doesn't)](../papers/cn-x-selection-controls/analysis.md)

- Functional checks plus structural diversity raised CodeLlama-7B ResBench pass@1 by 10.72 points, with a mixed result on a second benchmark. [Quality over Quantity: Diversity-Aware Data Selection for Efficient Verilog Code Generation](../papers/cn-x-verilog-diversity/analysis.md)

- Organizing batches improved middle-of-run GRPO accuracy more than final accuracy, with little final loss difference under SFT. [SDO: Structure-Aware Data Organization for Efficient LLM Post-Training](../papers/cn-x-structured-batches/analysis.md)
