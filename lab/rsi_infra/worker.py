"""Run only inside the isolated Python child. No grader or references mounted."""
import contextlib
import json
import resource
import sys

resource.setrlimit(resource.RLIMIT_CPU, (4, 5))
resource.setrlimit(resource.RLIMIT_AS, (384 << 20,) * 2)
resource.setrlimit(resource.RLIMIT_FSIZE, (4 << 20,) * 2)
resource.setrlimit(resource.RLIMIT_NPROC, (0, 0))
resource.setrlimit(resource.RLIMIT_NOFILE, (32, 32))
resource.setrlimit(resource.RLIMIT_CORE, (0, 0))

source, inputs = json.load(sys.stdin)
namespace = {"__name__": "candidate"}
with contextlib.redirect_stdout(None):
    exec(compile(source, "candidate.py", "exec"), namespace)
    solve = namespace["solve"]
    results = []
    for data in inputs:
        try:
            value = json.dumps(solve(data), allow_nan=False, separators=(",", ":"))
            results.append('{"value":' + value + '}')
        except BaseException as error:
            results.append(json.dumps({"exception": type(error).__name__}))
sys.stdout.write("[" + ",".join(results) + "]")
