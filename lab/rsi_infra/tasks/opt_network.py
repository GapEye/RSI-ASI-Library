"""Two plan optimization tasks with independently checkable, attained bounds."""

from random import Random


ROUTES = """Implement solve(data) to route simultaneous, unsplittable collective
transfers. capacity lists the positive bandwidth of each numbered link. Each
entry in flows is [demand, paths]. Choose one path per flow. A path lists
distinct zero-based link IDs, and consumes the full demand on each listed
link. The routes are prevalidated. All paths for one flow have equal length.
Return a list of integers in flow order, each a zero-based index into that
flow's paths. Minimize the largest load/capacity ratio over all links, where
load is the sum of assigned demands. Overload is allowed and slows the job.
Total bandwidth consumed divided by total capacity is a lower bound.
Instances have 100..500 flows, 20..300 links, 3..8 paths per flow, path
length 2..5, integer demands 1..50 and integer capacities 1..2500.
Example capacity=[3,2,2,3], flows=[[2,[[0,2],[1,2]]],[3,[[0,3],[1,3]]]]
admits [1,0] with cost 1. Only submit the list of path indices."""


def _route_greedy(data):
    cap, flows = data["capacity"], data["flows"]
    load = [0] * len(cap)
    plan = [0] * len(flows)
    for i in sorted(range(len(flows)), key=lambda i: -flows[i][0]):
        demand, paths = flows[i]
        choice = min(range(len(paths)), key=lambda j: max(
            (load[e] + demand) / cap[e] for e in paths[j]))
        plan[i] = choice
        for e in paths[choice]:
            load[e] += demand
    return plan


def _route_cost(data, answer):
    if type(answer) is not list or len(answer) != len(data["flows"]):
        return None
    loads = [0] * len(data["capacity"])
    for (demand, paths), choice in zip(data["flows"], answer):
        if type(choice) is not int or not 0 <= choice < len(paths):
            return None
        for e in paths[choice]:
            loads[e] += demand
    return max(load / cap for load, cap in zip(loads, data["capacity"]))


def _route_lower(data):
    # The capacity-weighted mean of the link utilizations is a lower
    # bound on the maximum. Using the shortest path is safe even on
    # a different instance where candidate lengths need not agree.
    return sum(d * min(map(len, paths)) for d, paths in data["flows"]) / sum(data["capacity"])


def _route_cases():
    rng = Random(14185)
    cases = []
    for i in range(16):
        width = (25, 27, 29, 30, 34, 40, 44, 49)[i % 8]
        depth = (2, 3, 4, 5, 3, 5, 4, 5)[i % 8]
        n = width * (4 + i % 5)
        cap = [0] * (width * depth)
        # Each stage has its own pool of links. Assign a feasible route to
        # every transfer before computing link budgets. Independently shuffle
        # the assignments within each stage so no route occupies an empty link.
        stages = []
        for h in range(depth):
            stage = [h * width + j % width for j in range(n)]
            rng.shuffle(stage)
            stages.append(stage)
        flows, witness = [], []
        for j in range(n):
            demand = rng.choice([4, 8, 16, 24, 32, 48]) if i % 2 else rng.randint(3, 50)
            route = [stage[j] for stage in stages]
            for e in route:
                cap[e] += demand
            paths = [route]
            count = rng.randint(3, 5 if i % 3 == 1 else 8)
            while len(paths) < count:
                candidate = [h * width + rng.randrange(width) for h in range(depth)]
                if candidate not in paths:
                    paths.append(candidate)
            rng.shuffle(paths)
            witness.append(paths.index(route))
            flows.append([demand, paths])
        data = {"capacity": cap, "flows": flows}
        if _route_cost(data, witness) != _route_lower(data):
            raise ValueError("routing certificate failed")
        cases.append(data)
    return cases


