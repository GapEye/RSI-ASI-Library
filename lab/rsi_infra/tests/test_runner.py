"""Exercise transport, isolated grading, artifact integrity and offline exchange."""
import contextlib
import io
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
import unittest
from unittest.mock import patch

from lab.rsi_infra import bench, grade, report, score, suite


class GraderTests(unittest.TestCase):
    def test_extraction(self):
        self.assertEqual(grade.extract("def solve(x): return x"), "def solve(x): return x")
        block = "```python\ndef solve(x): return x\n```"
        self.assertEqual(grade.extract(block), "def solve(x): return x\n")
        self.assertIsNone(grade.extract(block + "\n" + block))
        self.assertIsNone(grade.extract("   "))

    def test_strict_equality(self):
        self.assertFalse(grade.equal(True, 1))
        self.assertFalse(grade.equal(10**12, 10**12 + 1.0))
        self.assertFalse(grade.equal(0.5, float("nan")))
        self.assertTrue(grade.equal([1.0, {"ok": None}], [1.00000001, {"ok": None}]))
        self.assertFalse(grade.equal([1, 2], [2, 1]))

    def test_worker(self):
        grade.check_box()
        code = """def solve(data):
    import os
    return [os.path.exists('/home'), os.path.exists('/proc'), os.getenv('HOME'), data]
"""
        self.assertEqual(grade.grade(code, [0], [[False, False, None, 0]])["status"], "pass")
        self.assertEqual(grade.grade(code, [0], [0], "length")["status"], "finish=length")
        self.assertEqual(grade.grade("def solve(x): return 1/0", [0], [0])["status"], "exception")
        self.assertEqual(grade.grade("def solve(x): return x", [1, 2], [1, 3])["correct"], 1)

    def test_partial_credit(self):
        t = suite.Task("optimize", "storage", "demo", "", [0, 1], [1, 1],
                       "", lambda data, x: 2 if x else None)
        result = score.evaluate(t, "def solve(x): return x")
        self.assertEqual((result["quality"], result["correct"]), (0.25, 1))
        self.assertEqual(result["costs"], [None, 2])


class ExchangeTests(unittest.TestCase):
    def test_standard_request(self):
        args = SimpleNamespace(model="demo", mode=None, profile="standard", temperature=None,
                               top_p=None, seed=None, max_tokens=1024, token_field="max_tokens")
        self.assertEqual(bench.settings(args), dict(model="demo", max_tokens=1024, stream=False))
        args.profile = "capricorn"
        args.mode = "none"
        self.assertFalse(bench.settings(args)["chat_template_kwargs"]["enable_thinking"])

    def test_endpoint_and_offline_replay(self):
        # Use real prompts and the real sandbox, with a local fake transport.
        tasks = suite.suite("optimize")
        by_prompt = {t.prompt: t.source for t in tasks.values()}

        def fake(url, body, key, timeout):
            self.assertEqual(timeout, 7200)
            self.assertEqual(url, "http://localhost/v1/chat/completions")
            self.assertIsNone(key)
            self.assertEqual(set(body), {"stream", "max_tokens", "model", "messages"})
            reply = by_prompt[body["messages"][0]["content"]]
            choice = dict(message=dict(content=reply, reasoning_content="discard me"),
                          finish_reason="stop")
            return dict(model="demo-revision", choices=[choice], usage={"completion_tokens": 10})

        with TemporaryDirectory() as tmp, contextlib.redirect_stdout(io.StringIO()):
            tmp = Path(tmp)
            args = SimpleNamespace(folder=tmp / "live", model="demo", mode=None, profile="standard",
                                   temperature=None, top_p=None, seed=None, max_tokens=1024,
                                   token_field="max_tokens", track="optimize", jobs=2, request_timeout=7200,
                                   base_url="http://localhost/v1", api_key_env=None, action="run")
            with patch.object(bench, "request_json", side_effect=fake):
                bench.run(args, tasks)
            self.assertFalse(any("discard me" in p.read_text() for p in args.folder.glob("*.json")))
            with patch.object(report, "frozen", return_value=tasks):
                identity, _, _, live = report.bundle(args.folder)
            self.assertEqual(identity[1], "demo-revision")
            self.assertEqual(live["completion_tokens"], 50)
            self.assertEqual(live["optimization"]["feasible"], 80)
            args.action = "ingest"
            args.folder = tmp / "offline"
            args.file = tmp / "replies.jsonl"
            rows = [dict(slug=t.slug, prompt_sha256=suite.digest(t.prompt), answer=t.source)
                    for t in tasks.values()]
            args.file.write_text("\n".join(json.dumps(row) for row in rows))
            bench.ingest(args, tasks)
            args.action = "replay"
            bench.replay(args, tasks)
            with patch.object(report, "frozen", return_value=tasks):
                _, _, _, offline = report.bundle(args.folder)
                self.assertEqual(offline["optimization"], live["optimization"])
                path = args.folder / (rows[0]["slug"] + ".json")
                item = report.read(path)
                path.write_text(json.dumps({**item, "answer": ""}))
                with self.assertRaises(ValueError):
                    report.bundle(args.folder)
            args.file.write_text(json.dumps(rows[0]))
            with self.assertRaises(ValueError):
                bench.ingest(args, tasks)
