"""Balanced rollout scoring with prefix reuse and padded accelerator batches."""

import random


PROMPT = """Implement solve(data) for one synchronized RL scoring step. You may
reorder rollouts. Return a concrete schedule minimizing the time until all
data-parallel workers finish. Exact optimization is not required.

data = {"workers": W, "capacity": C, "launch": H, "prefix": P, "jobs": J}.
J[i] = [p, length] identifies a rollout by its zero-based job index i, its
zero-based prompt ID p, and its response length. P[p] is that prompt's
prefix length. All lengths and C are in token blocks. Within a microbatch
the prefix is cached ONCE per distinct prompt, and all responses are padded
to the longest response in that microbatch. Reusing the same prompt in
another microbatch incurs the prefix again, even on the same worker.

Return a list of W workers. Each worker is a list of nonempty microbatches.
Each microbatch is a list of integer job indices. Use every index exactly
once. A worker may be idle ([]). Each microbatch must fit in C blocks:
  occupied = sum(P[p] for distinct p present) + job_count * max_response_length
  batch_time = H + occupied
Workers run in parallel, each executing its microbatches serially. Minimize
the maximum over workers of the sum of their batch times.

A valid plan scores lower_bound / maximum_time, higher is better. Invalid
plans score zero. For a prompt with n jobs, total raw response length s and
longest response m, its occupied contribution is at least
P[p] + s + min(P[p], n*m - s), since it either repeats a prefix or pads all
its jobs together. Let B be the sum of these bounds over nonempty prompts.
At least ceil(B/C) launches are needed. The time bound is the larger of
ceil((B + H*ceil(B/C))/W) and H + the largest single-job occupancy.

2 <= W <= 12, 1 <= C <= 1024, 1 <= H <= C, 1..2500 jobs, all lengths
positive integers. Each job fits on its own. Example: for {"workers":2,
"capacity":12,"launch":3,"prefix":[4,2],"jobs":[[0,3],[1,5],[0,2]]},
[[[0,2]],[[1]]] has worker times 13 and 10, so its cost is 13."""


def baseline(data):
    """First fit by decreasing response length, followed by longest batch first."""
    jobs, prefix = data["jobs"], data["prefix"]
    batches = []
    for i in sorted(range(len(jobs)), key=lambda i: (-jobs[i][1], jobs[i][0])):
        prompt, length = jobs[i]
        for batch in batches:
            # Batch maxima never increase under this ordering.
            extra = batch[1] + (0 if prompt in batch[2] else prefix[prompt])
            if batch[0] + extra <= data["capacity"]:
                batch[0] += extra
                batch[2].add(prompt)
                batch[3].append(i)
                break
        else:
            batches.append([prefix[prompt] + length, length, {prompt}, [i]])
    plan = [[] for _ in range(data["workers"])]
    loads = [0] * len(plan)
    for slots, _, _, indices in sorted(batches, key=lambda x: -x[0]):
        w = min(range(len(plan)), key=loads.__getitem__)
        plan[w].append(indices)
        loads[w] += slots + data["launch"]
    return plan


def cost(data, answer):
    """Reconstruct all loads. Check each ID before indexing, never coerce values."""
    if type(answer) is not list or len(answer) != data["workers"]:
        return None
    jobs = data["jobs"]
    seen = set()
    peak = 0
    for worker in answer:
        if type(worker) is not list or len(worker) > len(jobs) - len(seen):
            return None
        load = 0
        for batch in worker:
            if type(batch) is not list or not 1 <= len(batch) <= len(jobs) - len(seen):
                return None
            longest = 0
            prompts = set()
            for index in batch:
                if type(index) is not int or not 0 <= index < len(jobs) or index in seen:
                    return None
                seen.add(index)
                p, length = jobs[index]
                prompts.add(p)
                longest = max(longest, length)
            blocks = len(batch) * longest + sum(data["prefix"][p] for p in prompts)
            if blocks > data["capacity"]:
                return None
            load += data["launch"] + blocks
        peak = max(peak, load)
    return peak if len(seen) == len(jobs) else None


