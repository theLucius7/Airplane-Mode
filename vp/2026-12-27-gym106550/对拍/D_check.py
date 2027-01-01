# Gym 106550 D 检查器。用法：python3 D_check.py <输入> <要检查的输出> <暴力的输出>
# 暴力的输出每组一行 YES 或 NO（D_brute.cpp 给的）。
# 要检查的输出是 -1 时暴力必须是 NO；否则按题面原样检查输出的多边形：严格凸、有左括号、从每个左括号出发两个方向都合法
import sys
inp = open(sys.argv[1]).read().split(); out = open(sys.argv[2]).read().split(); br = open(sys.argv[3]).read().split()
pi = po = 0
T = int(inp[pi]); pi += 1
def cross(o, a, b): return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
def valid(s):
    bal = 0
    for c in s:
        bal += 1 if c == 0 else -1
        if bal < 0: return False
    return bal == 0
for tc in range(1, T + 1):
    n = int(inp[pi]); pi += 1
    pts = [(int(inp[pi + 3 * i]), int(inp[pi + 3 * i + 1]), int(inp[pi + 3 * i + 2])) for i in range(n)]; pi += 3 * n
    if po >= len(out): sys.exit(f"第 {tc} 组：输出不够")
    if out[po] == "-1":
        po += 1
        if br[tc - 1] != "NO": sys.exit(f"第 {tc} 组：输出无解，暴力说有解")
        continue
    if br[tc - 1] != "YES": sys.exit(f"第 {tc} 组：给了方案，暴力说无解")
    m = int(out[po]); po += 1
    ids = [int(x) for x in out[po:po + m]]; po += m
    if m < 3 or len(ids) != m or len(set(ids)) != m or min(ids) < 1 or max(ids) > n: sys.exit(f"第 {tc} 组：编号不合法")
    q = [pts[i - 1] for i in ids]
    for i in range(m):   # 每条边：其余顶点都严格在同一侧
        side = [cross(q[i], q[(i + 1) % m], q[j]) for j in range(m) if j != i and j != (i + 1) % m]
        if not (all(s > 0 for s in side) or all(s < 0 for s in side)): sys.exit(f"第 {tc} 组：不是凸多边形，或者顺序不是边界顺序")
    ty = [x[2] for x in q]
    if 0 not in ty: sys.exit(f"第 {tc} 组：没有左括号")
    for s in range(m):
        if ty[s] == 0:
            for d in (1, m - 1):
                if not valid([ty[(s + k * d) % m] for k in range(m)]): sys.exit(f"第 {tc} 组：括号序列不合法")
print(f"OK，{T} 组，其中有解 {br.count('YES')} 组，无解 {br.count('NO')} 组")
