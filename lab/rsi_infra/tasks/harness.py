"""Offline agent-harness tasks. Random generators have independent fixed seeds."""


def stream(data):
    tokens = {}
    ends = {}
    for name, pos, text, final in data:
        chars = tokens.setdefault(name, {})
        for index, char in enumerate(text, pos):
            chars.setdefault(index, set()).add(char)
        if final:
            ends.setdefault(name, set()).add(pos + len(text))
    result = {}
    for name, chars in tokens.items():
        sizes = ends.get(name, set())
        if (len(sizes) > 1 or any(len(s) > 1 for s in chars.values())
                or (sizes and max(chars, default=-1) >= min(sizes))):
            result[name] = ["conflict"]
        elif sizes and len(chars) == min(sizes):
            result[name] = ["ready", "".join(next(iter(chars[i])) for i in range(len(chars)))]
        else:
            result[name] = ["pending"]
    return result


def stream_cases():
    from random import Random
    rng = Random(923)
    cases = [[], [["x", 2, "c", True], ["x", 0, "ab", False]],
             [["a", 999999999, "z", True], ["a", 0, "", False]],
             [["b", 0, "", True], ["b", 0, "q", False], ["c", 0, "", True]]]
    for _ in range(32):
        pieces = []
        for k in range(rng.randint(2, 9)):
            name = f"c{k}"
            text = "".join(rng.choices("abc😀é中", k=rng.randint(2, 30)))
            cut = rng.randint(1, len(text) - 1)
            pieces += [[name, 0, text[:cut], False], [name, cut, text[cut:], True]]
            variant = rng.randrange(7)
            if variant == 1:
                pieces.pop(-2)
            elif variant == 2:
                pieces.append([name, 1, "!", False])
            elif variant == 3:
                pieces.append([name, len(text) + 1, "", True])
            elif variant == 4:
                pieces[-1][-1] = False
            elif variant == 5:
                pieces.append([name, len(text), "!", False])
            else:
                pieces += [[name, cut - 1, text[cut-1:], True]] * 2
        rng.shuffle(pieces)
        cases.append(pieces)
    return cases


STREAM = """Reassemble out-of-order, retried tool argument streams. data is a list of
[call_id, offset, fragment, final] with string IDs, integer offsets 0..10^9,
Unicode text, and a boolean. Offsets count Python characters. Each record
writes fragment starting at offset. If final, it also declares total length
offset+len(fragment). An empty nonfinal record writes nothing.
Return a dict mapping every observed ID to a list. Use ["conflict"] if any
written characters disagree at an index, declared lengths disagree, or a
written character is at or beyond a declared length. Otherwise use ["ready", text]
if a length was declared and every position from 0 to length-1 is known,
or ["pending"] in all other cases. Duplicates are harmless. Text is opaque.
Example: [["x",2,"c",true],["x",0,"ab",false]] gives {"x":["ready","abc"]}."""


def context(data):
    nodes, budget = data["nodes"], data["budget"]
    children = [[] for _ in range(len(nodes) + 1)]
    for i, (parent, _, _) in enumerate(nodes):
        children[parent].append(i)

    def visit(i):
        if i == -1:
            states = {0: (0, 0)}
        else:
            _, weight, score = nodes[i]
            states = {weight: (score, 1 << (len(nodes) - i))} if weight <= budget else {}
        for j in children[i]:
            options = visit(j)
            combined = states.copy()
            for a, (s, x) in states.items():
                for b, (t, y) in options.items():
                    if a + b <= budget:
                        key = a + b
                        val = (s + t, x | y)
                        if key not in combined or val > combined[key]:
                            combined[key] = val
            states = combined
        return states

    _, _, mask = max((s, -w, m) for w, (s, m) in visit(-1).items())
    return [i for i in range(len(nodes)) if mask & (1 << (len(nodes) - i))]


def context_cases():
    from random import Random
    rng = Random(3849)
    cases = [{"budget": 4, "nodes": [[-1, 2, -1], [0, 2, 8], [-1, 3, 6]]},
             {"budget": 0, "nodes": []},
             {"budget": 5, "nodes": [[-1, 2, 1], [-1, 2, 3], [0, 2, 2], [-1, 3, 1]]}]
    for n in [5, 9, 14, 23, 42, 60, 85] * 4:
        nodes = [[-1 if rng.random() < 0.23 else rng.randrange(-1, i),
                  rng.randint(1, 12), rng.randint(-6, 13)] for i in range(n)]
        cases.append({"budget": rng.randint(0, min(150, n * 4)), "nodes": nodes})
    return cases


CONTEXT = """Compact an agent's conversation while keeping tool observations attached
to their ancestors. data has budget (0..150 tokens) and nodes, up to 85
entries [parent, tokens, utility]. Node IDs are zero-based array indices.
A node may be kept only if its parent is kept, unless parent is -1 (root).
Any other parent is a smaller ID. Tokens are positive integers, utility
is an integer and may be negative. Choose a subset with total tokens <=
budget maximizing total utility, then minimizing total tokens, then choosing
the lexicographically smallest increasing list of kept IDs. Return just that
list. Empty is allowed. Example: {"budget":4,"nodes":[[-1,2,-1],[0,2,8],[-1,3,6]]}
gives [0,1]."""


