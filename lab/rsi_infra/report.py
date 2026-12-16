"""Read whole runs, check task and answer hashes, and compare matched sections."""
from functools import lru_cache
import json
from pathlib import Path
import subprocess

if __package__:
    from .suite import digest, suite, TRACKS
    from .score import summarize
else:
    from suite import digest, suite, TRACKS
    from score import summarize


def protocol():
    root = Path(__file__).parent
    return {
        "grader": digest([(p, (root / p).read_text()) for p in ("grade.py", "worker.py", "score.py")]),
        "interpreter": subprocess.check_output(["/usr/bin/python3", "-V"], text=True).strip(),
    }


def read(path):
    return json.loads(path.read_text(encoding="utf8"))


def effective_limit(folder, requested):
    """Use an independently verified service cap when it is available."""
    if type(requested) is not int or requested < 1:
        raise ValueError("a recorded completion token budget is required")
    evidence = folder / "serving.json"
    if not evidence.is_file():
        return requested
    cap = read(evidence)["server_max_tokens"]
    if type(cap) is not int or cap < 1:
        raise ValueError(f"invalid server cap in {evidence}")
    return min(requested, cap)


@lru_cache
def frozen():
    return suite("all")


def validated(folder):
    manifest = read(folder / "manifest.json")
    if manifest.get("protocol") is not None and manifest["protocol"] != protocol():
        raise ValueError(f"grading protocol changed for {folder}")
    tracks = TRACKS[manifest.get("selection", "core")]
    tasks = {k: t for k, t in frozen().items() if t.track in tracks}
    if [t.spec() for t in tasks.values()] != manifest["tasks"]:
        raise ValueError(f"task drift or incomplete selection in {folder}")
    scores = read(folder / "scores.json")
    results = scores["results"]
    if set(results) != set(tasks):
        raise ValueError(f"incomplete scores in {folder}")
    returned = set()
    tokens = []
    for slug, task in tasks.items():
        r = read(folder / (slug + ".json"))
        row = results[slug]
        if (r["slug"] != slug or r["model"] != manifest["settings"]["model"]
                or digest(r["answer"]) != row["answer_sha256"]
                or row["total"] != len(task.cases)):
            raise ValueError(f"stale answer or wrong record for {slug}")
        tokens.append(r["usage"].get("completion_tokens"))
        returned.add(r.get("returned_model", r["model"]))
    if len(returned) != 1:
        raise ValueError(f"multiple model IDs returned in {folder}")
    summary = summarize(tasks, results)
    if manifest["version"] == 1:
        del summary["exact_by_track"]
    summary.update(completion_tokens=None if None in tokens else sum(tokens),
                   seconds=read(folder / "finished.json")["seconds"])
    if summary != scores["summary"]:
        raise ValueError(f"summary mismatch in {folder}")
    return manifest, returned.pop(), results, summary["completion_tokens"]


def bundle(folder):
    """One full run, or a directory of disjoint runs with identical settings."""
    paths = [folder] if (folder / "manifest.json").exists() else sorted(
        p.parent for p in folder.glob("*/manifest.json"))
    if not paths:
        raise ValueError(f"no run found in {folder}")
    identities, combined, jobs, tokens = [], {}, [], []
    for path in paths:
        manifest, model, results, count = validated(path)
        identity = (manifest["settings"], model, manifest.get("profile", "capricorn"))
        if identities and identity != identities[0]:
            raise ValueError(f"different model or decoding settings within {folder}")
        if combined.keys() & results.keys():
            raise ValueError(f"overlapping tasks within {folder}")
        identities.append(identity)
        combined.update(results)
        jobs.append(manifest["concurrency"])
        tokens.append(count)
    tasks = {k: t for k, t in frozen().items() if k in combined}
    summary = summarize(tasks, combined)
    summary["completion_tokens"] = None if None in tokens else sum(tokens)
    return identities[0], jobs, combined, summary


def compare(folders):
    rows = [(folder, *bundle(folder)) for folder in folders]
    print("Run | Returned model | Mode | Core | Stretch | Plan quality | Feasible | At bound | Tokens")
    for folder, (config, model, _), _, _, summary in rows:
        tracks = summary["exact_by_track"]
        stats = [f"{tracks[k]['passed']}/{tracks[k]['total']}" if k in tracks else "-"
                 for k in ("core", "stretch")]
        opt = summary.get("optimization")
        print(folder.name, model, config.get("reasoning_effort", "unspecified"), *stats,
              f"{opt['quality']:.2%}" if opt else "-",
              f"{opt['feasible']}/{opt['instances']}" if opt else "-",
              f"{opt['at_bound']}/{opt['instances']}" if opt else "-",
              summary["completion_tokens"], sep=" | ")
    for folder, (config, _, profile), jobs, _, _ in rows:
        print(folder.name, profile, "concurrency", jobs, json.dumps(config, sort_keys=True))
        if (folder / "serving.json").is_file():
            limit = config.get("max_tokens", config.get("max_completion_tokens"))
            print(folder.name, "effective completion limit", effective_limit(folder, limit))
    if any(set(row[3]) != set(rows[0][3]) for row in rows[1:]):
        print("Different task selections. Only compare shared sections. Token totals are unmatched.")
    if len(rows) == 2:
        a, b = rows[0][3], rows[1][3]
        common = sorted(a.keys() & b.keys())
        delta = [int(a[k]["status"] == "pass") - int(b[k]["status"] == "pass")
                 for k in common if not frozen()[k].cost]
        print("Exact tasks (first only / second only / tied)", *(delta.count(i) for i in (1, -1, 0)))
        for k in common:
            if frozen()[k].cost:
                print(k, "quality difference (first minus second)", f"{a[k]['quality']-b[k]['quality']:+.2%}")
