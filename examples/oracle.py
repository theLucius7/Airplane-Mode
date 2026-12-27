import sys

n, *values = map(int, sys.stdin.buffer.read().split())
if len(values) != n:
    raise ValueError("输入长度不匹配")
print(sum(values))
