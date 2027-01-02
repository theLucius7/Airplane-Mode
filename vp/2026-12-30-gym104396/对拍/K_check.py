# 12-30 K 的检查器：python3 K_check.py ./K [随机组数 = 200]
# 构造题没有标准答案，照题面一条一条查：该不该输出 No、行数、长度、两两不同、最大相似度恰好是 m。
# 先把小参数从小到大跑一遍，再跑随机的。有一条不满足就停下，打印输入和原因。
import random
import subprocess
import sys

exe = sys.argv[1]
times = int(sys.argv[2]) if len(sys.argv) > 2 else 200


def shared(s, size):
    """有没有两个串共用一段长为 size 的子串。"""
    owner = {}
    for i, a in enumerate(s):
        for p in range(len(a) - size + 1):
            if owner.setdefault(a[p : p + size], i) != i:
                return True
    return False


def problem(n, m, k, out):
    lines = out.split()
    none = n > 26 if m == 0 else m >= k
    if lines == ["No"]:
        return "" if none else "有解，却输出 No"
    if lines[:1] != ["Yes"]:
        return "第一行既不是 Yes 也不是 No"
    if none:
        return "无解，却输出 Yes"
    s = lines[1:]
    if len(s) != n:
        return f"应该有 {n} 行，输出了 {len(s)} 行"
    if any(len(a) != k or not a.isascii() or not a.islower() for a in s):
        return f"每行应该是 {k} 个小写字母"
    if len(set(s)) < n:
        return "有两行一样"
    if m and not shared(s, m):
        return f"最大相似度不到 {m}"
    if shared(s, m + 1):
        return f"最大相似度超过 {m}"
    return ""


def cases():
    for k in range(1, 6):
        for m in range(k + 2):
            for n in (2, 3, 4, 26, 27, 300):
                yield n, m, k
    rng = random.Random(1)
    for _ in range(times):
        yield rng.randint(2, 300), rng.randint(0, 50), rng.randint(1, 100)


count = 0
for n, m, k in cases():
    data = f"{n} {m} {k}\n"
    run = subprocess.run([exe], input=data, capture_output=True, text=True, timeout=10)
    why = problem(n, m, k, run.stdout) if run.returncode == 0 else f"退出码 {run.returncode}"
    if why:
        print(f"输入 {n} {m} {k}：{why}\n{run.stdout[:300]}")
        sys.exit(1)
    count += 1
print(f"{count} 组都对")
