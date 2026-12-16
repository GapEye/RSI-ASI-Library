"""Collect a single answer per task from Capricorn, or replay saved final answers."""
import argparse
from concurrent.futures import ThreadPoolExecutor, as_completed
from copy import deepcopy
from dataclasses import dataclass
from datetime import datetime, timezone
import hashlib
from importlib import import_module
import inspect
import json
from pathlib import Path
import re
import sys
import time
from urllib.request import build_opener, ProxyHandler, Request

from grade import check_box, grade

DOMAINS = ("communication", "rl", "harness", "storage", "diagnosis")
BASE_URL = "http://127.0.0.1:8888/v1"
MODEL = "DeepSeek-V4.1-Flash-1214"
PREAMBLE = """Write a complete Python 3 solution defining solve(data). Return only
source code (plain or in one Python code block). You may use Python's standard
library. No files, network, processes, stdin, printing or third-party packages.
Each test is a separate call with one JSON input. Return a JSON-serializable
result. Use zero-based indexing unless specified otherwise. Floating answers
are checked with 1e-7 relative or absolute tolerance. Other values and list
order must match exactly. The entire test batch (at most 60 calls) shares
4 CPU seconds and 384 MiB. Choose an efficient algorithm. No tools available.

"""


def digest(obj):
    return hashlib.sha256(json.dumps(obj, sort_keys=True, allow_nan=False,
                                     separators=(",", ":")).encode()).hexdigest()


def utc():
    return datetime.now(timezone.utc).isoformat(timespec="milliseconds")


@dataclass
class Task:
    domain: str
    slug: str
    prompt: str
    cases: list
    answers: list
    source: str

    def spec(self):
        return dict(domain=self.domain, slug=self.slug, prompt_sha256=digest(self.prompt),
                    cases=len(self.cases), inputs_sha256=digest(self.cases),
                    expected_sha256=digest(self.answers))


def suite():
    tasks = {}
    for domain in DOMAINS:
        items = import_module("tasks." + domain).TASKS
        if len(items) != 4:
            raise ValueError(f"incomplete domain: {domain}")
        for slug, prompt, cases, oracle in items:
            if slug in tasks or not re.fullmatch(r"[a-z0-9_]+", slug):
                raise ValueError(slug)
            if not 20 <= len(cases) <= 60:
                raise ValueError(f"unexpected case count for {slug}")
            answers = [oracle(deepcopy(case)) for case in cases]
            for values in (cases, answers):
                if json.loads(json.dumps(values, allow_nan=False)) != values:
                    raise ValueError(f"{slug} does not roundtrip through JSON")
            source = inspect.getsource(oracle) + "\nsolve = " + oracle.__name__
            tasks[slug] = Task(domain, slug, PREAMBLE + prompt, cases, answers, source)
    return tasks


def settings(model, mode):
    return dict(model=model, temperature=1.0, top_p=1.0, seed=1214, max_tokens=16384,
                reasoning_effort=mode, chat_template_kwargs={"enable_thinking": mode != "none"},
                stream=False)


def request_json(url, body=None):
    # Keep local traffic out of proxy environments.
    http = build_opener(ProxyHandler({}))
    request = Request(url, None if body is None else json.dumps(body).encode(),
                      {"Content-Type": "application/json"})
    with http.open(request, timeout=1200) as response:
        return json.load(response)


def save(path, obj):
    with path.open("x", encoding="utf8") as f:
        json.dump(obj, f, indent=2, ensure_ascii=False, allow_nan=False)
        f.write("\n")


def collect(task, url, config, folder):
    prompt = [dict(role="user", content=task.prompt)]
    start = time.monotonic()
    stamp = utc()
    response = request_json(url + "/chat/completions", dict(config, messages=prompt))
    elapsed = round(time.monotonic() - start, 3)
    if response.get("model") != config["model"] or len(response.get("choices", [])) != 1:
        raise ValueError("missing or unexpected model/choice")
    choice = response["choices"][0]
    message = choice["message"]
    record = dict(slug=task.slug, started_utc=stamp, seconds=elapsed,
                  model=response["model"], finish=choice["finish_reason"],
                  usage=response["usage"], reasoning_present=bool(
                      message.get("reasoning_content") or message.get("reasoning")),
                  answer=message.get("content") or "")
    save(folder / (task.slug + ".json"), record)
    print(task.slug, record["finish"], record["usage"]["completion_tokens"], "tokens",
          elapsed, "seconds", "thinking:", record["reasoning_present"], flush=True)


