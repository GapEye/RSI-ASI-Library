"""Independent small-instance checks for all six RL tasks."""

from collections import defaultdict
from itertools import combinations, product
from math import ceil, exp, inf
from random import Random
from statistics import mean, pstdev
import unittest

from lab.rsi_infra.tasks import rl, stretch_rl, opt_rl


def cuts(n, k):
    for split in combinations(range(1, n), k - 1):
        yield [slice(a, b) for a, b in zip((0,) + split, split + (n,))]


class RLTests(unittest.TestCase):
    def test_forward_gae(self):
        for data in rl.TASKS[0][2]:
            steps, g = data["steps"], data["gamma"]
            result = rl.interleaved_gae(data)
            self.assertEqual(len(result), len(steps))
            for i, row in enumerate(steps):
                if row[0] == -1:
                    self.assertIsNone(result[i])
                    continue
                # Sum discounted future TD errors directly until the reset.
                total, scale = 0, 1
                for j in range(i, len(steps)):
                    env, reward, value, nxt, dt, end = steps[j]
                    if env != row[0]:
                        continue
                    total += scale * (reward - value + (0 if end == 1 else g**dt * nxt))
                    if end:
                        break
                    scale *= (g * data["lam"])**dt
                self.assertAlmostEqual(result[i][0], total)
                self.assertAlmostEqual(result[i][1], total + row[2])

    def test_sign_aware_policy_loss(self):
        for data in rl.TASKS[1][2]:
            groups, clipped = defaultdict(list), []
            lo, hi = 1 - data["epsilon"], 1 + data["epsilon"]
            for p, reward, tokens in data["samples"]:
                ratios = [exp(new - old) for new, old, mask in tokens if mask]
                clipped.extend(r < lo or r > hi for r in ratios)
                if ratios:
                    groups[p].append((reward, ratios))
            losses = []
            for rows in groups.values():
                rewards = [y for y, _ in rows]
                mu, sigma = mean(rewards), pstdev(rewards) or 1
                samples = []
                for y, ratios in rows:
                    effective = [min(hi, r) if y >= mu else max(lo, r) for r in ratios]
                    samples.append((mu - y) / sigma * mean(effective))
                losses.append(mean(samples))
            loss, fraction = rl.group_policy_loss(data)
            self.assertAlmostEqual(loss, mean(losses or [0]))
            self.assertAlmostEqual(fraction, mean(clipped or [0]))

    def test_replay_by_linear_scan(self):
        for data in rl.TASKS[2][2]:
            capacity = data["capacity"]
            if capacity > 100:
                continue
            weights, expected = [], []
            for kind, *args in data["ops"]:
                if kind == 0:
                    weights.append(args[0])
                elif kind == 1:
                    if args[0] < len(weights):
                        weights[args[0]] = args[1]
                else:
                    tickets = range(max(0, len(weights) - capacity), len(weights))
                    mass = sum(weights[t] for t in tickets)
                    x = args[0] % (mass or 1)
                    for t in sorted(tickets, key=lambda t: t % capacity):
                        x -= weights[t]
                        if x < 0:
                            expected.append(t)
                            break
                    else:
                        expected.append(-1)
            self.assertEqual(rl.versioned_replay(data), expected)

    def test_all_rollout_cuts(self):
        rng = Random(173)
        for _ in range(150):
            n = rng.randint(1, 10)
            k, q = rng.randint(1, n), rng.randint(1, 5)
            lengths = [rng.randint(1, 12) for _ in range(n)]
            options = []
            for parts in cuts(n, k):
                sizes = [len(lengths[s]) * (q * ceil(max(lengths[s]) / q))**2 for s in parts]
                options.append([max(sizes), sum(sizes), [s.start for s in parts[1:]]])
            data = dict(lengths=lengths, ranks=k, quantum=q)
            self.assertEqual(rl.rollout_partition(data), min(options))

    def test_all_diversity_cuts(self):
        for data in stretch_rl.TASKS[0][3]:
            ids = data["ids"]
            if len(ids) > 15:
                continue
            best = -1
            for parts in cuts(len(ids), data["k"]):
                if all(sum(data["tokens"][s]) <= data["capacity"] for s in parts):
                    score = sum(data["weights"][str(p)] for s in parts for p in set(ids[s]))
                    best = max(best, score)
            self.assertEqual(stretch_rl.diversity_optimum(data), best)

    def test_placement(self):
        data = dict(workers=2, capacity=12, launch=3, prefix=[4, 2], jobs=[[0, 3], [1, 5], [0, 2]])
        self.assertEqual(opt_rl.cost(data, [[[0, 2]], [[1]]]), 13)
        for bad in [True, 1.0, None, [], -1, 0, 3, "1"]:
            self.assertIsNone(opt_rl.cost(data, [[[0, 2]], [[bad]]]))
        # Assign every job to one of three microbatch slots per worker.
        best = inf
        for assignment in product(range(6), repeat=3):
            plan, loads = [[], []], [0, 0]
            for slot in set(assignment):
                jobs = [i for i, s in enumerate(assignment) if s == slot]
                plan[slot // 3].append(jobs)
                blocks = 4 * int(0 in jobs or 2 in jobs) + 2 * int(1 in jobs)
                blocks += len(jobs) * max([3, 5, 2][i] for i in jobs)
                loads[slot // 3] += 3 + blocks if blocks <= 12 else inf
            target = max(loads)
            self.assertEqual(opt_rl.cost(data, plan), target if target < inf else None)
            best = min(best, target)
        self.assertLessEqual(opt_rl.lower(data), best)
        self.assertLessEqual(best, opt_rl.cost(data, opt_rl.baseline(data)))
