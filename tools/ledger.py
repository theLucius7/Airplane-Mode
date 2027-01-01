#!/usr/bin/env python3
"""飞行模式的 VP 台账。

从 data/ 的逐条提交重算每场成绩，和登记的数字对账，再查题目、待办、录屏问题这几张表的每一行，
排出每个人的补题队列。README 的成绩表、data/summary.md、vp/<场次>/README.md、补题清单、题单和
题型表都由这里生成，网页的数据也从这里导出。数字只在 data/ 里改。
"""

import argparse
import csv
from datetime import date
import json
from pathlib import Path
import re
import sys

import lists

ROOT = Path(__file__).resolve().parents[1]
REJECTED = {"WA", "TLE", "MLE", "RE", "PE", "ILE"}
PULLED = ["账号", "题号", "状态", "通过日期", "通过前被拒"]
# data/ 里每张表的列。多出来的列读的时候不要，写回去就没了，所以加列要先加在这里
SUBS = "场次 序号 赛时 题号 结果 失败测试点 提交编号 作者 依据 备注 错因 反例 哪一步能拦下".split()
UPS = ["场次", *PULLED, "计入个人", "怎么过的", "备注"]
PROBLEMS = (
    "比赛 场名 题号 题名 链接 大类 类型 依据 另一种归法 档 过题队数 要会什么 赛时停在 思路 思路依据 备注"
).split()
TASKS = "账号 比赛 题号 级别 专项 排位 怎么练 限时 状态 通过日期 通过前被拒 怎么过的 备注".split()
ISSUES = "场次 序号 问题 赛时起 赛时止 题 涉及 经过 代价 提交 动作 依据 出处".split()
KINDS = "问题 类型 守则 什么算".split()
SCREEN = "场次 赛时起 赛时止 屏幕上是 题 谁的文件".split()
BASES = ("确认", "推断", "待确认")
CAUSES = ("模型或结论没验证", "实现与记账", "边界", "复杂度与常数", "流程")
TOPICS = tuple(
    "计数与概率 贪心与结论 数据结构 图论与搜索 枚举与模拟 数论与数学 树 几何 动态规划 构造与交互 字符串".split()
)
LEVELS = ("补题", "选做", "讲题", "专项")
STOPS = ("没读", "读了没写", "写了没交", "交了没过", "过了")
HOWS = ("独立", "看提示", "看题解")
EVIDENCE = ("录屏", "对话", "提交", "源码", "复现", "榜单")
TEAM = "团队"
DOCS = {"review.md": "复盘", "hints.md": "分层提示", "long.md": "长复盘", "solutions.md": "题解"}
STATES = {
    "ac": "自己写",
    "up": "补过",
    "bad": "没过",
    "mate": "队友过",
    "none": "没补",
    "blind": "没记录",
}
GROUPS = ("首次通过", "被拒", "编译错误", "过题后再交", "其他")
NOTICE = (
    "<!-- 本页由 tools/ledger.py 生成。要改数字，改 data/ 里的台账，"
    "再运行 python3 tools/ledger.py render。 -->"
)
MARK = "<!-- ledger:{} {} -->"


def read_table(path, header):
    """读一张表。格数和表头不一样就停：多半是格子里有半角逗号没加引号，后面的字会错到别的列去。"""
    with path.open(encoding="utf-8-sig", newline="") as f:
        source = csv.reader(f)
        rows = [(source.line_num, r) for r in source if any(cell.strip() for cell in r)]
    if not rows or rows[0][1][: len(header)] != header:
        raise ValueError(f"{path.name} 的表头应以 {'、'.join(header)} 开头")
    width = len(rows[0][1])
    for line, r in rows:
        if len(r) != width:
            raise ValueError(
                f"{path.name} 第 {line} 行有 {len(r)} 格，表头是 {width} 格。格子里有半角逗号就给这一格加引号"
            )
    return [dict(zip(header, [cell.strip() for cell in r])) for _, r in rows[1:]]


def write_table(path, header, rows):
    with path.open("w", encoding="utf-8", newline="") as f:
        out = csv.writer(f, lineterminator="\n")
        out.writerow(header)
        out.writerows([r[k] for k in header] for r in rows)


def seconds(text):
    m = re.fullmatch(r"(\d+):([0-5]\d)(?::([0-5]\d))?", text)
    if not m:
        raise ValueError(f"赛时写成 h:mm:ss，读到的是“{text}”")
    return int(m[1]) * 3600 + int(m[2]) * 60 + int(m[3] or 0)


def is_day(text):
    """写成 2026-12-29 这样，而且日历上真有这一天。"""
    try:
        return bool(re.fullmatch(r"\d{4}-\d\d-\d\d", text) and date.fromisoformat(text))
    except ValueError:
        return False


def hm(minute):
    return f"{minute // 60}:{minute % 60:02d}"


def percent(rank, teams):
    return (200 * rank + teams) // (2 * teams)


def rate_text(rate):
    """通过率写成字：45.9 写 46%，3.6 写 3.6%，不到 1 写 <1%，差一点到 100 的不写 100%。"""
    if rate is None:
        return "—"
    if 0 < rate < 1:
        return "<1%"
    if 99 < rate < 100:
        return "99%"
    return f"{rate:.0f}%" if rate >= 10 else f"{rate:.1f}".rstrip("0").rstrip(".") + "%"


def cf_number(key):
    """题目表里“比赛”这一列：gym105139、cf2296 是 Codeforces 上的，补题记录查得到，返回比赛编号。别的是 0。"""
    m = re.fullmatch(r"(?:gym|cf)(\d+)", key)
    return int(m[1]) if m else 0


def gap_text(t):
    return str(t["gap"]) if t["solved"] else "全场未过"


def day(contest):
    return contest["date"][5:]


def title(contest):
    return contest["name"] + (f"（{contest['code']}）" if contest.get("code") else "")


def blank():
    """一个人在一场里的账：sure 是归属确认过的主写通过数和被拒数。"""
    return {"solved": [], "rejected": {}, "first_try": 0, "sure": [0, 0]}


def tally(rows, members):
    """按 ICPC 口径算一场。rows 已按序号排好，每条提交只进一个分组。"""
    solved, times, wrong, seen, first_try, penalty = [], {}, {}, set(), [], 0
    groups = dict.fromkeys(GROUPS, 0)
    who = {m: blank() for m in [*members, TEAM, ""]}
    for r in rows:
        p, verdict = r["题号"], r["结果"]
        mine, sure = who.setdefault(r["作者"], blank()), r["依据"] == "确认"
        opening = p not in seen
        seen.add(p)
        if p in times:
            groups["过题后再交"] += 1
        elif verdict == "AC":
            times[p] = seconds(r["赛时"]) // 60
            penalty += times[p] + 20 * wrong.get(p, 0)
            solved.append(p)
            groups["首次通过"] += 1
            mine["solved"].append(p)
            mine["sure"][0] += sure
            if opening:
                first_try.append(p)
                mine["first_try"] += 1
        elif verdict == "CE":
            groups["编译错误"] += 1
        elif verdict in REJECTED:
            wrong[p] = wrong.get(p, 0) + 1
            groups["被拒"] += 1
            mine["rejected"][p] = mine["rejected"].get(p, 0) + 1
            mine["sure"][1] += sure
        else:
            groups["其他"] += 1
    marks = [0] + [times[p] for p in solved]
    gap = max(((b - a, a, b) for a, b in zip(marks, marks[1:])), default=(0, 0, 0))
    return {
        "detailed": True,
        "solved": solved,
        "times": times,
        "penalty": penalty,
        "rejected": sum(wrong.values()),
        "first_try": len(first_try),
        "first_try_list": first_try,
        "gap": gap[0],
        "span": gap[1:],
        "groups": groups,
        "total": len(rows),
        "who": who,
    }


