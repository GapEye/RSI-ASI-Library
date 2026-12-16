"""Small independent oracles for the network and incident benchmarks."""

from itertools import permutations, product
from random import Random
import unittest

from lab.rsi_infra.tasks import communication, diagnosis, opt_network, stretch_network


class NetworkTests(unittest.TestCase):
    def test_packing_and_fairness(self):
        data = dict(counts=[[9, 1, 2], [0, 0, 1], [3, 2, 0]], widths=[2, 5, 4], align=3)
        self.assertEqual(communication._layout(data), [
            [9, 12, [-1, 0, 3], [-1, -1, 0]], [6, 12, [-1, -1, 0], [0, -1, 3]],
            [21, 12, [0, 12, -1], [0, 6, -1]]])
        # A flow short of its own cap must have a saturated bottleneck
        # where its weighted share is at least that of every other user.
        for data in communication.TASKS[1][2][:10]:
            flows, capacity = data["flows"], data["capacity"]
            rates = communication._rates(data)
            load = [sum(r * path.count(e) for r, (_, _, path) in zip(rates, flows))
                    for e in range(len(capacity))]
            for used, limit in zip(load, capacity):
                self.assertLessEqual(used, limit + 1e-8)
            for r, (w, cap, path) in zip(rates, flows):
                self.assertTrue(0 <= r <= cap)
                if r < cap:
                    self.assertTrue(any(abs(load[e] - capacity[e]) < 1e-8 and all(
                        x / v <= r / w + 1e-8 for x, (v, _, p) in zip(rates, flows) if e in p)
                        for e in path))

    def test_crossbar_lexicographic_rounds(self):
        for matrix in communication.TASKS[2][2]:
            if len(matrix) > 6:
                continue
            left = [row[:] for row in matrix]
            for actual in communication._crossbar(matrix):
                expected = next(p for p in permutations(range(len(left)))
                                if all(left[i][j] for i, j in enumerate(p)))
                self.assertEqual(actual, list(expected))
                for i, j in enumerate(actual):
                    left[i][j] -= 1
            self.assertFalse(any(map(any, left)))

    def test_routing_by_time_simulation(self):
        rng = Random(861)
        for _ in range(40):
            links = [[rng.randrange(6), rng.randrange(6), 5, rng.randrange(5),
                      rng.randint(1, 5), rng.randint(1, 6)] for _ in range(20)]
            first = [3] + [-1] * 5
            for t in range(70):  # At most 5 hops with wait plus transit <= 10 each.
                for u, v, period, phase, length, cost in links:
                    if 0 <= first[u] <= t and t >= phase and (t - phase) % period + cost <= length:
                        if first[v] < 0 or t + cost < first[v]:
                            first[v] = t + cost
            self.assertEqual(communication._routing(dict(n=6, source=0, start=3, links=links)), first)

    def test_loss_by_all_intervals(self):
        for data in diagnosis.TASKS[0][2]:
            rows = data["samples"]
            if len(rows) > 250:
                continue
            best, duration = [], 0
            for i, (start, epoch, _, _) in enumerate(rows):
                sent = lost = 0
                for j in range(i + 1, len(rows)):
                    if rows[j][1] != epoch:
                        break
                    sent += (rows[j][2] - rows[j - 1][2]) % data["modulus"]
                    lost += (rows[j][3] - rows[j - 1][3]) % data["modulus"]
                    if sent and lost * data["q"] >= sent * data["p"] and rows[j][0] - start > duration:
                        duration = rows[j][0] - start
                        best = [start, rows[j][0], sent, lost]
            self.assertEqual(diagnosis._loss(data), best)

    def test_faults_by_subsets(self):
        for data in diagnosis.TASKS[1][2]:
            if len(data["costs"]) > 10:
                continue
            by_cost = {}
            for mask in product([False, True], repeat=len(data["costs"])):
                bad = {i for i, bit in enumerate(mask) if bit}
                if all(bad.isdisjoint(p) for p in data["passed"]) and all(
                        bad.intersection(p) for p in data["failed"]):
                    by_cost.setdefault(sum(data["costs"][i] for i in bad), []).append(bad)
            opts = by_cost[min(by_cost)] if by_cost else []
            expected = [min(by_cost), len(opts), sorted(set.intersection(*opts))] if opts else None
            self.assertEqual(diagnosis._faults(data), expected)

    def test_clock_assignments_and_event_ties(self):
        rng = Random(734)
        for _ in range(40):
            msgs = [[rng.randrange(4), rng.randrange(4), 0, rng.randrange(6), 1, 4] for _ in range(4)]
            valid = [x for x in product(range(-2, 3), repeat=4)
                     if all(lo <= r - x[v] - s + x[u] <= hi for u, v, s, r, lo, hi in msgs)]
            expected = [[min(y), max(y)] for y in zip(*valid)] if valid else None
            self.assertEqual(diagnosis._skew(dict(bounds=[[-2, 2]] * 4, messages=msgs)), expected)
        events = [[0, -5, 8, 1, 5], [0, 2, 4, 2, 5], [0, 1, 5, 2, 1], [1, 0, 4, 1, 0]]
        self.assertEqual(diagnosis._profile(dict(finish=[6, 4], k=2, events=events)), [0, 2, [0, 0, 1]])

    def test_parity_by_recoloring(self):
        for data in stretch_network.TASKS[0][3]:
            if data["n"] > 500:
                continue
            active, expected = {}, []
            for op in data["ops"]:
                if op[0] == "+":
                    active[op[1]] = op[2:]
                elif op[0] == "-":
                    del active[op[1]]
                else:
                    graph = [[] for _ in range(data["n"])]
                    for u, v, p in active.values():
                        graph[u].append((v, p))
                        graph[v].append((u, p))
                    seen, todo, bad = {op[1]: 0}, [op[1]], False
                    while todo:
                        u = todo.pop()
                        for v, p in graph[u]:
                            if v not in seen:
                                seen[v] = seen[u] ^ p
                                todo.append(v)
                            bad |= seen[u] ^ seen[v] != p
                    expected.append(-1 if op[2] not in seen else -2 if bad else seen[op[2]])
            self.assertEqual(stretch_network._parity(data), expected)

    def test_impact_by_vertex_deletion(self):
        for data in stretch_network.TASKS[1][3]:
            if len(data["demand"]) > 150:
                continue
            graph = [[] for _ in data["demand"]]
            for u, v in data["links"]:
                graph[u].append(v)

            def served(off):
                seen, todo = set(), [data["source"]]
                while todo:
                    u = todo.pop()
                    if u != off and u not in seen:
                        seen.add(u)
                        todo.extend(graph[u])
                return sum(data["demand"][u] for u in seen)

            total = served(None)
            self.assertEqual(stretch_network._impact(data), [total - served(i) for i in range(len(graph))])

    def test_certificates_and_invalid_plans(self):
        routes = dict(capacity=[3, 2, 2, 3], flows=[[2, [[0, 2], [1, 2]]], [3, [[0, 3], [1, 3]]]])
        probes = dict(impact=[1, 2, 3, 4, 5, 6], devices=[[6, [0, 1, 2]], [15, [3, 4, 5]], [12, [1, 2, 4]]])
        for task, data, plan, optimum in zip(opt_network.OPT, [routes, probes], [[1, 0], [0, 1]], [1, 21]):
            cost, lower = task[-2:]
            self.assertEqual(lower(data), optimum)
            self.assertEqual(cost(data, plan), optimum)
            for malformed in [None, {}, [], [-1, 0], [1.0, 0], [True, 0], [[0], 1], [0, 99]]:
                self.assertIsNone(cost(data, malformed))
        self.assertIsNone(opt_network._cover_cost(probes, [0, 1, 1]))
        self.assertIsNone(opt_network._cover_cost(probes, [1, 2]))
