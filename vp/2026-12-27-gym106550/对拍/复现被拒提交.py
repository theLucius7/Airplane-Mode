#!/usr/bin/env python3
# 复现 12-27（Gym 106550）被拒的 11 发：重新编译每一发，和下面的暴力比小数据，打印最小反例。
# 用法：python3 复现被拒提交.py <提交记录文件夹>      提交源码不在仓库里，先把 Drive 上这一场的 提交记录/ 下载到仓库外面
# 需要 g++。全部跑完大约两三分钟。A 的两发（#5、#8）小数据全对，要用最大数据才出错，单独列在后面。
import itertools, os, subprocess, sys, tempfile
from functools import lru_cache

if len(sys.argv) < 2:
    sys.exit("用法：python3 复现被拒提交.py <提交记录文件夹>")
SRC = sys.argv[1]
TMP = tempfile.mkdtemp(prefix="vp106550_")


def build(name):
    exe = os.path.join(TMP, name)
    if not os.path.exists(exe):
        subprocess.run(["g++", "-std=gnu++20", "-O2", "-o", exe, os.path.join(SRC, name + ".cpp")], check=True)
    return exe


def run(name, inp, timeout=10):
    try:
        return subprocess.run([build(name)], input=inp, capture_output=True, text=True, timeout=timeout).stdout.split()
    except subprocess.TimeoutExpired:
        return ["超时"]


# ---------- 暴力 ----------
def brute_I(s, t):
    """两个串的长度为 2 的公共子序列里字典序最小的。"""
    best = None
    for i in range(len(s)):
        for j in range(i + 1, len(s)):
            p = s[i] + s[j]
            k = t.find(p[0])
            if k >= 0 and t.find(p[1], k + 1) >= 0 and (best is None or p < best):
                best = p
    return best or "HENG!"


def brute_A(k, zombies):
    """一秒一秒地模拟，直到 [0, k] 全被盖住。zombies 是 (出现时刻, 位置)。"""
    t = 0
    while True:
        cov = [False] * (k + 1)
        for a, b in zombies:
            if a <= t:
                for x in range(max(0, b - (t - a)), min(k, b + (t - a)) + 1):
                    cov[x] = True
        if all(cov):
            return t
        t += 1


def brute_F(b):
    """枚举模数 m 和 mex 的取值 t：0..t-1 每个数都要有一个 b 里的余数来当。"""
    n, top = len(b), max(b)
    cnt = {}
    for v in b:
        cnt[v] = cnt.get(v, 0) + 1
    ok = set()
    for m in range(top + 1, top + n + 3):
        for t in range(0, n + 1):
            need = {}
            for v in range(t):
                need[v % m] = need.get(v % m, 0) + 1
            if all(cnt.get(r, 0) >= c for r, c in need.items()):
                ok.add(t)
    return len(ok)


@lru_cache(maxsize=None)
def win_L(state):
    """state 是排好序的正整数元组。轮到的人能赢返回 True。"""
    if not state:
        return False
    for i, x in enumerate(state):
        if i and state[i - 1] == x:
            continue
        ns = [min(y, x) for j, y in enumerate(state) if j != i]
        if x > 1:
            ns.append(x - 1)
        if not win_L(tuple(sorted(ns))):
            return True
    return False


def brute_B(x):
    best, a = x, 0                      # a = b = 0，c = x
    while a * a <= x:
        b = a
        while a * b <= x:
            c = x - a * b
            best = min(best, max(a, b, c) - min(a, b, c))
            if a == 0:
                break
            b += 1
        a += 1
    return best


def report(name, total, bad):
    head = f"{name}：{total} 组里错 {len(bad)} 组"
    print(head + ("" if not bad else f"，最小的反例 {bad[0]}"))


