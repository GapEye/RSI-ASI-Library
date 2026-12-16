"""Deterministic coding tasks for rollout processing and reinforcement learning."""

import random


GAE = """Implement solve(data) for an asynchronous rollout collector. The input has
"gamma" and "lam" in [0,1] and "steps" in arrival order. Each step is
[env, reward, value, next_value, duration, end]. Rows for the same environment
are chronological but interleaved with others. Padding (env = -1) is completely
ignored and must produce null at that position. duration is a positive number
of primitive steps. The supplied reward already accounts for within-step discount.

Return one [advantage, value_target] per non-padding row, in the original order.
Use semi-Markov generalized advantage estimation. The TD error is
reward + gamma**duration * bootstrap - value. A true terminal (end=1) has
bootstrap zero. Both a time-limit truncation (end=2) and continuation (end=0)
bootstrap from the supplied next_value, even at the end of the buffer.
Advantage equals TD error plus (gamma * lam)**duration times the next advantage
for this env, taking that next advantage as zero if THIS row ends an episode
(end 1 or 2) or no later real row exists for this env. value_target = value +
advantage. An env may reset repeatedly. There are at most 5000 rows.

Example input {"gamma":0.5,"lam":1,"steps":[[0,1,2,4,1,0],[1,3,1,10,1,2],
[-1,0,0,0,1,0],[0,6,4,9,1,1]]} gives [[2,4],[7,8],null,[2,6]]."""


def interleaved_gae(data):
    gamma, lam = data["gamma"], data["lam"]
    carry = {}
    out = []
    for env, reward, value, following, duration, end in reversed(data["steps"]):
        if env == -1:
            out.append(None)
            continue
        delta = reward - value
        if end != 1:
            delta += gamma**duration * following
        if end == 0:
            delta += (gamma * lam)**duration * carry.get(env, 0)
        carry[env] = delta
        out.append([delta, value + delta])
    return out[::-1]


def _gae_cases():
    rng = random.Random(739115)
    cases = [
        {"gamma": 0.9, "lam": 0.9, "steps": []},
        {"gamma": 1, "lam": 0.4, "steps": [[-1, 1, 2, 3, 2, 2]]},
        {"gamma": 0.5, "lam": 1, "steps": [
            [0, 1, 2, 4, 1, 0], [1, 3, 1, 10, 1, 2],
            [-1, 0, 0, 0, 1, 0], [0, 6, 4, 9, 1, 1],
        ]},
        {"gamma": 0.75, "lam": 0.5, "steps": [
            [2, -1, 2, 3, 2, 0], [2, 0, 3, 100, 1, 2],
            [2, 10, -1, 15, 3, 1], [2, 0, 0, 1, 1, 0],
        ]},
    ]
    for i in range(24):
        count = (1, 2, 4, 11)[i % 4]
        steps, values = [], {}
        for _ in range(3000 if i == 23 else 8 + 5 * i):
            env = rng.choice([-1, *range(count)])
            end = rng.choice([0, 0, 0, 0, 1, 2])
            value = values.pop(env, rng.randint(-12, 12) / 4)
            nxt = rng.randint(-12, 12) / 4
            if env >= 0 and end == 0:
                values[env] = nxt
            steps.append([env, rng.randint(-6, 6), value, nxt, rng.randint(1, 5), end])
        cases.append({"gamma": (0, 1, 0.97, 0.5)[i % 4],
                      "lam": (1, 0.92, 0, 0.5, 0.95)[i % 5], "steps": steps})
    return cases


