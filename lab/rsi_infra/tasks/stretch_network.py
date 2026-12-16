"""Hard exact problems for communication and diagnosis."""

from random import Random


PARITY = """Implement solve(data) for a two-phase synchronization fabric on
n ranks numbered 0..n-1. Every rank has an unknown bit x. Initially there
are no constraints. Process ops in order, each one of the following lists.
["+",id,u,v,p] activates the equation x[u] XOR x[v] = p, where p is 0 or 1.
["-",id] removes that active equation. An ID is unique among active equations
but can be reused after removal. Parallel equations and self-loops are valid.
["?",u,v] queries the active undirected graph of equations. Return -1 if
u and v are disconnected, even when a component is inconsistent. Otherwise
return -2 if their connected component has no satisfying bit assignment.
In all other cases return the uniquely determined value x[u] XOR x[v].
Contradictions in other components have no effect. Return a list of the query
results in chronological order. Operations are known in advance. n is 1..10000,
there are up to 40000 operations and IDs are integers in [0,10^9]. Use a
subquadratic algorithm. Example n=3, ops=[["+",5,0,1,1],["?",0,1],
["+",9,1,0,0],["?",1,1],["?",0,2],["-",5],["?",0,1]] gives [1,-2,-1,0]."""


def _parity(data):
    ops, n = data["ops"], data["n"]
    base = 1
    while base < len(ops):
        base *= 2
    tree = [[] for _ in range(2 * base)]

    def interval(a, b, edge):
        a, b = a + base, b + base
        while a < b:
            if a % 2:
                tree[a].append(edge)
                a += 1
            if b % 2:
                b -= 1
                tree[b].append(edge)
            a //= 2
            b //= 2

    active = {}
    for t, op in enumerate(ops):
        if op[0] == "+":
            active[op[1]] = (t, op[2:])
        elif op[0] == "-":
            a, edge = active.pop(op[1])
            interval(a, t, edge)
    for a, edge in active.values():
        interval(a, len(ops), edge)

    # Negative sizes at roots. Keep XOR to parent and count violated
    # non-tree edges in each component, undoing changes in reverse order.
    parent = [-1] * n
    bits = [0] * n
    bad = [0] * n
    undo, out = [], []

    def find(u):
        parity = 0
        while parent[u] >= 0:
            parity ^= bits[u]
            u = parent[u]
        return u, parity

    def walk(node):
        before = len(undo)
        for u, v, p in tree[node]:
            a, x = find(u)
            b, y = find(v)
            if a == b:
                if x ^ y ^ p:
                    undo.append((a, -1, 0, 0))
                    bad[a] += 1
                continue
            if parent[a] > parent[b]:
                a, b = b, a
            undo.append((a, b, parent[a], parent[b]))
            parent[a] += parent[b]
            parent[b] = a
            bits[b] = x ^ y ^ p
            bad[a] += bad[b]
        if node < base:
            walk(2 * node)
            walk(2 * node + 1)
        elif node - base < len(ops):
            op = ops[node - base]
            if op[0] == "?":
                a, x = find(op[1])
                b, y = find(op[2])
                out.append(-1 if a != b else -2 if bad[a] else x ^ y)
        while len(undo) > before:
            a, b, sa, sb = undo.pop()
            if b < 0:
                bad[a] -= 1
            else:
                parent[a], parent[b] = sa, sb
                bits[b] = 0
                bad[a] -= bad[b]

    walk(1)
    return out


def _parity_cases():
    rng = Random(8229)
    cases = [
        dict(n=1, ops=[]),
        dict(n=1, ops=[["+", 7, 0, 0, 1], ["?", 0, 0], ["-", 7],
                       ["+", 7, 0, 0, 0], ["?", 0, 0]]),
        dict(n=4, ops=[["+", 1, 0, 1, 1], ["+", 2, 0, 1, 0], ["+", 3, 2, 2, 1],
                       ["?", 0, 2], ["+", 4, 1, 2, 0], ["-", 2], ["?", 1, 0],
                       ["-", 4], ["?", 0, 1], ["?", 2, 2], ["?", 3, 3]]),
    ]
    for n in [1, 2, 3, 4, 5, 6, 8, 9, 12, 13, 17, 20, 24, 28, 33, 40, 56, 380]:
        ops, active = [], []
        free = rng.sample(range(10**9 + 1), 2 * n + 3)
        for _ in range(8 * n + 38):
            action = rng.random()
            if action < 0.34 and free:
                key = free.pop()
                active.append(key)
                ops.append(["+", key, rng.randrange(n), rng.randrange(n), rng.randrange(2)])
            elif action < 0.64 and active:
                key = active.pop(rng.randrange(len(active)))
                free.append(key)
                ops.append(["-", key])
            else:
                ops.append(["?", rng.randrange(n), rng.randrange(n)])
        cases.append(dict(n=n, ops=ops))

    # A large permuted backbone undergoes temporary reroutes, reconnections
    # and polarity changes. The set of constraints changes before each query.
    n = 6500
    order = list(range(n))
    rng.shuffle(order)
    ops = [["+", i, order[i], order[i + 1], rng.randrange(2)] for i in range(n - 1)]
    for _ in range(3350):
        cut = rng.randrange(n - 1)
        u, v = rng.sample(range(n), 2)
        ops.extend([["+", n, u, v, rng.randrange(2)], ["?", rng.randrange(n), rng.randrange(n)],
                    ["-", cut], ["?", rng.randrange(n), rng.randrange(n)],
                    ["-", n], ["?", rng.randrange(n), rng.randrange(n)],
                    ["+", cut, order[cut], order[cut + 1], rng.randrange(2)],
                    ["?", rng.randrange(n), rng.randrange(n)]])
    cases.append(dict(n=n, ops=ops))
    return cases