def run(args, tasks):
    url = args.base_url.rstrip("/")
    config = settings(args.model, args.mode)
    if args.model not in [d["id"] for d in request_json(url + "/models")["data"]]:
        raise ValueError("requested model isn't served")
    check_box()
    folder = args.folder
    folder.mkdir(parents=True, exist_ok=False)
    spec = dict(version=1, settings=config, concurrency=args.jobs, started_utc=utc(),
                tasks=[t.spec() for t in tasks.values()], python=sys.version.split()[0])
    save(folder / "manifest.json", spec)
    start = time.monotonic()
    failed = []
    with ThreadPoolExecutor(args.jobs) as pool:
        futures = {pool.submit(collect, t, url, config, folder): t.slug for t in tasks.values()}
        for f in as_completed(futures):
            if f.exception() is not None:
                failed.append(futures[f])
                print(futures[f], repr(f.exception()), file=sys.stderr, flush=True)
    if failed:
        raise SystemExit(f"Incomplete run. No automatic retries. Failed requests: {failed}")
    save(folder / "finished.json", dict(ended_utc=utc(), seconds=round(time.monotonic()-start, 3)))
    replay(args, tasks)


def read(path):
    return json.loads(path.read_text(encoding="utf8"))


def replay(args, tasks):
    check_box()
    folder = args.folder
    manifest = read(folder / "manifest.json")
    if manifest["tasks"] != [t.spec() for t in tasks.values()]:
        raise ValueError("prompt, case or expected output drift")
    results = {}
    counts = {domain: 0 for domain in DOMAINS}
    tokens = 0
    for task in tasks.values():
        record = read(folder / (task.slug + ".json"))
        if record["slug"] != task.slug or record["model"] != manifest["settings"]["model"]:
            raise ValueError(f"wrong record: {task.slug}")
        tokens += record["usage"]["completion_tokens"]
        report = grade(record["answer"], task.cases, task.answers, record["finish"],
                       details=getattr(args, "explain", None) == task.slug)
        if "example" in report:
            print(json.dumps(report.pop("example"), indent=2))
        print(f"{task.slug:26} {report['correct']:2}/{report['total']}  {report['status']}",
              flush=True)
        counts[task.domain] += int(report["status"] == "pass")
        results[task.slug] = dict(report, answer_sha256=digest(record["answer"]))
    summary = dict(passed=sum(counts.values()), total=len(tasks), by_domain=counts,
                   completion_tokens=tokens, seconds=read(folder / "finished.json")["seconds"])
    print(json.dumps(summary, indent=2))
    obj = dict(summary=summary, results=results)
    path = folder / "scores.json"
    if args.action == "run":
        save(path, obj)
    elif path.exists() and read(path) != obj:
        raise SystemExit("Replay disagrees with saved scores")


def verify(tasks):
    check_box()
    for t in tasks.values():
        result = grade(t.source, t.cases, t.answers)
        if result["status"] != "pass":
            raise AssertionError((t.slug, result))
        negative = grade("def solve(data): return None", t.cases, t.answers)
        if negative["status"] == "pass":
            raise AssertionError(f"weak test set: {t.slug}")
        print(f"{t.slug:26} {len(t.cases)} checks passed, null solution rejected")
    print(len(tasks), "tasks,", sum(len(t.cases) for t in tasks.values()), "checks")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="action", required=True)
    commands.add_parser("verify")
    show = commands.add_parser("prompt")
    show.add_argument("slug")
    run_parser = commands.add_parser("run")
    run_parser.add_argument("folder", type=Path)
    run_parser.add_argument("--mode", choices=("high", "none"), default="high")
    run_parser.add_argument("--base-url", default=BASE_URL)
    run_parser.add_argument("--model", default=MODEL)
    run_parser.add_argument("--jobs", type=int, default=8)
    replay_parser = commands.add_parser("replay")
    replay_parser.add_argument("folder", type=Path)
    replay_parser.add_argument("--explain", metavar="TASK")
    args = parser.parse_args()
    tasks = suite()
    if args.action == "prompt":
        print(tasks[args.slug].prompt)
    elif args.action == "verify":
        verify(tasks)
    elif args.action == "run":
        run(args, tasks)
    else:
        replay(args, tasks)


if __name__ == "__main__":
    main()
