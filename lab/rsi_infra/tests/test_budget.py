"""Check that a virtual short budget drops only submissions beyond the cap."""
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from lab.rsi_infra import budget


class BudgetTests(unittest.TestCase):
    def test_effective_cap(self):
        with TemporaryDirectory() as d:
            root = Path(d)
            self.assertEqual(budget.effective_limit(root, 65536), 65536)
            (root / "serving.json").write_text('{"server_max_tokens": 32768}')
            self.assertEqual(budget.effective_limit(root, 65536), 32768)
            self.assertEqual(budget.effective_limit(root, 16384), 16384)
            (root / "serving.json").write_text('{"server_max_tokens": -1}')
            with self.assertRaises(ValueError):
                budget.effective_limit(root, 16384)

    def test_boundary(self):
        solved = dict(status="pass", correct=8, total=8)
        self.assertEqual(budget.impose_cap(solved, 16384, 16384), solved)
        clipped = budget.impose_cap(solved, 16385, 16384)
        self.assertEqual(clipped, dict(status="finish=length", correct=0, total=8))
        self.assertEqual(solved["correct"], 8)

    def test_clipped_plan_has_no_credit(self):
        scored = dict(status="scored", correct=15, total=16, optimal=2, quality=0.7)
        clipped = budget.impose_cap(scored, 19000, 16384)
        self.assertEqual((clipped["correct"], clipped["optimal"], clipped["quality"]), (0, 0, 0.0))

    def test_mismatched_settings(self):
        with patch.object(budget, "load_run", side_effect=[
                ({"seed": 1}, 16384, {}, {}, {}), ({"seed": 2}, 65536, {}, {}, {})]):
            with self.assertRaises(ValueError):
                budget.compare_budgets(Path("short"), Path("long"))
