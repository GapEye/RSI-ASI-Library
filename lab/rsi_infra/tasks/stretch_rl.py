"""Exact diversity-aware rollout segmentation under per-microbatch token caps."""

import random


PROMPT = """Implement solve(data) for an RL learner consuming an immutable ordered
rollout log. Split the whole log into exactly k nonempty contiguous microbatches.
Do not discard, duplicate, split, or reorder any rollout. Each microbatch must
have at most capacity tokens, summing the token counts of all its rollouts.

data has "ids" (prompt ID per rollout), "tokens" (parallel list of lengths),
"weights" (object mapping the decimal STRING of each prompt ID to its integer
priority), "k", and "capacity". A microbatch earns the sum of the priorities
of the DISTINCT prompt IDs it contains. A prompt may earn its priority again
in another microbatch. Return the maximum possible sum of microbatch rewards
as a single integer, or -1 if no valid split exists.

1 <= n = len(ids) = len(tokens) <= 6000, 1 <= k <= 16. IDs are nonnegative
integers up to 10**9 and may repeat arbitrarily. Weights are in [0,10**9],
token counts in [1,4096], and capacity in [1,10**8]. A single rollout can
exceed capacity. Wide windows make quadratic transitions too slow.

Example {"ids":[8,3,8,3],"tokens":[1,1,2,4],"weights":{"8":2,"3":4},
"k":2,"capacity":5} returns 10. Cutting after rollout three scores 6+4.
Cutting after rollout two would score 12 but the right batch needs 6 tokens."""


def diversity_optimum(data):
    ids, tokens, k = data["ids"], data["tokens"], data["k"]
    cap, weights = data["capacity"], data["weights"]
    n = len(ids)
    if k > n or max(tokens) > cap:
        return -1
    left = used = 0
    seen, events = {}, []
    for i, p in enumerate(ids):
        used += tokens[i]
        while used > cap:
            used -= tokens[left]
            left += 1
        events.append((left, seen.get(p, -1) + 1, weights[str(p)]))
        seen[p] = i

    # At endpoint j, a start s earns the new prompt's reward exactly when
    # its previous occurrence precedes s. Update a contiguous interval of
    # starts, then query the subinterval that fits the token budget.
    size = 1 << (n - 1).bit_length()
    impossible = float("-inf")
    prev = [0] + [impossible] * n

    # Tree entries include their own lazy offset, but exclude all ancestor
    # offsets. No pushes are necessary for range additions and range maxima.
    def increase(node, a, b):
        if start <= a and b <= stop:
            tree[node] += weight
            if node < size:
                lazy[node] += weight
            return
        mid = (a + b) // 2
        if start < mid:
            increase(2 * node, a, mid)
        if stop > mid:
            increase(2 * node + 1, mid, b)
        tree[node] = lazy[node] + max(tree[2 * node], tree[2 * node + 1])

    def maximum(node, a, b):
        if first <= a and b <= stop:
            return tree[node]
        mid = (a + b) // 2
        if first >= mid:
            return lazy[node] + maximum(2 * node + 1, mid, b)
        if stop <= mid:
            return lazy[node] + maximum(2 * node, a, mid)
        return lazy[node] + max(maximum(2 * node, a, mid), maximum(2 * node + 1, mid, b))

    for t in range(1, k + 1):
        tree = [impossible] * (2 * size)
        tree[size:size + n] = prev[:n]
        lazy = [0] * size
        for node in range(size - 1, 0, -1):
            tree[node] = max(tree[2 * node], tree[2 * node + 1])
        curr = [impossible] * (n + 1)
        for i in range(t - 1, n - k + t):
            first, start, weight = events[i]
            stop = i + 1
            increase(1, 0, size)
            curr[stop] = maximum(1, 0, size)
        prev = curr
    return -1 if prev[n] == impossible else prev[n]


def _cases():
    cases = [
        dict(ids=[8, 3, 8, 3], tokens=[1, 1, 2, 4], weights={"8": 2, "3": 4},
             k=2, capacity=5),
        dict(ids=[0], tokens=[3], weights={"0": 0}, k=1, capacity=3),
        dict(ids=[2, 2], tokens=[1, 1], weights={"2": 11}, k=3, capacity=10),
        dict(ids=[0, 2], tokens=[3, 6], weights={"0": 1, "2": 5}, k=2, capacity=5),
        dict(ids=[7] * 5, tokens=[3] * 5, weights={"7": 0}, k=3, capacity=6),
        dict(ids=[1] * 5, tokens=[3] * 5, weights={"1": 7}, k=3, capacity=5),
        dict(ids=[1] * 7, tokens=[2] * 7, weights={"1": 10**9}, k=7, capacity=2),
        dict(ids=[7, 0, 7, 9], tokens=[4, 6, 4, 6],
             weights={"0": 9, "7": 3, "9": 5}, k=1, capacity=20),
        dict(ids=[0, 1, 0, 2, 1, 0], tokens=[3, 3, 2, 3, 1, 1],
             weights={"0": 20, "1": 50, "2": 9}, k=3, capacity=5),
    ]
    rng = random.Random(2026121502)
    # Most cases can be independently checked by exhaustive search. The last
    # three have many valid cuts, nonlocal repeats and wide feasible windows.
    shapes = [(n, rng.randint(2, n - 1), rng.randint(2, n)) for n in range(5, 15)]
    shapes += [(81, 16, 15), (1703, 8, 352), (2339, 7, 570), (4537, 8, 1088)]
    for n, k, distinct in shapes:
        pool = rng.sample(range(10**9), distinct)
        ids = [rng.choice(pool) for _ in range(n)]
        weights = {str(p): rng.randint(1, 10**9) for p in sorted(set(ids))}
        tokens = [rng.randint(1, 4096) for _ in range(n)]
        # A consecutive equal-count split is always feasible for these cases.
        edges = [n * j // k for j in range(k + 1)]
        cap = max(sum(tokens[a:b]) for a, b in zip(edges, edges[1:]))
        if n > 1000 and k == 8:
            cap = sum(tokens) // 2
        cases.append(dict(ids=ids, tokens=tokens, weights=weights, k=k, capacity=cap))
    return cases


TASKS = [("rl", "rollout_diversity", PROMPT, _cases(), diversity_optimum)]
