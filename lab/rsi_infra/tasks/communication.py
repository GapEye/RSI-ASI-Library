"""Deterministic communication problems and independent reference solvers."""

from random import Random


LAYOUT = """Implement solve(data) for a variable-size all-to-all exchange. data has
counts, a square n by n matrix of record counts from source i to destination j,
widths, a list of bytes per record indexed by SOURCE, and align, a positive
byte alignment. For each rank allocate separate send and receive buffers.
Skip self transfers and zero counts entirely. In each buffer, visit peers in
increasing rank order. Place each block at the first offset >= the current end
that is a multiple of align. Round the final size up to a multiple of align too.
Return a list in rank order, one [send_size, recv_size, sends, recvs] per rank.
sends and recvs list the starting offsets indexed by peer, with -1 for skipped
peers. n is 1..64, counts 0..10^9, widths and align 1..256. Use exact integers.
Example counts=[[1,2],[3,0]], widths=[2,3], align=4 gives
[[4,12,[-1,0],[-1,0]],[12,4,[0,-1],[0,-1]]]."""


def _layout(data):
    counts, widths, a = data["counts"], data["widths"], data["align"]
    n = len(counts)
    result = [[0, 0, [-1] * n, [-1] * n] for _ in range(n)]
    for i, row in enumerate(counts):
        for j, count in enumerate(row):
            if i != j and count:
                padded = (count * widths[i] + a - 1) // a * a
                result[i][2][j] = result[i][0]
                result[j][3][i] = result[j][1]
                result[i][0] += padded
                result[j][1] += padded
    return result


def _layout_cases():
    rng = Random(734)
    cases = [dict(counts=[[42]], widths=[2], align=13),
             dict(counts=[[0] * 3 for _ in range(3)], widths=[1, 2, 3], align=5)]
    for n in [2, 3, 4, 7, 9, 16, 23, 32] * 3 + [64]:
        cases.append(dict(
            counts=[[rng.choice([0, 1, 0, rng.randrange(10**9 + 1), rng.randrange(100)])
                     for _ in range(n)] for _ in range(n)],
            widths=[rng.randint(1, 256) for _ in range(n)],
            align=rng.choice([1, 3, 7, 16, 64, 127, 256])))
    return cases


RATES = """Implement solve(data) to compute weighted max-min fair transfer rates.
capacity is a list of integer link capacities. flows lists [weight, cap, path],
where path is a nonempty list of link indices. A flow at rate r consumes r
on EACH occurrence of a link in its path, so repeats count multiple times.
All rates start at zero. Increase every unfrozen flow's rate simultaneously
at speed weight. As soon as any flow hits its own cap or a link reaches
capacity, freeze all affected flows (any flow at its cap or using a saturated
link). Frozen flows keep consuming capacity. Handle ties and zero limits at
time zero the same way. Continue until all flows are frozen. Return a list
of final numeric rates in input order. Up to 64 links, 128 flows, path length
1..10, weight 1..20 and all caps/capacities 0..10000. The flow list may be empty.
Example capacity=[12,6], flows=[[1,20,[0]],[2,20,[0,1]],[1,20,[1]]]
gives [8,4,2]."""


def _rates(data):
    from fractions import Fraction
    flows = data["flows"]
    left = list(map(Fraction, data["capacity"]))
    active = set(range(len(flows)))
    rates = [Fraction(0)] * len(flows)
    while active:
        load = [0] * len(left)
        for i in active:
            for link in flows[i][2]:
                load[link] += flows[i][0]
        step = min((flows[i][1] - rates[i]) / flows[i][0] for i in active)
        for available, speed in zip(left, load):
            if speed:
                step = min(step, available / speed)
        for i in active:
            rates[i] += flows[i][0] * step
        left = [x - step * v for x, v in zip(left, load)]
        active = {i for i in active if rates[i] < flows[i][1]
                  and all(left[link] > 0 for link in flows[i][2])}
    return list(map(float, rates))


def _rate_cases():
    cases = [dict(capacity=[0], flows=[]),
             dict(capacity=[0, 30], flows=[[1, 9, [0, 1]], [2, 0, [1]], [3, 50, [1]]]),
             dict(capacity=[12], flows=[[2, 5, [0, 0]], [1, 7, [0]]]),
             dict(capacity=[15, 5], flows=[[1, 5, [0, 1]], [2, 10, [0]]])]
    rng = Random(1734)
    for m, n in [(1, 5), (4, 7), (7, 12), (11, 30), (22, 45), (64, 128)] * 4:
        cases.append(dict(
            capacity=[rng.randint(0, 5000) for _ in range(m)],
            flows=[[rng.randint(1, 20), rng.randint(0, 3000),
                    [rng.randrange(m) for _ in range(rng.randint(1, 10))]]
                   for _ in range(n)]))
    return cases