COVER = """Implement solve(data) to select a low-cost set of devices for a
failure investigation. There are len(impact) failed probes with zero-based
IDs. devices[i] is [cost, probes], giving the integer investigation cost
and the distinct probe IDs that device i can explain. A valid plan is a
list of distinct zero-based device IDs covering every failed probe at
least once. Overlap is allowed. Minimize the sum of selected device costs.
Each probe's positive impact is its minimum investigation effort. Each
device costs at least the sum of the impacts of its listed probes, so
sum(impact) is a lower bound, even when several devices overlap.
There are 100..500 probes, 100..1500 devices, 3..9 probes per device,
integer impacts 1..100 and costs 1..1200. A cover exists.
Example impact=[1,2,3,4,5,6], devices=[[6,[0,1,2]],[15,[3,4,5]],
[12,[1,2,4]]] admits [0,1] with cost 21. Only submit the list of device IDs."""


def _cover_greedy(data):
    devices = data["devices"]
    sets = [set(ids) for _, ids in devices]
    missing = set(range(len(data["impact"])))
    plan = []
    while missing:
        # Choose the largest number of newly covered probes per cost unit.
        i = max(range(len(sets)), key=lambda i: len(sets[i] & missing) / devices[i][0])
        if sets[i].isdisjoint(missing):
            raise ValueError("infeasible probe set")
        plan.append(i)
        missing.difference_update(sets[i])
    return plan


def _cover_cost(data, answer):
    devices = data["devices"]
    if type(answer) is not list or not 1 <= len(answer) <= len(devices):
        return None
    seen, covered = set(), set()
    total = 0
    for i in answer:
        if type(i) is not int or not 0 <= i < len(devices) or i in seen:
            return None
        seen.add(i)
        price, probes = devices[i]
        covered.update(probes)
        total += price
    return total if len(covered) == len(data["impact"]) else None


def _cover_lower(data):
    # The probe impacts form a feasible dual solution for set cover.
    # Each selected device pays for at least the impacts of every probe
    # it covers. Summing the costs pays for each required probe at least once.
    if any(cost < sum(data["impact"][p] for p in probes) for cost, probes in data["devices"]):
        raise ValueError("invalid dual certificate")
    return sum(data["impact"])


def _cover_cases():
    rng = Random(24185)
    cases = []
    for i in range(16):
        n = (120, 171, 204, 246, 291, 342, 393, 456)[i % 8]
        degree = (6, 8, 10, 7, 11, 8, 7, 9)[i % 8]
        k = (3, 4, 5, 6, 7, 5, 4, 6)[i % 8]
        impact = [rng.randint(1, 100 if i % 2 == 0 else 12) for _ in range(n)]
        # One partition is a witness. Other partitions are mixed by incidence
        # swaps, preserving probe degrees and each device's cardinality. Thus
        # choosing a device just because it contains a rare probe is unhelpful.
        groups = []
        for layer in range(degree):
            ids = list(range(n))
            rng.shuffle(ids)
            offset = 0
            while offset < n:
                size = rng.randint(max(3, k - 1), k + 1)
                if n - offset - size < 3:
                    size = n - offset
                group = ids[offset:offset + size]
                if len(group) > 9:
                    size -= 3
                    group = group[:size]
                groups.append(group)
                offset += size
            if layer == 0:
                selected = len(groups)
        for _ in range(4 * n * (degree - 1)):
            a, b = rng.sample(range(selected, len(groups)), 2)
            x, y = groups[a], groups[b]
            j, h = rng.randrange(len(x)), rng.randrange(len(y))
            if x[j] not in y and y[h] not in x:
                x[j], y[h] = y[h], x[j]
        order = list(range(len(groups)))
        rng.shuffle(order)
        devices, witness = [], []
        for j in order:
            ids = sorted(groups[j])
            cost = sum(impact[p] for p in ids)
            if j < selected:
                witness.append(len(devices))
            elif rng.randrange(5) == 0:
                cost += rng.randint(1, max(1, cost // 3))
            devices.append([cost, ids])
        data = {"impact": impact, "devices": devices}
        if _cover_cost(data, witness) != _cover_lower(data):
            raise ValueError("probe certificate failed")
        cases.append(data)
    return cases


OPT = [
    ("communication", "collective_routes", ROUTES, _route_cases(), _route_greedy,
     _route_cost, _route_lower),
    ("diagnosis", "probe_cover", COVER, _cover_cases(), _cover_greedy,
     _cover_cost, _cover_lower),
]