def manual(contest, members):
    """没有逐条提交的场，直接用登记的数。三个人的拆分是确认过才登记的。"""
    rec, split, who = contest["recorded"], contest["manual"]["members"], {}
    for m in members:
        solved, rejected = (
            list(split.get(m, {}).get("solved", [])),
            split.get(m, {}).get("rejected", 0),
        )
        who[m] = {
            "solved": solved,
            "rejected": rejected,
            "first_try": None,
            "sure": [len(solved), rejected],
        }
    return {
        "detailed": False,
        "solved": rec["solved"].split(),
        "times": {},
        "penalty": rec["penalty"],
        "rejected": rec["rejected"],
        "first_try": rec["first_try"],
        "first_try_list": [],
        "gap": rec["longest_gap"],
        "span": None,
        "groups": None,
        "total": None,
        "who": who,
    }


class Ledger:
    def __init__(self, root=ROOT):
        self.root = Path(root)
        self.meta = json.loads((self.root / "data/contests.json").read_text(encoding="utf-8"))
        self.members = self.meta["team"]["members"]
        self.former = self.meta["team"].get("former_names", {})
        self.contests = sorted(self.meta["contests"], key=lambda c: c["date"])
        self.subs, self.ups, self.problems, self.tasks, self.issues, self.kinds, self.screens = (
            read_table(self.root / "data" / f"{name}.csv", header)
            for name, header in (
                ("submissions", SUBS),
                ("upsolves", UPS),
                ("problems", PROBLEMS),
                ("tasks", TASKS),
                ("issues", ISSUES),
                ("kinds", KINDS),
                ("screen", SCREEN),
            )
        )
        # 题目表和待办表用平台上的编号认比赛，场次 id 去掉日期就是它
        self.vp = {c["id"][11:]: c for c in self.contests}
        self.prob = {(r["比赛"], r["题号"]): r for r in self.problems}
        self._cache = {}

    def now(self, name):
        """改过名的账号换成现在的名字。以前导出的记录里还是旧名。"""
        return self.former.get(name, name)

    def rows(self, cid):
        return [r for r in self.subs if r["场次"] == cid]

    def result(self, contest):
        cid = contest["id"]
        if cid not in self._cache:
            self._cache[cid] = (
                tally(self.rows(cid), self.members)
                if contest["source"] == "submissions"
                else manual(contest, self.members)
            )
        return self._cache[cid]

    def upsolved(self, member, cid=None):
        return [
            u
            for u in self.ups
            if u["账号"] == member
            and u["状态"] == "已过"
            and u["计入个人"] == "是"
            and cid in (None, u["场次"])
        ]

    # ---------- 题目和待办 ----------

    def rules(self):
        """守则的短名，取 team/rules.md 每一条加粗的那半句。等三个人确认的记成 待1、待2。"""
        fixed, waiting = (
            (self.root / "team/rules.md").read_text(encoding="utf-8").split("\n## ")[:2]
        )
        out = dict(re.findall(r"^(\d+)\. \*\*(.+?)。\*\*", fixed, re.M))
        for i, name in enumerate(re.findall(r"^- \*\*(.+?)。\*\*", waiting, re.M), 1):
            out[f"待{i}"] = name
        return out

    def letters(self, c):
        return [chr(ord("A") + i) for i in range(c["problems"] or 0)]

    def problem(self, c, p):
        """一场里的一道题在题目表里那一行。还没填就是空的。"""
        return self.prob.get((c["id"][11:], p)) or dict.fromkeys(PROBLEMS, "")

    def rate(self, c, p):
        """正式队里过了这道题的占百分之几，按第一张榜算。没有数就是 None。"""
        n = self.problem(c, p)["过题队数"]
        return 100 * int(n) / c["boards"][0]["teams"] if n and c.get("boards") else None

    def tier(self, c, p):
        """签到、中档、难。只有第一张榜是正式队终榜（final）的场才分，别的榜人不一样，分了没法比。"""
        rate = self.rate(c, p)
        if rate is None or not c["boards"][0].get("final"):
            return ""
        return "签到" if rate >= 50 else "中档" if rate >= 5 else "难"

    def short(self, key):
        """一场比赛的短名：打过的写日期，题库里的写场名。"""
        if key in self.vp:
            return day(self.vp[key])
        return next(r["场名"] for r in self.problems if r["比赛"] == key)

    def upsolve(self, c, p, member):
        """补题台账里这个人这道题的那一行。没有就是 None。"""
        want = (c["id"], member, p)
        return next((u for u in self.ups if (u["场次"], u["账号"], u["题号"]) == want), None)

    def state(self, c, p, member):
        """一个人碰没碰过一道题：ac 赛中自己写过，up 赛后补过，bad 自己交过没过，mate 赛中队友写过，

        none 没碰，blind 不在 Codeforces 上，补没补查不到。
        """
        t, u = self.result(c), self.upsolve(c, p, member)
        who = t["who"][member]
        if p in who["solved"]:
            return "ac"
        if u and u["状态"] == "已过" and u["计入个人"] == "是":
            return "up"
        if u and u["状态"] == "未过" or t["detailed"] and p in who["rejected"]:
            return "bad"
        if p in t["solved"]:
            return "mate"
        return "none" if self.seen(c) else "blind"

    def seen(self, c):
        """这一场在不在 Codeforces 上。不在的，赛后补没补查不到。"""
        return cf_number(c["id"][11:]) > 0

    def due(self, c, p):
        """该补的题：赛时没过，5% 以上的队过了。除了漏掉的签到题，就是中档题。"""
        return p not in self.result(c)["solved"] and (self.rate(c, p) or 0) >= 5

    def owes(self, c, p, member):
        """一个人欠不欠这道题：该补的都欠着，更难的只看待办表里排没排。"""
        want = member, c["id"][11:], p
        return self.due(c, p) or any((t["账号"], t["比赛"], t["题号"]) == want for t in self.tasks)

    # ---------- 补题队列 ----------

    def missed(self):
        """全部该补的题，按通过率从高到低。"""
        rows = [(c, p) for c in self.contests for p in self.letters(c) if self.due(c, p)]
        return sorted(rows, key=lambda r: (-self.rate(*r), r[0]["date"], r[1]))

    def item(self, member, key, p, row=None):
        """一个人要做的一道题，和做到哪了。row 是待办表里那一行，自动排上的没有。

        VP 的题过没过看补题台账，别的看待办表自己那几格。
        """
        row = row or dict.fromkeys(TASKS, "")
        c, q, level = self.vp.get(key), self.prob[key, p], row["级别"] or "补题"
        u = self.upsolve(c, p, member) if c and level != "讲题" else None
        done = u or row
        status = {"已过": "过了", "未过": "交过没过"}.get(done["状态"])
        if status == "过了" and u and u["计入个人"] == "否":
            status = "要重写"
        # 不在 Codeforces 上的查不到：VP 的题写“没记录”，专项题写“自己记”
        blank = (
            "没讲" if level == "讲题" else "没做" if cf_number(key) else "没记录" if c else "自己记"
        )
        return {
            "who": member,
            "key": key,
            "vp": c["id"] if c else "",
            "short": self.short(key),
            "p": p,
            "name": q["题名"],
            "link": q["链接"],
            "topic": q["大类"],
            "medal": q["档"],
            "share": rate_text(self.rate(c, p)) if c else "",
            "level": level,
            "round": row["专项"],
            "place": 0,
            "late": False,
            "what": row["怎么练"] or q["要会什么"],
            "limit": row["限时"] or lists.LIMIT.get(q["档"], ""),
            "status": status or blank,
            "date": done["通过日期"],
            "tries": done["通过前被拒"],
            "how": done["怎么过的"],
            "note": "；".join(x for x in (row["备注"], u["备注"] if u else "") if x),
        }

    def queue(self, member):
        """一个人的补题队列，前几道就是现在做的；另一份是放久了、降为选做的。

        没过的题按通过率排，待办表里写了“选做”的不排。填了排位的插到那个位置，放多久都不降。
        手上没有专项题，就按题单的先后自动轮到下一道，排在现在做的最后一位。
        """
        rule, rows = self.meta["queue"], {}
        for t in self.tasks:
            if t["账号"] == member and t["级别"] != "讲题":
                key = t["比赛"], t["题号"]
                rows[key] = t, self.item(member, *key, t)
        left = {k: t for k, (t, i) in rows.items() if i["status"] != "过了"}
        fixed = sorted((int(t["排位"]), k) for k, t in left.items() if t["排位"])
        drills = [k for k, t in left.items() if t["专项"]]
        if drills and not any(k in drills for _, k in fixed):
            fixed.append((rule["now"], min(drills, key=lambda k: lists.turn(left[k]["专项"]))))
            fixed.sort()
        line, late, placed = [], [], [k for _, k in fixed]
        for c, p in self.missed():
            key = c["id"][11:], p
            row, one = rows.get(key) or ({}, self.item(member, *key))
            if one["status"] in ("过了", "没记录") or key in placed or row.get("级别") == "选做":
                continue
            since = max(rule["since"], c["date"])
            waited = sum(x["date"] > since for x in self.contests)
            (line if waited < rule["drop_after"] else late).append(one)
        for place, key in fixed:
            line.insert(place - 1, rows[key][1])
        return line, late

    def todo(self, member):
        """一个人要做的全部，先做的在前：队列，放久了的，再是待办表里剩下的。做完的也在，好数做了几道。"""
        line, late = self.queue(member)
        out = [{**t, "place": n} for n, t in enumerate(line, 1)]
        out += [{**t, "level": "选做", "late": True} for t in late]
        seen = {(t["key"], t["p"]) for t in out}
        for t in self.tasks:
            if t["账号"] == member and (t["比赛"], t["题号"]) not in seen:
                out.append(self.item(member, t["比赛"], t["题号"], t))
        return out

    # ---------- 对账 ----------

    def errors(self):
        errs, ids = [], [c["id"] for c in self.contests]
        as_of = self.meta["upsolves_as_of"]
        if not (is_day(as_of[:10]) and re.fullmatch(r"( \d\d:\d\d)?", as_of[10:])):
            errs.append("contests.json 的 upsolves_as_of 写成 2026-12-29 01:24 这样")
        rule = self.meta["queue"]
        if not is_day(rule["since"]) or min(rule["now"], rule["drop_after"]) < 1:
            errs.append("contests.json 的 queue：since 写日期，now 和 drop_after 写 1 以上的数")
        if not is_day(self.meta["tasks_since"]):
            errs.append("contests.json 的 tasks_since 写成 2026-12-25 这样")
        if len(set(ids)) != len(ids):
            errs.append("contests.json 里有重复的场次 id")
        for c in self.contests:
            if not is_day(c["date"]) or not c["id"].startswith(c["date"] + "-"):
                errs.append(f"{c['id']}：date 写成 2026-12-27 这样，id 以它开头")
            if not all(isinstance(c[k], int) for k in ("problems", "minutes")):
                errs.append(f"{c['id']}：problems 和 minutes 写数")
            start = c.get("start")
            if start and not (
                re.fullmatch(r"\d\d:[0-5]\d:[0-5]\d", start["at"]) and start["basis"] in BASES[:2]
            ):
                errs.append(f"{c['id']}：start 写 hh:mm:ss 和“确认”或“推断”，没有录屏就写 null")
        authors = set(self.members) | {TEAM, ""}
        sids = [r["提交编号"] for r in self.subs if r["提交编号"]]
        if len(set(sids)) != len(sids):
            errs.append("submissions.csv 里有重复的提交编号")
        for i, r in enumerate(self.subs, 2):
            where = f"submissions.csv 第 {i} 行"
            if r["场次"] not in ids:
                errs.append(f"{where}：场次 {r['场次']} 不在 contests.json 里")
            if r["依据"] not in BASES:
                errs.append(f"{where}：依据只能是 {'、'.join(BASES)}")
            if r["作者"] not in authors:
                errs.append(f"{where}：作者 {r['作者']} 不是队里的账号")
            if (r["作者"] == "") != (r["依据"] == "待确认"):
                errs.append(f"{where}：作者留空时依据写“待确认”，写了作者就标“确认”或“推断”")
            if not re.fullmatch(r"[A-Z][A-Z0-9_]{0,47}", r["结果"]):
                errs.append(f"{where}：结果 {r['结果']} 不像判定缩写")
            if r["错因"] not in ("", *CAUSES):
                errs.append(f"{where}：没有“{r['错因']}”这种错因，只有 {'、'.join(CAUSES)}")
            if r["结果"] not in REJECTED and (r["错因"] or r["反例"] or r["哪一步能拦下"]):
                errs.append(f"{where}：这一发不算被拒，错因、反例、哪一步能拦下都不填")
            try:
                seconds(r["赛时"])
            except ValueError as err:
                errs.append(f"{where}：{err}")
        if errs:
            return errs
        for c in self.contests:
            errs += self.contest_errors(c)
        for i, u in enumerate(self.ups, 2):
            where = f"upsolves.csv 第 {i} 行"
            if u["场次"] not in ids or u["账号"] not in self.members:
                errs.append(f"{where}：场次或账号不认识")
            elif u["题号"] not in self.letters(self.vp[u["场次"][11:]]):
                errs.append(f"{where}：这一场没有 {u['题号']} 题")
            if u["状态"] not in ("已过", "未过") or u["计入个人"] not in ("是", "否"):
                errs.append(f"{where}：状态写“已过”或“未过”，计入个人写“是”或“否”")
            if not (is_day(u["通过日期"]) if u["状态"] == "已过" else u["通过日期"] == ""):
                errs.append(f"{where}：已过的题要有通过日期，写成 2026-12-29 这样，未过的不填")
            if not u["通过前被拒"].isdigit():
                errs.append(f"{where}：通过前被拒要填数字")
            if u["怎么过的"] and not (u["状态"] == "已过" and u["怎么过的"] in HOWS):
                errs.append(f"{where}：怎么过的写 {'、'.join(HOWS)}，过了才填")
        keys = [(u["场次"], u["账号"], u["题号"]) for u in self.ups]
        if len(set(keys)) != len(keys):
            errs.append("upsolves.csv 里同一场、同一账号、同一题出现了两行")
        errs += self.problem_errors()
        return errs or self.task_errors() + self.screen_errors()

    def problem_errors(self):
        errs, seen = [], set()
        for i, r in enumerate(self.problems, 2):
            key, c = (r["比赛"], r["题号"]), self.vp.get(r["比赛"])
            for ok, text in (
                (re.fullmatch("[A-Z]", r["题号"]), f"题号“{r['题号']}”要写一个大写字母"),
                (not c or r["题号"] in self.letters(c), f"这一场没有 {r['题号']} 题"),
                (c or r["场名"], f"{r['比赛']} 没打过，要写场名"),
                (key not in seen, f"{r['比赛']} 的 {r['题号']} 写了两行"),
                (re.fullmatch(r"(https://\S+)?", r["链接"]), "链接要以 https:// 开头"),
                (r["大类"] in ("", *TOPICS), f"大类只有 {'、'.join(TOPICS)}"),
                (r["依据"] in ("", *lists.SOURCES), f"依据只有 {'、'.join(lists.SOURCES)}"),
                (bool(r["大类"]) == bool(r["依据"]), "大类和依据要么都写，要么都空着"),
                (r["档"] in ("", *lists.MEDALS), f"档只有 {'、'.join(lists.MEDALS)}"),
                (re.fullmatch(r"\d*", r["过题队数"]), "过题队数只写数字"),
                (c or not r["过题队数"], "没打过的场没有登记榜单，过题队数空着"),
                (r["赛时停在"] in ("", *STOPS), f"赛时停在只有 {'、'.join(STOPS)}"),
                (c or not r["赛时停在"] + r["思路依据"], "没打过的场，赛时停在和思路都空着"),
                (
                    not r["思路"] or set(r["思路"].split("+")) <= set(self.members),
                    "思路写账号，几个人一起想的用 + 连",
                ),
                (
                    r["思路依据"] in (BASES[:2] if r["思路"] else ("", "待确认")),
                    "写了思路就标“确认”或“推断”，还没问到是谁就写“待确认”",
                ),
            ):
                if not ok:
                    errs.append(f"problems.csv 第 {i} 行：{text}")
            seen.add(key)
        if errs:
            return errs
        for c in self.contests:
            teams = c["boards"][0]["teams"] if c.get("boards") else 0
            for p in self.letters(c):
                r, where = self.problem(c, p), f"problems.csv：{c['id']} 的 {p}，"
                if int(r["过题队数"] or 0) > teams:
                    errs.append(where + "过题队数比榜上的队还多")
                t, stop = self.result(c), r["赛时停在"]
                solved = p in t["solved"]
                sent = any(s["题号"] == p for s in self.rows(c["id"]))
                if stop and (stop == "过了") != solved:
                    errs.append(
                        f"{where}赛时停在写的是“{stop}”，台账里{'过了' if solved else '没过'}"
                    )
                elif stop and t["detailed"] and not solved and (stop == "交了没过") != sent:
                    errs.append(
                        f"{where}赛时停在写的是“{stop}”，台账里{'交过' if sent else '没交过'}"
                    )
        return errs

    def task_errors(self):
        errs, seen = [], set()
        for i, r in enumerate(self.tasks, 2):
            key, c = (r["比赛"], r["题号"]), self.vp.get(r["比赛"])
            mine, slot = (r["账号"], *key), (r["账号"], r["专项"])
            for ok, text in (
                (r["账号"] in self.members, f"账号 {r['账号']} 不是队里的"),
                (key in self.prob, f"problems.csv 里没有 {r['比赛']} 的 {r['题号']}"),
                (mine not in seen, f"{r['账号']} 的 {r['比赛']} {r['题号']} 写了两行"),
                (r["级别"] in LEVELS, f"级别只有 {'、'.join(LEVELS)}"),
                (
                    re.fullmatch(f"(({'|'.join(lists.ROUNDS)}) \\d+)?", r["专项"]),
                    f"专项写成“第一轮 3”，轮次只有 {'、'.join(lists.ROUNDS)}",
                ),
                (not r["专项"] or slot not in seen, f"{r['账号']} 的专项 {r['专项']} 写了两行"),
                (
                    bool(r["专项"]) == (r["级别"] == "专项"),
                    "专项这一格只有级别是专项的写，而且要写",
                ),
                (re.fullmatch(r"([1-9]\d*)?", r["排位"]), "排位写 1、2、3 这样的数，平时空着"),
                (r["排位"] == "" or r["级别"] in ("补题", "专项"), "排进队列的，级别写补题或专项"),
                (r["限时"].isdigit() or not r["限时"], "限时只写分钟数"),
                (r["状态"] in ("", "已过", "未过"), "状态写“已过”或“未过”，没做就空着"),
                (
                    is_day(r["通过日期"]) if r["状态"] == "已过" else r["通过日期"] == "",
                    "已过的题要有通过日期，写成 2026-12-29 这样，别的不填",
                ),
                (r["通过前被拒"].isdigit() or not r["通过前被拒"], "通过前被拒只写数字"),
                (
                    not (c and r["级别"] != "讲题" and r["状态"]),
                    "VP 的题过没过记在 upsolves.csv，这里的状态空着",
                ),
                (
                    not r["怎么过的"] or r["状态"] == "已过" and r["怎么过的"] in HOWS,
                    f"怎么过的写 {'、'.join(HOWS)}，过了才填",
                ),
            ):
                if not ok:
                    errs.append(f"tasks.csv 第 {i} 行：{text}")
            seen |= {mine, slot}
        if errs:
            return errs
        auto, places = {(c["id"][11:], p) for c, p in self.missed()}, {}
        for i, r in enumerate(self.tasks, 2):
            where, key = f"tasks.csv 第 {i} 行", (r["比赛"], r["题号"])
            if r["级别"] == "补题" and not r["排位"] and not (key in auto and cf_number(r["比赛"])):
                errs.append(f"{where}：这道自动排不进队列，想做就填排位，不急就写选做")
            if r["排位"] and self.item(r["账号"], *key, r)["status"] != "过了":
                slot = r["账号"], r["排位"]
                if slot in places:
                    errs.append(f"{where}：和第 {places[slot]} 行排在同一位")
                places.setdefault(slot, i)
        return errs

    def screen_errors(self):
        """录屏问题、问题的叫法、屏幕上开着谁的文件。"""
        errs, count, last = [], {}, {}
        kinds, rules = {k["问题"]: k for k in self.kinds}, self.rules()
        for i, k in enumerate(self.kinds, 2):
            where = f"kinds.csv 第 {i} 行"
            if k["类型"] not in ("问题", "保留"):
                errs.append(f"{where}：类型写“问题”或“保留”")
            if k["守则"] and k["守则"] not in rules:
                errs.append(f"{where}：team/rules.md 里没有守则 {k['守则']}")
        if len(kinds) != len(self.kinds):
            errs.append("kinds.csv 里有重名的问题")
        ids = {c["id"]: c for c in self.contests}
        tables = (("issues.csv", self.issues), ("screen.csv", self.screens))
        for name, i, r in ((name, i, r) for name, rows in tables for i, r in enumerate(rows, 2)):
            where, c = f"{name} 第 {i} 行", ids.get(r["场次"])
            if not c:
                errs.append(f"{where}：场次 {r['场次']} 不在 contests.json 里")
                continue
            try:
                start = seconds(r["赛时起"])
                end = seconds(r["赛时止"]) if r["赛时止"] else start
            except ValueError as err:
                errs.append(f"{where}：{err}")
                continue
            if not last.get((name, c["id"]), 0) <= start <= end <= c["minutes"] * 60:
                errs.append(f"{where}：要按赛时先后排，止不能比起早，也不能超过终场")
            last[name, c["id"]] = start
            if any(p not in self.letters(c) for p in r["题"].split()):
                errs.append(f"{where}：这一场没有 {r['题']} 题")
            if name == "screen.csv":
                if r["谁的文件"] not in ("", *self.members):
                    errs.append(f"{where}：{r['谁的文件']} 不是队里的账号")
                continue
            count[c["id"]] = count.get(c["id"], 0) + 1
            if r["序号"] != str(count[c["id"]]):
                errs.append(f"{where}：序号要从 1 连续排下去")
            if r["问题"] not in kinds:
                errs.append(f"{where}：kinds.csv 里没有“{r['问题']}”。先用已有的叫法，真是新的再加")
            if any(w not in ("", "全队", *self.members) for w in r["涉及"].split("、")):
                errs.append(f"{where}：涉及写账号、“全队”，认不出就空着")
            if not 0 < len(r["经过"]) <= 70:
                errs.append(f"{where}：经过写 1 到 70 个字，现在 {len(r['经过'])} 个")
            if any(e not in EVIDENCE for e in r["依据"].split("、")):
                errs.append(f"{where}：依据只有 {'、'.join(EVIDENCE)}")
            sent = {s["序号"]: s["题号"] for s in self.rows(c["id"])}
            for n in filter(None, r["提交"].split("、")):
                if n not in sent:
                    errs.append(f"{where}：这一场没有第 {n} 发")
                elif r["题"] and sent[n] not in r["题"].split():
                    errs.append(f"{where}：第 {n} 发交的是 {sent[n]}，题那一格写的是 {r['题']}")
        return errs

    def contest_errors(self, c):
        errs, cid, rows, rec = [], c["id"], self.rows(c["id"]), c["recorded"]
        if c["source"] == "manual":
            if rows:
                errs.append(f"{cid}：标了 manual 却有逐条提交")
            split = c["manual"]["members"]
            done = sorted(p for m in split.values() for p in m["solved"])
            if done != sorted(rec["solved"].split()):
                errs.append(f"{cid}：三个人的过题拼起来和登记的过题对不上")
            if (
                sum(m["rejected"] for m in split.values())
                + c["manual"].get("team_only_rejected", 0)
                != rec["rejected"]
            ):
                errs.append(f"{cid}：三个人的被拒加起来和登记的被拒对不上")
            return errs
        if not rows:
            return [f"{cid}：submissions.csv 里没有这一场"]
        if [r["序号"] for r in rows] != [str(i) for i in range(1, len(rows) + 1)]:
            errs.append(f"{cid}：序号要从 1 连续排下去")
        for r in rows:
            if r["题号"] not in self.letters(c):
                errs.append(f"{cid}：第 {r['序号']} 发的题号是 {r['题号']}，这一场没有这道题")
        moments = [seconds(r["赛时"]) for r in rows]
        if moments != sorted(moments):
            errs.append(f"{cid}：赛时没有按先后排")
        t = self.result(c)
        got = {
            "solved": " ".join(t["solved"]),
            "penalty": t["penalty"],
            "rejected": t["rejected"],
            "first_try": t["first_try"],
            "longest_gap": t["gap"],
        }
        for key, value in rec.items():
            if got.get(key) != value:
                errs.append(f"{cid}：{key} 登记的是 {value}，按提交算出来是 {got.get(key)}")
        if sum(t["groups"].values()) != t["total"]:
            errs.append(f"{cid}：提交分组加起来不等于总数")
        return errs

    def notes(self):
        """不算错、但还没做完的地方。"""
        out = []
        for c in self.contests:
            if c["source"] != "submissions":
                continue
            missing = [
                k
                for k in ("solved", "penalty", "rejected", "first_try", "longest_gap")
                if k not in c["recorded"]
            ]
            if missing:
                out.append(
                    f"{c['id']}：recorded 还缺 {'、'.join(missing)}，按提交算出来的数没有和平台榜单核对过"
                )
            pending = sum(r["依据"] == "待确认" for r in self.rows(c["id"]))
            if pending:
                out.append(f"{c['id']}：还有 {pending} 发没认出作者，不并进个人合计")
            if not c.get("boards"):
                out.append(f"{c['id']}：还没有折合名次")
        for c in self.contests:
            rows = {p: self.problem(c, p) for p in self.letters(c)}
            lack = [p for p, r in rows.items() if not r["题名"]]
            if lack:
                out.append(f"{c['id']}：problems.csv 里还缺 {' '.join(lack)}")
            lack = [p for p, r in rows.items() if r["题名"] and not r["大类"]]
            if lack:
                out.append(f"{c['id']}：{' '.join(lack)} 还没有大类")
            lack = [p for p, r in rows.items() if r["思路依据"] == "待确认"]
            if lack:
                out.append(f"{c['id']}：{' '.join(lack)} 的思路还不知道是谁的")
            if not any(r["场次"] == c["id"] for r in self.issues):
                out.append(f"{c['id']}：issues.csv 里还没有这一场的录屏问题")
        return out

    # ---------- 出表 ----------

    def docs(self, c):
        """这一场目录里手写的几份，按 DOCS 的顺序：文件名和叫法。"""
        folder = self.root / "vp" / c["id"]
        return [(name, label) for name, label in DOCS.items() if (folder / name).exists()]

    def doc_links(self, c, prefix=""):
        return "、".join(f"[{label}]({prefix}{name})" for name, label in self.docs(c))

    def board(self, c, index=0):
        boards = c.get("boards") or []
        if index >= len(boards):
            return "—"
        b = boards[index]
        text = f"{b['rank']}/{b['teams']}，前 {percent(b['rank'], b['teams'])}%"
        if len(boards) > 1:
            text = f"{b['name']} {text}"
        return text + (f"，{b['zone']}" if b.get("zone") else "")

    def results_block(self):
        lines = [
            "| 日期 | 比赛 | 过题，按通过先后 | 罚时 | 折合正式榜 | 这一场 |",
            "|---|---|---|---|---|---|",
        ]
        notes = []
        for c in self.contests:
            t = self.result(c)
            links = [f"[事实页](vp/{c['id']}/README.md)", self.doc_links(c, f"vp/{c['id']}/")]
            lines.append(
                f"| {day(c)} | {title(c)} | {len(t['solved'])}/{c['problems']}：{' '.join(t['solved'])} "
                f"| {t['penalty']} | {self.board(c)} | {'、'.join(x for x in links if x)} |"
            )
            extra = "；".join(self.board(c, i) for i in range(1, len(c.get("boards") or [])))
            if extra:
                notes.append(f"{day(c)} 同一套题还有{extra}。")
        return "\n".join(lines + ([""] + notes if notes else []))

    def screen(self, c):
        s = c.get("screen") or {}
        o = s.get("occupancy")
        return (f"{o['minutes']}（{o['problem']}，{o['kind']}）" if o else "—"), s.get(
            "first_board_look"
        ) or "—"

    def metrics_block(self):
        goal = self.meta["targets"]
        lines = [
            "| 场次 | 首交通过 | 被拒（发） | 最长无通过（分钟） | 单题最长占机（分钟） | 第一次看榜 |",
            "|---|---|---|---|---|---|",
            f"| 目标 | {goal['first_try']} | {goal['rejected']} | {goal['longest_gap']} "
            f"| {goal['occupancy']} | {goal['first_board_look']} |",
        ]
        for c in self.contests:
            t = self.result(c)
            occupancy, look = self.screen(c)
            lines.append(
                f"| {day(c)} | {t['first_try']}/{len(t['solved'])} | {t['rejected']} | {gap_text(t)} "
                f"| {occupancy} | {look} |"
            )
        return "\n".join(lines)

    def totals(self, member):
        solved = rejected = first = base = 0
        for c in self.contests:
            w = self.result(c)["who"][member]
            solved += len(w["solved"])
            if self.result(c)["detailed"]:
                rejected += sum(w["rejected"].values())
                first += w["first_try"]
                base += len(w["solved"])
            else:
                rejected += w["rejected"]
        return solved, rejected, first, base, len(self.upsolved(member))

    def confirmed(self, member):
        """只算归属确认过的：主写通过几题，被拒几发。手填的场是确认过才登记的。"""
        pairs = [self.result(c)["who"][member]["sure"] for c in self.contests]
        return sum(a for a, _ in pairs), sum(b for _, b in pairs)

    def team_only(self):
        """只计入团队和还没认出作者的被拒：各有几发，在哪几道题上。"""
        out = {TEAM: [0, []], "": [0, []]}
        for c in self.contests:
            t = self.result(c)
            if t["detailed"]:
                for key, (_, where) in out.items():
                    for p, n in t["who"][key]["rejected"].items():
                        out[key][0] += n
                        where.append(f"{day(c)} 的 {p}" + (f" {n} 发" if n > 1 else ""))
        return out

    def members_block(self):
        lines = [
            "| 账号 | 主写通过（其中确认） | 被拒，发（其中确认） | 一发过 | 赛后补过 |",
            "|---|---|---|---|---|",
        ]
        for m in self.members:
            solved, rejected, first, base, ups = self.totals(m)
            sure = self.confirmed(m)
            lines.append(
                f"| {m} | {solved}（{sure[0]}） | {rejected}（{sure[1]}） | {first}/{base} | {ups} |"
            )
        detailed = sum(self.result(c)["detailed"] for c in self.contests)
        extra = self.team_only()
        notes = ["括号里是 Lucius7 或本人确认过归属的，其余是按写法推断的。"]
        if extra[TEAM][0]:
            notes.append(f"另有 {extra[TEAM][0]} 发被拒只计入团队（{'、'.join(extra[TEAM][1])}）。")
        lost = [(day(c), self.result(c)["who"].get("", blank())["solved"]) for c in self.contests]
        lost = [f"{when} 的 {'、'.join(ps)}" for when, ps in lost if ps]
        if lost:
            notes.append(f"{'，'.join(lost)} 过了，但没认出是谁写的，没有算进来。")
        if extra[""][0]:
            notes.append(f"还有 {extra[''][0]} 发被拒没认出是谁写的（{'、'.join(extra[''][1])}）。")
        notes.append(f"一发过只统计有逐条提交的 {detailed} 场，分母是这几场里主写通过的题数。")
        notes.append(
            f"赛后补过按各人自己账号在 Codeforces 上的赛后提交算，截至 {self.meta['upsolves_as_of']}。"
        )
        notes.append("主写多的人被拒自然多，这张表只看走势。")
        return "\n".join(lines + ["", "".join(notes)])

    def member_cells(self, c, member):
        t, w = self.result(c), self.result(c)["who"][member]
        lost = any(r["依据"] == "待确认" for r in self.rows(c["id"]))
        if t["detailed"]:
            solved = (
                "、".join(
                    f"{p} {hm(t['times'][p])}" + ("（一发过）" if p in t["first_try_list"] else "")
                    for p in w["solved"]
                )
                or "—"
            )
            count = sum(w["rejected"].values())
            rejected = (
                f"{count}：" + "、".join(f"{p} {n}" for p, n in w["rejected"].items())
                if count
                else "—" if lost else "0"
            )
        else:
            solved, rejected = "、".join(w["solved"]) or "—", str(w["rejected"])
        ups = [u for u in self.ups if u["账号"] == member and u["场次"] == c["id"]]
        done = "、".join(
            u["题号"] + ("" if u["计入个人"] == "是" else "（不计）")
            for u in ups
            if u["状态"] == "已过"
        )
        stuck = "、".join(
            f"{u['题号']} 交了 {u['通过前被拒']} 发没过" for u in ups if u["状态"] == "未过"
        )
        return solved, rejected, "；".join(x for x in (done, stuck) if x) or "—"

    def problem_table(self, c):
        """每道题：通过率、大类、赛中停在哪、思路是谁的、三个人各补了没有。做法会剧透，不写在这里。"""
        t, rows = self.result(c), []
        for p in sorted(self.letters(c), key=lambda p: -(self.rate(c, p) or 0)):
            q = self.problem(c, p)
            sent = [r for r in self.rows(c["id"]) if r["题号"] == p]
            wrong = sum(r["结果"] in REJECTED for r in sent)
            if p in t["times"]:
                first = next(r for r in sent if r["结果"] == "AC")
                live = f"{hm(t['times'][p])} {first['作者'] or '作者待确认'}"
                live += f"，被拒 {wrong}" if wrong else ""
            elif p in t["solved"]:
                live = "过了"
            else:
                live = (
                    f"交了 {wrong} 发没过"
                    if wrong
                    else q["赛时停在"] or ("没交" if t["detailed"] else "没过")
                )
            words = []
            for m in self.members:
                s = self.state(c, p, m)
                if s == "up":
                    words.append(f"{self.upsolve(c, p, m)['通过日期'][5:]} 补过")
                else:
                    words.append("" if s == "none" and not self.owes(c, p, m) else STATES[s])
            share = rate_text(self.rate(c, p)) + (f" {self.tier(c, p)}" if self.tier(c, p) else "")
            name = lists.named(f"{p} · {q['题名']}" if q["题名"] else p, q["链接"])
            idea = q["思路依据"]
            if q["思路"]:
                idea = f"{q['思路'].replace('+', '、')}（{idea}）"
            rows.append([name, share, q["大类"], live, idea, *words])
        share = "正式队通过率" if c.get("boards") and c["boards"][0].get("final") else "榜上通过率"
        head = ["题", share, "大类", "赛中", "思路", *self.members]
        if not any(r[4] for r in rows):  # 一道题的思路都没记，就不留这一列
            head, *rows = (r[:4] + r[5:] for r in (head, *rows))
        return lists.table(head, rows)

    def issue_table(self, c):
        """录屏、对话和提交里发现的事，一行一件。"""
        kinds, rows = {k["问题"]: k for k in self.kinds}, []
        for r in self.issues:
            if r["场次"] != c["id"]:
                continue
            kind, span = kinds[r["问题"]], r["赛时起"] + (f"–{r['赛时止']}" if r["赛时止"] else "")
            what = ("做得好：" if kind["类型"] == "保留" else "") + r["问题"]
            rows.append(
                [r["序号"], span, what, kind["守则"], r["题"], r["涉及"], r["经过"], r["代价"]]
            )
        if not rows:
            return "还没有整理。"
        head = ["#", "赛时", "什么事", "守则", "题", "涉及", "经过", "代价"]
        note = f"{c['issues_note']}，空着不代表没有。\n\n" if c.get("issues_note") else ""
        return note + lists.table(head, rows)

    def contest_page(self, c):
        t = self.result(c)
        occupancy, look = self.screen(c)
        boards = "；".join(self.board(c, i) for i in range(len(c.get("boards") or []))) or "—"
        out = [
            f"# {day(c)} · {title(c)}",
            "",
            NOTICE,
            "",
            f"- 日期：{c['date']}，{c['problems']} 题，{c['minutes']} 分钟",
            f"- 成绩：过 {len(t['solved'])} 题（{' '.join(t['solved'])}），罚时 {t['penalty']}",
            f"- 折合正式榜：{boards}",
        ]
        out += [
            f"- 榜单说明：{b['name']}，{b['note']}" for b in c.get("boards") or [] if b.get("note")
        ]
        gap = f"- 首交通过 {t['first_try']}/{len(t['solved'])}，被拒 {t['rejected']} 发，最长无通过（分钟）：{gap_text(t)}"
        if t["span"] and t["solved"]:
            gap += f"（{hm(t['span'][0])} 到 {hm(t['span'][1])}），末次通过到终场 {c['minutes'] - t['times'][t['solved'][-1]]} 分钟"
        out.append(gap)
        out.append(
            f"- 单题最长占机（分钟）：{occupancy}；第一次看榜：{look}"
            + (f"。{c['screen']['note']}" if (c.get("screen") or {}).get("note") else "")
        )
        docs = self.doc_links(c)
        out += [
            "",
            (f"这一场的复盘：{docs}。" if docs else "这一场还没有复盘。")
            + "全部场次在 [上一级](../README.md)。",
            "",
        ]
        out += ["## 每道题", "", self.problem_table(c), ""]
        out += [
            "## 每个人",
            "",
            "| 账号 | 主写通过 | 被拒 | 赛后补过 |",
            "|---|---|---|---|",
        ]
        out += [f"| {m} | " + " | ".join(self.member_cells(c, m)) + " |" for m in self.members]
        lost = sum(r["依据"] == "待确认" for r in self.rows(c["id"]))
        if lost:
            out += ["", f"还有 {lost} 发没认出是谁写的，没有算到谁头上。"]
        out += ["", "## 录屏里发现的", "", self.issue_table(c), "", "## 提交", ""]
        if not t["detailed"]:
            return "\n".join(out + [c["manual"]["basis"], ""])
        cells = ("序号", "赛时", "题号", "结果", "失败测试点", "作者", "依据", "错因", "备注")
        rows = [[r[k] for k in cells] for r in self.rows(c["id"])]
        out.append(
            lists.table(
                ["序号", "赛时", "题", "结果", "测试点", "作者", "依据", "错因", "备注"], rows
            )
        )
        groups = " + ".join(f"{name} {t['groups'][name]}" for name in GROUPS)
        out += [
            "",
            f"对账：{t['total']} 发 = {groups}。作者一栏写“推断”的是按写法认的，"
            "认法见 [team/attribution.md](../../team/attribution.md)。",
            "",
        ]
        return "\n".join(out)

    def summary_page(self):
        out = [
            "# 台账汇总",
            "",
            NOTICE,
            "",
            f"飞行模式到 {self.contests[-1]['date']} 为止打了 {len(self.contests)} 场 VP。"
            "每一场的逐条提交和每个人的明细在 `vp/<场次>/README.md`，口径见 [README.md](README.md)。",
            "",
            "## 成绩",
            "",
            self.results_block().replace("](vp/", "](../vp/"),
            "",
            "## 指标",
            "",
            self.metrics_block(),
            "",
            "## 三个人合计",
            "",
            self.members_block(),
            "",
        ]
        for m in self.members:
            out += [f"## {m}", "", "| 场次 | 主写通过 | 被拒 | 赛后补过 |", "|---|---|---|---|"]
            out += [
                f"| {day(c)} | " + " | ".join(self.member_cells(c, m)) + " |" for c in self.contests
            ]
            out.append("")
        counts = {b: sum(r["依据"] == b for r in self.subs) for b in BASES}
        out += [
            "## 归属有多可靠",
            "",
            f"逐条提交共 {len(self.subs)} 发："
            + "，".join(f"{b} {n} 发" for b, n in counts.items())
            + "。“确认”是 Lucius7 或本人认过的，“推断”是按写法认的。",
            "",
        ]
        return "\n".join(out)

    def outputs(self):
        """所有生成文件：相对路径 -> 应有的内容。手写的页面只换标记之间的部分。"""
        files = {"data/summary.md": self.summary_page()}
        for c in self.contests:
            files[f"vp/{c['id']}/README.md"] = self.contest_page(c)
        results = self.results_block()
        blocks = {
            "README.md": {
                "results": results,
                "metrics": self.metrics_block(),
                "members": self.members_block(),
            },
            "vp/README.md": {"results": results.replace("](vp/", "](")},
            **lists.blocks(self, TOPICS),
        }
        for path, parts in blocks.items():
            text = (self.root / path).read_text(encoding="utf-8")
            for name, block in parts.items():
                begin, end = MARK.format("begin", name), MARK.format("end", name)
                if text.count(begin) != 1 or text.count(end) != 1:
                    raise ValueError(f"{path} 里要有一对标记：{begin} 和 {end}")
                head, rest = text.split(begin)
                text = f"{head}{begin}\n{block}\n{end}{rest.split(end)[1]}"
            files[path] = text
        return files

    def book(self):
        """网页要的全部数据。算好再给，网页只管排版，不重算。"""
        return {
            "members": self.members,
            "asof": self.meta["upsolves_as_of"],
            "targets": self.meta["targets"],
            "topics": TOPICS,
            "causes": CAUSES,
            "rules": self.rules(),
            "totals": {
                m: dict(
                    zip(("solved", "rejected", "first", "base", "ups"), self.totals(m)),
                    sure=self.confirmed(m),
                )
                for m in self.members
            },
            "contests": [self.contest_data(c) for c in self.contests],
            "queue": self.meta["queue"],
            "todo": [{**t, "now": lists.status(t)} for m in self.members for t in self.todo(m)],
        }

    def contest_data(self, c):
        t, cid = self.result(c), c["id"]
        kinds = {k["问题"]: k for k in self.kinds}
        return {
            **{k: c.get(k) for k in ("id", "date", "name", "code", "problems", "minutes")},
            "day": day(c),
            "start": c.get("start"),
            "partial": c.get("issues_note", ""),
            "detailed": t["detailed"],
            **{k: t[k] for k in ("solved", "penalty", "rejected", "first_try", "gap", "span")},
            "boards": [
                {**b, "percent": percent(b["rank"], b["teams"])} for b in c.get("boards") or []
            ],
            "occupancy": (c.get("screen") or {}).get("occupancy"),
            "look": (c.get("screen") or {}).get("first_board_look"),
            "list": [self.problem_data(c, p) for p in self.letters(c)],
            "ups": {
                m: sum(u["题号"] not in t["solved"] for u in self.upsolved(m, cid))
                for m in self.members
            },
            "submissions": [
                {
                    "n": int(r["序号"]),
                    "at": seconds(r["赛时"]),
                    "p": r["题号"],
                    "verdict": r["结果"],
                    "bad": r["结果"] in REJECTED,
                    "test": r["失败测试点"],
                    "who": r["作者"],
                    "basis": r["依据"],
                    "note": r["备注"],
                    "cause": r["错因"],
                    "counter": r["反例"],
                    "guard": r["哪一步能拦下"],
                }
                for r in self.rows(cid)
            ],
            "issues": [
                {
                    "n": int(r["序号"]),
                    "kind": r["问题"],
                    "good": kinds[r["问题"]]["类型"] == "保留",
                    "rule": kinds[r["问题"]]["守则"],
                    "means": kinds[r["问题"]]["什么算"],
                    "from": seconds(r["赛时起"]),
                    "to": seconds(r["赛时止"]) if r["赛时止"] else None,
                    "p": r["题"].split(),
                    "who": (
                        self.members if r["涉及"] == "全队" else re.findall(r"[^、]+", r["涉及"])
                    ),
                    "team": r["涉及"] == "全队",
                    "what": r["经过"],
                    "cost": r["代价"],
                    "next": r["动作"],
                    "basis": r["依据"],
                }
                for r in self.issues
                if r["场次"] == cid
            ],
            "screen": [
                {
                    "from": seconds(r["赛时起"]),
                    # 没写止的是不足 20 秒的一瞥，画出来留 10 秒宽
                    "to": seconds(r["赛时止"]) if r["赛时止"] else seconds(r["赛时起"]) + 10,
                    "what": r["屏幕上是"],
                    "who": r["谁的文件"],
                }
                for r in self.screens
                if r["场次"] == cid
            ],
        }

    def problem_data(self, c, p):
        q, t = self.problem(c, p), self.result(c)
        sent = [r for r in self.rows(c["id"]) if r["题号"] == p]
        first = next((r for r in sent if r["结果"] == "AC"), None)
        rate = self.rate(c, p)
        return {
            "p": p,
            "name": q["题名"],
            "link": q["链接"],
            "topic": q["大类"],
            "kind": q["类型"],
            "rate": rate,
            "share": rate_text(rate) if rate is not None else "",
            "tier": self.tier(c, p),
            "solved": p in t["solved"],
            "at": seconds(first["赛时"]) if first else None,
            "by": first["作者"] if first else "",
            "basis": first["依据"] if first else "",
            "wrong": sum(r["结果"] in REJECTED for r in sent),
            "stop": q["赛时停在"],
            "ideas": [m for m in q["思路"].split("+") if m],
            "ideaBasis": q["思路依据"],
            "learn": q["要会什么"],
            "who": {m: self.state(c, p, m) for m in self.members},
            "due": self.due(c, p),
            "owes": [m for m in self.members if self.owes(c, p, m)],
        }

    def stale(self):
        """不是最新的页面：{相对路径: 应有的内容}。"""
        return {
            path: text
            for path, text in self.outputs().items()
            if not (self.root / path).exists()
            or (self.root / path).read_text(encoding="utf-8") != text
        }


