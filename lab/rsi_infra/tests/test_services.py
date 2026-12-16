"""Independent small oracles and regression fixtures for both services domains."""

from collections import Counter
from fnmatch import fnmatchcase
from itertools import groupby, permutations, product
from random import Random
import unittest

from lab.rsi_infra.tasks import harness, opt_services, storage, stretch_services


class HarnessTests(unittest.TestCase):
    def test_reassembly_order(self):
        fragments = [["t", 1, "é", True], ["t", 0, "😀é", False], ["t", 0, "😀", False]]
        for order in permutations(fragments):
            self.assertEqual(harness.stream(order), {"t": ["ready", "😀é"]})
        self.assertEqual(harness.stream(fragments + [["t", 2, "!", False]]), {"t": ["conflict"]})
        self.assertEqual(harness.stream(fragments[:1]), {"t": ["pending"]})

    def test_context_exhaustive(self):
        for data in harness.context_cases():
            nodes = data["nodes"]
            if len(nodes) > 10:
                continue
            options = []
            for flags in product([False, True], repeat=len(nodes)):
                ids = [i for i, keep in enumerate(flags) if keep]
                tokens = sum(nodes[i][1] for i in ids)
                if tokens <= data["budget"] and all(nodes[i][0] in [-1, *ids] for i in ids):
                    options.append((-sum(nodes[i][2] for i in ids), tokens, ids))
            self.assertEqual(harness.context(data), min(options)[2])

    def test_concurrent_retries_and_failure(self):
        jobs = [[[], "a", 2, 2, 2], [[], "b", 2, 0, 1], [[1], "a", 2, 0, 1],
                [[0], "b", 1, 0, 1], [[3], "b", 1, 0, 1]]
        self.assertEqual(harness.schedule({"jobs": jobs, "workers": 2}), {
            "starts": [[0, 0], [0, 1], [2, 2], [4, 0]],
            "states": ["failed", "ok", "ok", "blocked", "blocked"]})

    def test_route_by_enumeration(self):
        words = ["".join(w) for n in range(7) for w in product("abc", repeat=n)]
        for a, b in product(["", "*", "a*", "*b", "?*?", "c**", "b?a", "*?a"], repeat=2):
            want = next((w for w in words if fnmatchcase(w, a) and fnmatchcase(w, b)), None)
            self.assertEqual(harness.ambiguity([a, b]), want)

    def test_motif_by_enumeration(self):
        rng = Random(581)
        for _ in range(60):
            rows = ["".join(rng.choices("abbc", k=rng.randrange(12))) for _ in range(5)]
            k, f = rng.randint(1, 5), rng.randint(1, 8)
            hits, sessions = Counter(), Counter()
            for text in rows:
                parts = [text[i:j] for i in range(len(text)) for j in range(i+1, len(text)+1)]
                hits.update(parts)
                sessions.update(set(parts))
            want = sum(hits[t] >= f and sessions[t] >= k for t in hits)
            self.assertEqual(stretch_services.repeated_tools(dict(sessions=rows, k=k, f=f)), want)

    def test_dispatch_constraints(self):
        data = {"jobs": [[[2, 1, 0, 0], [0], []], [[1, 2, 0, 0], [0], [[0, 3]]],
                         [[1, 1, 0, 0], [0], []]]}
        check = opt_services.dispatch_cost
        self.assertEqual(check(data, [[1, 0], [0, 4], [1, 1]]), 5)
        self.assertEqual(check(data, [[1, 0], [1, 1], [0, 3]]), 4)
        for row in [[0, 3], [1, 0], [3, 9], [True, 4], [0, 4.0], [1, -1]]:
            self.assertIsNone(check(data, [[1, 0], row, [0, 1]]))