def schedule(data):
    jobs = data["jobs"]
    states = ["queued"] * len(jobs)
    ready = [0] * len(jobs)
    runs = [0] * len(jobs)
    active = {}
    log = []
    now = 0
    while True:
        for i in sorted(list(active)):
            if active[i] != now:
                continue
            del active[i]
            _, _, duration, failures, limit = jobs[i]
            if runs[i] > failures:
                states[i] = "ok"
            elif runs[i] == limit:
                states[i] = "failed"
            else:
                states[i] = "queued"
                ready[i] = now + 2 ** (runs[i] - 1)
        locked = {jobs[k][1] for k in active}
        for i, (deps, lock, duration, _, _) in enumerate(jobs):
            if states[i] != "queued":
                continue
            if any(states[j] in {"blocked", "failed"} for j in deps):
                states[i] = "blocked"
            elif (all(states[j] == "ok" for j in deps) and ready[i] <= now
                  and lock not in locked and len(active) < data["workers"]):
                active[i] = now + duration
                locked.add(lock)
                states[i] = "active"
                runs[i] += 1
                log.append([now, i])
        future = list(active.values()) + [t for t in ready if t > now]
        if not future:
            return {"starts": log, "states": states}
        now = min(future)


def schedule_cases():
    from random import Random
    rng = Random(2851)
    cases = [{"workers": 2, "jobs": [[[], "a", 2, 1, 2], [[], "a", 2, 0, 1]]},
             {"workers": 1, "jobs": []},
             {"workers": 3, "jobs": [[[], "a", 1, 1, 1], [[0], "a", 1, 0, 1],
                                      [[1], "b", 1, 0, 1], [[], "c", 1, 0, 2]]}]
    for _ in range(32):
        jobs = []
        for i in range(rng.randint(8, 65)):
            jobs.append([rng.sample(range(i), rng.randint(0, min(3, i))),
                         rng.choice("abcde"), rng.choice([1, 2, 3, 4, 10000000]),
                         rng.choice([0, 0, 1, 2, 3]), rng.randint(1, 4)])
        cases.append({"workers": rng.randint(1, 5), "jobs": jobs})
    return cases


SCHEDULE = """Simulate an asynchronous tool executor starting at integer time 0.
data has workers (1..5) and jobs (up to 65). Job ID is its zero-based index.
Each job is [dependency_ids, lock_name, duration, failures, attempt_limit].
Dependencies are smaller IDs. Each attempt holds one worker and exclusive
access to its named lock for duration (1..10^7). The first failures attempts
fail, later ones succeed. If attempt k (numbered from 1) fails and k is
below attempt_limit (1..4), the job can retry starting 2**(k-1) time units
after that finish. A failure at the limit is permanent. Jobs downstream of
permanent failures are blocked transitively.
At each time process ALL completions first, releasing resources. Then scan
eligible jobs (including retries) by ascending ID, starting each that fits,
skipping busy locks. A job requires success of all its dependencies.
A sleeping retry holds no resources. Simulate until all jobs are terminal.
Return {"starts":[[start_time,id],...], "states":[...]} with every attempt
in dispatch order and final strings "ok", "failed" or "blocked" by ID.
Example: {"workers":2,"jobs":[[[],"a",2,1,2],[[],"a",2,0,1]]} gives
{"starts":[[0,0],[2,1],[4,0]],"states":["ok","ok"]}."""


def ambiguity(data):
    from heapq import heappush, heappop
    from itertools import product
    a, b = data

    def steps(pattern, i, char):
        while i < len(pattern):
            if pattern[i] == "*":
                yield i
                i += 1
            else:
                if pattern[i] in ("?", char):
                    yield i + 1
                break

    queue = [(0, "", 0, 0)]
    best = {(0, 0): (0, "")}
    while queue:
        length, word, i, j = heappop(queue)
        if best[i, j] != (length, word):
            continue
        if not a[i:].strip("*") and not b[j:].strip("*"):
            return word
        for c in "abc":
            for x, y in product(steps(a, i, c), steps(b, j, c)):
                candidate = (length + 1, word + c)
                if (x, y) not in best or candidate < best[x, y]:
                    best[x, y] = candidate
                    heappush(queue, (*candidate, x, y))
    return None


def ambiguity_cases():
    from random import Random
    rng = Random(2413)
    cases = [["a*b", "?c*"], ["", "**"], ["a*", "b*"], ["*a?", "?*b"],
             ["?" * 20 + "c", "a" * 20 + "b"], ["*a" * 12, "*b" * 11 + "*a"],
             ["*b*" * 8, "*c*" * 8], ["?*" * 15, "*" * 30]]
    for _ in range(36):
        cases.append(["".join(rng.choices("abc??***", k=rng.randint(2, 23))) for _ in range(2)])
    return cases


AMBIGUITY = """Detect ambiguity between two tool routing rules. data is [pattern1,
pattern2], strings of length 0..30 over abc?*. A route is any finite
string over abc, including the empty string. In each pattern '?' matches
exactly one arbitrary character and '*' matches any sequence of zero or
more arbitrary characters. Literals match themselves. Adjacent stars are
legal. The entire route must match each pattern. Return the shortest
route accepted by both rules, breaking ties lexicographically (a<b<c).
Return null if no such string exists. Example: ["a*b","?c*"] gives "acb"."""


TASKS = [
    ("tool_reassembly", STREAM, stream_cases(), stream),
    ("context_budget", CONTEXT, context_cases(), context),
    ("tool_dispatch", SCHEDULE, schedule_cases(), schedule),
    ("route_overlap", AMBIGUITY, ambiguity_cases(), ambiguity),
]
