"""Optimization tasks with independently verifiable, attainable lower bounds.

The generators construct and check a witness, then discard it. A solver sees
only the ordinary problem instance. Neither validator needs the witness.
"""


def dispatch_cost(data, answer):
    """Check every assignment, resource reservation and data dependency."""
    jobs = data["jobs"]
    if type(answer) is not list or len(answer) != len(jobs):
        return None
    workers = len(jobs[0][0])
    reservations = {}
    ends = []
    for row, (times, locks, _) in zip(answer, jobs):
        if type(row) is not list or len(row) != 2:
            return None
        worker, start = row
        if type(worker) is not int or type(start) is not int:
            return None
        if not 0 <= worker < workers or not times[worker] or not 0 <= start <= 10**9:
            return None
        end = start + times[worker]
        ends.append(end)
        for resource in [worker] + [workers + lock for lock in locks]:
            reservations.setdefault(resource, []).append((start, end))
    for intervals in reservations.values():
        intervals.sort()
        if any(left[1] > right[0] for left, right in zip(intervals, intervals[1:])):
            return None
    for (worker, start), (_, _, deps) in zip(answer, jobs):
        for parent, delay in deps:
            if start < ends[parent] + (delay if worker != answer[parent][0] else 0):
                return None
    return max(ends)


def dispatch_bound(data):
    """Even with free transfers and no locks, m workers perform <=m*T work."""
    jobs = data["jobs"]
    workers = len(jobs[0][0])
    work = sum(min(t for t in times if t) for times, _, _ in jobs)
    return (work + workers - 1) // workers


def dispatch_greedy(data):
    """Start the first available job, preferring the earliest finish on ties."""
    jobs = data["jobs"]
    free = [0] * len(jobs[0][0])
    unlock = {}
    plan = [None] * len(jobs)
    ends = [0] * len(jobs)
    pending = set(range(len(jobs)))
    while pending:
        best = None
        for i in pending:
            times, locks, deps = jobs[i]
            if any(plan[p] is None for p, _ in deps):
                continue
            clear = max((unlock.get(lock, 0) for lock in locks), default=0)
            for w, duration in enumerate(times):
                if duration == 0:
                    continue
                start = max(free[w], clear)
                for p, delay in deps:
                    start = max(start, ends[p] + (delay if plan[p][0] != w else 0))
                option = (start, start + duration, i, w)
                if best is None or option < best:
                    best = option
        start, finish, i, w = best
        pending.remove(i)
        plan[i] = [w, start]
        free[w] = ends[i] = finish
        for lock in jobs[i][1]:
            unlock[lock] = finish
    return plan


def dispatch_cases():
    from random import Random
    rng = Random(401532)
    cases = []
    for k in range(16):
        m = 4 + k % 7
        horizon = 115 + 10 * k
        # Tile every worker's timeline, then choose locks and edges respected
        # by those intervals. Many workers tie for a job's best duration.
        slots = []
        for w in range(m):
            t = 0
            while t < horizon:
                duration = rng.randint(4, 24)
                if t + duration + 4 > horizon:
                    duration = horizon - t
                slots.append((t, t + duration, w))
                t += duration
        rng.shuffle(slots)
        jobs = [None] * len(slots)
        witness = [[w, t] for t, _, w in slots]
        lock_free = [0] * (2 * m)
        completed = []
        for i in sorted(range(len(slots)), key=lambda j: slots[j][0]):
            start, end, w = slots[i]
            duration = end - start
            times = [rng.choice([0, 0, duration + rng.randint(2, 20)]) for _ in range(m)]
            others = [j for j in range(m) if j != w]
            for j in [w] + rng.sample(others, rng.randint(1, min(3, m - 1))):
                times[j] = duration
            available = [j for j, t in enumerate(lock_free) if t <= start]
            locks = rng.sample(available, min(len(available), rng.choice([0, 1, 1, 1, 2])))
            for lock in locks:
                lock_free[lock] = end
            candidates = []
            for j in completed:
                _, finish, worker = slots[j]
                delay = rng.randint(1, 11)
                if finish + (delay if worker != w else 0) <= start:
                    candidates.append([j, delay])
            recent = sorted(candidates, key=lambda item: slots[item[0]][1])[-2*m:]
            deps = rng.sample(recent, min(len(recent), rng.choice([0, 1, 1, 2, 2, 3])))
            jobs[i] = [times, locks, deps]
            completed.append(i)
        data = {"jobs": jobs}
        assert dispatch_cost(data, witness) == horizon == dispatch_bound(data)
        cases.append(data)
    return cases


