import random, sys
random.seed(int(sys.argv[1]))
n, m = random.randint(2, 4), random.randint(2, 4)      # 越小越好: 反例一眼就能看懂
p = random.choice([0.3, 0.5, 0.7])
g = [['#' if random.random() < p else '.' for _ in range(m)] for _ in range(n)]
g[0][0] = g[-1][-1] = '.'
print(1)
print(n, m)
for row in g:
    print(''.join(row))
