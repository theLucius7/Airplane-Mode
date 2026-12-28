"""仅用合成数据。屏蔽网络和真实环境变量。"""

import base64
import csv
import io
import os
from pathlib import Path
import sys
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import cf_pull as cf


def entry(sid, kind="VIRTUAL", verdict="OK", index="A"):
    return {"contestId": 123456, "id": sid, "author": {"participantType": kind},
            "problem": {"index": index}, "relativeTimeSeconds": sid * 60,
            "creationTimeSeconds": 1600000000, "programmingLanguage": "PyPy 3",
            "verdict": verdict, "passedTestCount": 1}


class PullTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.addCleanup(os.chdir, os.getcwd())
        os.chdir(tmp.name)
        self.dest = Path("123456/提交记录")
        self.argv = ["123456", "owner", "mate"]
        env = patch.dict(os.environ, {"CF_API_KEY": "dummy-key", "CF_API_SECRET": "dummy-secret"},
                         clear=True)
        env.start()
        self.addCleanup(env.stop)
        net = patch.object(cf.urllib.request, "build_opener", side_effect=AssertionError("联网"))
        net.start()
        self.addCleanup(net.stop)

    def invoke(self, rows, *options):
        log = io.StringIO()
        with patch.object(cf, "api", side_effect=rows) as api, redirect_stdout(log), redirect_stderr(log):
            try:
                status = cf.main(self.argv + list(options))
            except SystemExit as err:
                status = err.code
        self.assertNotIn("dummy-", log.getvalue())
        return status, log.getvalue(), api

    def data(self):
        with (self.dest / "提交记录.csv").open(encoding="utf-8-sig", newline="") as f:
            return list(csv.reader(f))[1:]

    def test_virtual_only_and_no_auth_by_default(self):
        vp = [entry(1, verdict="COMPILATION_ERROR"), entry(2, verdict="WRONG_ANSWER"),
              entry(5), entry(7, verdict="WRONG_ANSWER"), entry(8, "PRACTICE", index="B"),
              entry(9, "CONTESTANT", index="C"), entry(10, "OUT_OF_COMPETITION", index="D")]
        status, log, api = self.invoke([vp[::-1], [entry(11, "PRACTICE", index="E"), entry(12)]])
        self.assertEqual(status, 0)
        self.assertIn("估算罚时 25 分钟", log)
        self.assertIn("owner：B 已过", log)
        self.assertIn("mate：E 已过", log)
        self.assertEqual([r[6] for r in self.data()], ["1", "2", "5", "7"])
        self.assertEqual([r[1] for r in self.data()], ["0:01:00", "0:02:00", "0:05:00", "0:07:00"])
        with (self.dest / "赛后练习.csv").open(encoding="utf-8-sig", newline="") as f:
            self.assertEqual(list(csv.reader(f))[1:], [["owner", "B", "已过", "2020-09-13", "0"],
                                                       ["mate", "E", "已过", "2020-09-13", "0"]])
        self.assertTrue(all(not r[-1] for r in self.data()))
        self.assertEqual(api.call_count, 2)
        self.assertTrue(all("credentials" not in c.kwargs for c in api.call_args_list))

    def test_only_owner_vp_sources(self):
        page = [{"id": i, "sourceBase64": base64.b64encode(b"print(1)")} for i in [8, 5]]
        status, _, api = self.invoke([[entry(5), entry(8, "PRACTICE")], [], page], "--sources")
        self.assertEqual(status, 0)
        self.assertEqual(api.call_args.kwargs["handle"], "owner")
        self.assertEqual((self.dest / self.data()[0][-1]).read_bytes(), b"print(1)")
        self.assertEqual(sorted(f.name for f in self.dest.iterdir()),
                         ["01_A_AC_00-05.py", "提交记录.csv", "赛后练习.csv"])

    def test_missing_credentials_or_source_failure(self):
        with patch.dict(os.environ, {}, clear=True):
            status, _, api = self.invoke([], "--sources")
            self.assertEqual(status, 2)
            api.assert_not_called()
        status, _, _ = self.invoke([[entry(5)], [], RuntimeError("dummy-secret")], "--sources")
        self.assertEqual(status, 3)
        self.assertEqual(self.data()[0][-1], "")

    def test_no_virtual_or_bad_path(self):
        self.assertEqual(self.invoke([[entry(1, "PRACTICE")], []])[0], 1)
        self.assertEqual(self.invoke([[entry(2, index="../../bad")], []])[0], 2)
        self.assertFalse(self.dest.exists())

    def test_no_overwrite_or_symlink(self):
        other = Path("other")
        other.mkdir()
        self.dest.parent.symlink_to(other, target_is_directory=True)
        self.assertEqual(self.invoke([])[0], 2)
        self.dest.parent.unlink()
        self.dest.mkdir(parents=True)
        original = self.dest / "提交记录.csv"
        original.write_bytes(b"original")
        self.assertEqual(self.invoke([])[0], 2)
        self.assertEqual(original.read_bytes(), b"original")


if __name__ == "__main__":
    unittest.main()