DISPATCH = """Minimize makespan for an agent's tool DAG on heterogeneous workers.
data["jobs"] lists 1..300 jobs in arbitrary order. Job IDs and worker IDs
are zero-based indices. Each job is [times, locks, deps].
* times[w] is its integer duration on worker w, or 0 if unsupported.
  Each job has a supported worker. There are 4..10 workers.
* locks is a list of exclusive lock IDs (a separate resource from workers).
* Each dependency [p,d] requires the job to start at least d time units
  after job p finishes if placed on a different worker, or at/after p's
  finish on the same worker. Transfers consume no resources. No cycles.
Return one [worker,start] pair per job in original array order. Use integer
start times in [0,10^9]. A job runs uninterrupted, occupying its worker
and ALL named locks throughout [start,start+duration). No resource may
be used concurrently. Minimize the last finish time. The quality of a
valid schedule is ceil(sum of fastest supported durations / worker count)
divided by makespan. Invalid plans earn zero."""


def rescue_cost(data, answer):
    """Count distinct contributing racks separately for each stripe."""
    packs = data["packs"]
    if type(answer) is not list or len(answer) > len(packs):
        return None
    racks = [set() for _ in data["sizes"]]
    seen = set()
    total = 0
    for i in answer:
        if type(i) is not int or not 0 <= i < len(packs) or i in seen:
            return None
        seen.add(i)
        rack, overhead, stripes = packs[i]
        total += overhead
        for s in stripes:
            racks[s].add(rack)
            total += data["sizes"][s]
    if any(len(found) < k for found, k in zip(racks, data["need"])):
        return None
    return total


def rescue_bound(data):
    """Each of the required rack-distinct fragments costs at least its size."""
    return sum(k * size for k, size in zip(data["need"], data["sizes"]))


def rescue_greedy(data):
    """Maximize newly useful bytes per downloaded byte, favoring large gains."""
    sizes = data["sizes"]
    packs = data["packs"]
    covered = [set() for _ in sizes]
    remain = data["need"][:]
    costs = [extra + sum(sizes[s] for s in group) for _, extra, group in packs]
    answer = []
    while any(remain):
        best = None
        for i, (rack, _, group) in enumerate(packs):
            gain = sum(sizes[s] for s in group if remain[s] and rack not in covered[s])
            value = (gain / costs[i], gain, i)
            if best is None or value > best:
                best = value
        i = best[-1]
        answer.append(i)
        rack, _, group = packs[i]
        for s in group:
            if remain[s] and rack not in covered[s]:
                remain[s] -= 1
                covered[s].add(rack)
    return answer


def rescue_cases():
    from random import Random
    rng = Random(934372)
    cases = []
    for i in range(16):
        n = 32 + 7 * i
        rack_count = 6 + i % 6
        sizes = [rng.randint(8, 60) for _ in range(n)]
        need = [rng.randint(2, 4) for _ in range(n)]
        # Partition the exact requisite fragments on each rack into packs.
        # Mix in other packs with overlapping coverage before assigning IDs.
        by_rack = [[] for _ in range(rack_count)]
        for s, k in enumerate(need):
            for rack in rng.sample(range(rack_count), k):
                by_rack[rack].append(s)
        items = []
        for rack, group in enumerate(by_rack):
            rng.shuffle(group)
            while group:
                length = rng.randint(3, 8)
                if len(group) - length < 3:
                    length = len(group)
                items.append(([rack, 0, group[:length]], True))
                group = group[length:]
        for _ in range(3 * len(items)):
            group = rng.sample(range(n), rng.randint(3, 9))
            extra = rng.choice([0, 0, 0, rng.randint(1, 45)])
            items.append(([rng.randrange(rack_count), extra, group], False))
        rng.shuffle(items)
        data = {"sizes": sizes, "need": need, "packs": [p for p, _ in items]}
        witness = [j for j, (_, keep) in enumerate(items) if keep]
        assert rescue_cost(data, witness) == rescue_bound(data)
        cases.append(data)
    return cases


RESCUE = """Recover an erasure-coded checkpoint by downloading whole packs from
surviving racks. Minimize total bytes. data has sizes, need and packs.
Stripe s needs fragments from at least need[s] DISTINCT racks. A fragment
of stripe s has sizes[s] bytes. Each pack is [rack, overhead, stripes],
where stripes lists distinct zero-based stripe IDs present in this pack,
one fragment each. Downloading it costs overhead + sum(sizes[s] for s in
stripes), including redundant fragments. Multiple selected packs on the
same rack can contribute to different stripes, but count at most once for
any given stripe. No partial downloads. All sizes are positive integers,
overheads nonnegative. There are at most 140 stripes, 500 packs and 11
racks, and demands are 2..4. A feasible plan exists.
Return a list of distinct zero-based pack indices, in any order. A valid
plan earns sum(sizes[s]*need[s] over stripes) divided by total bytes,
since every required fragment incurs its own size. Invalid plans earn zero."""


OPT = [
    ("harness", "tool_makespan", DISPATCH, dispatch_cases(),
     dispatch_greedy, dispatch_cost, dispatch_bound),
    ("storage", "recovery_packs", RESCUE, rescue_cases(),
     rescue_greedy, rescue_cost, rescue_bound),
]