class StorageTests(unittest.TestCase):
    def test_stripe_by_enumeration(self):
        for rows in ([[2, 0, 7]], [[1, 2, 3], [5, 4, 9]], [[1, 1, 2], [2, 2, 5]]):
            solutions = [(x, y) for x, y in product(range(257), repeat=2)
                         if all((a*x + b*y) % 257 == c for a, b, c in rows)]
            want = [v[0] if len(set(v)) == 1 else None for v in zip(*solutions)]
            self.assertEqual(storage.parity({"n": 2, "rows": rows}), want or "corrupt")

    def test_interleaved_commits_and_crash(self):
        log = [["begin", 1], ["put", 1, "x", 2], ["begin", 2], ["put", 2, "x", 3],
               ["put", 2, "y", 0], ["commit", 2], ["flush"], ["abort", 1], ["crash"]]
        self.assertEqual(storage.journal(log), {"x": 3, "y": 0})
        log += [["commit", 1], ["flush"], ["begin", 2], ["erase", 2, "y"], ["commit", 2]]
        self.assertEqual(storage.journal(log), {"x": 2, "y": 0})
        self.assertEqual(storage.journal(log + [["flush"]]), {"x": 2})

    def test_journal_backward_scan(self):
        for trace in storage.journal_cases():
            keep, durable, want = False, [], {}
            for event in reversed(trace):
                if event[0] in ("flush", "crash"):
                    keep = event[0] == "flush"
                elif keep:
                    durable.append(event)
            for i in reversed(range(len(durable))):
                op, txn, *_ = durable[i]
                if op != "commit":
                    continue
                updates = []
                for prev in durable[i+1:]:
                    if prev[1] != txn:
                        continue
                    if prev[0] in ("abort", "commit"):
                        break
                    if prev[0] == "begin":
                        for record in reversed(updates):
                            if record[0] == "erase":
                                want.pop(record[2], None)
                            else:
                                want[record[2]] = record[3]
                        break
                    updates.append(prev)
            self.assertEqual(storage.journal(trace), want)

    def test_restore_by_recipe_product(self):
        for data in storage.restore_cases()[:12]:
            layers = data["layers"][:4]
            options = []
            for ids in product(*(range(len(row)) for row in layers)):
                objects = {o for row, i in zip(layers, ids) for o in row[i]}
                options.append((sum(data["cost"][o] for o in objects), list(ids)))
            size, ids = min(options)
            self.assertEqual(storage.restore(dict(data, layers=layers)), {"bytes": size, "choice": ids})

    def test_snapshot_by_dense_copy(self):
        versions = [[-1, 1, 8, "a"], [0, 2, 5, None], [0, 6, 9, "a"], [1, 3, 4, "b"]]
        files = {-1: [None] * 10}
        for i, (p, a, b, label) in enumerate(versions):
            files[i] = files[p].copy()
            files[i][a:b] = [label] * (b-a)
        reads = [[i, 0, 10] for i in files]
        for row, content in zip(storage.snapshot(dict(versions=versions, reads=reads)), files.values()):
            self.assertEqual([label for _, _, label in row], [k for k, _ in groupby(content)])
            self.assertEqual([(j, v) for a, b, v in row for j in range(a, b)], list(enumerate(content)))

    def test_singletons_by_scan(self):
        for data in stretch_services.singleton_cases():
            if len(data["objects"]) > 1000:
                continue
            objects, want = data["objects"][:], []
            for op, i, j in data["ops"]:
                if op == "set":
                    objects[i] = j
                else:
                    counts = Counter(objects[i:j])
                    want.append(sum(data["costs"][s] for s, v in counts.items() if v == 1))
            self.assertEqual(stretch_services.singleton_bytes(data), want)

    def test_recovery_needs_distinct_racks(self):
        data = {"sizes": [3], "need": [2], "packs": [[1, 0, [0]], [1, 1, [0]], [0, 0, [0]]]}
        self.assertEqual(opt_services.rescue_cost(data, [0, 2]), opt_services.rescue_bound(data))
        self.assertEqual(opt_services.rescue_cost(data, [0, 1, 2]), 10)
        for indices in [[0, 1], [0, 0, 2], [False, 2], [0, 2.0], [0, -1], [0, []]]:
            self.assertIsNone(opt_services.rescue_cost(data, indices))
