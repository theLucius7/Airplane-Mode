# M 的小数据生成器：n <= 6，数值 <= 8
import sys, random
random.seed(int(sys.argv[1]))
n = random.randint(1, 6)
print(n)
print(*[random.randint(1, 8) for _ in range(n)])
