"""Run infrastructure coding tasks against a chat endpoint or saved completions."""
import argparse
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import sys
import time
from urllib.request import build_opener, ProxyHandler, Request

if __package__:
    from .grade import check_box
    from .score import evaluate, summarize
    from .suite import TRACKS, digest, suite
else:
    from grade import check_box
    from score import evaluate, summarize
    from suite import TRACKS, digest, suite

BASE_URL = "http://127.0.0.1:8888/v1"
MODEL = "DeepSeek-V4.1-Flash-1214"


def utc():
    return datetime.now(timezone.utc).isoformat(timespec="milliseconds")


def read(path):
    return json.loads(path.read_text(encoding="utf8"))


def save(path, obj):
    with path.open("x", encoding="utf8") as f:
        json.dump(obj, f, indent=2, ensure_ascii=False, allow_nan=False)
        f.write("\n")


def settings(args):
    config = {"model": args.model, "stream": False, args.token_field: args.max_tokens}
    if args.profile == "capricorn":
        config.update(temperature=1.0, top_p=1.0, seed=1214,
                      reasoning_effort=args.mode or "high",
                      chat_template_kwargs={"enable_thinking": args.mode != "none"})
    elif args.mode:
        config["reasoning_effort"] = args.mode
    for key in ("seed", "top_p", "temperature"):
        if getattr(args, key) is not None:
            config[key] = getattr(args, key)
    return config


def request_json(url, body=None, key=None):
    http = build_opener(ProxyHandler({}))
    request = Request(url, None if body is None else json.dumps(body).encode(),
                      {"Content-Type": "application/json"})
    if key:
        request.add_unredirected_header("Authorization", "Bearer " + key)
    with http.open(request, timeout=1200) as response:
        return json.load(response)


def messages(task):
    return [dict(role="user", content=task.prompt)]


def collect(task, url, config, folder, key, strict):
    start = time.monotonic()
    stamp = utc()
    response = request_json(url + "/chat/completions", dict(config, messages=messages(task)), key)
    elapsed = round(time.monotonic() - start, 3)
    if len(response.get("choices", [])) != 1 or not response.get("model"):
        raise ValueError("missing or unexpected model/choice")
    if strict and response["model"] != config["model"]:
        raise ValueError("unexpected model identity")
    choice = response["choices"][0]
    message = choice["message"]
    record = dict(slug=task.slug, started_utc=stamp, seconds=elapsed,
                  model=config["model"], returned_model=response["model"],
                  finish=choice["finish_reason"], usage=response.get("usage") or {},
                  reasoning_present=bool(message.get("reasoning_content") or message.get("reasoning")),
                  answer=message.get("content") or "")
    save(folder / (task.slug + ".json"), record)
    print(task.slug, record["finish"], record["usage"].get("completion_tokens"), "tokens",
          elapsed, "seconds", "thinking:", record["reasoning_present"], flush=True)


def start_run(args, tasks, config, profile, jobs):
    check_box()
    args.folder.mkdir(parents=True, exist_ok=False)
    spec = dict(version=2, selection=args.track, settings=config, profile=profile,
                concurrency=jobs, started_utc=utc(), tasks=[t.spec() for t in tasks.values()],
                python=sys.version.split()[0])
    save(args.folder / "manifest.json", spec)


def run(args, tasks):
    url = args.base_url.rstrip("/")
    config = settings(args)
    key = os.environ[args.api_key_env] if args.api_key_env else None
    strict = args.profile == "capricorn"
    if strict and args.model not in [d["id"] for d in request_json(url + "/models", key=key)["data"]]:
        raise ValueError("requested model isn't served")
    start_run(args, tasks, config, args.profile, args.jobs)
    start = time.monotonic()
    failed = []
    with ThreadPoolExecutor(args.jobs) as pool:
        futures = {pool.submit(collect, t, url, config, args.folder, key, strict): t.slug
                   for t in tasks.values()}
        for f in as_completed(futures):
            if f.exception() is not None:
                failed.append(futures[f])
                print(futures[f], repr(f.exception()), file=sys.stderr, flush=True)
    if failed:
        raise SystemExit(f"Incomplete run. No automatic retries. Failed requests: {failed}")
    save(args.folder / "finished.json", dict(ended_utc=utc(), seconds=round(time.monotonic()-start, 3)))
    replay(args, tasks)


def ingest(args, tasks):
    rows = [json.loads(line) for line in args.file.read_text().splitlines() if line.strip()]
    if sorted(r["slug"] for r in rows) != sorted(tasks):
        raise ValueError("provide exactly one answer for each selected task")
    for r in rows:
        if r["prompt_sha256"] != digest(tasks[r["slug"]].prompt) or not isinstance(r["answer"], str):
            raise ValueError("prompt mismatch or invalid answer")
    start_run(args, tasks, {"model": args.model}, "offline", None)
    for r in rows:
        record = dict(slug=r["slug"], model=args.model, answer=r["answer"], usage={},
                      finish=r.get("finish", "stop"))
        save(args.folder / (r["slug"] + ".json"), record)
    save(args.folder / "finished.json", dict(ended_utc=utc(), seconds=None))
    replay(args, tasks)


