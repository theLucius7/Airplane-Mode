# 12-30 L 的数据：python3 L_gen.py 种子 [组数 = 200] [边长上限 = 4]
# 先把大长方体一刀一刀切开，一半的组原样输出（答案是 Yes），另一半改一处：
# 换掉一块、挪动一块、缩短一块，或者删一块再把别的块抄一遍。体积常常不变，只比体积会判错。
import random
import sys

seed = int(sys.argv[1])
t = int(sys.argv[2]) if len(sys.argv) > 2 else 200
m = int(sys.argv[3]) if len(sys.argv) > 3 else 4
rng = random.Random(seed)


def cut(size, times):
    boxes = [([0, 0, 0], list(size))]
    for _ in range(times):
        i = rng.randrange(len(boxes))
        l, r = boxes[i]
        axes = [a for a in range(3) if r[a] - l[a] > 1]
        if not axes:
            continue
        a = rng.choice(axes)
        c = rng.randint(l[a] + 1, r[a] - 1)
        left, right = r[:], l[:]
        left[a] = right[a] = c
        boxes[i] = (l, left)
        boxes.append((right, r))
    return boxes


def change(boxes, size):
    i = rng.randrange(len(boxes))
    l, r = boxes[i]
    kind = rng.randrange(4)
    if kind == 0:  # 换成任意一块
        l = [rng.randint(0, s - 1) for s in size]
        r = [rng.randint(a + 1, s) for a, s in zip(l, size)]
    elif kind == 1:  # 大小不变，换个地方
        d = [b - a for a, b in zip(l, r)]
        l = [rng.randint(0, s - w) for s, w in zip(size, d)]
        r = [a + w for a, w in zip(l, d)]
    elif kind == 2:  # 一条边缩短一格
        a = rng.randrange(3)
        if r[a] - l[a] > 1:
            r = r[:]
            r[a] -= 1
    else:  # 删掉这块，把别的一块再放一遍
        l, r = rng.choice(boxes)
    boxes[i] = (l, r)


print(t)
for _ in range(t):
    size = [rng.randint(1, m) for _ in range(3)]
    boxes = cut(size, rng.randint(0, 6))
    if rng.random() < 0.5:
        change(boxes, size)
    rng.shuffle(boxes)
    print(*size)
    print(len(boxes))
    for l, r in boxes:
        print(*l, *r)
