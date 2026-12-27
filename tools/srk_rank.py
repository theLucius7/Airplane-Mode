# 用法：python3 srk_rank.py <榜单.srk.json> <题数> <罚时>
import json, math, sys
from decimal import Decimal

d = json.load(open(sys.argv[1], encoding="utf-8"))
solved, pen = int(sys.argv[2]), int(sys.argv[3])
unit_penalty, penalty_unit = d["sorter"].get("config", {}).get("penalty", [20, "min"])
to_sec = {"ms": lambda v: v / 1000, "s": lambda v: v, "min": lambda v: v * 60, "h": lambda v: v * 3600}

penalty_seconds = to_sec[penalty_unit](unit_penalty)
if penalty_seconds < 0 or penalty_seconds % 60:
    sys.exit("本工具仅支持以整分钟为计罚单位的比赛")
per_wa = int(penalty_seconds // 60)
teams, submitted = [], 0                    # 每支正式队的 (题数, 罚时)；交过题的正式队数
for row in d["rows"]:
    if not row["user"].get("official", True):                   # 打星队不参与排名
        continue
    k = t = 0
    for st in row["statuses"]:
        if st.get("result") in ("AC", "FB"):                    # FB = 一血，也是通过
            value, unit = st["time"]
            k += 1
            t += int(to_sec[unit](value) // 60) + per_wa * (st.get("tries", 1) - 1)
    teams.append((k, t))
    submitted += any(st.get("result") is not None for st in row["statuses"])

def place(k, t):                            # 名次 = 1 + 严格排在前面的队伍数
    return 1 + sum(1 for a, b in teams if a > k or (a == k and b < t))

print("正式队 %d 支；%d 题 / %d → 第 %d 名" % (len(teams), solved, pen, place(solved, pen)))
print("多过一题：最差第 %d 名" % place(solved + 1, 10**9))

opt = (d.get("series") or [{}])[0].get("rule", {}).get("options", {})         # 奖牌线
rules = []
if "ratio" in opt:                          # 按比例：比例逐级累加，乘以基数后取整（默认向上）
    r = opt["ratio"]
    scored = sum(1 for k, _ in teams if k > 0)
    base = {"scored": scored, "submitted": submitted}.get(r.get("denominator"), len(teams))
    rnd = {"floor": math.floor, "round": lambda x: math.floor(x + Decimal("0.5"))}.get(r.get("rounding"), math.ceil)
    acc = Decimal(0)
    rules.append([rnd((acc := acc + Decimal(str(v))) * base) for v in r["value"]])
if any(opt.get("count", {}).get("value", [])):                  # 按固定数量
    acc = 0
    rules.append([(acc := acc + c) for c in opt["count"]["value"]])
ends = [min(e) for e in zip(*rules)]        # 两种规则都给了，就要同时满足
order = sorted(teams, key=lambda x: (-x[0], x[1]))
for name, end in zip("金银铜", ends):
    if 1 <= end <= len(order):
        print("%s牌线：第 %d 名 = %d 题 / %d" % ((name, end) + order[end - 1]))
if not ends:
    print("榜单没有给奖牌数：奖牌区只能估算，写进复盘时注明是估算")
