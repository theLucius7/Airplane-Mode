#!/usr/bin/env python3
"""把 VP 成绩放回原赛的 SRK 榜单：折合名次、奖牌线、各题通过数和榜上的下一题。

用法：
  python3 srk_rank.py <榜单.srk.json> <题数> <罚时> [--solved "C I F A L"]
  python3 srk_rank.py <榜单.srk.json> --problems
只和正式队比。静态折算，别的队成绩不变。
"""

import argparse
import json
import math
import sys
from decimal import Decimal

TO_SEC = {
    "ms": lambda v: v / 1000,
    "s": lambda v: v,
    "min": lambda v: v * 60,
    "h": lambda v: v * 3600,
}


def load(path):
    with open(path, encoding="utf-8") as f:
        d = json.load(f)
    unit_penalty, penalty_unit = d["sorter"].get("config", {}).get("penalty", [20, "min"])
    penalty_seconds = TO_SEC[penalty_unit](unit_penalty)
    if penalty_seconds < 0 or penalty_seconds % 60:
        sys.exit("本工具仅支持以整分钟为计罚单位的比赛")
    per_wa = int(penalty_seconds // 60)

    # 正式队的 (题数, 罚时)、有提交的正式队数、各题通过的正式队数
    teams, submitted, passed = [], 0, {}
    for row in d["rows"]:
        if not row["user"].get("official", True):
            continue
        k = t = 0
        for j, st in enumerate(row["statuses"]):
            if st.get("result") in ("AC", "FB"):  # FB 也算通过
                value, unit = st["time"]
                k += 1
                t += int(TO_SEC[unit](value) // 60) + per_wa * (st.get("tries", 1) - 1)
                passed[j] = passed.get(j, 0) + 1
        teams.append((k, t))
        submitted += any(st.get("result") is not None for st in row["statuses"])
    return d, teams, submitted, passed


def rank(d, teams, submitted, solved, pen):
    def place(k, t):
        return 1 + sum(1 for a, b in teams if a > k or (a == k and b < t))

    print("正式队 %d 支；%d 题 / %d → 第 %d 名" % (len(teams), solved, pen, place(solved, pen)))
    print("多过一题：最差第 %d 名" % place(solved + 1, 10**9))

    opt = (d.get("series") or [{}])[0].get("rule", {}).get("options", {})  # 奖牌线
    rules = []
    if "ratio" in opt:  # 比例逐档累加后取整，默认向上
        r = opt["ratio"]
        scored = sum(1 for k, _ in teams if k > 0)
        base = {"scored": scored, "submitted": submitted}.get(r.get("denominator"), len(teams))
        rnd = {"floor": math.floor, "round": lambda x: math.floor(x + Decimal("0.5"))}.get(
            r.get("rounding"), math.ceil
        )
        acc = Decimal(0)
        rules.append([rnd((acc := acc + Decimal(str(v))) * base) for v in r["value"]])

    if any(opt.get("count", {}).get("value", [])):
        acc = 0
        rules.append([(acc := acc + c) for c in opt["count"]["value"]])

    ends = [min(e) for e in zip(*rules)]  # 比例与固定名额并存时取较小值
    order = sorted(teams, key=lambda x: (-x[0], x[1]))
    for name, end in zip("金银铜", ends):
        if 1 <= end <= len(order):
            print("%s牌线：第 %d 名 = %d 题 / %d" % ((name, end) + order[end - 1]))
    if not ends:
        print("榜单没有给奖牌数：奖牌区只能估算，写进复盘时注明是估算")


def problems(d, teams, passed, ours):
    listed = d.get("problems") or []
    width = max([len(listed)] + [len(row["statuses"]) for row in d["rows"]])
    names = [
        (listed[j].get("alias") if j < len(listed) else None) or chr(65 + j) for j in range(width)
    ]
    unknown = [p for p in ours if p not in names]
    if unknown:
        sys.exit("榜单里没有这些题号：" + " ".join(unknown))

    # 按通过的正式队数从多到少排，同数按题号
    table = sorted(
        ((passed.get(j, 0), names[j]) for j in range(width)), key=lambda x: (-x[0], x[1])
    )
    total = max(len(teams), 1)
    cells = [
        "%s %d（%d%%）%s" % (n, c, (200 * c + total) // (2 * total), "✓" if n in ours else "")
        for c, n in table
    ]
    print("各题通过的正式队数（共 %d 支）：" % len(teams) + "，".join(cells))
    if not ours:
        return

    missed = [(c, n) for c, n in table if n not in ours]
    floor = min(c for c, n in table if n in ours)
    print("榜上的下一题：" + ("、".join("%s（%d 队）" % (n, c) for c, n in missed[:2]) or "没有了"))
    hot = ["%s（%d 队）" % (n, c) for c, n in missed if c > floor]
    if hot:
        print("比我们过掉的某道题通过的队还多、却没过的：" + "、".join(hot))


def main(argv=None):
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument("board", help="SRK 榜单文件")
    parser.add_argument("solved", nargs="?", type=int, help="我们的过题数")
    parser.add_argument("penalty", nargs="?", type=int, help="我们的罚时（分钟）")
    parser.add_argument(
        "--solved", dest="ours", default="", help="我们过了哪些题，空格隔开，用来找榜上的下一题"
    )
    parser.add_argument("--problems", action="store_true", help="只看各题通过数，用来挑下一场")
    args = parser.parse_args(argv)
    if (args.solved is None) != (args.penalty is None) or (
        args.solved is None and not args.problems
    ):
        parser.error("给出题数和罚时，或者加 --problems 只看各题通过数")
    d, teams, submitted, passed = load(args.board)
    if args.solved is not None:
        rank(d, teams, submitted, args.solved, args.penalty)
    if args.problems or args.ours:
        problems(d, teams, passed, args.ours.split())
    return 0


if __name__ == "__main__":
    sys.exit(main())