# ---------- I：字母 a、b，长度不超过 3 的两个串 ----------
strs = ["".join(p) for n in range(1, 4) for p in itertools.product("ab", repeat=n)]
cases = sorted(((s, t) for s in strs for t in strs), key=lambda c: (len(c[0]) + len(c[1]), c))
inp = f"{len(cases)}\n" + "".join(f"{s}\n{t}\n" for s, t in cases)
for name in ["02_I_WA_test5_00-16", "03_I_AC_00-25"]:
    out = run(name, inp)
    bad = [f"s={s} t={t}，应为 {brute_I(s, t)}，输出 {o}" for (s, t), o in zip(cases, out) if o != brute_I(s, t)]
    report(name, len(cases), bad)

# ---------- A：k ≤ 3，一到两只僵尸 ----------
cases = []
for k in range(0, 4):
    pts = [(a, b) for a in range(k + 1) for b in range(k + 1)]
    for n in (1, 2):
        cases += [(k, z) for z in itertools.product(pts, repeat=n)]
big = [(10 ** 12, [(10 ** 12, 0)], 2 * 10 ** 12)]            # 小数据拦不住的那一类：答案超过二分上界
for name in ["04_A_WA_test4_00-51", "05_A_WA_test14_00-58", "08_A_WA_test14_01-17", "10_A_AC_01-24"]:
    bad = []
    for k, z in cases:
        o = run(name, f"{len(z)} {k}\n" + "".join(f"{a} {b}\n" for a, b in z))
        e = brute_A(k, z)
        if o != [str(e)]:
            bad.append(f"k={k} 僵尸(时刻,位置)={list(z)}，应为 {e}，输出 {' '.join(o)}")
    report(name, len(cases), bad)
    for k, z, e in big:
        o = run(name, f"{len(z)} {k}\n" + "".join(f"{a} {b}\n" for a, b in z))
        print(f"    最大数据 k={k} 僵尸={z}：应为 {e}，输出 {' '.join(o)}")

# ---------- F：n ≤ 5，b 的值在 0 到 4 ----------
cases = [b for n in range(1, 6) for b in itertools.product(range(5), repeat=n)]
for name in ["06_F_WA_test7_01-00", "07_F_AC_01-07"]:
    bad = []
    for b in cases:
        o = run(name, f"{len(b)}\n{' '.join(map(str, b))}\n")
        e = brute_F(b)
        if o != [str(e)]:
            bad.append(f"b={list(b)}，应为 {e}，输出 {' '.join(o)}")
    report(name, len(cases), bad)

# ---------- L：n ≤ 5，值在 1 到 7 ----------
cases = [a for n in range(1, 6) for a in itertools.combinations_with_replacement(range(1, 8), n)]
inp = f"{len(cases)}\n" + "".join(f"{len(a)}\n{' '.join(map(str, a))}\n" for a in cases)
for name in ["09_L_WA_test2_01-18", "16_L_AC_04-50"]:
    out = run(name, inp)
    exp = ["Insight" if win_L(a) else "Maya" for a in cases]
    bad = [f"a={list(a)}，应为 {e}，输出 {o}" for a, o, e in zip(cases, out, exp) if o != e]
    report(name, len(cases), bad)

# ---------- B：x 从 0 到 3000 ----------
xs = list(range(0, 3001))
exp = [brute_B(x) for x in xs]
for name in ["11_B_WA_test2_04-19", "12_B_WA_test2_04-24", "13_B_WA_test2_04-41", "14_B_TLE_test2_04-45", "15_B_TLE_test2_04-46"]:
    out = run(name, f"{len(xs)}\n" + "\n".join(map(str, xs)) + "\n", timeout=120)
    bad = [f"x={x}，应为 {e}，输出 {o}" for x, o, e in zip(xs, out, exp) if o != str(e)]
    report(name, len(xs), bad)
print("#14、#15 是正确的枚举，x 到 10⁹、T 到 10⁵ 时超时：", run("14_B_TLE_test2_04-45", "1\n1000000000\n", timeout=5))
