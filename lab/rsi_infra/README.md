# RSI Infra

A repeatable Python coding benchmark for model-training infrastructure. Each model receives the same 30 prompts without access to tests, tools or a feedback loop. Report three numbers side by side.

| Section | Tasks | Cases | Score |
|---|---:|---:|---|
| Core | 20 | 628 | Fraction of tasks passing every case on the first submission |
| Stretch | 5 | 111 | Same rule on large inputs that reward efficient algorithms |
| Optimization | 5 | 80 | Mean plan quality across five problems with verified attainable optima |

[DeepSeek's December 14 release](https://api-docs.deepseek.com/news/news261214/) describes its Internal-RSI-Infra-Bench and a separate test for Ascend 950DT kernels. The [published chart](https://api-docs.deepseek.com/img/v4.1_261214_rsi_bench_en.png) gives aggregate scores. We could find no released task set, scoring code or detailed evaluation protocol for the internal infrastructure test. The five subject areas and first-attempt metric guided this independent suite. The tasks, model settings and grading rules are our own. Scores cannot be converted to DeepSeek's numbers.

This tests code generation for simulated infrastructure problems. It does not exercise real accelerator kernels, distributed deployments, multi-file repository changes, or a training loop in which a model improves itself.

## DeepSeek on four Sparks

With high reasoning and a 65,536-token cap, DeepSeek-V4.1-Flash-1214 solved 24 of 25 exact tasks and produced 80 feasible plans at 81.98% mean quality. At 16,384 tokens it solved 21 exact tasks and returned no planning programs. All eight interrupted responses recovered at 64K. Only rollout placement needed more than 32K. Total completion tokens rose 17.7% from 16K to 64K.

[Matched 16K, 32K and 64K runs](results/1214/thinking-64k/README.md) · [Original direct and high-reasoning comparison](results/1214/README.md)

## Run from the repository root

Use Linux with a merged `/usr`, system Python 3.11+ at `/usr/bin/python3`, and Bubblewrap with working unprivileged user namespaces and `--disable-userns`. The reference controller used Python 3.14.4 and Bubblewrap 0.11.1. All Python code uses the standard library. Use the same controller and Python version for comparison, especially for timing-sensitive programs.

```sh
python3 -m unittest discover -s lab/rsi_infra/tests
python3 -m lab.rsi_infra verify
python3 -m lab.rsi_infra prompt journal_replay
```

The tests include small independent enumerations, alternative implementations, malformed plans, interleaved journal commits, a mock chat endpoint and an offline round trip. The verifier runs every reference solution or greedy baseline through the same isolated worker as a submission, then checks that a null program fails.

### Capricorn

The default endpoint is the local SSH forward at `http://127.0.0.1:8888/v1`. The client checks the model ID before submitting requests. Each command uses a fresh output directory. The default `--track all` runs all 30 tasks. Select `core`, `stretch`, `optimize` or `advanced` (stretch plus optimization) for a subset.

```sh
D=lab/rsi_infra/runs
python3 -m lab.rsi_infra run "$D/thinking" --track all --mode high
python3 -m lab.rsi_infra run "$D/direct" --track all --mode none
python3 -m lab.rsi_infra compare "$D/thinking" "$D/direct"
python3 -m lab.rsi_infra replay "$D/thinking" --explain journal_replay
```

The Capricorn profile requests DeepSeek-V4.1-Flash-1214, temperature 1, top-p 1, seed 1214 and a 16,384-token generation limit shared by reasoning and final code. High reasoning is the default. Adjust `--jobs` to the available request slots. Concurrency defaults to eight. A fixed seed is a request to the server and does not guarantee identical completions across engines.

### Comparing token budgets

The default HTTP read timeout is 1,200 seconds per request. Slow or heavily batched deployments may need more time to produce a long completion. For a matched budget comparison, keep the endpoint, model, prompts, sampling settings and number of workers fixed.

```sh
D=lab/rsi_infra/runs
python3 -m lab.rsi_infra run "$D/high-16k" --mode high --max-tokens 16384
python3 -m lab.rsi_infra run "$D/high-64k" --mode high --max-tokens 65536 --request-timeout 7200
python3 -m lab.rsi_infra.budget "$D/high-16k" "$D/high-64k"
```

Check the model server's output cap separately from its context length. A server can silently shorten requests. When verified, record the server limit as the positive integer `server_max_tokens` in `serving.json` at the run or combined directory being compared. Include the verification method. The budget tool uses the smaller of this value and the requested limit. Without the file it uses the requested limit.

The budget report compares the two observed scores. It also takes the longer run alone and counts each answer exceeding the old cap as a truncation, which earns zero under the grading rules. Comparing that projection with the full longer run isolates the points that required extra tokens on the observed generations. Compare the projection with the actual short run to check for other differences. An identical seed cannot prove that the model generated the same hidden reasoning in both runs.

### Other chat models

Use `--profile standard` for a Chat Completions endpoint. This sends a single user message, model ID, token limit and `stream=false`. It omits DeepSeek-specific fields. Seed, temperature, top-p and reasoning effort are sent only if specified. The endpoint should return a model ID, one choice, a finish reason and a string in `message.content`. Usage is optional. Change the token field with `--token-field max_completion_tokens` if needed.

```sh
python3 -m lab.rsi_infra run lab/rsi_infra/runs/other --track all \
  --profile standard --base-url http://127.0.0.1:8000/v1 \
  --model "$MODEL_ID" --jobs 4 --max-tokens 16384
```

For authenticated endpoints, add `--api-key-env NAME`, where NAME is the name of an existing environment variable. Use a trusted HTTPS server or loopback. The runner never stores that value. It records both requested and returned model IDs. Check aliases and provider defaults before interpreting differences.

### Offline or custom inference

```sh
python3 -m lab.rsi_infra export --track all > prompts.jsonl
# Feed each messages array to the model exactly once. Write answers.jsonl as described below.
python3 -m lab.rsi_infra ingest lab/rsi_infra/runs/offline answers.jsonl \
  --track all --model "$MODEL_ID"
```

The export contains `slug`, `prompt_sha256` and `messages` only. For each row preserve `slug` and `prompt_sha256`, add `answer` containing the unedited final text and `finish` containing the finish reason. The default finish reason is `stop`. Duplicate IDs, missing answers or mismatched prompt hashes are rejected. Offline model labels and generation settings are self-reported. Keep a separate record of that inference configuration.

## Tasks

| Domain | Core | Stretch | Optimization |
|---|---|---|---|
| Communication | Variable all-to-all layout, weighted fair transfers, crossbar scheduling, reserved links | Changing parity constraints | Route unsplittable flows |
| Reinforcement learning | Interleaved advantages, masked group policy loss, versioned replay, rollout partitioning | Diversity under batch limits | Place rollouts with cache reuse and padding |
| Agent harnesses | Stream reassembly, context selection, retries and locks, route ambiguity | Repeated tool sequences | Schedule a tool DAG across heterogeneous workers |
| Fault-tolerant storage | Parity recovery, journal replay, deduplicated restore, sparse snapshots | Dynamic single-copy exposure | Recover stripes from distinct racks |
| Cluster diagnosis | Wrapped counters, fault localization, clock skew, stall attribution | Single-router failure impact | Cover failed probes at minimum cost |

## What counts as a solution

Each response must contain a complete Python `solve(data)` function as raw source or one Python code block. A new worker runs each submission, calling the function once per JSON input. Only the final response is retained. The grader never chooses among alternative answers. A truncated response, syntax failure, worker failure or invalid response format earns zero on that task. Transport failures leave an incomplete run and are never resampled by the runner. For diagnosis use `replay DIR --partial` to see available answers without assigning a score to missing ones.

**Exact tasks.** The unit is one program. Any wrong answer or exception fails the task. Integer targets compare exactly, booleans remain distinct, list order matters and floating targets use absolute or relative tolerance of 1e-7. Case counts help diagnose a bug and carry no extra voting weight.

**Optimization.** Each answer supplies a concrete plan. A host-side checker reconstructs feasibility and cost. Invalid plans score zero on that instance. A valid plan earns the certified lower bound divided by its cost. Every generator constructs a feasible plan attaining the bound, checks it and withholds it from the model. Average over 16 instances per problem, then weight the five problems equally. Also report feasible plans and plans reaching the bound. A batch timeout loses the entire task.

| Task | Certificate for the minimum cost | Simple greedy quality |
|---|---|---:|
| Collective routing | Capacity-weighted mean utilization | 79.16% |
| Probe cover | Sum of dual probe weights | 79.80% |
| Rollout placement | Mandatory occupancy, launches and longest job | 71.16% |
| Tool makespan | Minimum work divided by worker count, rounded up | 74.79% |
| Recovery packs | Bytes in required rack-distinct fragments | 77.19% |
| **Mean** | | **76.42%** |

In a [blind coding assistant trial](results/calibration/README.md), every plan was feasible. Average quality reached 91.47% and 17 of 80 plans reached the optimum. Keep plan quality separate from exact pass rates. These tasks are designed to reveal differences near the high end. Saturation must be checked empirically for each new model family.

### Isolation and audit

Bubblewrap starts a fresh network and process namespace with no home, checkout, API credentials or expected outputs mounted. Only the interpreter, system libraries and worker are present, read-only. The worker has a 384 MiB address-space limit, a 4-second soft CPU limit (5-second hard limit), a 10-second parent timeout and a 4 MiB output file limit. No child processes are allowed. Failure to launch isolation stops grading. Use a disposable host for deliberately hostile submissions. The evaluator is designed for ordinary model-generated code.

A run stores the request configuration, task fingerprints, one JSON file per answer, timing and completion counts when available, and a score report. The comparison command accepts a single run or a directory of disjoint runs with matching model and decoding settings. It checks task definitions, answer hashes and summaries. Replay re-executes the answers and checks the resulting grades. The `--explain TASK` option prints the first failing exact case or lowest-quality plan, which may be large.

For a model comparison, preselect the same tasks, input version, serving conditions, tools and generation budget. Report any differences in reasoning support or sampling settings. For stronger evidence, repeat the whole comparison with the same predeclared seeds for each model and report variation across runs. Do not pick the best seed. Treat this public suite as a regression set once a model has seen the solutions. Use new unpublished tasks to test transfer. The 819 cases exercise 30 submitted programs and are correlated within each task.
