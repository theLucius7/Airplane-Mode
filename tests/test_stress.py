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

    def test_cpp_candidate_compiles_and_matches_oracle(self):
        self.file(
            "sum.cpp",
            "#include <bits/stdc++.h>\n"
            "#define int long long\n"
            "signed main() {\n"
            "    std::ios::sync_with_stdio(false);\n"
            "    std::cin.tie(nullptr);\n"
            "    int n, sum = 0;\n"
            "    if (!(std::cin >> n)) return 1;\n"
            "    for (int i = 0; i < n; i++) {\n"
            "        int x;\n"
            "        if (!(std::cin >> x)) return 1;\n"
            "        sum += x;\n"
            "    }\n"
            "    std::cout << sum << \"\\n\";\n"
            "    return 0;\n"
            "}\n",
        )
        self.file(
            "sum_oracle.py",
            "import sys\n"
            "n, *values = map(int, sys.stdin.buffer.read().split())\n"
            "if len(values) != n: raise ValueError('bad input')\n"
            "print(sum(values))\n",
        )
        self.file(
            "sum_gen.py",
            "import random, sys\n"
            "rng = random.Random(int(sys.argv[1]))\n"
            "n = rng.randint(1, 30)\n"
            "print(n)\n"
            "print(*(rng.randint(-10**9, 10**9) for _ in range(n)))\n",
        )
        self.file("sample.in", "5\n1000000000 1000000000 1000000000 -1 1\n")

        single = subprocess.run(
            [sys.executable, "-B", str(CLI), "sum.cpp", "sum_oracle.py", "-i", "sample.in"],
            cwd=self.work, text=True, capture_output=True, timeout=60,
        )
        self.assertEqual(single.returncode, 0, single.stderr)
        self.assertIn("通过 1 组", single.stdout)
        self.assertIn("编译器", single.stderr)

        batch = subprocess.run(
            [sys.executable, "-B", str(CLI), "sum.cpp", "sum_oracle.py",
             "-g", "sum_gen.py", "-n", "20", "--seed", "1", "--timeout", "2"],
            cwd=self.work, text=True, capture_output=True, timeout=60,
        )
        self.assertEqual(batch.returncode, 0, batch.stderr)
        self.assertIn("通过 20 组", batch.stdout)


if __name__ == "__main__":
    unittest.main()
