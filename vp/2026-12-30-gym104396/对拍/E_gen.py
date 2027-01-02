# 12-30 E 的数据：python3 E_gen.py 种子 [x 的上限 = 150] [k 的上限 = 6]
import random
import sys

rng = random.Random(int(sys.argv[1]))
x = int(sys.argv[2]) if len(sys.argv) > 2 else 150
k = int(sys.argv[3]) if len(sys.argv) > 3 else 6
print(rng.randint(1, x), rng.randint(1, k))
