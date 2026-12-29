"""仅用合成数据，在临时目录里搭一份小台账。"""

import contextlib
import csv
import io
import json
from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import ledger

CONTESTS = {
    "team": {"name": "示例队", "name_en": "Sample", "members": ["ann", "bob"], "vp_account": "ann"},
    "targets": {"first_try": "六成以上", "rejected": "3 以内", "longest_gap": "60 以内",
                "occupancy": "连续 30 以内", "first_board_look": "0:30 以内"},
    "upsolves_as_of": "2000-01-03",
    "contests": [
        {"id": "2000-01-02-b", "date": "2000-01-02", "name": "乙场", "code": "Gym 2", "problems": 5,
         "minutes": 300, "source": "submissions",
         "recorded": {"solved": "A B", "penalty": 90, "rejected": 4, "first_try": 0, "longest_gap": 60},
         "boards": [{"name": "甲榜", "rank": 3, "teams": 8, "zone": "银牌区", "note": ""},
                    {"name": "乙榜", "rank": 1, "teams": 3, "zone": "", "note": ""}],
         "screen": {"occupancy": {"minutes": 40, "kind": "累计", "problem": "C"}, "first_board_look": "0:50"}},
        {"id": "2000-01-01-a", "date": "2000-01-01", "name": "甲场", "code": "", "problems": 4,
         "minutes": 300, "source": "manual",
         "recorded": {"solved": "X Y", "penalty": 100, "rejected": 3, "first_try": 1, "longest_gap": 70},
         "manual": {"basis": "手填的。", "team_only_rejected": 1,
                    "members": {"ann": {"solved": ["X"], "rejected": 2}, "bob": {"solved": ["Y"], "rejected": 0}}},
         "boards": [], "screen": {}},
    ],
}
SUBS = [  # 序号, 赛时, 题号, 结果, 测试点, 编号, 作者, 依据
    ("1", "0:05:10", "A", "CE", "", "11", "ann", "确认"),
    ("2", "0:10:59", "A", "AC", "", "12", "ann", "确认"),      # 先 CE 再过，不算首交通过，也不计罚
    ("3", "0:20:00", "B", "WA", "2", "13", "bob", "推断"),
    ("4", "0:30:00", "B", "TLE", "3", "14", "团队", "确认"),    # 只计入团队
    ("5", "0:40:00", "C", "WA", "1", "15", "", "待确认"),       # 没过的题也算被拒
    ("6", "0:50:00", "C", "RE", "1", "16", "bob", "推断"),
    ("7", "1:10:30", "B", "AC", "", "17", "bob", "推断"),
    ("8", "1:20:00", "B", "WA", "1", "18", "bob", "推断"),      # 过题后再交
    ("9", "1:30:00", "D", "TESTING", "", "19", "ann", "确认"),
]
UPS = [("2000-01-02-b", "ann", "C", "已过", "2000-01-03", "1", "否", "队友的代码"),
       ("2000-01-02-b", "bob", "C", "已过", "2000-01-03", "0", "是", ""),
       ("2000-01-02-b", "bob", "D", "未过", "", "2", "是", "")]
README = "开头\n<!-- ledger:begin results -->\n旧表\n<!-- ledger:end results -->\n结尾\n"


class LedgerTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        (self.root / "data").mkdir()
        self.save(CONTESTS)
        self.table("submissions.csv", ledger.SUBS, [("2000-01-02-b", *r, "") for r in SUBS])
        self.table("upsolves.csv", ledger.UPS, UPS)
        (self.root / "README.md").write_text(README, encoding="utf-8")

    def save(self, meta):
        (self.root / "data/contests.json").write_text(json.dumps(meta, ensure_ascii=False), encoding="utf-8")

    def table(self, name, header, rows):
        with (self.root / "data" / name).open("w", encoding="utf-8", newline="") as f:
            csv.writer(f).writerows([header, *rows])

    def run_tool(self, *argv):
        log = io.StringIO()
        with contextlib.redirect_stdout(log), contextlib.redirect_stderr(log):
            status = ledger.main(["--root", str(self.root), *argv])
        return status, log.getvalue()

    def test_report_head_line(self):
        self.good()
        self.assertEqual(
            self.run_tool("show", "2000-01-02-b", "--head"),
            (0, "2/5 · 罚时 120 · 首交通过 0/2 · 最长无通过 60 分钟\n"),
        )
        self.assertEqual(
            self.run_tool("show", "2000-01-01-a", "--head"),
            (0, "2/4 · 罚时 100 · 首交通过 1/2 · 最长无通过 70 分钟\n"),
        )
        self.assertIn("逐条提交", self.run_tool("show")[1])
        self.assertNotIn("最长无通过 60 分钟", self.run_tool("show", "2000-01-02-b")[1])
        self.assertNotEqual(self.run_tool("show", "--head")[0], 0)
        self.assertNotEqual(self.run_tool("show", "unknown", "--head")[0], 0)

    def test_report_unknown_and_no_ac(self):
        book = ledger.Ledger(self.root)
        c = book.contests[0]
        c["recorded"].update(first_try=None, longest_gap=None)
        self.assertEqual(book.score_head(c), "2/4 · 罚时 100 · 首交通过 — · 最长无通过 —")
        book.subs = [r for r in book.subs if r["结果"] != "AC"]
        self.assertEqual(
            book.score_head(book.contests[1]), "0/5 · 罚时 0 · 首交通过 — · 最长无通过 全场未过"
        )
        c["problems"] = "数字以外的内容"
        with self.assertRaises(ValueError):
            book.score_head(c)

    def test_report_rejects_inconsistent_records(self):
        status, out = self.run_tool("show", "2000-01-02-b", "--head")
        self.assertNotEqual(status, 0)
        self.assertNotIn("罚时 90", out)

    def test_pages_link_the_reports_in_each_folder(self):
        self.good()
        folder = self.root / "vp/2000-01-02-b"
        folder.mkdir(parents=True)
        (folder / "solutions.md").write_text("# 01-02 · 乙场 · 题解\n", encoding="utf-8")
        (folder / "review.md").write_text("# 01-02 · 乙场 · VP 复盘\n", encoding="utf-8")
        index = "<!-- ledger:begin results -->\n<!-- ledger:end results -->\n"
        (self.root / "vp/README.md").write_text(index, encoding="utf-8")
        self.assertEqual(self.run_tool("render")[0], 0)
        page = (folder / "README.md").read_text(encoding="utf-8")
        self.assertIn("这一场的复盘：[VP 复盘](review.md)、[题解](solutions.md)。", page)
        self.assertIn("<!-- web:timeline -->", page)
        other = (self.root / "vp/2000-01-01-a/README.md").read_text(encoding="utf-8")
        self.assertIn("这一场还没有复盘。", other)
        self.assertNotIn("web:timeline", other)  # 手填的场没有逐条提交，画不出时间线
        links = "[事实页](vp/2000-01-02-b/README.md)、[VP 复盘](vp/2000-01-02-b/review.md)、[题解]"
        self.assertIn(links, (self.root / "README.md").read_text(encoding="utf-8"))
        index = (self.root / "vp/README.md").read_text(encoding="utf-8")
        self.assertIn("[事实页](2000-01-02-b/README.md)、[VP 复盘](2000-01-02-b/review.md)", index)
        self.assertIn("[事实页](2000-01-01-a/README.md) |", index)
        self.assertEqual(self.run_tool("check")[0], 0)
        (folder / "review.md").unlink()
        self.assertIn("vp/README.md 不是最新的", self.run_tool("check")[1])

    def test_icpc_rules_and_groups(self):
        book = ledger.Ledger(self.root)
        t = book.result(book.contests[1])
        self.assertEqual((t["solved"], t["penalty"], t["rejected"], t["first_try"], t["gap"]),
                         (["A", "B"], 10 + 70 + 40, 4, 0, 60))
        self.assertEqual(t["groups"], {"首次通过": 2, "被拒": 4, "编译错误": 1, "过题后再交": 1, "其他": 1})
        self.assertEqual(book.totals("bob"), (2, 2, 0, 1, 1))
        self.assertEqual(book.totals("ann"), (2, 2, 0, 1, 0))
        self.assertEqual((book.confirmed("ann"), book.confirmed("bob")), ((2, 2), (1, 0)))   # bob 的逐条提交全是推断
        self.assertEqual(book.team_only(), {"团队": [1, ["01-02 的 B"]], "": [1, ["01-02 的 C"]]})
        self.assertEqual(ledger.percent(168, 386), 44)
        self.assertEqual(ledger.percent(1, 8), 13)

    def test_recorded_numbers_must_match(self):
        status, log = self.run_tool("check")
        self.assertEqual(status, 1)
        self.assertIn("penalty 登记的是 90，按提交算出来是 120", log)
        self.assertEqual(self.run_tool("render")[0], 1)
        self.assertFalse((self.root / "data/summary.md").exists())

    def good(self):
        meta = json.loads(json.dumps(CONTESTS))
        meta["contests"][0]["recorded"]["penalty"] = 120
        self.save(meta)
        return meta

    def test_render_then_check_and_stale_pages(self):
        self.good()
        self.assertEqual(self.run_tool("check")[0], 1)          # 还没生成
        status, log = self.run_tool("render")
        self.assertEqual(status, 0, log)
        status, log = self.run_tool("check")
        self.assertEqual(status, 0, log)
        self.assertIn("提示：2000-01-02-b：还有 1 发没认出作者", log)
        readme = (self.root / "README.md").read_text(encoding="utf-8")
        self.assertTrue(readme.startswith("开头\n") and readme.endswith("结尾\n"))
        self.assertNotIn("旧表", readme)
        self.assertIn("| 01-02 | 乙场（Gym 2） | 2/5：A B | 120 | 甲榜 3/8，前 38%，银牌区 |", readme)
        self.assertIn("01-02 同一套题还有乙榜 1/3，前 33%。", readme)
        page = (self.root / "vp/2000-01-02-b/README.md").read_text(encoding="utf-8")
        self.assertIn("9 发 = 首次通过 2 + 被拒 4 + 编译错误 1 + 过题后再交 1 + 其他 1", page)
        self.assertIn("| bob | B 1:10 | 2：B 1、C 1 | C；D 交了 2 发没过 |", page)
        self.assertIn("| ann | A 0:10 | 0 | C（不计） |", page)
        self.assertIn("手填的。", (self.root / "vp/2000-01-01-a/README.md").read_text(encoding="utf-8"))
        summary = (self.root / "data/summary.md").read_text(encoding="utf-8")
        self.assertIn("| ann | 2（2） | 2（2） | 0/1 | 0 |", summary)
        self.assertIn("| bob | 2（1） | 2（0） | 0/1 | 1 |", summary)
        self.assertIn("另有 1 发被拒只计入团队（01-02 的 B）。还有 1 发被拒没认出是谁写的（01-02 的 C）。", summary)
        (self.root / "data/summary.md").write_text("手改过", encoding="utf-8")
        status, log = self.run_tool("check")
        self.assertEqual(status, 1)
        self.assertIn("data/summary.md 不是最新的", log)

    def test_bad_rows_are_reported(self):
        self.good()
        rows = [("2000-01-02-b", *r, "") for r in SUBS]
        rows[2] = ("2000-01-02-b", "3", "0:20", "B", "WA", "2", "13", "carol", "猜的", "")
        rows[4] = ("2000-01-02-b", "5", "40 分", "C", "WA", "1", "13", "", "确认", "")
        self.table("submissions.csv", ledger.SUBS, rows)
        status, log = self.run_tool("check")
        self.assertEqual(status, 1)
        for text in ("重复的提交编号", "作者 carol 不是队里的账号", "依据只能是", "赛时写成 h:mm:ss", "作者留空时"):
            self.assertIn(text, log)
        meta = self.good()
        meta["contests"][1]["manual"]["members"]["ann"]["rejected"] = 5
        self.save(meta)
        self.table("submissions.csv", ledger.SUBS, [("2000-01-02-b", *r, "") for r in SUBS])
        self.assertIn("三个人的被拒加起来和登记的被拒对不上", self.run_tool("check")[1])

    def test_add_and_refresh_upsolves(self):
        meta = self.good()
        meta["contests"].append({"id": "2000-01-05-c", "date": "2000-01-05", "name": "丙场", "code": "", "problems": 3,
                                 "minutes": 300, "source": "submissions", "recorded": {}, "boards": [], "screen": {}})
        self.save(meta)
        pulled = self.root / "提交记录.csv"
        with pulled.open("w", encoding="utf-8-sig", newline="") as f:
            csv.writer(f).writerows([["序号", "赛时", "题号", "结果", "失败测试点", "作者", "提交编号", "用时 ms"],
                                     ["1", "0:03:20", "A", "WA", "1", "", "31", "15"],
                                     ["2", "0:09:59", "A", "AC", "", "bob", "32", "15"]])
        status, log = self.run_tool("add", "2000-01-05-c", str(pulled))
        self.assertEqual(status, 0, log)
        self.assertIn("过题 A，罚时 29，被拒 1，首交通过 0/1", log)
        book = ledger.Ledger(self.root)
        self.assertEqual([(r["作者"], r["依据"]) for r in book.rows("2000-01-05-c")], [("", "待确认"), ("bob", "待确认")])
        self.assertEqual(self.run_tool("add", "2000-01-05-c", str(pulled))[0], 1)
        self.assertEqual(self.run_tool("add", "2000-01-01-a", str(pulled))[0], 1)
        self.assertIn("作者留空时", self.run_tool("check")[1])    # 填了作者就要定依据
        rows = [[r[k] for k in ledger.SUBS] for r in book.subs]
        rows[-1][ledger.SUBS.index("依据")] = "推断"
        rows.append(["2000-01-05-c", "3", "0:30:00", "B", "WA", "1", "33", "", "待确认", ""])
        rows.append(["2000-01-05-c", "4", "0:31:00", "B", "WA", "1", "34", "", "待确认", ""])
        self.table("submissions.csv", ledger.SUBS, rows)
        self.assertEqual(self.run_tool("render")[0], 0)
        status, log = self.run_tool("check")
        self.assertEqual(status, 0, log)
        for text in ("2000-01-05-c：recorded 还缺 solved、penalty、rejected、first_try、longest_gap",
                     "2000-01-05-c：还有 3 发没认出作者", "2000-01-05-c：还没有折合名次"):
            self.assertIn(text, log)
        self.assertIn("还有 4 发被拒没认出是谁写的（01-02 的 C、01-05 的 A、01-05 的 B 2 发）。",
                      (self.root / "README.md").read_text(encoding="utf-8") + (self.root / "data/summary.md").read_text(encoding="utf-8"))
        fresh = self.root / "赛后练习.csv"
        with fresh.open("w", encoding="utf-8-sig", newline="") as f:
            csv.writer(f).writerows([ledger.PULLED, ["ann", "C", "已过", "2000-01-03", "1"],
                                     ["bob", "D", "已过", "2000-01-06", "2"], ["stranger", "A", "已过", "2000-01-06", "0"]])
        self.assertEqual(self.run_tool("upsolves", "2000-01-02-b", str(fresh))[0], 0)
        book = ledger.Ledger(self.root)
        self.assertEqual([(u["账号"], u["题号"], u["状态"], u["计入个人"], u["备注"]) for u in book.ups],
                         [("ann", "C", "已过", "否", "队友的代码"), ("bob", "D", "已过", "是", "")])


if __name__ == "__main__":
    unittest.main()
