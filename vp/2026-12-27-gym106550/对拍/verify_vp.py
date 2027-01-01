"""复测 B 和 L：比复现被拒提交.py 多比 B.in 里的一万组数和两份没交的草稿。

用法：CXX=g++-16 python3 verify_vp.py <这一场的文件夹>
这个文件夹从 Drive 下载到仓库外面，里面要有 B.in、b.cpp、dabiaoL.cpp 和 提交记录/。
"""
from functools import lru_cache
from itertools import combinations_with_replacement
from math import isqrt
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

ROOT = Path(sys.argv[1] if len(sys.argv) > 1 else ".").resolve()
CXX = os.getenv("CXX") or next((p for p in ("g++-16","g++-15","g++-14","g++") if shutil.which(p)), "g++")


@lru_cache(None)
def win(a):
    for i, x in enumerate(a):
        b = [min(y, x) for j, y in enumerate(a) if j != i]
        if x > 1:
            b.append(x - 1)
        if not win(tuple(sorted(b))):
            return True
    return False


def compare(work, name, path, tests, expected, label):
    binary = work / name
    if not binary.exists():
        subprocess.run([CXX, "-std=c++23", "-O2", "-Wall", "-Wextra", str(path), "-o", str(binary)], check=True, cwd=work)
    data = str(len(tests)) + "\n" + "\n".join(tests) + "\n"
    got = subprocess.run([str(binary)], input=data, text=True, stdout=subprocess.PIPE,
                         check=True, cwd=work, timeout=20).stdout.split()
    if len(got) != len(expected):
        raise RuntimeError(f"{name} 只有 {len(got)} 项输出，预期 {len(expected)}")
    failures = [(i, t, g, e) for i, (t, g, e) in enumerate(zip(tests, got, expected), 1) if g != e]
    print(f"{name:8} {label:8} 错 {len(failures):4}/{len(tests)}", end="")
    if failures:
        i, t, g, e = failures[0]
        print(f"  首错第 {i} 组，输入 {t.splitlines()[-1]}，得到 {g}，应为 {e}", end="")
    print()
    return got


def submission(n):
    path, = (ROOT / "提交记录").glob(f"{n:02d}_*.cpp")
    return path


def check_l(work):
    positions = [a for n in range(1, 7) for a in combinations_with_replacement(range(1, 7), n)]
    tests = [f"{len(a)}\n" + " ".join(map(str, a)) for a in positions]
    expected = ["Insight" if win(a) else "Maya" for a in positions]
    for name, path in (("L09", submission(9)), ("L16", submission(16)), ("L-dfs", ROOT / "dabiaoL.cpp")):
        got = compare(work, name, path, tests, expected, "枚举")
        if name == "L09":
            for winner in ("Insight", "Maya"):
                bad = [a for a, e, g in zip(positions, expected, got) if g != e == winner]
                print(f"  应为 {winner} 却误判的有 {len(bad)} 组，首例 {bad[:1]}")


def check_b(work):
    count, *saved = (ROOT / "B.in").read_text().split()
    if int(count) != len(saved) or list(map(int, saved)) != list(range(10000, 20000)):
        raise ValueError("B.in 内容已变，请先确认是否选对比赛")
    brute = work / "bf"
    subprocess.run([CXX, "-std=c++17", "-O2", "-Wall", "-Wextra",
                    str(Path(__file__).resolve().with_name("B_brute.cpp")), "-o", str(brute)], check=True, cwd=work)
    for label, tests in (("小数据", list(map(str, range(3001)))), ("B.in", saved)):
        data = str(len(tests)) + "\n" + "\n".join(tests) + "\n"
        expected = subprocess.run([str(brute)], input=data, text=True, stdout=subprocess.PIPE,
                                  check=True, cwd=work, timeout=20).stdout.split()
        if len(expected) != len(tests):
            raise RuntimeError("暴力输出组数不符")
        outputs = [compare(work, f"B{n}", submission(n), tests, expected, label) for n in range(11, 16)]
        draft = compare(work, "B-draft", ROOT / "b.cpp", tests, expected, label)
        common = [i for i, e in enumerate(expected) if all(a[i] != e for a in [*outputs[:3], draft])]
        print("  三份 WA 与草稿同时出错", len(common), "组，首例", tests[common[0]] if common else "无")
        probe = "95" if label == "小数据" else "10350"
        i = tests.index(probe)
        print(f"  x={probe}，前 3 发、草稿、暴力", *(a[i] for a in [*outputs[:3], draft, expected]))
    x = 10**9
    for start in (1, round(x**0.25)):
        print(f"  x={x}，从 {start} 开始，内循环次数", sum(x//i-i+1 for i in range(start, isqrt(x)+1)))


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as folder:
        check_l(Path(folder))
        check_b(Path(folder))
