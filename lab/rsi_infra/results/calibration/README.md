# Blind optimization check

We used this trial to check whether the optimization problems leave room for improvement when a coding assistant can produce a feasible plan. Five fresh Codex agents were each assigned a single exported prompt, one agent per problem. Each was asked to maximize its score in one submission without seeing the cases, references, other agents' work or test feedback. The permitted tool actions were reading its prompt and saving the answer. We imported the unedited source using `ingest`.

| Problem | Simple greedy | Blind submission | Optimal instances |
|---|---:|---:|---:|
| Collective routing | 79.16% | 88.74% | 0 / 16 |
| Probe cover | 79.80% | 90.22% | 5 / 16 |
| Rollout placement | 71.16% | 89.92% | 0 / 16 |
| Tool makespan | 74.79% | 90.82% | 0 / 16 |
| Recovery packs | 77.19% | 97.63% | 12 / 16 |
| **Mean quality** | **76.42%** | **91.47%** | **17 / 80** |

All 80 returned plans were feasible. A yes/no feasibility test would have given full marks. Measuring cost retained an 8.53 percentage point gap to optimal quality on average. Routing, cover and placement still separated good solutions from exact optima. Recovery packs were much closer to the ceiling.

This is an informal difficulty check. The Codex agent environment did not provide a pinned serving revision, sampling configuration or a matched token budget for this trial. This result cannot establish a model ranking or guarantee headroom for every frontier model. The timing in the offline manifest describes ingestion, not inference. The [saved scores](scores.json) contain one cost per instance. From the repository root, replay the five submitted programs with the same limits as the endpoint runs.

```sh
python3 -m lab.rsi_infra replay lab/rsi_infra/results/calibration
```
