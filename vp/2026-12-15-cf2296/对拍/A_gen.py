# A 题数据生成器：python3 gen_a.py <随机种子>
# 每次生成 1 组小数据（2 <= n <= 6），方便直接看出反例。
import random
import sys

random.seed(int(sys.argv[1]))
n = random.randint(2, 6)
s = "".join(random.choice("SD") for _ in range(n - 1))
a = "".join(random.choice("01") for _ in range(n))
b = "".join(random.choice("01") for _ in range(n))
print(1)
print(n)
print(s)
print(a)
print(b)