IMPACT = """Implement solve(data) for single-router failure analysis in a directed
network. demand gives each router's nonnegative local demand. links lists
directed edges [u,v]. A router is served if reachable from source, including
source itself via a zero-length path. For each router independently remove it
and all incident edges from the original graph. Find the sum of demands of
previously served routers that are no longer served. Include the failed router
itself if it was served. Removing source stops all service. A router that
was initially unreachable has zero effect. Return the list of integer losses
in router ID order. Router IDs run from 0 to len(demand)-1. Cycles, parallel
edges, self-loops and unreachable regions are allowed. There are 1..20000
routers, 0..50000 links and demands are integers in [0,10^9]. Use a
subquadratic algorithm on sparse graphs. Example source=0, demand=[2,3,5,7,11],
links=[[0,1],[0,2],[1,3],[2,3],[3,1],[4,0]] gives [17,3,5,7,0]."""


def _impact(data):
    # Lengauer-Tarjan with iterative DFS and iterative path compression.
    n = len(data["demand"])
    adj = [[] for _ in range(n)]
    for u, v in data["links"]:
        adj[u].append(v)
    number = [0] * n
    vertex, parent = [-1], [0]
    stack = [(data["source"], 0)]
    while stack:
        u, p = stack.pop()
        if number[u]:
            continue
        number[u] = len(vertex)
        vertex.append(u)
        parent.append(p)
        for v in adj[u]:
            if not number[v]:
                stack.append((v, number[u]))
    size = len(vertex)
    pred = [[] for _ in range(size)]
    for u, v in data["links"]:
        if number[u]:
            pred[number[v]].append(number[u])

    semi = list(range(size))
    label = list(range(size))
    ancestor = [0] * size
    idom = [0] * size
    pending = [[] for _ in range(size)]

    def evaluate(v):
        path = []
        x = v
        while ancestor[ancestor[x]]:
            path.append(x)
            x = ancestor[x]
        for x in reversed(path):
            a = ancestor[x]
            if semi[label[a]] < semi[label[x]]:
                label[x] = label[a]
            ancestor[x] = ancestor[a]
        return label[v]

    for i in range(size - 1, 1, -1):
        for p in pred[i]:
            semi[i] = min(semi[i], semi[evaluate(p)])
        pending[semi[i]].append(i)
        a = parent[i]
        ancestor[i] = a
        for v in pending[a]:
            u = evaluate(v)
            idom[v] = u if semi[u] < semi[v] else a
        pending[a].clear()
    for i in range(2, size):
        if idom[i] != semi[i]:
            idom[i] = idom[idom[i]]

    # A failure removes exactly the reachable descendants of the failed
    # node in the dominator tree, including itself. Parents have earlier IDs.
    result = [0] * n
    for i in range(size - 1, 0, -1):
        u = vertex[i]
        result[u] += data["demand"][u]
        if i > 1:
            result[vertex[idom[i]]] += result[u]
    return result


def _impact_cases():
    rng = Random(9229)
    cases = [
        dict(source=0, demand=[100], links=[]),
        dict(source=1, demand=[5, 0, 2], links=[[0, 0], [0, 1], [0, 2]]),
        dict(source=2, demand=[0, 8, 9, 0, 2, 3, 4], links=[
            [2, 0], [0, 3], [2, 3], [3, 4], [4, 0], [0, 1], [1, 4], [5, 6], [6, 1]]),
    ]
    for n in [2, 3, 5, 7, 9, 12, 16, 20, 23, 27, 31, 38, 44, 51, 66, 81, 112]:
        links = [[rng.randrange(n), rng.randrange(n)] for _ in range(rng.randint(n, 4 * n))]
        cases.append(dict(source=rng.randrange(n),
                          demand=[rng.choice([0, rng.randrange(10**9 + 1)]) for _ in range(n)],
                          links=links))
    for n, chained in [(6200, False), (13800, True)]:
        order = list(range(n))
        rng.shuffle(order)
        limit = n - n // 15
        links = []
        if chained:
            # Deep DFS, many feedback links, and sparse bypasses.
            for j in range(1, limit):
                links.append([order[j - 1], order[j]])
                links.append([order[j], order[rng.randrange(j)]])
                if j > 4 and rng.randrange(9) == 0:
                    links.append([order[max(0, j - rng.randint(2, 14))], order[j]])
        else:
            # Each region has one entry router, internal cycles and multiple
            # ingress paths from earlier regions. Incoming unreachable edges
            # are intentionally irrelevant to the dominator relation.
            for start in range(0, limit, 12):
                end = min(start + 12, limit)
                if start:
                    for _ in range(2):
                        links.append([order[rng.randrange(start)], order[start]])
                for j in range(start + 1, end):
                    links.append([order[rng.randrange(start, j)], order[j]])
                for _ in range(2 * (end - start)):
                    links.append([order[rng.randrange(start, end)], order[rng.randrange(start, end)]])
        for j in range(limit, n):
            links.append([order[j], order[rng.randrange(n)]])
        rng.shuffle(links)
        cases.append(dict(source=order[0], demand=[rng.randint(0, 10**9) for _ in range(n)],
                          links=links))
    return cases


TASKS = [
    ("communication", "dynamic_parity", PARITY, _parity_cases(), _parity),
    ("diagnosis", "router_impact", IMPACT, _impact_cases(), _impact),
]
