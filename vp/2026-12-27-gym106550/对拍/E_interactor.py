# Gym 106550 E 本地交互器。用法：python3 E_interactor.py <解的可执行文件> <n> <种子> [边的密度，0 到 1，默认 0.5]
# 随机生成一张 2^n 个点的简单图，检查：每次询问恰好选了一半的点，询问次数不超过 2^(n+1)，最后的答案正确
import random, subprocess, sys
exe, n, seed = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
dens = float(sys.argv[4]) if len(sys.argv) > 4 else 0.5
random.seed(seed)
N = 1 << n
edges = [(u, v) for u in range(N) for v in range(u + 1, N) if random.random() < dens]
adj = [0] * N   # adj[u]：和 u 相连、编号比 u 大的点，压成二进制
for u, v in edges: adj[u] |= 1 << v
p = subprocess.Popen([exe], stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True)
p.stdin.write(f"{n}\n"); p.stdin.flush()
asked = 0
while True:
    line = p.stdout.readline().split()
    if not line: sys.exit("FAIL：程序没有给出答案就结束了")
    if line[0] == "!":
        ok = int(line[1]) == len(edges)
        print(f"n={n} 种子={seed} 密度={dens}：边数 {len(edges)}，回答 {line[1]}，询问 {asked} 次（上限 {2 * N}）：{'OK' if ok else 'WRONG'}")
        sys.exit(0 if ok else 1)
    if line[0] != "?" or len(line) != 2: sys.exit(f"FAIL：看不懂的输出 {' '.join(line)}")
    s = line[1]; asked += 1
    if len(s) != N or set(s) - set("01") or s.count("1") != N // 2: sys.exit(f"FAIL：第 {asked} 次询问选的不是恰好一半的点")
    if asked > 2 * N: sys.exit("FAIL：询问次数超过上限")
    out = sum(1 << u for u in range(N) if s[u] == "0")   # 没选的点
    both_out = sum(bin(adj[u] & out).count("1") for u in range(N) if s[u] == "0")
    p.stdin.write(f"{len(edges) - both_out}\n"); p.stdin.flush()