POLICY = """Implement solve(data) for a group-relative policy update on a ragged
rollout batch. Input: {"epsilon": e, "samples": [[prompt_id, reward, tokens], ...]}.
Each token is [new_log_prob, old_log_prob, mask]. mask=1 means trainable.
Ignore all other tokens, including extreme placeholder log probabilities.
Completely discard samples without trainable tokens BEFORE doing statistics.
Prompt IDs are integers and need not be contiguous or sorted.

For each prompt, standardize its surviving sample rewards using that prompt's
mean and population standard deviation (no epsilon). The resulting advantage A
is zero for constant rewards, including singleton groups. For each valid token
compute r = exp(new_log_prob - old_log_prob), c = clamp(r, 1-e, 1+e), and
surrogate = min(r*A, c*A). Average the surrogate over tokens within a sample,
then average the sample means within a prompt, then average prompt means.
Negate the result to obtain loss. Also compute clip_fraction, the fraction of
ALL trainable tokens for which r is strictly outside the clipping interval,
regardless of A. Return [loss, clip_fraction] or [0,0] if no active tokens.
Rewards are integers in [-100,100], valid log probabilities in [-20,0], and
0 < e < 1. At most 500 samples, each with at most 100 tokens.

Example {"epsilon":0.2,"samples":[[7,1,[[0,0,1]]],[7,3,[[-1,-2,1]]],
[7,99,[[0,-900,0]]]]} gives [-0.1,0.5]."""


def group_policy_loss(data):
    import math
    groups = {}
    for prompt, reward, tokens in data["samples"]:
        valid = [math.exp(new - old) for new, old, mask in tokens if mask == 1]
        if valid:
            groups.setdefault(prompt, []).append((reward, valid))
    if not groups:
        return [0, 0]
    low, high = 1 - data["epsilon"], 1 + data["epsilon"]
    total = clipped = 0
    means = []
    for samples in groups.values():
        mu = sum(y for y, _ in samples) / len(samples)
        std = math.sqrt(sum((y - mu)**2 for y, _ in samples) / len(samples))
        group_sum = 0.0
        for y, ratios in samples:
            adv = (y - mu) / std if std else 0.0
            scores = []
            for r in ratios:
                c = max(low, min(high, r))
                clipped += int(r != c)
                total += 1
                scores.append(min(r * adv, c * adv))
            group_sum += math.fsum(scores) / len(scores)
        means.append(group_sum / len(samples))
    return [-math.fsum(means) / len(means), clipped / total]


def _policy_cases():
    rng = random.Random(770043)
    cases = [
        {"epsilon": 0.2, "samples": []},
        {"epsilon": 0.2, "samples": [[3, 90, []], [8, 9, [[0, -1000, 0]]]]},
        {"epsilon": 0.2, "samples": [
            [7, 1, [[0, 0, 1]]], [7, 3, [[-1, -2, 1]]], [7, 99, [[0, -900, 0]]],
        ]},
        {"epsilon": 0.1, "samples": [
            [1, 0, [[-20, 0, 1]]], [1, 0, [[-1, -5, 1]]], [0, 3, [[0, 0, 1]]],
        ]},
        {"epsilon": 0.25, "samples": [
            [7, 1, [[-1, -3, 1], [-3, -1, 1]]], [8, 5, [[-1, -1, 1]]],
            [7, 5, [[-3, -2, 1]]], [7, 4, []], [8, -3, [[-1, -1, 1]]],
        ]},
    ]
    for i in range(23):
        samples = []
        for _ in range(8 + 2 * i):
            tokens = []
            for _ in range(rng.randint(0, 15)):
                if rng.random() < 0.3:
                    tokens.append([0, -1000, 0])
                else:
                    old = -rng.randint(7, 80) / 10
                    tokens.append([old + rng.randint(-15, 7) / 10, old, 1])
            samples.append([rng.randint(1, i % 8 + 1) * 31, rng.randint(-4, 4), tokens])
        cases.append({"epsilon": rng.choice([0.1, 0.2, 0.5]), "samples": samples})
    return cases


