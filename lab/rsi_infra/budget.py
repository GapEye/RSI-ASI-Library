"""Compare two matched runs and apply the shorter cap to the longer answers."""
import argparse
import json
from pathlib import Path

from .report import bundle, effective_limit, frozen, read
from .score import summarize


def load_run(root):
    (settings, model, profile), _, scores, summary = bundle(root)
    settings = settings.copy()
    field = "max_tokens" if "max_tokens" in settings else "max_completion_tokens"
    limit = effective_limit(root, settings.pop(field, None))
    records = {}
    jobs = {}
    manifests = [root / "manifest.json"] if (root / "manifest.json").exists() else root.glob("*/manifest.json")
    for path in manifests:
        manifest = read(path)
        for task in manifest["tasks"]:
            slug = task["slug"]
            r = read(path.parent / f"{slug}.json")
            n = r["usage"].get("completion_tokens")
            if type(n) is not int or not 0 <= n <= limit:
                raise ValueError(f"missing or invalid token count for {slug}")
            status = scores[slug]["status"]
            if ((r["finish"] == "stop" and status.startswith("finish=")) or
                    (r["finish"] != "stop" and status != "finish=" + r["finish"])):
                raise ValueError(f"inconsistent finish reason for {slug}")
            records[slug] = r
            jobs[slug] = manifest["concurrency"]
    return (settings, field, model, profile, jobs), limit, scores, records, summary


def impose_cap(score, tokens, limit):
    # No prefix execution. Per the grading rules, an interrupted response scores zero.
    if tokens <= limit:
        return score
    result = dict(status="finish=length", correct=0, total=score["total"])
    if "quality" in score:
        result.update(quality=0.0, optimal=0)
    return result


def compare_budgets(short, long):
    before, small, a, original, baseline = load_run(short)
    after, large, b, rerun, observed = load_run(long)
    if before != after or a.keys() != b.keys() or not small < large:
        raise ValueError("need identical model, decoding settings, tasks and concurrency, with a larger cap")
    projected = {}
    changes = {}
    for slug in sorted(a):
        old, new = original[slug], rerun[slug]
        old_tokens = old["usage"]["completion_tokens"]
        new_tokens = new["usage"]["completion_tokens"]
        projected[slug] = impose_cap(b[slug], new_tokens, small)
        changes[slug] = dict(
            old_status=a[slug]["status"], new_status=b[slug]["status"],
            old_tokens=old_tokens, new_tokens=new_tokens,
            old_truncated=old["finish"] == "length", new_truncated=new["finish"] == "length",
            exceeds_old_cap=new_tokens > small,
            identical_answer=old["answer"] == new["answer"],
            old_final_is_prefix=bool(old["answer"]) and new["answer"].startswith(old["answer"]),
            old_correct=a[slug]["correct"], new_correct=b[slug]["correct"], cases=b[slug]["total"])
        if "quality" in b[slug]:
            changes[slug].update(old_quality=a[slug]["quality"], new_quality=b[slug]["quality"])
    selected = {k: frozen()[k] for k in projected}
    return dict(small_budget=small, large_budget=large, original=baseline, rerun=observed,
                rerun_with_short_cap=summarize(selected, projected), tasks=changes)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("short", type=Path)
    parser.add_argument("long", type=Path)
    args = parser.parse_args()
    print(json.dumps(compare_budgets(args.short, args.long), indent=2))
