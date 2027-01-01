#!/usr/bin/env python3
"""看三个人的专项题单做到哪了。题单从 training/drills/README.md 的表里读，提交从 Codeforces 的公开接口取，不用密钥。

洛谷、牛客、QOJ 上的题查不到，单独列出来。
"""

import argparse
import calendar
from pathlib import Path
import re
import sys
import time

sys.path.insert(0, str(Path(__file__).resolve().parent))
import cf_pull

PLAN = Path(__file__).resolve().parents[1] / "training/drills/README.md"
START = "2026-12-25"  # 题单排定的日子（北京时间）。这天之前交的不算进一发过
ROW = re.compile(r"\| \d+ \| \[([^\]]+)\]\(([^)]+)\)")
GYM = re.compile(r"https://codeforces\.com/gym/(\d+)/problem/(\w+)")


def read(text):
    """账号 -> [(轮次, 题, 比赛编号和题号)]，不在 Codeforces 上的题最后一项是 None。"""
    plan, who, turn = {}, None, ""
    for line in text.splitlines():
        if line.startswith("#"):
            who = line[4:].strip() if line.startswith("### ") else None
        elif m := re.fullmatch(r"\*\*(第.轮|备选)\*\*", line.strip()):
            turn = m[1]
        elif who and (m := ROW.match(line)):
            g = GYM.fullmatch(m[2])
            plan.setdefault(who, []).append((turn, m[1], (int(g[1]), g[2]) if g else None))
    return plan


def progress(items, subs, start):
    """每道题一句话，和排题单以后过了几题、一发过几题。"""
    old, new = {}, {}
    for s in sorted(subs, key=lambda s: s["id"]):
        if s.get("verdict") in (None, "TESTING", "COMPILATION_ERROR"):
            continue
        box = new if s["creationTimeSeconds"] >= start else old
        key = (s.get("contestId"), s["problem"]["index"])
        box.setdefault(key, []).append(s["verdict"] == "OK")
    lines, done, first = [], 0, 0
    for turn, name, key in items:
        if not key:
            continue
        a, b = old.get(key, []), new.get(key, [])
        if True in b:
            done += 1
            first += b[0]
            note = "一发过" if b[0] else f"第 {b.index(True) + 1} 发过"
        elif True in a:
            note = "排题单以前就过了"
        else:
            note = f"交了 {len(b)} 发没过" if b else "还没交"
            if a:
                note += f"，排题单以前交过 {len(a)} 发没过"
        lines.append(f"{turn}  {name}：{note}")
    return lines, done, first


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("who", nargs="*", help="只看这几个账号，不写就是三个人")
    args = parser.parse_args(argv)
    plan = read(PLAN.read_text(encoding="utf-8"))
    unknown = [w for w in args.who if w not in plan]
    if unknown or not plan:
        parser.error(f"题单里没有 {'、'.join(unknown)}" if unknown else f"{PLAN} 里没有读到题单")
    start = calendar.timegm(time.strptime(START, "%Y-%m-%d")) - 8 * 3600
    for who in args.who or plan:
        items = plan[who]
        try:
            subs = cf_pull.of_user("user.status", who)
        except RuntimeError as err:
            print(f"{who}：{err}", file=sys.stderr)
            return 1
        lines, done, first = progress(items, subs, start)
        print(f"\n== {who} ==", *lines, sep="\n")
        print(f"Codeforces 上的 {len(lines)} 题，{START} 以后过了 {done} 题，其中一发过 {first} 题")
        other = [name for _, name, key in items if not key]
        if other:
            print("查不到、要自己记的：" + "，".join(other))
    return 0


if __name__ == "__main__":
    sys.exit(main())
