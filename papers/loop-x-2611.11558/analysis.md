# [InfraRSI: Harnessing Recursive Self-Improvement for Training Infrastructure](https://arxiv.org/abs/2611.11558v1)

InfraRSI Team, Tian, Yuchuan, Mei, Haocheng and colleagues. First submitted 2026/11/08. Reviewed 2611.11558v1, 22 pages. [Versioned PDF](https://arxiv.org/pdf/2611.11558v1)

**Finding.** Across four training workloads InfraRSI reports mean model FLOPs utilization rising from 17.4% to 30.0%. The 2.75× best speedup was for Gemma MoE on eight H200s.

**Evidence.** Main four-workload comparison, p. 12. The system profiles whole steps, learns from unsuccessful memory configurations, and remeasures leading code and launch changes under fixed loss and timing contracts.

**Interpretation for the lab.** Speedups depend on the initial implementation and hardware. On GB10 compare against an already-tuned PyTorch baseline, time whole training steps, and log failed trials and memory peaks.