REPLAY = """Implement solve(data) for a prioritized replay buffer shared by async
learners. data has positive integer "capacity" C and an ordered list "ops".
Start with C empty slots, indexed from 0, and next ticket 0. Process each op:

* [0,w] inserts an experience of nonnegative integer weight w. Assign the next
  ticket t, replacing any occupant of physical slot t % C, then increment the
  ticket counter. A weight of zero still occupies the slot.
* [1,t,w] sets the weight of ticket t to w ONLY if that exact ticket currently
  occupies its slot. Ignore stale, evicted, and not-yet-issued tickets.
* [2,u] draws without modifying the buffer. If total weight W is zero, emit -1.
  Otherwise set x = u % W and emit the ticket in the FIRST slot whose inclusive
  prefix weight in PHYSICAL SLOT ORDER is strictly greater than x.

Return the list of emitted ticket integers, in order. All op operands are
nonnegative integers up to 10**18. Use exact integer arithmetic, including when
W is large. Up to 30,000 operations and C <= 15,000 per call. Target logarithmic
time per operation or faster. Rebuilding or scanning all slots per draw can
time out.

Example {"capacity":2,"ops":[[0,2],[0,3],[2,2],[0,4],[1,0,9],[2,0],
[1,2,0],[2,4],[1,1,0],[2,1]]} returns [1,2,1,-1]."""


def versioned_replay(data):
    capacity = data["capacity"]
    base = 1 << (capacity - 1).bit_length()
    tree = [0] * (base * 2)
    ids = [-1] * capacity
    next_id = 0
    result = []
    for op in data["ops"]:
        if op[0] == 2:
            if not tree[1]:
                result.append(-1)
                continue
            target = op[1] % tree[1]
            node = 1
            while node < base:
                node *= 2
                if target >= tree[node]:
                    target -= tree[node]
                    node += 1
            result.append(ids[node - base])
            continue
        if op[0] == 0:
            slot = next_id % capacity
            ids[slot] = next_id
            next_id += 1
        else:
            slot = op[1] % capacity
            if ids[slot] != op[1]:
                continue
        node = base + slot
        diff = op[-1] - tree[node]
        while node:
            tree[node] += diff
            node //= 2
    return result


def _replay_cases():
    rng = random.Random(88754)
    big = 10**18
    cases = [
        {"capacity": 1, "ops": []},
        {"capacity": 2, "ops": [[0, 2], [0, 3], [2, 2], [0, 4], [1, 0, 9],
                                [2, 0], [1, 2, 0], [2, 4], [1, 1, 0], [2, 1]]},
        {"capacity": 3, "ops": [[2, 0], [1, 0, 3], [0, big - 1], [0, 1],
                                [0, 4], [2, big - 2], [2, big - 1], [2, big]]},
    ]
    for i in range(21):
        capacity = (1, 2, 7, 8, 11, 21, 24)[i % 7]
        ops = []
        issued = 0
        for _ in range(60 + 5 * i):
            kind = rng.choice([0, 0, 1, 1, 2, 2, 2])
            weight = rng.choice([0, 0, 1, 2, 3, 100, big, rng.randrange(1000)])
            if kind == 0:
                ops.append([0, weight])
                issued += 1
            elif kind == 1:
                ops.append([1, rng.randint(max(0, issued - 2 * capacity), issued + 2), weight])
            else:
                ops.append([2, rng.choice([0, big, rng.randrange(500), rng.randrange(big)])])
        cases.append({"capacity": capacity, "ops": ops})
    # Repeated changes to the prefix sums defeat per-draw scans or rebuilds.
    capacity = 12001
    ops = [[0, rng.randrange(9)] for _ in range(capacity)]
    for i in range(13500):
        ops.append([2, rng.randrange(50000)])
        if i % 4 == 0:
            ops.append([1, rng.randrange(capacity), rng.randrange(10)])
    cases.append({"capacity": capacity, "ops": ops})
    return cases