def replay(args, tasks):
    check_box()
    folder = args.folder
    manifest = read(folder / "manifest.json")
    if manifest["tasks"] != [t.spec() for t in tasks.values()]:
        raise ValueError("prompt, case, validator or expected output drift")
    results = {}
    tokens = []
    for task in tasks.values():
        record = read(folder / (task.slug + ".json"))
        if record["slug"] != task.slug or record["model"] != manifest["settings"]["model"]:
            raise ValueError(f"wrong record: {task.slug}")
        tokens.append(record["usage"].get("completion_tokens"))
        report = evaluate(task, record["answer"], record["finish"],
                          details=getattr(args, "explain", None) == task.slug)
        if "example" in report:
            print(json.dumps(report.pop("example"), indent=2))
        quality = f"  {report['quality']:.2%}" if task.cost else ""
        print(f"{task.slug:26} {report['correct']:2}/{report['total']}  {report['status']}{quality}",
              flush=True)
        results[task.slug] = dict(report, answer_sha256=digest(record["answer"]))
    summary = summarize(tasks, results)
    if manifest["version"] == 1:
        del summary["exact_by_track"]
    summary.update(completion_tokens=None if None in tokens else sum(tokens),
                   seconds=read(folder / "finished.json")["seconds"])
    print(json.dumps(summary, indent=2))
    obj = dict(summary=summary, results=results)
    path = folder / "scores.json"
    if args.action != "replay":
        save(path, obj)
    elif path.exists() and read(path) != obj:
        raise SystemExit("Replay disagrees with saved scores")


def verify(tasks):
    check_box()
    greedy = {}
    for t in tasks.values():
        result = evaluate(t, t.source)
        if result["correct"] != len(t.cases):
            raise AssertionError((t.slug, result))
        if t.cost:
            greedy[t.slug] = result["quality"]
        negative = evaluate(t, "def solve(data): return None")
        if negative["status"] == "pass" or negative.get("quality", 0):
            raise AssertionError(f"weak test set: {t.slug}")
        print(f"{t.slug:26} {len(t.cases)} checks passed, null solution rejected")
    print(len(tasks), "tasks,", sum(len(t.cases) for t in tasks.values()), "checks")
    if greedy:
        print("Greedy baselines", greedy, "mean", sum(greedy.values()) / len(greedy))


def compare(folders):
    print("Run | Model | Reasoning | Core | Stretch | Plan quality | Plans valid | Tokens")
    known = {}
    for folder in folders:
        manifest = read(folder / "manifest.json")
        for spec in manifest["tasks"]:
            if known.setdefault(spec["slug"], spec) != spec:
                raise ValueError(f"task drift in {folder}")
        s = read(folder / "scores.json")["summary"]
        tracks = s.get("exact_by_track", {"core": s})
        stats = [f"{tracks[k]['passed']}/{tracks[k]['total']}" if k in tracks else "-"
                 for k in ("core", "stretch")]
        opt = s.get("optimization")
        config = manifest["settings"]
        print(folder.name, config["model"], config.get("reasoning_effort", "unspecified"),
              *stats, f"{opt['quality']:.2%}" if opt else "-",
              f"{opt['feasible']}/{opt['instances']}" if opt else "-",
              s["completion_tokens"], sep=" | ")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="action", required=True)
    verify_parser = commands.add_parser("verify")
    show = commands.add_parser("prompt")
    show.add_argument("slug")
    export = commands.add_parser("export")
    run_parser = commands.add_parser("run")
    run_parser.add_argument("folder", type=Path)
    run_parser.add_argument("--profile", choices=("capricorn", "standard"), default="capricorn")
    run_parser.add_argument("--mode", choices=("high", "none", "low", "medium", "max"))
    run_parser.add_argument("--base-url", default=BASE_URL)
    run_parser.add_argument("--api-key-env", help="name of an environment variable, never a key")
    run_parser.add_argument("--model", default=MODEL)
    run_parser.add_argument("--jobs", type=int, default=8)
    run_parser.add_argument("--token-field", choices=("max_tokens", "max_completion_tokens"),
                            default="max_tokens")
    run_parser.add_argument("--max-tokens", type=int, default=16384)
    run_parser.add_argument("--temperature", type=float)
    run_parser.add_argument("--top-p", type=float)
    run_parser.add_argument("--seed", type=int)
    ingest_parser = commands.add_parser("ingest")
    ingest_parser.add_argument("folder", type=Path)
    ingest_parser.add_argument("file", type=Path)
    ingest_parser.add_argument("--model", required=True)
    for sub in (export, verify_parser, run_parser, ingest_parser):
        sub.add_argument("--track", choices=TRACKS, default="core" if sub == run_parser else "all")
    replay_parser = commands.add_parser("replay")
    replay_parser.add_argument("folder", type=Path)
    replay_parser.add_argument("--explain", metavar="TASK")
    commands.add_parser("compare").add_argument("folders", type=Path, nargs="+")
    args = parser.parse_args()
    if args.action == "compare":
        return compare(args.folders)
    if args.action == "replay":
        args.track = read(args.folder / "manifest.json").get("selection", "core")
    tasks = suite(getattr(args, "track", "all"))
    if args.action == "prompt":
        print(tasks[args.slug].prompt)
    elif args.action == "export":
        for task in tasks.values():
            print(json.dumps(dict(slug=task.slug, prompt_sha256=digest(task.prompt),
                                  messages=messages(task))))
    elif args.action == "verify":
        verify(tasks)
    elif args.action == "run":
        run(args, tasks)
    elif args.action == "ingest":
        ingest(args, tasks)
    else:
        replay(args, tasks)


if __name__ == "__main__":
    main()
