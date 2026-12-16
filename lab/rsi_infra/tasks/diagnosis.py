"""Synthetic reliability and observability problems for distributed training."""

from random import Random


LOSS = """Implement solve(data) for a NIC packet-loss incident. samples lists
[time, epoch, sent_counter, lost_counter] in strictly increasing integer time.
Both counters wrap modulo modulus. Between adjacent samples of the same epoch,
each true increment is in [0, modulus) and lost <= sent in increments. An epoch
change invalidates the interval across it. Find two distinct samples i < j
within one uninterrupted epoch whose total sent increment is positive and
whose aggregate lost/sent ratio is >= p/q. Maximize elapsed time, breaking
ties by earliest start. Return [start_time,end_time,total_sent,total_lost]
or [] if impossible. Count all intermediate increments, even over many wraps.
There are 1..12000 samples, 2 <= modulus <= 2^32, times are in [0,10^12],
epochs are nonnegative integer labels, 1 <= p <= q <= 10^6. Avoid testing
every pair on large traces. Example modulus=10, p=1, q=2,
samples=[[2,0,8,9],[4,0,2,1],[9,0,5,2],[12,1,0,0]] gives [2,4,4,2]."""


def _loss(data):
    from itertools import groupby

    m, p, q = data["modulus"], data["p"], data["q"]
    best = []
    longest = 0
    for _, group in groupby(data["samples"], key=lambda row: row[1]):
        rows = list(group)
        sent, lost, score = [0], [0], [0]
        for x, y in zip(rows, rows[1:]):
            sent.append(sent[-1] + (y[2] - x[2]) % m)
            lost.append(lost[-1] + (y[3] - x[3]) % m)
            score.append(lost[-1] * q - sent[-1] * p)
        # Every viable left endpoint is dominated by an earlier prefix minimum.
        starts = []
        for i, value in enumerate(score):
            if not starts or value < score[starts[-1]]:
                starts.append(i)
        for j in reversed(range(len(rows))):
            while starts and score[starts[-1]] <= score[j]:
                i = starts.pop()
                if sent[j] <= sent[i]:
                    continue
                duration = rows[j][0] - rows[i][0]
                if duration > longest or (duration == longest and rows[i][0] < best[0]):
                    longest = duration
                    best = [rows[i][0], rows[j][0], sent[j] - sent[i], lost[j] - lost[i]]
    return best


def _loss_cases():
    rng = Random(4400)
    cases = [dict(modulus=2, p=1, q=1, samples=[[0, 0, 0, 0]]),
             dict(modulus=7, p=1, q=2, samples=[[i, 1, 2, 3] for i in range(20)]),
             dict(modulus=10, p=1, q=1,
                  samples=[[0, 3, 0, 0], [4, 3, 3, 3], [8, 3, 4, 3], [12, 3, 5, 4]]),
             dict(modulus=5, p=1, q=2, samples=[[0, 1, 0, 0], [1, 1, 0, 0],
                  [4, 1, 2, 1], [5, 1, 2, 1], [6, 2, 0, 0], [7, 1, 1, 1]])]
    for n in [2, 4, 9, 21, 47, 83, 134, 209] * 3 + [11500]:
        m = rng.choice([2, 15, 1001, 2**32]) if n < 500 else 97
        p, q = rng.choice([(1, 3), (1, 1), (1, 2), (4, 7), (500001, 1000000)])
        rows = []
        s, loss, epoch, t = 0, 0, 0, 0
        for _ in range(n):
            if n < 500 and rng.randrange(10) == 0:
                epoch += 1
                s, loss = rng.randrange(m), rng.randrange(m)
            inc = rng.randrange(m)
            s = (s + inc) % m
            loss = (loss + rng.randint(0, inc)) % m
            t += rng.randint(1, 99)
            rows.append([t, epoch, s, loss])
        cases.append(dict(samples=rows, p=p, q=q, modulus=m))
    return cases


FAULTS = """Implement solve(data) to localize failed devices using end-to-end
probes. costs[i] is the positive integer cost of marking device i faulty.
passed and failed are lists of paths, each a list of zero-based device IDs.
A path fails iff it includes at least one faulty device. A diagnosis is a
subset of devices consistent with ALL probes. Minimize total cost, counting
each device once. Return [minimum_cost, number_of_distinct_optimal_subsets,
sorted_list_of_device_IDs_present_in_every_optimal_subset], or null (Python
None) if inconsistent. Paths may overlap, repeat devices, be identical or
empty. There are 1..96 devices, costs 1..1000, up to 14 failed paths, up to
30 passed paths, each path has length 0..96. Avoid exhaustive enumeration of
device subsets. Example costs=[2,1,1,3], passed=[[3]], failed=[[0,1],[0,2]]
gives [2,2,[]], since both {0} and {1,2} are optimal."""


