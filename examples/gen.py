"""第一个参数是种子。生成 n 和 n 个有符号整数。"""

import random
import sys

rng = random.Random(int(sys.argv[1]))
n = rng.randint(1, 30)
print(n)
print(*(rng.randint(-10**9, 10**9) for _ in range(n)))
