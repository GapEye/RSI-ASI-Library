"""Recovery and planning on synthetic storage metadata, with no external I/O."""


def parity(data):
    width = data["n"]
    rows = [row[:] for row in data["rows"]]
    pivots = []
    for col in range(width):
        k = len(pivots)
        src = next((j for j in range(k, len(rows)) if rows[j][col]), None)
        if src is None:
            continue
        rows[k], rows[src] = rows[src], rows[k]
        inv = pow(rows[k][col], -1, 257)
        rows[k] = [x * inv % 257 for x in rows[k]]
        for j, row in enumerate(rows):
            if j != k and row[col]:
                rows[j] = [(x - row[col] * y) % 257 for x, y in zip(row, rows[k])]
        pivots.append(col)
    if any(row[-1] for row in rows[len(pivots):]):
        return "corrupt"
    result = [None] * width
    for col, row in zip(pivots, rows):
        if sum(x != 0 for x in row[:-1]) == 1:
            result[col] = row[-1]
    return result


def parity_cases():
    from random import Random
    rng = Random(473)
    cases = [{"n": 3, "rows": [[1, 2, 2, 9], [0, 1, 1, 3]]},
             {"n": 1, "rows": []}, {"n": 1, "rows": [[0, 1]]},
             {"n": 2, "rows": [[0, 256, 256], [256, 0, 1]]}]
    for i in range(40):
        n = rng.randint(3, 18)
        known = [rng.randrange(257) for _ in range(n)]
        rows = []
        for _ in range(rng.randint(2, n + 6)):
            coeff = [rng.randrange(257) if rng.random() < 0.35 else 0 for _ in range(n)]
            rows.append(coeff + [sum(a*b for a, b in zip(coeff, known)) % 257])
        rows.append(rows[0][:])
        if i % 4 == 0:
            rows[-1][-1] = (rows[-1][-1] + 1) % 257
        rng.shuffle(rows)
        cases.append({"n": n, "rows": rows})
    return cases


PARITY = """Recover a checkpoint stripe after losing some coded shards. data has n
(1..18) original symbols and rows (up to 25) of surviving equations. A row
[a0,...,a(n-1),b] means sum(ai * xi) == b modulo the prime 257, where
x0..x(n-1) are the unknown original symbols. All entries are in 0..256.
Rows can be redundant or inconsistent. Return the string "corrupt" if no
solution exists. Otherwise return a length-n list giving each symbol's
value in 0..256 if that symbol has the same value in EVERY solution, and
null wherever ambiguous. Example: {"n":3,"rows":[[1,2,2,9],[0,1,1,3]]}
gives [3,null,null]."""


def journal(data):
    durable = []
    dirty = []
    for event in data:
        if event[0] == "flush":
            durable.extend(dirty)
            dirty.clear()
        elif event[0] == "crash":
            dirty.clear()
        else:
            dirty.append(event)
    state, live = {}, {}
    for op, txn, *args in durable:
        if op == "begin":
            live[txn] = {}
        elif txn in live:
            if op == "put":
                live[txn][args[0]] = args[1]
            elif op == "erase":
                live[txn][args[0]] = None
            elif op == "abort":
                del live[txn]
            elif op == "commit":
                for key, value in live.pop(txn).items():
                    if value is None:
                        state.pop(key, None)
                    else:
                        state[key] = value
    return state


def journal_cases():
    from random import Random
    rng = Random(7392)
    cases = [[["begin", 1], ["put", 1, "x", 7], ["flush"], ["commit", 1],
              ["crash"], ["commit", 1], ["flush"]],
             [["begin", 0], ["put", 0, "x", 9], ["commit", 0]],
             [["begin", 1], ["put", 1, "x", 3], ["begin", 2], ["put", 2, "x", 0],
              ["commit", 2], ["flush"], ["commit", 1], ["flush"]], []]
    for _ in range(30):
        trace = []
        for _ in range(125):
            op = rng.choice(["begin"] * 4 + ["put"] * 7 + ["erase", "abort", "commit",
                            "commit", "commit", "flush", "flush", "flush", "crash"])
            record = [op]
            if op not in ("flush", "crash"):
                record.append(rng.randrange(4))
            if op in ("put", "erase"):
                record.append(rng.choice("abcd"))
            if op == "put":
                record.append(rng.randint(-5, 5))
            trace.append(record)
        cases.append(trace)
    return cases


JOURNAL = """Replay a training metadata service's write-ahead journal. Input data is
an ordered list of <=125 events. First recover the durable log. Ordinary
events append to a volatile buffer. ["flush"] appends that whole buffer to
the durable log in order and clears it. ["crash"] discards only the buffer.
At end, discard any remaining buffer. Flush and crash do not become log records.
Replay durable records in order starting with an empty key-value store and no
open transactions. ["begin",id] opens an empty transaction, replacing any
open one with that ID. ["put",id,key,value] stages an integer assignment,
["erase",id,key] stages deletion. Last staged operation per key wins.
["commit",id] applies all its staged operations atomically to the current
store, then closes that transaction. ["abort",id] closes without applying.
Ignore operations other than begin on closed IDs. Durable open transactions
survive crashes. Erasing absent keys is harmless. IDs are integers, keys are
strings. Return the committed store as a dict. Example: [["begin",1],
["put",1,"x",7],["flush"],["commit",1],["crash"],["commit",1],["flush"]]
gives {"x":7}."""


