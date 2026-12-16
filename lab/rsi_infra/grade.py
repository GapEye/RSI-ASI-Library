"""Keep model programs separate from the host, expected answers and scorer."""
import json
import math
from pathlib import Path
import re
import subprocess
import tempfile

WORKER = Path(__file__).with_name("worker.py").resolve()
BOX = [
    "bwrap", "--unshare-all", "--unshare-user", "--disable-userns", "--cap-drop", "ALL",
    "--die-with-parent", "--new-session", "--clearenv", "--chdir", "/",
    "--ro-bind", "/usr/lib", "/usr/lib", "--ro-bind-try", "/usr/lib64", "/usr/lib64",
    "--symlink", "usr/lib", "/lib", "--symlink", "usr/lib64", "/lib64",
    "--ro-bind", "/usr/bin/python3", "/usr/bin/python3",
    "--ro-bind", str(WORKER), "/worker.py", "--remount-ro", "/",
    "/usr/bin/python3", "-ISB", "/worker.py",
]


def extract(answer):
    """Accept one Python block or plain source, never select among alternatives."""
    if not answer.strip():
        return None
    if "\x60\x60\x60" not in answer:
        return answer
    blocks = re.findall(r"^\x60{3}(?:python(?:3)?|py)?[ \t]*\r?\n(.*?)^\x60{3}[ \t]*\r?$",
                        answer, flags=re.M | re.S | re.I)
    return blocks[0] if len(blocks) == 1 and answer.count("\x60\x60\x60") == 2 else None


def equal(a, b):
    if type(a) in (int, float) and type(b) in (int, float):
        if type(a) is int:
            return a == b
        try:
            return math.isclose(a, b, rel_tol=1e-7, abs_tol=1e-7)
        except OverflowError:
            return False
    if type(a) is not type(b):
        return False
    if isinstance(a, dict):
        return a.keys() == b.keys() and all(equal(a[k], b[k]) for k in a)
    if isinstance(a, list):
        return len(a) == len(b) and all(equal(x, y) for x, y in zip(a, b))
    return a == b


def execute(source, cases):
    payload = json.dumps([source, cases], allow_nan=False).encode()
    with tempfile.TemporaryFile() as output, tempfile.TemporaryFile() as errors:
        try:
            proc = subprocess.run(BOX, input=payload, stdout=output, stderr=errors, timeout=10)
        except subprocess.TimeoutExpired:
            return "timeout", []
        errors.seek(0)
        if errors.read(256).startswith(b"bwrap:"):
            raise RuntimeError("bubblewrap failed to launch the worker, check user namespaces")
        if proc.returncode:
            return f"exit {proc.returncode}", []
        output.seek(0)
        try:
            rows = json.load(output)
        except (ValueError, RecursionError):
            return "invalid output", []
    if not isinstance(rows, list) or len(rows) != len(cases) or any(
            not isinstance(row, dict) or set(row) not in ({"value"}, {"exception"}) for row in rows):
        return "invalid output", []
    return "ok", rows


def check_box():
    status, rows = execute("import os\ndef solve(x): return [x, os.path.exists('/home')]", [7])
    if status != "ok" or rows != [{"value": [7, False]}]:
        raise RuntimeError(f"isolated worker check failed ({status})")


def grade(answer, cases, expected, finish="stop", *, details=False):
    report = dict(correct=0, total=len(cases))
    if finish != "stop":
        return dict(report, status="finish=" + str(finish))
    source = extract(answer)
    if source is None:
        return dict(report, status="format")
    status, rows = execute(source, cases)
    if status != "ok":
        return dict(report, status=status)
    report["status"] = "pass"
    for i, (row, want) in enumerate(zip(rows, expected, strict=True)):
        if "value" in row and equal(want, row["value"]):
            report["correct"] += 1
        elif "first_failure" not in report:
            report["first_failure"] = i
            report["status"] = "exception" if "exception" in row else "wrong answer"
            if details:
                report["example"] = dict(data=cases[i], expected=want, actual=row)
    return report
