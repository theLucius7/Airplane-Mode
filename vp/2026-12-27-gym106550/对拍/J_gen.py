# Gym 106550 J 随机小数据。用法：python3 J_gen.py <种子> [n 上限] [需求上限] [颜色种数]
# 配 J_brute.cpp 用时，n 上限不要超过 10，需求上限不要超过 8
import random, sys
seed = int(sys.argv[1]); N = int(sys.argv[2]) if len(sys.argv) > 2 else 9; P = int(sys.argv[3]) if len(sys.argv) > 3 else 6; C = int(sys.argv[4]) if len(sys.argv) > 4 else 5
random.seed(seed)
n = random.randint(4, N)
print(n)
for _ in range(n):
    z = random.random()   # 这张牌有多少种颜色的需求是 0
    row = [random.randint(0, P) if random.random() > z * 0.6 else 0 for _ in range(5)]
    print(random.randint(1, C), *row)
