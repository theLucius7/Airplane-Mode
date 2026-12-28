"""用合成清单和极小榜单验证输出，不连接网盘或比赛平台。"""
from collections import defaultdict
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

TOOLS = Path(__file__).resolve().parents[1] / "tools"
sys.path.insert(0, str(TOOLS))
import drive_index as idx


def item(key="a", path="docs/text.md", size=12):
    return {"id": key, "path": path, "size": size}


def diff(local, cloud):
    issues = defaultdict(list)
    idx.compare(idx.index(local, "本机", issues), idx.index(cloud, "云端", issues), issues)
    return issues


class Files(unittest.TestCase):
    def test_finder_metadata_only_skips_local_regular_file(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            (root / ".DS_Store").touch()
            issues = defaultdict(list)
            with patch.object(idx, "drive_id", return_value=None):
                rows = idx.scan(root, issues)
            self.assertEqual(rows, [])
            self.assertFalse(issues)
            cloud = [item("synced", ".DS_Store", 0)]
            self.assertEqual(diff(rows, cloud)["仅云端有此 ID"], [".DS_Store"])
            with patch.object(idx, "drive_id", return_value="synced"):
                self.assertEqual(idx.scan(root, issues), cloud)

    def test_hidden_directories_and_missing_business_ids_are_retained(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            (root / ".vscode" / ".DS_Store").mkdir(parents=True)
            (root / ".vscode" / "tasks.json").touch()
            (root / "review.md").touch()
            with patch.object(idx, "drive_id", return_value=None):
                rows = idx.scan(root, defaultdict(list))
            self.assertEqual(diff(rows, [])["本机缺失或无效 ID"],
                             [".vscode", ".vscode/.DS_Store", ".vscode/tasks.json", "review.md"])

    def test_local_renamed(self):
        issues = diff([item(path="file (1).zip")], [item(path="file.zip")])
        self.assertEqual(list(issues.values()), [["file (1).zip → file.zip"]])

    def test_collision(self):
        issues = diff([item("b")], [item()])
        self.assertIn("同路径不同 ID", issues)
        self.assertIn("仅本机有此 ID", issues)
        self.assertIn("仅云端有此 ID", issues)
        issues = diff([item(), item("b")], [item()])
        self.assertIn("本机重复路径（NFC）", issues)

    def test_directories_and_files(self):
        self.assertFalse(diff([item(size=None)], [item(size=None)]))
        self.assertIn("同 ID 类型不同", diff([item(size=None)], [item(size=0)]))
        self.assertIn("同 ID 大小不同（本机 → 云端）", diff([item()], [item(size=0)]))

    def test_normalize_and_refuse_escape(self):
        with tempfile.TemporaryDirectory() as d:
            source = Path(d) / "input"
            for path in ("cafe\u0301", "../other", "/other"):
                source.write_text(json.dumps([item(path=path, size="12")]))
                if path.startswith("c"):
                    self.assertEqual(idx.read_cloud(source), [item(path="café")])
                else:
                    with self.assertRaises(ValueError):
                        idx.read_cloud(source)
            with self.assertRaises(ValueError):
                idx.save(Path(d) / "index", Path(d).resolve(), "test")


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
