import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

CLI = Path(__file__).resolve().parents[1] / "tools" / "stress.py"


class StressTests(unittest.TestCase):
    def setUp(self):
        work = tempfile.TemporaryDirectory()
        self.addCleanup(work.cleanup)
        self.work = Path(work.name)
        self.file("case.in", "42\n")
        self.file("oracle.py", "print(input())\n")

    def file(self, name, content):
        (self.work / name).write_text(content, encoding="utf-8")

    def invoke(self, code, *args, oracle="oracle.py"):
        self.file("candidate.py", code)
        result = subprocess.run(
            [sys.executable, str(CLI), "candidate.py", oracle, *(args or ("-i", "case.in"))],
            cwd=self.work, text=True, capture_output=True, timeout=20,
        )
        self.assertEqual((self.work / "case.in").read_text(), "42\n")
        if result.returncode != 0:
            self.assertNotIn("通过", result.stdout)
        return result

    def capture_failure(self, result):
        self.assertEqual(result.returncode, 1, result.stderr)
        folder = Path(result.stderr.split("反例保存在 ")[-1].strip())
        self.assertEqual(folder.parent, Path("/tmp"))
        self.assertTrue(folder.name.startswith("cp-failure-"))
        self.addCleanup(shutil.rmtree, folder)
        return folder

    def test_tokens_and_private_workdir(self):
        self.file("out", "original")
        result = self.invoke("open('out', 'w').close()\nprint('   ', input(), '\\t')")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual((self.work / "out").read_text(), "original")

    def test_seed_and_first_difference(self):
        self.file("gen.py", "import sys\nprint(sys.argv[1])")
        result = self.invoke("x = int(input())\nprint(x, 'extra' if x == 12 else '')",
                             "-g", "gen.py", "-n", "5", "--seed", "10")
        folder = self.capture_failure(result)
        self.assertIn("seed=12", result.stderr)
        self.assertIn("第 2 个", result.stderr)
        self.assertEqual((folder / "input.txt").read_text(), "12\n")
        self.assertEqual((folder / "candidate.out").read_text(), "12 extra\n")
        self.assertEqual((folder / "oracle.out").read_text(), "12\n")

    def test_runtime_errors_even_with_equal_stdout(self):
        bad = "print(input())\nraise SystemExit(3)"
        self.capture_failure(self.invoke(bad))
        self.file("bad.py", bad)
        self.capture_failure(self.invoke("print(input())", oracle="bad.py"))

    def test_generator_failure(self):
        self.file("gen.py", "raise ValueError('bad generator')")
        folder = self.capture_failure(self.invoke("print(input())", "-g", "gen.py"))
        self.assertIn("bad generator", (folder / "gen.err").read_text())

    def test_timeout(self):
        result = self.invoke("import time\ntime.sleep(10)", "-i", "case.in", "--timeout", "0.3")
        self.capture_failure(result)
        self.assertIn("超时", result.stderr)

    def test_invalid_inputs(self):
        for args in [("-g", "gen.py", "-n", "0"), ("-i", "missing.in"),
                     ("-i", "case.in", "--timeout", "nan")]:
            self.assertEqual(self.invoke("print(input())", *args).returncode, 2)


if __name__ == "__main__":
    unittest.main()
