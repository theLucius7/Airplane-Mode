# Gym 106550 D 随机数据，保证点互不相同、没有三点共线。
# 用法：python3 D_gen.py <种子> [组数] [n 上限] [坐标上限] [模式] [只要第几组]
# 模式：0 括号随机；1 左括号很少；2 两种括号大致被一条直线分开（多数无解）；3 点在一个圆附近；不写或写 -1 就每组随机选
# 最后一个参数写 i，就只输出同一份数据里的第 i 组（D_check.py 报错以后，用它把那一组单独拿出来）
# 配 D_brute.cpp 用时 n 上限不要超过 12
import math, random, sys
a = sys.argv[1:] + [None] * 6
seed = int(a[0]); T = int(a[1] or 100); N = int(a[2] or 9); C = int(a[3] or 12); mode = int(a[4]) if a[4] is not None else -1; only = int(a[5] or 0)
random.seed(seed)
def cross(o, p, q): return (p[0] - o[0]) * (q[1] - o[1]) - (p[1] - o[1]) * (q[0] - o[0])
print(1 if only else T)
for tc in range(1, T + 1):
    n = random.randint(1, N); md = mode if mode >= 0 else random.randint(0, 3)
    pts = []
    tries = 0
    while len(pts) < n and tries < 20000:
        tries += 1
        if md == 3:
            ang = random.random() * 2 * math.pi; rad = C / 2 * (0.9 + 0.1 * random.random())
            q = (int(C / 2 + rad * math.cos(ang)), int(C / 2 + rad * math.sin(ang)))
        else:
            q = (random.randint(0, C), random.randint(0, C))
        if q in pts or not (0 <= q[0] <= C and 0 <= q[1] <= C): continue
        if any(cross(pts[i], pts[j], q) == 0 for i in range(len(pts)) for j in range(i)): continue
        pts.append(q)
    n = len(pts)
    out = [str(n)]
    ca, cb = random.randint(-3, 3), random.randint(-3, 3)
    thr = sorted(ca * x + cb * y for x, y in pts)[n // 2]
    for x, y in pts:
        if md == 1: t = 0 if random.random() < 0.2 else 1
        elif md == 2: t = (0 if ca * x + cb * y < thr else 1) if random.random() < 0.97 else random.randint(0, 1)
        else: t = random.randint(0, 1)
        out.append(f"{x} {y} {t}")
    if not only or only == tc:
        print("\n".join(out))
