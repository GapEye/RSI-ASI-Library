# How much did truncation cost DeepSeek?

DeepSeek-V4.1-Flash-1214 · Four DGX Sparks · December 15, 2026 · [RSI Infra](../../../README.md)

**Truncation accounted for three of the four exact-task failures and all five missing planning programs at 16K.** With high reasoning and 65,536 completion tokens available per response, DeepSeek passed 24 of 25 exact tasks and produced 80 feasible plans. Mean plan quality rose from zero to 81.98%. None of the 80 plans reached the known optimum.

| Mode | Effective cap | Truncated | Core | Stretch | Exact pass@1 | Plan quality | Feasible | Completion tokens |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| [Direct](../direct/) | 16,384 | 1/30 | 18/20 | 3/5 | 84% | 26.13% | 32/80 | 62,432 |
| [High](../thinking/) | 16,384 | 8/30 | 17/20 | 4/5 | 84% | 0.00% | 0/80 | 290,911 |
| [High](../thinking-32k/) | 32,768 | 1/30 | 19/20 | 5/5 | 96% | 67.58% | 64/80 | 337,977 |
| **High** | **65,536** | **0/30** | **19/20** | **5/5** | **96%** | **81.98%** | **80/80** | **342,371** |

At 16K, high reasoning tied direct mode on exact tasks and trailed by 26.13 percentage points on plan quality. At 64K, high reasoning led the original direct run by 12 points on exact tasks and 55.85 points on quality. Direct mode was only run at 16K. The matched budget comparison uses the three high-reasoning runs.

## How we isolated truncation

We ran all 30 tasks afresh at each budget, with one submission per task and no selection across runs. For every one of the 22 responses that finished normally at 16K, the 64K run returned **byte-identical final text and the same completion token count**. The same held for all 29 responses that finished normally at 32K. Seven of the eight truncated responses at 16K returned no code. The partial fault localization answer was an exact prefix of the finished answer.

We also applied each shorter cap to the 64K run in isolation. Under the benchmark rules, a response that would have exceeded the cap earns zero. This reproduced both shorter runs' exact scores, feasible counts and plan quality, including the score for each individual task. The entire observed gain came from the eight interrupted responses. This is evidence for one seed on this deployment. The saved answers cannot establish that hidden reasoning was identical.

[16K versus 64K by task](paired-16k.json) · [32K versus 64K by task](paired-32k.json) · [Original 16K study](../README.md)

| Truncated at 16K | Completion tokens at 64K | Result at 64K |
|---|---:|---:|
| [Fault localization](core/fault_localization.json) | 17,138 | 26/26 correct |
| [Rollout partition](core/rollout_partition.json) | 18,487 | 31/31 correct |
| [Rollout diversity](advanced/rollout_diversity.json) | 21,836 | 23/23 correct |
| [Collective routing](advanced/collective_routes.json) | 20,268 | 83.37% quality |
| [Tool scheduling](advanced/tool_makespan.json) | 22,135 | 86.39% quality |
| [Probe cover](advanced/probe_cover.json) | 22,199 | 82.27% quality |
| [Recovery packs](advanced/recovery_packs.json) | 23,307 | 85.84% quality |
| [Rollout placement](advanced/rollout_placement.json) | 37,162 | 72.02% quality |

**Only rollout placement needed more than 32K.** Its extra 4,394 tokens accounted for the final 14.40 percentage points of mean plan quality. Each of the five planning tasks has 16 cases and equal weight. Each feasible plan scores the known optimum divided by its cost. The grader allows four CPU seconds for the full batch per program.

The remaining exact failure, [journal replay](core/journal_replay.json), finished in 1,194 tokens at all three budgets. It kept only one transaction open at a time, losing earlier writes when a second transaction began. It passed 8 of 34 cases.

## Serving limits and cost

The first rerun requested 65,536 tokens. The local `dsfront` server silently clamped the request to its [32,768-token default](../thinking-32k/serving.json), even though it advertised a 1,048,576-token context. Rollout placement stopped at exactly 32,768. We retained this full run as a separate control.

For the second rerun we temporarily set `dsfront serve --max-tokens 65536`, [verified the flag on the live process](serving.json) and checked that the frontend and rank-zero executable hashes matched the control. Afterward we restored the original service configuration and verified the health endpoint and all four ranks.

Reasoning and final code share the cap. The 64K run used 342,371 completion tokens, including 309,947 reported reasoning tokens. That is **17.7% more total completion tokens** than high reasoning at 16K. The [core batch](core/scores.json) took 1,083 seconds and the [advanced batch](advanced/scores.json) took 1,497 seconds. They ran concurrently. These timings include contention.

## Reproduce the comparison

Run from the repository root in the [benchmark environment](../../../README.md). The run manifests record the prompt and case hashes. The server returned the requested model ID for every response. No reasoning text is archived.

```sh
D=lab/rsi_infra/results/1214
python3 -m lab.rsi_infra compare "$D/direct" "$D/thinking" "$D/thinking-32k" "$D/thinking-64k"
python3 -m lab.rsi_infra.budget "$D/thinking" "$D/thinking-64k"
python3 -m lab.rsi_infra.budget "$D/thinking-32k" "$D/thinking-64k"
python3 -m lab.rsi_infra replay "$D/thinking-64k/core" --explain journal_replay
python3 -m lab.rsi_infra replay "$D/thinking-64k/advanced"
```

For fresh inference, verify that the server permits 65,536 output tokens. The Capricorn profile uses temperature 1, top-p 1 and seed 1214. The longer HTTP timeout allows slow generations to complete. It leaves the grading time limit unchanged.

```sh
D=lab/rsi_infra/runs/new-64k
python3 -m lab.rsi_infra run "$D/core" --track core --jobs 10 --mode high --max-tokens 65536 --request-timeout 7200 &
core_pid=$!
python3 -m lab.rsi_infra run "$D/advanced" --track advanced --jobs 6 --mode high --max-tokens 65536 --request-timeout 7200
wait "$core_pid"
```
