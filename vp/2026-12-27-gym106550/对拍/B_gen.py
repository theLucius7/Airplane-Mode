# Gym 106550 B 数据。用法：python3 B_gen.py <种子> [组数] [x 上限]
# 种子为 0 时输出 x = 0, 1, 2, ...（从最小的数连着比），其余种子随机
import random, sys
seed = int(sys.argv[1]); T = int(sys.argv[2]) if len(sys.argv) > 2 else 1000; X = int(sys.argv[3]) if len(sys.argv) > 3 else 20000
random.seed(seed)
print(T)
for i in range(T):
    print(i if seed == 0 else random.randint(0, X))
