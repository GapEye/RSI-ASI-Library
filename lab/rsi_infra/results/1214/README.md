# DeepSeek-V4.1-Flash-1214 on four Sparks

December 15, 2026 · [Benchmark and scoring rules](../../README.md)

**[Follow-up at 32K and 64K](thinking-64k/README.md)** — With room to finish all eight truncated programs, high reasoning solved 24 of 25 exact tasks and produced 80 feasible plans at 81.98% mean quality. All 22 previously completed answers were unchanged.

## Original 16K run

**Both modes solved 21 of 25 exact coding tasks on the first attempt.** Direct mode used 78.5% fewer completion tokens. It is the better starting point on this deployment with this budget, especially when the caller needs executable code back. High reasoning still solved four exact tasks that direct mode missed. This was one sample per mode per task, so the difference in any one category is uncertain.

| Mode | Core | Stretch | Exact pass@1 | Plan quality | Feasible plans | Completion tokens |
|---|---:|---:|---:|---:|---:|---:|
| Direct | 18/20 | 3/5 | 21/25 (84%) | 26.13% | 32/80 | 62,432 |
| High reasoning | 17/20 | 4/5 | 21/25 (84%) | 0.00% | 0/80 | 290,911 |

The plan quality score includes submission failures. **All five high-reasoning planning requests spent their entire 16,384-token allowance on reasoning and returned no code.** That zero measures the model's ability to deliver under the cap. It cannot tell us how good its plans would be with a larger allowance. Of all high-mode completion tokens, 275,973 (94.9%) were reported as reasoning. Eight of 30 high and one of 30 direct responses ended at the cap.

This is a local benchmark inspired by [DeepSeek's description](https://api-docs.deepseek.com/news/news261214/). The 84% here is not comparable with the 48.1% in [DeepSeek's internal results](https://api-docs.deepseek.com/img/v4.1_261214_rsi_bench_en.png). The model wrote standalone Python programs for infrastructure simulations. We did not test recursive training or Ascend kernels.

## The same score came from different programs

Both modes passed 17 exact tasks, including dynamic parity constraints on a changing network and the impact of individual router failures on service. Each solved four that the other missed. No exact task failed in both modes. There was no second try or automated selector.

| Domain, five exact tasks each | Direct | High reasoning |
|---|---:|---:|
| Communication | 5/5 | 5/5 |
| Reinforcement learning | 5/5 | 3/5 |
| Agent harnesses | 3/5 | 5/5 |
| Fault-tolerant storage | 4/5 | 4/5 |
| Cluster diagnosis | 4/5 | 4/5 |

| Only solved by | Task | What the other submission did |
|---|---|---|
| Direct | Rollout partition | High reasoning returned no code before the token cap. |
| Direct | Rollout diversity | High reasoning returned no code before the token cap. |
| Direct | Fault localization | High reasoning returned an unfinished program at the cap. |
| Direct | Journal replay | High reasoning kept only one open transaction. Beginning transaction 2 discarded transaction 1's writes. On the first failed case, committing transaction 1 last should have restored x to 3. The program returned 0. |
| High reasoning | Tool dispatch | Direct mode included a retry time already reached when the lock was still busy. Simulated time could stop advancing. The worker hit its CPU limit. |
| High reasoning | Clock skew | For an isolated clock with bounds [-3, 4], direct mode returned [-3, 0]. It passed 15 of 32 cases. |
| High reasoning | Shared tool motifs | Direct mode reached the token cap. |
| High reasoning | Single-copy exposure | Direct mode ended with a placeholder and returned None on every case. |

## Planning under a runtime limit

Each generated function has four CPU seconds for its full 16-instance batch. Cost is checked independently. A feasible plan scores the known optimum divided by the plan cost. All five problems have equal weight.

| Challenge | Direct quality | Direct outcome | Greedy reference |
|---|---:|---|---:|
| Collective routing | 76.69% | 16 feasible | 79.16% |
| Probe cover | 0% | CPU limit | 79.80% |
| Rollout placement | 53.94% | 16 feasible | 71.16% |
| Tool scheduling | 0% | 16 IndexErrors. The initial worker selection used durations as worker IDs. | 74.79% |
| Recovery packs | 0% | CPU limit | 77.19% |
| **Mean** | **26.13%** | **32 of 80 feasible, none optimal** | **76.42%** |

A diagnostic reran the two timed-out programs one instance at a time with a fresh four-second allowance each. Recovery packs returned 16 feasible plans averaging 84.28%. Probe cover returned 11 feasible plans, and five still hit the limit. This diagnostic used the original code and a different time budget. It did not change either score.

The [blind calibration trial](../calibration/README.md) reached 91.47% plan quality and 17 optima with five independent coding assistant submissions. That check shows room at both ends of the scale. Its unpinned agent settings prevent a matched model comparison.

## Run record and reproduction

Inference used the existing four-rank GB10 service with the [1214 checkpoint](https://huggingface.co/deepseek-ai/DeepSeek-V4.1-Flash-1214/tree/8108c1f477ea07125394e8be834696f6f9b13cfe) and the [four-Spark recipe](https://github.com/MiaAI-Lab/DeepSeek-V4.1-Flash-1214-4x-DGX-Sparks/tree/93d1e1196ba38188504d57c2253837c25e9bef24) recorded in the deployment inventory. The controller graded on CPU with Python 3.14.4 and Bubblewrap 0.11.1. The model saw only one user prompt for each task. Submitted settings were temperature 1, top-p 1, seed 1214 and 16,384 maximum generated tokens. The two modes set reasoning effort to high or none and enabled or disabled template thinking respectively. Every response matched the requested model ID.

| Batch | Concurrency | Elapsed generation | Tokens | Scores and response files |
|---|---:|---:|---:|---|
| Direct core | 10 | 98.0 s | 18,728 | [Scores](direct/core/scores.json) · [Run](direct/core/) |
| Direct advanced | 6 | 236.8 s | 43,704 | [Scores](direct/advanced/scores.json) · [Run](direct/advanced/) |
| High core | 10 | 1,000.7 s | 147,540 | [Scores](thinking/core/scores.json) · [Run](thinking/core/) |
| High advanced | 6 | 1,118.3 s | 143,371 | [Scores](thinking/advanced/scores.json) · [Run](thinking/advanced/) |

Some batches overlapped on the same endpoint. Elapsed times include contention and should not be added or interpreted as a controlled speed comparison. The high core run began at commit `b2c606b` and high advanced at `e9b939d`. The direct runs also include grading-environment fingerprints. We checked the same prompt, input and expected-output hashes for both modes and replayed all four batches. Only the model's final responses and usage metadata are retained.

Run from the repository root.

```sh
D=lab/rsi_infra/results/1214
python3 -m lab.rsi_infra compare "$D/thinking" "$D/direct"
for mode in thinking direct
do
  for track in core advanced
  do
    python3 -m lab.rsi_infra replay "$D/$mode/$track"
  done
done
python3 -m lab.rsi_infra replay "$D/thinking/core" --explain journal_replay
```