def restore(data):
    cost = data["cost"]
    layers = data["layers"]
    options = [[sum(1 << j for j in set(s)) for s in layer] for layer in layers]
    states = {0: []}
    for row in options:
        following = {}
        for mask, prefix in states.items():
            for i, subset in enumerate(row):
                key = mask | subset
                plan = prefix + [i]
                if key not in following or plan < following[key]:
                    following[key] = plan
        states = following
    total, choice = min((sum(v for i, v in enumerate(cost) if mask & (1 << i)), plan)
                        for mask, plan in states.items())
    return {"bytes": total, "choice": choice}


def restore_cases():
    from random import Random
    rng = Random(269)
    cases = [{"cost": [4, 4, 7], "layers": [[[0], [2]], [[1], [2]]]},
             {"cost": [], "layers": []},
             {"cost": [1, 2, 3], "layers": [[[2, 2], [0, 1]], [[2], [0, 1]]]},
             {"cost": [0, 0], "layers": [[[1], []], [[1, 0], [0]]]}]
    for i in range(26):
        n = rng.randint(6, 14)
        cases.append({"cost": [rng.randrange(100) for _ in range(n)],
                      "layers": [[rng.choices(range(n), k=rng.randint(1, 5))
                                  for _ in range(rng.randint(2, 5))]
                                 for _ in range(rng.randint(4, 16))]})
    cases.append({"cost": list(range(1, 15)),
                  "layers": [[[k] for k in rng.sample(range(14), 5)] for _ in range(16)]})
    return cases


RESTORE = """Minimize network traffic when restoring model layers from deduplicated
checkpoint objects. data.cost is a list of nonnegative byte costs indexed
by object ID (at most 14 objects). data.layers contains up to 16 layers.
A layer is a list of 1..5 alternative restore recipes. A recipe is a list
of object IDs, possibly empty or with duplicates. Choose exactly one recipe
per layer. Each distinct object needed anywhere in the plan is downloaded
only once. Minimize total bytes over all layers. Break ties by the
lexicographically smallest vector of zero-based recipe indices in layer order.
Return {"bytes":minimum,"choice":vector}. Example: {"cost":[4,4,7],
"layers":[[[0],[2]],[[1],[2]]]} gives {"bytes":7,"choice":[1,1]}."""


def snapshot(data):
    versions = data["versions"]
    result = []
    for version, start, end in data["reads"]:
        history = []
        cuts = {start, end}
        while version >= 0:
            version, left, right, label = versions[version]
            if left < end and right > start:
                history.append((left, right, label))
                cuts.update([max(left, start), min(right, end)])
        edges = sorted(cuts)
        parts = []
        for a, b in zip(edges, edges[1:]):
            label = next((v for l, r, v in history if l <= a < r), None)
            if parts and parts[-1][2] == label:
                parts[-1][1] = b
            else:
                parts.append([a, b, label])
        result.append(parts)
    return result


def snapshot_cases():
    from random import Random
    rng = Random(4502)
    cases = [{"versions": [[-1, 1, 6, "a"], [0, 2, 3, None], [0, 4, 8, "a"]],
              "reads": [[1, 1, 4], [2, 2, 8]]},
             {"versions": [], "reads": [[-1, 0, 0], [-1, 0, 10**12]]}]
    for _ in range(30):
        versions, reads = [], []
        scale = rng.choice([1, 10**9])
        for i in range(rng.randint(20, 100)):
            a, b = sorted(rng.choices(range(101), k=2))
            parent = i - 1 if rng.random() < .8 else rng.randrange(-1, i)
            versions.append([parent, a * scale, b * scale, rng.choice(["a", "b", "c", None])])
        for i in range(24):
            a, b = sorted(rng.choices(range(108), k=2))
            reads.append([rng.randrange(-1, len(versions)), a * scale, b * scale])
        cases.append({"versions": versions, "reads": reads})
    return cases


SNAPSHOT = """Read sparse copy-on-write checkpoint snapshots. data.versions holds up
to 100 operations, creating immutable versions numbered from 0 in array
order. Version -1 is all holes. Each operation [parent,start,end,label]
copies an earlier version (possibly -1), then overwrites the half-open
range [start,end) with a string label, or punches a hole if label is null.
Versions can branch. data.reads is a list of up to 24 [version,start,end]
requests, possibly for -1. All endpoints are integers 0..10^12, start<=end.
Return one list per read in order. Each list must cover precisely the read
range in increasing order with maximal adjacent equal-label runs [lo,hi,label],
using absolute half-open offsets, including holes as null and omitting
zero-length runs. Example: {"versions":[[-1,1,6,"a"],[0,2,3,null],[0,4,8,"a"]],
"reads":[[1,1,4],[2,2,8]]} gives [[[1,2,"a"],[2,3,null],[3,4,"a"]],[[2,8,"a"]]]."""


TASKS = [
    ("stripe_recovery", PARITY, parity_cases(), parity),
    ("journal_replay", JOURNAL, journal_cases(), journal),
    ("restore_plan", RESTORE, restore_cases(), restore),
    ("snapshot_reads", SNAPSHOT, snapshot_cases(), snapshot),
]
