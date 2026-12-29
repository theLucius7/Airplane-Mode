"""用极小榜单验证 srk_rank.py 的输出，不连接比赛平台。"""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

TOOLS = Path(__file__).resolve().parents[1] / "tools"


class Rank(unittest.TestCase):
    def test_ties_units_unofficial_and_missing_medals(self):
        rows = []
        for t, official in [(59, True), (60, True), (30, False)]:
            rows.append({"user": {"official": official}, "statuses": [
                {"result": "FB", "time": [t, "s"], "tries": 2}, {"result": "WA"}]})
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / "rank"
            for penalty in [[20, "min"], [1200, "s"]]:
                path.write_text(json.dumps({"rows": rows, "sorter": {"config": {"penalty": penalty}}}))
                output = subprocess.check_output(
                    [sys.executable, str(TOOLS/"srk_rank.py"), str(path), "1", "21"], text=True)
                self.assertIn("正式队 2 支", output)
                self.assertIn("第 2 名", output)
                self.assertIn("估算", output)

    def test_problem_counts_and_next_problem(self):
        def row(official, *results):
            return {"user": {"official": official}, "statuses": [
                {"result": r, "time": [10, "min"], "tries": 1} if r else {"result": None} for r in results]}
        board = {"problems": [{"alias": "A"}, {"alias": "B"}, {}], "sorter": {},
                 "rows": [row(True, "AC", "FB", None), row(True, "AC", "RJ", "AC"), row(True, "AC", "AC", None),
                          row(False, "AC", "AC", "AC")]}
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / "rank"
            path.write_text(json.dumps(board))
            run = lambda *args: subprocess.run([sys.executable, str(TOOLS/"srk_rank.py"), str(path), *args],
                                               text=True, capture_output=True)
            only = run("--problems")
            self.assertEqual(only.returncode, 0, only.stderr)
            self.assertNotIn("名", only.stdout)
            self.assertIn("各题通过的正式队数（共 3 支）：A 3（100%），B 2（67%），C 1（33%）", only.stdout)
            both = run("1", "30", "--solved", "C")
            self.assertIn("1 题 / 30 → 第 4 名", both.stdout)
            self.assertIn("C 1（33%）✓", both.stdout)
            self.assertIn("榜上的下一题：A（3 队）、B（2 队）", both.stdout)
            self.assertIn("却没过的：A（3 队）、B（2 队）", both.stdout)
            self.assertNotIn("却没过的", run("2", "30", "--solved", "A B").stdout)
            self.assertNotEqual(run("1", "30", "--solved", "Z").returncode, 0)
            self.assertNotEqual(run("1").returncode, 0)
            self.assertNotEqual(run().returncode, 0)
