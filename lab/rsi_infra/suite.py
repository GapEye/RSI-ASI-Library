"""Versioned task definitions. Only the prompt field is sent to the model."""
from copy import deepcopy
from dataclasses import dataclass
import hashlib
from importlib import import_module
import inspect
import json
import re
from typing import Callable

DOMAINS = ("communication", "rl", "harness", "storage", "diagnosis")
TRACKS = {
    "core": ("core",),
    "stretch": ("stretch",),
    "optimize": ("optimize",),
    "advanced": ("stretch", "optimize"),
    "all": ("core", "stretch", "optimize"),
}
PREAMBLE = """Write a complete Python 3 solution defining solve(data). Return only
source code (plain or in one Python code block). You may use Python's standard
library. No files, network, processes, stdin, printing or third-party packages.
Each test is a separate call with one JSON input. Return a JSON-serializable
result. Use zero-based indexing unless specified otherwise. Floating answers
are checked with 1e-7 relative or absolute tolerance. Other values and list
order must match exactly. The entire test batch (at most 60 calls) shares
4 CPU seconds and 384 MiB. Choose an efficient algorithm. No tools available.

"""
PLAN = """This is an optimization problem. Return a feasible plan, even if you
cannot find the optimum. Each instance scores a proven lower bound divided
by your plan cost (higher is better). An invalid plan scores zero. The task
score is the mean over instances. Use a deterministic algorithm.

"""


def digest(obj):
    return hashlib.sha256(json.dumps(obj, sort_keys=True, allow_nan=False,
                                     separators=(",", ":")).encode()).hexdigest()


@dataclass
class Task:
    track: str
    domain: str
    slug: str
    prompt: str
    cases: list
    answers: list
    source: str
    cost: Callable | None

    def spec(self):
        spec = dict(domain=self.domain, slug=self.slug, prompt_sha256=digest(self.prompt),
                    cases=len(self.cases), inputs_sha256=digest(self.cases),
                    expected_sha256=digest(self.answers))
        if self.cost:
            spec["validator_sha256"] = digest(inspect.getsource(self.cost))
        return spec


def definitions(track):
    prefix = (__package__ + "." if __package__ else "") + "tasks."
    if track == "core":
        for domain in DOMAINS:
            for item in import_module(prefix + domain).TASKS:
                yield (domain, *item)
    else:
        for name in ("network", "rl", "services"):
            if track == "stretch":
                yield from import_module(prefix + "stretch_" + name).TASKS
            else:
                yield from import_module(prefix + "opt_" + name).OPT


def suite(selection="all"):
    tasks = {}
    for track in TRACKS[selection]:
        counts = dict.fromkeys(DOMAINS, 0)
        for domain, slug, prompt, cases, oracle, *extra in definitions(track):
            counts[domain] += 1
            if slug in tasks or not re.fullmatch(r"[a-z0-9_]+", slug):
                raise ValueError(slug)
            if not (12 if track == "optimize" else 20) <= len(cases) <= 60:
                raise ValueError(f"unexpected case count for {slug}")
            cost, reference = extra if track == "optimize" else (None, oracle)
            answers = [reference(deepcopy(case)) for case in cases]
            for values in (cases, answers):
                if json.loads(json.dumps(values, allow_nan=False)) != values:
                    raise ValueError(f"{slug} does not roundtrip through JSON")
            source = inspect.getsource(oracle) + "\nsolve = " + oracle.__name__
            text = PREAMBLE + (PLAN if cost else "") + prompt
            tasks[slug] = Task(track, domain, slug, text, cases, answers, source, cost)
        if set(counts.values()) != {4 if track == "core" else 1}:
            raise ValueError(f"incomplete {track} track: {counts}")
    return tasks