def save_pages(pages, root):
    for path, text in pages.items():
        target = root / path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(text, encoding="utf-8")
        print("已更新", path)


def cmd_check(args):
    ledger = Ledger(args.root)
    errs = ledger.errors()
    if not errs:
        errs = [
            f"{path} 不是最新的，运行 python3 tools/ledger.py render" for path in ledger.stale()
        ]
    for e in errs:
        print("✗", e)
    if not errs:
        print(
            f"台账对得上：{len(ledger.contests)} 场，{len(ledger.subs)} 发逐条提交，生成的页面都是最新的。"
        )
        for note in ledger.notes():
            print("提示：" + note)
    return 1 if errs else 0


def cmd_render(args):
    ledger = Ledger(args.root)
    errs = ledger.errors()
    if errs:
        for e in errs:
            print("✗", e)
        print("台账有对不上的地方，先改好再生成。")
        return 1
    save_pages(ledger.stale(), ledger.root)
    return 0


def cmd_export(args):
    ledger = Ledger(args.root)
    errs = ledger.errors()
    for e in errs:
        print("✗", e, file=sys.stderr)
    if errs:
        print("台账有对不上的地方，网页停在这里，先改好。", file=sys.stderr)
        return 1
    target = ledger.root / "site/src/data/book.json"
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(json.dumps(ledger.book(), ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"网页的数据写好了：{len(ledger.contests)} 场，待办 {len(ledger.tasks)} 条。")
    return 0


def cmd_show(args):
    ledger = Ledger(args.root)
    if args.contest:
        found = [c for c in ledger.contests if c["id"] == args.contest]
        if not found:
            print(
                "没有这一场。可选：" + "、".join(c["id"] for c in ledger.contests), file=sys.stderr
            )
            return 1
        print(ledger.contest_page(found[0]))
    else:
        print(ledger.summary_page())
    return 0


def cmd_add(args):
    """把 cf_pull.py 导出的提交记录并进台账，作者留给人填。"""
    ledger = Ledger(args.root)
    found = [c for c in ledger.contests if c["id"] == args.contest]
    if not found or found[0]["source"] != "submissions":
        print("先在 data/contests.json 里登记这一场，source 写 submissions。")
        return 1
    if ledger.rows(args.contest):
        print("这一场已经在台账里了。要重来，先手动删掉 submissions.csv 里这一场的行。")
        return 1
    pulled = read_table(
        Path(args.csv), ["序号", "赛时", "题号", "结果", "失败测试点", "作者", "提交编号"]
    )
    new = []
    for r in sorted(pulled, key=lambda r: int(r["序号"])):
        seconds(r["赛时"])
        author = ledger.now(r["作者"])
        new.append(
            {
                "场次": args.contest,
                "序号": str(len(new) + 1),
                "赛时": r["赛时"],
                "题号": r["题号"],
                "结果": r["结果"],
                "失败测试点": r["失败测试点"],
                "提交编号": r["提交编号"],
                "作者": author if author in ledger.members else "",
                "依据": "待确认",
                **dict.fromkeys(("备注", "错因", "反例", "哪一步能拦下"), ""),
            }
        )
    if any(r["赛时"].count(":") < 2 for r in new):
        print("提示：这份记录的赛时没有秒，是旧版 cf_pull.py 导出的。罚时不受影响。")
    write_table(ledger.root / "data/submissions.csv", SUBS, ledger.subs + new)
    t = tally(new, ledger.members)
    print(
        f"已并入 {len(new)} 发。按提交算：过题 {' '.join(t['solved']) or '无'}，罚时 {t['penalty']}，"
        f"被拒 {t['rejected']}，首交通过 {t['first_try']}/{len(t['solved'])}，最长无通过 {t['gap']} 分钟。"
    )
    print(
        "接下来：在 submissions.csv 里填作者和依据；把上面的数和平台榜单核对后写进 contests.json 的 recorded；"
        "再运行 render 和 check。"
    )
    return 0


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", default=ROOT, help=argparse.SUPPRESS)
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser(
        "check", help="对账：重算成绩，和登记的数比，检查生成的页面是不是最新"
    ).set_defaults(run=cmd_check)
    sub.add_parser(
        "render", help="重新生成成绩表、汇总、每场的事实页、补题清单、题单和题型表"
    ).set_defaults(run=cmd_render)
    sub.add_parser("export", help="给网页导出数据，生成网页时自动跑").set_defaults(run=cmd_export)
    show = sub.add_parser("show", help="打印汇总；带场次 id 时打印那一场")
    show.add_argument("contest", nargs="?")
    show.set_defaults(run=cmd_show)
    add = sub.add_parser("add", help="把 cf_pull.py 导出的 提交记录.csv 并进台账")
    add.add_argument("contest")
    add.add_argument("csv")
    add.set_defaults(run=cmd_add)
    args = parser.parse_args(argv)
    try:
        return args.run(args)
    except (OSError, ValueError, KeyError, json.JSONDecodeError) as err:
        print(f"台账读不了：{err}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
