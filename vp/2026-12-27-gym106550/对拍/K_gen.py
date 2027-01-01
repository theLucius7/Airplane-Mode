# Gym 106550 K 随机小数据。用法：python3 K_gen.py <种子> [n 上限] [价格上限]
import random, sys
seed = int(sys.argv[1]); N = int(sys.argv[2]) if len(sys.argv) > 2 else 8; V = int(sys.argv[3]) if len(sys.argv) > 3 else 10
random.seed(seed)
T = random.randint(1, 4)
print(T)
for _ in range(T):
    n = random.randint(1, N)
    a = random.randint(1, V - 1)
    mode = random.randint(0, 3)
    if mode == 0:
        v = [random.randint(1, V) for _ in range(n)]
    elif mode == 1:   # 买点多
        v = [random.randint(1, a) if random.random() < 0.6 else random.randint(1, V) for _ in range(n)]
    elif mode == 2:   # 卖点多
        v = [random.randint(a + 1, V) if random.random() < 0.6 else random.randint(1, V) for _ in range(n)]
    else:             # 价格都挤在 a 附近，恰好等于 a、等于 b 的情况多
        v = [random.choice([a, a + 1, min(V, a + 2), max(1, a - 1)]) for _ in range(n)]
    m = random.randint(1, N)
    b = [random.randint(a + 1, V) for _ in range(m)]
    print(n, a); print(*v); print(m); print(*b)
