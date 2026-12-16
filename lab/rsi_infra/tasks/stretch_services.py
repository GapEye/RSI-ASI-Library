"""Long-trace exact tasks for the agent and storage domains."""


def repeated_tools(data):
    # Suffix automaton on the joined stream. Bits encode the sessions of
    # end positions. Exclude lengths crossing the separator in each state
    # using one representative's distance from the previous separator.
    edges = [{}]
    link = [-1]
    length = [0]
    hits = [0]
    sessions = [0]
    clean = [0]
    tail = 0
    for i, text in enumerate(data["sessions"]):
        for offset, ch in enumerate("#" + text):
            p = tail
            tail = len(edges)
            edges.append({})
            length.append(length[p] + 1)
            link.append(0)
            hits.append(1)
            sessions.append(1 << i)
            clean.append(offset)
            while p >= 0 and ch not in edges[p]:
                edges[p][ch] = tail
                p = link[p]
            if p < 0:
                continue
            q = edges[p][ch]
            if length[q] == length[p] + 1:
                link[tail] = q
                continue
            clone = len(edges)
            edges.append(edges[q].copy())
            length.append(length[p] + 1)
            link.append(link[q])
            hits.append(0)
            sessions.append(0)
            clean.append(clean[q])
            while p >= 0 and edges[p].get(ch) == q:
                edges[p][ch] = clone
                p = link[p]
            link[q] = link[tail] = clone
    answer = 0
    for v in sorted(range(1, len(edges)), key=length.__getitem__, reverse=True):
        parent = link[v]
        hits[parent] += hits[v]
        sessions[parent] |= sessions[v]
        if hits[v] >= data["f"] and sessions[v].bit_count() >= data["k"]:
            answer += max(0, min(length[v], clean[v]) - length[parent])
    return answer


def repeated_cases():
    from random import Random
    rng = Random(636746)
    cases = [
        {"sessions": ["aaaa", "aaa", "ba"], "k": 2, "f": 3},
        {"sessions": ["", ""], "k": 1, "f": 1},
        {"sessions": ["abc", "def", "cde"], "k": 2, "f": 2},
        {"sessions": ["aa", "aa", "aa", "aa"], "k": 4, "f": 5},
        {"sessions": ["ababa", "baba", ""], "k": 3, "f": 1},
    ]
    for n in range(2, 12):
        rows = ["".join(rng.choices("abbaac", k=rng.randint(0, 22))) for _ in range(n)]
        cases.append({"sessions": rows, "k": rng.randint(1, n), "f": rng.randint(1, 9)})
    cases.append({"sessions": ["a" * 28000, "a" * 19000], "k": 2, "f": 3200})
    for count, span, k, f in [(1, 42000, 1, 1), (2, 14400, 2, 2), (5, 5300, 2, 6),
                               (30, 710, 9, 18), (95, 255, 31, 43), (16, 1600, 3, 3)]:
        pool = ["".join(rng.choices("abcdefg", k=span // 4)) for _ in range(9)]
        rows = []
        for i in range(count):
            fresh = "".join(rng.choices("abcdefg", k=span // 4))
            rows.append(fresh + "".join(rng.choices(pool, k=3)))
        cases.append({"sessions": rows, "k": k, "f": f})
    return cases


REPEATED = """Find reusable execution motifs in tool logs. data["sessions"] is a
list of 1..100 lowercase ASCII strings, at most 50000 characters in total.
Each character identifies one tool. Count DISTINCT nonempty contiguous
strings occurring in at least data["k"] different sessions AND having at
least data["f"] total occurrences across all sessions. Return the integer
count. Overlapping occurrences count separately. No occurrence can cross
a session boundary. Identical sessions at different indices are separate
sessions. Empty sessions are allowed. k and f are positive integers.
Example: {"sessions":["aaaa","aaa","ba"],"k":2,"f":3} gives 3 ("a", "aa",
"aaa"). Avoid enumerating all substrings."""


def singleton_bytes(data):
    # Combine subtree presence and singleton bitsets. The union contains
    # an object exactly once iff just one child has it, exactly once.
    costs = data["costs"]
    masks = [sum(1 << i for i, c in enumerate(costs) if c & (1 << bit))
             for bit in range(max(costs).bit_length())]
    n = len(data["objects"])
    seen = [0] * n + [1 << x for x in data["objects"]]
    single = seen.copy()

    def pull(node):
        a = node * 2
        b = a + 1
        single[node] = (single[a] & ~seen[b]) | (single[b] & ~seen[a])
        seen[node] = seen[a] | seen[b]

    for node in range(n - 1, 0, -1):
        pull(node)
    result = []
    for op, a, b in data["ops"]:
        if op == "set":
            i = n + a
            single[i] = seen[i] = 1 << b
            i //= 2
            while i:
                pull(i)
                i //= 2
            continue
        left, right = n + a, n + b
        union = once = 0
        while left < right:
            if left & 1:
                once = (once & ~seen[left]) | (single[left] & ~union)
                union |= seen[left]
                left += 1
            if right & 1:
                right -= 1
                once = (once & ~seen[right]) | (single[right] & ~union)
                union |= seen[right]
            left //= 2
            right //= 2
        result.append(sum((once & mask).bit_count() << bit for bit, mask in enumerate(masks)))
    return result


def singleton_cases():
    from random import Random
    rng = Random(632821)
    cases = [
        {"costs": [2, 7, 4], "objects": [1, 0, 1, 2],
         "ops": [["read", 0, 4], ["set", 2, 2], ["read", 1, 4], ["read", 0, 3]]},
        {"costs": [9], "objects": [0], "ops": [["read", 0, 0], ["read", 1, 1]]},
        {"costs": [3, 5], "objects": [1, 0], "ops": [["set", 1, 0], ["set", 1, 1]]},
    ]
    for n, q, m in ([(i * 3, 65, i + 1) for i in range(1, 15)] +
                    [(384, 780, 1), (127, 610, 256), (700, 620, 612),
                     (21000, 13500, 3048), (23000, 14300, 4096)]):
        costs = [rng.randint(1, 4095) for _ in range(m)]
        objects = rng.choices(range(m), k=n)
        ops = []
        for _ in range(q):
            if rng.random() < .19:
                ops.append(["set", rng.randrange(n), rng.randrange(m)])
            elif rng.random() < .5:
                ops.append(["read", rng.randrange(n // 3 + 1), rng.randint(2*n // 3, n)])
            else:
                a, b = sorted(rng.choices(range(n + 1), k=2))
                ops.append(["read", a, b])
        cases.append({"objects": objects, "costs": costs, "ops": ops})
    return cases


SINGLE = """Track single-copy exposure inside slices of a changing snapshot
manifest. data["objects"] is an array of 1..24000 zero-based object IDs.
data["costs"] gives the byte cost of each ID (1..4095 bytes, <=4096 IDs).
Apply data["ops"] in order (up to 15000 operations):
* ["set", index, id] replaces the ID at zero-based index with id.
* ["read", l, r] asks for the sum of costs of IDs appearing EXACTLY ONCE
  within the current half-open slice [l,r). Ignore occurrences outside
  that slice. An empty slice yields 0. All indices and ranges are valid.
Return a list of integers, one per read in order. Avoid scanning every slice.
Example: {"costs":[2,7,4],"objects":[1,0,1,2],"ops":[["read",0,4],
["set",2,2],["read",1,4],["read",0,3]]} gives [6,2,13]."""


TASKS = [
    ("harness", "shared_motifs", REPEATED, repeated_cases(), repeated_tools),
    ("storage", "singleton_bytes", SINGLE, singleton_cases(), singleton_bytes),
]