def lower(data):
    """Charge each padded response to its prompt. One batch implies padding
    to at least that prompt's maximum, multiple batches pay another prefix.
    The total-block bound also forces a minimum number of serial launches
    summed across workers. The largest job must run somewhere, even if alone.
    """
    prefix = data["prefix"]
    groups = {}
    single = 0
    for p, length in data["jobs"]:
        groups.setdefault(p, []).append(length)
        single = max(single, prefix[p] + length)
    blocks = 0
    for p, lengths in groups.items():
        raw = sum(lengths)
        blocks += prefix[p] + raw + min(prefix[p], len(lengths) * max(lengths) - raw)
    c, h, w = data["capacity"], data["launch"], data["workers"]
    launches = (blocks + c - 1) // c
    return max(h + single, (blocks + h * launches + w - 1) // w)


def _case(rng, workers, pairs, unit, spread, share, launch):
    # Build full microbatches in pairs at different response lengths. Split
    # prompts save enough padding to pay for the duplicated prefix, while a
    # nonsplit family can have jitter up to the cost of one prefix. Thus each
    # group's contribution meets its independent bound. Shuffle both ID spaces
    # and retain only the instance, never a solution or any membership labels.
    c = 64 * unit
    prefixes, jobs, batches = [], [], []
    for _ in range(pairs):
        short, long = unit, spread * unit
        while True:
            count = rng.randint(3, 6)
            sizes = [rng.randint(3 * unit, 10 * unit) for _ in range(count - 1)]
            residual = c - sum(sizes)
            high_n = (residual - 3 * unit) // long
            if high_n < count:
                continue
            sizes.append(residual - high_n * long)
            lows = [(s + long - short - 1) // (long - short) for s in sizes]
            low_n = high_n * spread
            if sum(lows) <= low_n:
                break
        highs = [1] * count
        for counts, total in ((lows, low_n), (highs, high_n)):
            for _ in range(total - sum(counts)):
                counts[rng.randrange(count)] += 1
        left, right = [], []
        for size, lo, hi in zip(sizes, lows, highs):
            linked = rng.random() < share
            for batch, length, n in ((left, short, lo), (right, long, hi)):
                if batch is left or not linked:
                    prefixes.append(size)
                # Keep at least one longest response and bound total savings
                # from splitting shorter siblings by the prefix cost.
                budget = 0 if linked else size
                for j in range(n):
                    reduction = rng.randint(0, min(length // 2, budget)) if j else 0
                    budget -= reduction
                    batch.append(len(jobs))
                    jobs.append([len(prefixes) - 1, length - reduction])
        batches.extend([left, right])
    prompt_ids = list(range(len(prefixes)))
    job_ids = list(range(len(jobs)))
    rng.shuffle(prompt_ids)
    rng.shuffle(job_ids)
    data = dict(workers=workers, capacity=c, launch=launch,
                prefix=[None] * len(prefixes), jobs=[None] * len(jobs))
    for i, size in enumerate(prefixes):
        data["prefix"][prompt_ids[i]] = size
    for i, (p, length) in enumerate(jobs):
        data["jobs"][job_ids[i]] = [prompt_ids[p], length]
    # A transient schedule certifies that the analytic bound is tight.
    witness = [[] for _ in range(workers)]
    for i, batch in enumerate(batches):
        witness[i % workers].append([job_ids[j] for j in batch])
    assert cost(data, witness) == lower(data)
    return data


def _cases():
    rng = random.Random(2026121517)
    cases = []
    for i, workers in enumerate([2, 3, 5, 4, 6, 8, 3, 5, 6, 7, 8, 10, 6, 8, 10, 12]):
        pairs = workers * (1 + i // 8)
        unit = rng.choice([4, 6, 8, 12, 16])
        cases.append(_case(rng, workers, pairs, unit, rng.randint(3, 6),
                           [0.25, 0.5, 0.75, 1.0][i % 4], rng.randint(8, 32) * unit))
    return cases


OPT = [("rl", "rollout_placement", PROMPT, _cases(), baseline, cost, lower)]