CROSSBAR = """Implement solve(data) for a slotted n-input, n-output crossbar.
data is a square nonnegative integer matrix. Entry [i][j] counts unit packets
queued at input i for output j. Every row and column sum equals the same d.
In each round send exactly one packet from each input and exactly one to each
output. Choose the lexicographically smallest feasible destination vector
at that round, where position i gives the zero-based output chosen for input i.
Subtract the sent packets and repeat until the matrix is empty. Return a list
of the vectors, earliest first. n is 1..40, d is 0..30. Perfect matchings
always exist for nonempty residual matrices. Avoid enumerating permutations.
Example [[1,1,0],[1,0,1],[0,1,1]] gives [[0,2,1],[1,0,2]]."""


def _crossbar(data):
    q = [row[:] for row in data]
    n = len(q)
    rounds = []
    for _ in range(sum(q[0])):
        adj = [[j for j, count in enumerate(row) if count] for row in q]
        # Maintain a matching for the entire suffix when fixing each next edge.
        owner = [-1] * n

        def visit(i, seen):
            for j in adj[i]:
                if j in seen:
                    continue
                seen.add(j)
                if owner[j] == -1 or visit(owner[j], seen):
                    owner[j] = i
                    return True
            return False

        for i in range(n):
            if not visit(i, set()):
                raise ValueError("Unmatchable input")
        fixed = set()
        result = []
        for i in range(n):
            old = owner.index(i)
            owner[old] = -1
            for j in adj[i]:
                if j in fixed:
                    continue
                if j == old or visit(owner[j], fixed | {j}):
                    owner[j] = i
                    fixed.add(j)
                    result.append(j)
                    q[i][j] -= 1
                    break
        rounds.append(result)
    return rounds


def _crossbar_cases():
    rng = Random(2734)
    cases = [[[0]], [[4]], [[0, 0], [0, 0]], [[2, 1], [1, 2]]]
    for n, d in [(3, 3), (5, 7), (9, 3), (12, 6), (17, 4), (20, 11),
                 (24, 3), (32, 6)] * 3 + [(40, 30)]:
        a = [[0] * n for _ in range(n)]
        for _ in range(d):
            p = list(range(n))
            rng.shuffle(p)
            for i, j in enumerate(p):
                a[i][j] += 1
        cases.append(a)
    return cases


ROUTING = """Implement solve(data) for earliest delivery of one activation
through a directed network with repeating bandwidth reservations. Nodes are
0..n-1. Start at source at integer time start. Waiting at a node is unlimited.
Each entry [u,v,period,phase,window,duration] in links independently allows
transmission from u to v during half-open windows
[phase+k*period, phase+k*period+window) for integers k >= 0. A transfer
occupies [t,t+duration) and must fit wholly within ONE window. It can finish
at the closing boundary. If duration exceeds window the link is unusable.
The packet can be forwarded immediately on arrival. Return earliest absolute
arrival times at all nodes in index order, or -1 for unreachable nodes.
1 <= n <= 1500, 0 <= start <= 10^15, up to 6000 links, 1 <= period <= 10^6,
0 <= phase < period, 1 <= window <= period and 1 <= duration <= 10^6.
Parallel links and self loops are allowed. Example n=3, source=0, start=3,
links=[[0,1,6,1,3,2],[1,2,3,0,1,1]] gives [3,9,10]."""


def _routing(data):
    from heapq import heappop, heappush
    edges = [[] for _ in range(data["n"])]
    for u, v, p, phase, length, cost in data["links"]:
        if cost <= length:
            edges[u].append((v, p, phase, length - cost, cost))
    dist = [-1] * len(edges)
    events = [(data["start"], data["source"])]
    while events:
        now, u = heappop(events)
        if dist[u] >= 0:
            continue
        dist[u] = now
        for v, p, phase, slack, cost in edges[u]:
            if dist[v] < 0:
                k = max(0, (now - phase - slack + p - 1) // p)
                heappush(events, (max(now, phase + k * p) + cost, v))
    return dist


def _routing_cases():
    rng = Random(3734)
    cases = [dict(n=1, source=0, start=0, links=[]),
             dict(n=4, source=0, start=1, links=[[0, 1, 3, 2, 1, 2],
                  [0, 2, 4, 0, 4, 3], [2, 3, 5, 4, 1, 1]])]
    for n in [2, 3, 4, 7, 13, 21, 35, 48, 65] * 3 + [1500]:
        links = []
        for _ in range(4 * n):
            p = rng.choice([1, 7, 38, rng.randint(1, 10**6)])
            length = rng.randint(1, p)
            links.append([rng.randrange(n), rng.randrange(n), p, rng.randrange(p),
                          length, rng.randint(1, min(length + 1, 10**6))])
        cases.append(dict(n=n, source=rng.randrange(n),
                          start=rng.choice([0, 17, 10**15]), links=links))
    return cases


TASKS = [
    ("alltoall_layout", LAYOUT, _layout_cases(), _layout),
    ("fair_transfer_rates", RATES, _rate_cases(), _rates),
    ("crossbar_rounds", CROSSBAR, _crossbar_cases(), _crossbar),
    ("reservation_routing", ROUTING, _routing_cases(), _routing),
]