def _faults(data):
    blocked = {i for path in data["passed"] for i in path}
    masks = [0] * len(data["costs"])
    for j, path in enumerate(data["failed"]):
        for i in path:
            masks[i] |= 1 << j
    dp = {0: (0, 1, 0)}
    for i, (price, cover) in enumerate(zip(data["costs"], masks)):
        if not cover or i in blocked:
            continue
        prev = dp.copy()
        for mask, (cost, count, common) in prev.items():
            new = mask | cover
            old = dp.get(new)
            value = cost + price
            used = common | (1 << i)
            if old is None or value < old[0]:
                dp[new] = (value, count, used)
            elif value == old[0]:
                dp[new] = (value, count + old[1], old[2] & used)
    key = (1 << len(data["failed"])) - 1
    if key not in dp:
        return None
    cost, count, shared = dp[key]
    return [cost, count, [i for i in range(len(masks)) if shared & (1 << i)]]


def _fault_cases():
    rng = Random(5400)
    cases = [dict(costs=[1], passed=[], failed=[]),
             dict(costs=[1], passed=[[]], failed=[[]]),
             dict(costs=[2, 3], passed=[[1]], failed=[[0, 1], [1, 1]]),
             dict(costs=[1, 1, 3], passed=[], failed=[[0, 0, 1], [2], [2]]),
             dict(costs=[1] * 84, passed=[],
                  failed=[list(range(i, i + 6)) for i in range(0, 84, 6)])]
    for n, f in [(4, 2), (6, 6), (9, 8), (12, 10), (16, 11), (38, 13), (96, 14)] * 3:
        cases.append(dict(costs=[rng.randint(1, 5) for _ in range(n)],
                          passed=[[rng.randrange(n)] for _ in range(n // 5)],
                          failed=[rng.sample(range(n), rng.randint(1, min(12, n)))
                                  for _ in range(f)]))
    return cases


SKEW = """Implement solve(data) to diagnose inconsistent distributed traces.
Clock i reports true_time + offset[i], for an unknown constant integer offset.
bounds[i] gives [minimum,maximum] inclusive for offset[i]. messages lists
[u,v,s,r,lo,hi] where s is u's local send timestamp, r is v's local receive
timestamp and the true transit time is between lo and hi inclusive. Messages
impose no constraints on each other except the shared offsets. Return null
(Python None) if no assignment exists. Otherwise return the tightest possible
[min_offset,max_offset] for each node in input order over all assignments.
Different extrema need not occur in the same assignment. There are 1..100 nodes
and up to 1500 messages, possibly between the same endpoints, including u=v.
Offsets and timestamps have absolute value <= 10^12, 0 <= lo <= hi <= 10^9.
Example bounds=[[0,0],[-20,20]], messages=[[0,1,4,12,3,5]] gives
[[0,0],[3,5]]."""


def _skew(data):
    n = len(data["bounds"])
    size = n + 1
    d = [[float("inf")] * size for _ in range(size)]
    for i in range(size):
        d[i][i] = 0
    for i, (low, high) in enumerate(data["bounds"]):
        d[n][i], d[i][n] = high, -low
    for u, v, s, r, low, high in data["messages"]:
        d[u][v] = min(d[u][v], r - s - low)
        d[v][u] = min(d[v][u], s - r + high)
    for k in range(size):
        row = d[k]
        for i in range(size):
            if d[i][k] == float("inf"):
                continue
            off = d[i][k]
            d[i] = [min(x, off + y) for x, y in zip(d[i], row)]
            if d[i][i] < 0:
                return None
    return [[-d[i][n], d[n][i]] for i in range(n)]


def _skew_cases():
    rng = Random(6400)
    cases = [dict(bounds=[[-3, 4]], messages=[]),
             dict(bounds=[[-2, 4]], messages=[[0, 0, 1, 3, 0, 1]]),
             dict(bounds=[[-100, 100]] * 3,
                  messages=[[0, 1, 0, 1, 0, 0], [1, 2, 0, 1, 0, 0], [2, 0, 0, 1, 0, 0]]),
             dict(bounds=[[-10**12, 10**12]] * 2,
                  messages=[[0, 1, 10**12, -10**12, 0, 0]])]
    for n in [2, 3, 4, 5, 6, 9, 12, 18, 24] * 3 + [100]:
        offsets = [rng.randint(-100, 100) for _ in range(n)]
        bounds = [[x - rng.randrange(30), x + rng.randrange(30)] for x in offsets]
        messages = []
        for _ in range(n * 6):
            u, v = rng.sample(range(n), 2)
            t, delta = rng.randrange(1000), rng.randrange(90)
            messages.append([u, v, t + offsets[u], t + delta + offsets[v],
                             rng.randint(0, delta), delta + rng.randrange(10)])
        if rng.random() < 0.3:
            messages[0][3] += 80
        cases.append(dict(bounds=bounds, messages=messages))
    return cases


PROFILE = """Implement solve(data) to attribute a distributed training stall.
finish[i] is rank i's positive integer completion time. Each rank runs from
time zero until its finish. events lists [rank,start,end,kind,priority]
using integer times and half-open intervals [start,end). Clip to that rank's
run. When events overlap on a rank, attribute each instant to the active
event with greatest priority, breaking ties by LATER entry in the input list.
Use kind 0 for uncovered time and kinds 1..k for events.
Choose the rank with greatest finish (smallest index on ties). For every
kind including 0, find its total attributed duration on this rank minus
the median of its attributed durations across ALL ranks, including that rank
and all zeros. For even rank counts, average the middle two values.
Return [chosen_rank, kind_with_greatest_difference, differences_in_kind_order],
breaking kind ties by smallest ID. There are 1..64 ranks, 1 <= k <= 32, up
to 10000 events, 0 <= priority <= 100, start <= end and all times have
absolute value <= 10^12. Example finish=[6,4], k=2,
events=[[0,0,6,1,5],[0,2,4,2,5],[1,0,4,1,0]] gives [0,2,[0,0,1]]."""


def _profile(data):
    from heapq import heappop, heappush

    finish = data["finish"]
    totals = [[0] * (data["k"] + 1) for _ in finish]
    starts = [[] for _ in finish]
    for i, (rank, a, b, kind, priority) in enumerate(data["events"]):
        a, b = max(0, a), min(finish[rank], b)
        if a < b:
            starts[rank].append((a, -priority, -i, b, kind))
    for rank, group in enumerate(starts):
        # A sentinel beginning at finish flushes the previous interval.
        group.append((finish[rank], 0, 0, 0, 0))
        queue = []
        t = 0
        for a, prio, order, end, kind in sorted(group):
            while t < a:
                while queue and queue[0][2] <= t:
                    heappop(queue)
                step = min(a, queue[0][2]) if queue else a
                totals[rank][queue[0][3] if queue else 0] += step - t
                t = step
            heappush(queue, (prio, order, end, kind))
    chosen = finish.index(max(finish))
    diff = []
    n = len(finish)
    for values in zip(*totals):
        ordered = sorted(values)
        diff.append(values[chosen] - (ordered[n // 2] + ordered[(n - 1) // 2]) / 2)
    return [chosen, diff.index(max(diff)), diff]


def _profile_cases():
    rng = Random(7400)
    cases = [dict(k=1, finish=[1], events=[]),
             dict(k=2, finish=[50, 50, 40], events=[[1, 0, 2, 1, 2], [0, -2, 89, 1, 0],
                  [0, 0, 14, 2, 2], [0, 3, 5, 1, 2], [2, 38, 38, 2, 9]]),
             dict(k=2, finish=[1, 4, 8, 5], events=[])]
    for n, ne in [(1, 8), (2, 12), (3, 40), (4, 90), (6, 130), (13, 200),
                  (32, 240), (64, 300)] * 3 + [(4, 7000)]:
        k = rng.randint(1, 32)
        scale = 10**8 if ne < 60 else 1
        finish = [scale * rng.randint(30, 200) for _ in range(n)]
        events = []
        for _ in range(ne):
            a = rng.randint(-10, 210)
            events.append([rng.randrange(n), scale * a, scale * (a + rng.randrange(60)),
                           rng.randint(1, k), rng.randrange(5)])
        cases.append(dict(k=k, finish=finish, events=events))
    return cases


TASKS = [
    ("loss_incident", LOSS, _loss_cases(), _loss),
    ("fault_localization", FAULTS, _fault_cases(), _faults),
    ("clock_skew", SKEW, _skew_cases(), _skew),
    ("stall_attribution", PROFILE, _profile_cases(), _profile),
]
