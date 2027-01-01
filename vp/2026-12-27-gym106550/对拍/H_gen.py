# Gym 106550 H 随机小数据。
# 用法：python3 H_gen.py <种子> [组数] [n 上限] [k 上限] [硬币数量上限] [血量上限是 k 的几倍] [模式] [只要第几组]
# 模式 0（默认）：三种事件随机混，硬币一次来 1 到“数量上限”枚，血量 1 到 k 的若干倍
# 模式 1：金币一枚一枚来，怪兽血量多数小于 k。专门考“零头用银币补，还是多花一枚金币”，这时第 5、6 个参数不起作用
# 最后一个参数写 i，就只输出同一份数据里的第 i 组（对拍出错以后，用它把那一组单独拿出来）
import random, sys
a = sys.argv[1:] + [None] * 8
seed = int(a[0]); T = int(a[1] or 200); N = int(a[2] or 10); K = int(a[3] or 4); C = int(a[4] or 3); XM = int(a[5] or 2); mode = int(a[6] or 0); only = int(a[7] or 0)
random.seed(seed)
print(1 if only else T)
for tc in range(1, T + 1):
    out = []
    n = random.randint(1, N)
    if mode == 1:
        k = random.randint(2, max(2, K))
        for i in range(n):
            o = random.choices([1, 2, 3], weights=[3, 1, 3])[0]
            if o == 1: out.append("1 1")
            elif o == 2: out.append(f"2 {random.randint(1, k - 1)}")
            else: out.append(f"3 {random.randint(1, k - 1) if random.random() < 0.85 else random.randint(k, 2 * k)}")
    else:
        k = random.randint(1, K)
        wg, ws, wm = random.choice([1, 2, 3]), random.choice([1, 2, 3]), 2 * random.choice([1, 1, 2, 3])
        for i in range(n):
            o = random.choices([1, 2, 3], weights=[wg, ws, wm])[0]
            out.append(f"{o} {random.randint(1, max(1, XM * k)) if o == 3 else random.randint(1, C)}")
    if not only or only == tc:
        print(n, k)
        print("\n".join(out))
