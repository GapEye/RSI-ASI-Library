"""Functional correctness and feasibility are checked outside the candidate process."""
import math
from statistics import mean

if __package__:
    from .grade import execute, extract, grade
    from .suite import DOMAINS
else:
    from grade import execute, extract, grade
    from suite import DOMAINS


def evaluate(task, answer, finish="stop", details=False):
    if not task.cost:
        return grade(answer, task.cases, task.answers, finish, details=details)
    report = dict(correct=0, total=len(task.cases), quality=0.0, optimal=0)
    if finish != "stop":
        return dict(report, status="finish=" + str(finish))
    source = extract(answer)
    if source is None:
        return dict(report, status="format")
    status, rows = execute(source, task.cases)
    if status != "ok":
        return dict(report, status=status)
    costs = []
    ratios = []
    for i, (data, row, bound) in enumerate(zip(task.cases, rows, task.answers, strict=True)):
        value = task.cost(data, row["value"]) if "value" in row else None
        if value is not None:
            if not math.isfinite(value) or not 0 < bound <= value + 1e-10:
                raise ValueError(f"invalid bound or cost for {task.slug} case {i}")
            report["correct"] += 1
            report["optimal"] += int(math.isclose(bound, value, abs_tol=1e-10, rel_tol=1e-12))
        costs.append(value)
        ratios.append(min(1.0, bound / value) if value is not None else 0.0)
    report.update(costs=costs, quality=round(mean(ratios), 8), status="scored")
    if details:
        i = ratios.index(min(ratios))
        report["example"] = dict(case=i, data=task.cases[i], actual=rows[i],
                                 cost=costs[i], lower_bound=task.answers[i])
    return report


def summarize(tasks, results):
    exact = [t for t in tasks.values() if not t.cost]
    plans = [results[t.slug] for t in tasks.values() if t.cost]
    counts = dict.fromkeys(DOMAINS, 0)
    by_track = {}
    for t in exact:
        passed = int(results[t.slug]["status"] == "pass")
        counts[t.domain] += passed
        row = by_track.setdefault(t.track, {"passed": 0, "total": 0})
        row["passed"] += passed
        row["total"] += 1
    summary = dict(passed=sum(counts.values()), total=len(exact), by_domain=counts,
                   exact_by_track=by_track)
    if plans:
        summary["optimization"] = dict(
            quality=round(mean(p["quality"] for p in plans), 8),
            feasible=sum(p["correct"] for p in plans), instances=sum(p["total"] for p in plans),
            at_bound=sum(p["optimal"] for p in plans))
    return summary