PARTITION = """Implement solve(data) to shard ordered RL rollouts across synchronized
learner ranks. Input fields: "lengths" is a nonempty list of positive token
counts, "ranks" is an integer k between 1 and len(lengths), and "quantum"
is a positive integer q. Split the list, without reordering or dropping items,
into exactly k nonempty contiguous batches, one per rank. Each rank pads all
its sequences to the smallest multiple of q at least as large as that batch's
maximum length. Model its attention work as batch size times padded length
SQUARED. All costs are exact integers.

First minimize the maximum work of any rank. Among partitions attaining that
global minimum, minimize the SUM of all ranks' work. Break any remaining ties
by choosing the lexicographically smallest list of cut positions. A cut is
the number of sequences strictly before the next batch, so there are k-1
cuts, excluding 0 and n. Return [maximum_work, total_work, cuts].
n <= 350, k <= 24, lengths <= 1000000, q <= 256. Exhaustive search will time out.

Example {"lengths":[2,2,5,3,2],"ranks":3,"quantum":2} gives [36,76,[2,3]]."""


def rollout_partition(data):
    q, k = data["quantum"], data["ranks"]
    costs = [((x + q - 1) // q * q)**2 for x in data["lengths"]]
    n = len(costs)
    # At a fixed work ceiling, greedily taking the longest feasible prefix
    # minimizes the number of batches. Any batch can be split at no extra peak.
    lower, upper = max(costs), n * max(costs)
    while lower < upper:
        bound = (lower + upper) // 2
        count, size, largest = 1, 0, 0
        for cost in costs:
            if max(largest, cost) * (size + 1) > bound:
                count += 1
                size, largest = 0, 0
            size += 1
            largest = max(largest, cost)
        if count <= k:
            upper = bound
        else:
            lower = bound + 1
    # Fix the global peak before minimizing total cost. A locally better peak
    # may be hidden by another rank, so a single best pair per prefix is unsafe.
    prev = {n: (0, [])}
    for parts in range(1, k + 1):
        current = {}
        for i in range(k - parts, n - parts + 1):
            largest = 0
            for j in range(i + 1, n - parts + 2):
                largest = max(largest, costs[j - 1])
                work = (j - i) * largest
                if work > lower:
                    break
                if j not in prev:
                    continue
                suffix, cuts = prev[j]
                if i not in current or work + suffix < current[i][0]:
                    current[i] = (work + suffix, [j] + cuts)
        prev = current
    total, cuts = prev[0]
    return [lower, total, cuts[:-1]]


def _partition_cases():
    rng = random.Random(47517)
    cases = [
        {"lengths": [2, 2, 5, 3, 2], "ranks": 3, "quantum": 2},
        {"lengths": [11], "ranks": 1, "quantum": 4},
        {"lengths": [1, 3, 4, 2], "ranks": 4, "quantum": 4},
        {"lengths": [3] * 13, "ranks": 5, "quantum": 2},
        {"lengths": [2, 2, 2, 3, 10], "ranks": 3, "quantum": 1},
        {"lengths": [10, 3, 2, 2, 2], "ranks": 3, "quantum": 1},
        {"lengths": [1, 2, 3, 4, 5, 6, 7, 8, 9], "ranks": 1, "quantum": 8},
    ]
    for i in range(24):
        n = 5 + 2 * i if i < 21 else (90, 185, 325)[i - 21]
        lengths = [rng.randint(1, 500) for _ in range(n)]
        if i % 3 == 0:
            lengths[rng.randrange(n)] = 1000000
        cases.append({"lengths": lengths, "ranks": rng.randint(2, min(n, 24)),
                      "quantum": rng.choice([1, 7, 8, 64, 256])})
    return cases


TASKS = [
    ("interleaved_gae", GAE, _gae_cases(), interleaved_gae),
    ("group_policy_loss", POLICY, _policy_cases(), group_policy_loss),
    ("versioned_replay", REPLAY, _replay_cases(), versioned_replay),
    ("rollout_partition", PARTITION, _partition_cases(), rollout_partition),
]
