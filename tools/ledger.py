#!/usr/bin/env python3
"""飞行模式的 VP 台账。

从 data/ 的逐条提交重算每场成绩，和登记的数字对账，排出每个人的补题队列，生成 README 的成绩表、
data/summary.md、vp/<场次>/README.md 和 training/ 里的补题清单。数字只在 data/ 里改，别的地方都由这里生成。
"""

import argparse
import csv
import json
from pathlib import Path
import re
import sys

import cf_pull
import drill
import texdoc

ROOT = Path(__file__).resolve().parents[1]
REJECTED = {"WA", "TLE", "MLE", "RE", "PE", "ILE"}
SUBS = ["场次", "序号", "赛时", "题号", "结果", "失败测试点", "提交编号", "作者", "依据", "备注"]
PROBS = "场次 题号 题名 大类 要会什么 过题队数 正式队数 赛时停在 思路 思路依据 链接".split()
UPS = "场次 账号 题号 状态 通过日期 通过前被拒 计入个人 排位 怎么过的 备注".split()
DRILL = "专项"  # 专项题不属于哪一场，“场次”一列写这个
KINDS = (  # 和 training/drills/types.md 的 11 个大类一致
    "贪心与结论 图论与搜索 树 数据结构 动态规划 计数与概率 "
    "数论与数学 字符串 构造与交互 枚举与模拟 几何"
).split()
STOPS = ("没读", "读了没写", "写了没交", "交了没过", "过了")
HOWS = ("独立", "看提示", "看题解")
CODEFORCES = re.compile(r"(CF|Gym) (\d+)")
BASES = ("确认", "推断", "待确认")
TEAM = "团队"
GROUPS = ("首次通过", "被拒", "编译错误", "过题后再交", "其他")
NOTICE = (
    "<!-- 本页由 tools/ledger.py 生成。要改数字，改 data/ 里的台账，"
    "再运行 python3 tools/ledger.py render。 -->"
)
MARK = "<!-- ledger:{} {} -->"


def read_table(path, header):
    with path.open(encoding="utf-8-sig", newline="") as f:
        rows = [r for r in csv.reader(f) if any(cell.strip() for cell in r)]
    if not rows or rows[0][: len(header)] != header:
        raise ValueError(f"{path.name} 的表头应以 {'、'.join(header)} 开头")
    return [dict(zip(header, [cell.strip() for cell in r] + [""] * len(header))) for r in rows[1:]]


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


def hm(minute):
    return f"{minute // 60}:{minute % 60:02d}"


def percent(rank, teams):
    return (200 * rank + teams) // (2 * teams)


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
        self.subs = read_table(self.root / "data/submissions.csv", SUBS)
        self.probs = read_table(self.root / "data/problems.csv", PROBS)
        self.ups = read_table(self.root / "data/upsolves.csv", UPS)
        self.contest = {c["id"]: c for c in self.contests}
        self.problem = {(r["场次"], r["题号"]): r for r in self.probs}
        self.up = {(u["场次"], u["账号"], u["题号"]): u for u in self.ups}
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
            and u["场次"] != DRILL
            and cid in (None, u["场次"])
        ]

    # ---------- 补题 ----------

    def url(self, r):
        """题面的地址。Codeforces 上的场按比赛编号拼，别处的题写在“链接”一列。"""
        m = CODEFORCES.fullmatch(self.contest.get(r["场次"], {}).get("code", ""))
        if r["链接"] or not m:
            return r["链接"]
        kind = "contest" if m[1] == "CF" else "gym"
        return f"https://codeforces.com/{kind}/{m[2]}/problem/{r['题号']}"

    def linked(self, r, text):
        return f"[{text}]({self.url(r)})" if self.url(r) else text

    def label(self, r):
        """一道题平时的叫法，比如 12-15 A。专项题的题号里已经有场次。"""
        return r["题号"] if r["场次"] == DRILL else f"{r['场次'][5:10]} {r['题号']}"

    def state(self, member, r):
        """这个人在这道题上到哪了：还欠不欠，和一句话。"""
        u = self.up.get((r["场次"], member, r["题号"]))
        if not u:  # 没有行：Codeforces 上的是没交，别处的查不到
            return (True, "没交") if "codeforces.com" in self.url(r) else (False, "没记录")
        if u["状态"] == "没交":
            return True, "没交"
        if u["状态"] == "未过":
            return True, f"交了 {u['通过前被拒']} 发没过"
        if u["计入个人"] == "否":
            return True, "过了不计入，要自己重写"
        text = "一发过" if u["通过前被拒"] == "0" else f"被拒 {u['通过前被拒']} 发后过"
        return False, f"{u['通过日期'][5:]} {text}" + (
            f"，{u['怎么过的']}" if u["怎么过的"] else ""
        )

    def middles(self):
        """赛时没过的中档题，也就是正式队通过率 5% 到 50% 的，从高到低。"""
        rows = []
        for r in self.probs:
            if r["过题队数"] and r["赛时停在"] != "过了":
                share = int(r["过题队数"]) / int(r["正式队数"])
                if 0.05 <= share < 0.5:
                    rows.append((-share, len(rows), r))
        return [r for _, _, r in sorted(rows, key=lambda x: x[:2])]

    def queue(self, member):
        """这个人的补题队列，前几道就是现在做的；后面一份是放了几场没动、降为选做的。

        没过的中档题按通过率排。填了排位的插到那个位置，放多久都不降。
        """
        rule, line, late = self.meta["queue"], [], []
        fixed = [u for u in self.ups if u["账号"] == member and u["排位"] and u["状态"] != "已过"]
        fixed = [(int(u["排位"]), self.problem[u["场次"], u["题号"]]) for u in fixed]
        for r in self.middles():
            if self.state(member, r)[0] and r not in [x for _, x in fixed]:
                since = max(rule["since"], self.contest[r["场次"]]["date"])
                waited = sum(c["date"] > since for c in self.contests)
                (line if waited < rule["drop_after"] else late).append(r)
        for place, r in sorted(fixed, key=lambda x: x[0]):
            line.insert(place - 1, r)
        return line, late

    # ---------- 对账 ----------

    def errors(self):
        errs, ids = [], [c["id"] for c in self.contests]
        if len(set(ids)) != len(ids):
            errs.append("contests.json 里有重复的场次 id")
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
            try:
                seconds(r["赛时"])
            except ValueError as err:
                errs.append(f"{where}：{err}")
        if errs:
            return errs
        for c in self.contests:
            errs += self.contest_errors(c)
        return errs + self.problem_errors() + self.upsolve_errors()

    def problem_errors(self):
        errs, listed = [], [r["场次"] for r in self.probs]
        for i, r in enumerate(self.probs, 2):
            say = []
            if r["大类"] and r["大类"] not in KINDS:
                say.append(f"大类写 {'、'.join(KINDS)}，归不进去就空着")
            if r["赛时停在"] and r["赛时停在"] not in STOPS:
                say.append(f"赛时停在写 {'、'.join(STOPS)}，不知道就空着")
            who = r["思路"].split("+") if r["思路"] else []
            if set(who) - set(self.members):
                say.append("思路写账号，几个人一起想的用 + 连")
            if r["思路依据"] not in (("确认", "推断") if who else ("", "待确认")):
                say.append("写了思路就标“确认”或“推断”，还没问到是谁就写“待确认”")
            if r["场次"] in self.contest:
                say += self.stop_errors(r)
            elif r["场次"] != DRILL:
                say.append(f"场次 {r['场次']} 不在 contests.json 里，专项题写“{DRILL}”")
            elif not r["链接"].startswith("https://"):
                say.append("专项题要有题面的链接")
            errs += [f"problems.csv 第 {i} 行：{x}" for x in say]
        if len(self.problem) != len(self.probs):
            errs.append("problems.csv 里同一场的同一道题出现了两行")
        for c in self.contests:
            n = listed.count(c["id"])
            if n not in (0, c["problems"]):
                errs.append(f"{c['id']}：problems.csv 里有 {n} 道题，登记的是 {c['problems']} 道")
        return errs

    def stop_errors(self, r):
        """一道赛题的队数和“赛时停在”，要和榜单、逐条提交对得上。"""
        errs, c = [], self.contest[r["场次"]]
        teams = (c.get("boards") or [{}])[0].get("teams")
        if teams and r["正式队数"] != str(teams):
            errs.append(f"正式队数要和 contests.json 里第一张榜的 {teams} 一样")
        if r["过题队数"] and not r["过题队数"].isdigit():
            errs.append("过题队数填数字，不知道就空着")
        elif r["过题队数"] and int(r["过题队数"]) > int(r["正式队数"] or 0):
            errs.append("过题队数比正式队数还多")
        t, stop = self.result(c), r["赛时停在"]
        solved = r["题号"] in t["solved"]
        sent = any(s["题号"] == r["题号"] for s in self.rows(c["id"]))
        if (stop == "过了") != solved:
            errs.append(f"赛时停在写的是“{stop}”，台账里这道题{'过了' if solved else '没过'}")
        elif t["detailed"] and not solved and (stop == "交了没过") != sent:
            errs.append(f"赛时停在写的是“{stop}”，台账里这道题{'交过' if sent else '没有提交'}")
        return errs

    def upsolve_errors(self):
        errs, places, listed = [], [], {r["场次"] for r in self.probs}
        for i, u in enumerate(self.ups, 2):
            say, sent, done = [], u["状态"] != "没交", u["状态"] == "已过"
            if u["账号"] not in self.members or u["场次"] not in [*self.contest, DRILL]:
                say.append("场次或账号不认识")
            elif (u["场次"], u["题号"]) not in self.problem and (u["场次"] in listed or u["排位"]):
                say.append("problems.csv 里没有这道题")
            if u["状态"] not in ("已过", "未过", "没交"):
                say.append("状态写“已过”“未过”或“没交”")
            if u["计入个人"] not in (("是", "否") if sent else ("",)):
                say.append("交过的题计入个人写“是”或“否”，没交的不填")
            if done != bool(re.fullmatch(r"\d{4}-\d\d-\d\d", u["通过日期"])):
                say.append("已过的题要有通过日期，没过的不填")
            if sent != u["通过前被拒"].isdigit():
                say.append("通过前被拒要填数字，没交的不填")
            if u["怎么过的"] and not (done and u["怎么过的"] in HOWS):
                say.append(f"怎么过的写 {'、'.join(HOWS)}，过了才填")
            if u["排位"] and not re.fullmatch(r"[1-9]\d*", u["排位"]):
                say.append("排位写 1、2、3 这样的数，平时空着")
            if u["排位"] and not done:
                places.append((u["账号"], u["排位"]))
            errs += [f"upsolves.csv 第 {i} 行：{x}" for x in say]
        if len(self.up) != len(self.ups):
            errs.append("upsolves.csv 里同一场、同一账号、同一题出现了两行")
        if len(set(places)) != len(places):
            errs.append("upsolves.csv 里同一个人有两道没过的题排在同一位")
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
            rows = [r for r in self.probs if r["场次"] == c["id"]]
            unsure = [r["题号"] for r in rows if r["思路依据"] == "待确认"]
            if not rows:
                out.append(f"{c['id']}：problems.csv 里还没有这一场的题，补题清单没算上它")
            if unsure:
                out.append(f"{c['id']}：{'、'.join(unsure)} 的思路还不知道是谁的")
        for m in self.members:
            if not any(r["场次"] == DRILL for r in self.queue(m)[0]):
                out.append(f"{m} 手上没有专项题，从 training/drills/README.md 里挑一道排上")
        return out

    # ---------- 出表 ----------

    def score_head(self, c):
        """复盘开头那一行数字：过题、罚时、首交通过、最长无通过。照台账算，缺的写“—”。"""
        t = self.result(c)
        passed = len(t["solved"])
        for value in (c["problems"], t["penalty"], t["first_try"], t["gap"]):
            if value is not None and (type(value) is not int or value < 0):
                raise ValueError("开头的四项数字应为非负整数，缺失项用 null")
        total = c["problems"] if c["problems"] is not None else "—"
        penalty = t["penalty"] if t["penalty"] is not None else "—"
        first = f"{t['first_try']}/{passed}" if passed and t["first_try"] is not None else "—"
        gap = gap_text(t) if not passed or t["gap"] is not None else "—"
        gap = f"{gap} 分钟" if str(gap).isdigit() else gap
        return f"{passed}/{total} · 罚时 {penalty} · 首交通过 {first} · 最长无通过 {gap}"

    def docs(self, c):
        """这一场目录里手写的成果：文件名，和标题最后一段（“VP 复盘”“题解”）。复盘排在前面。

        成果是 tex：只算能单独编译的那几份，图和被读进去的片段不算。Markdown 的页面也认。
        """
        out = []
        folder = self.root / "vp" / c["id"]
        for path in sorted(folder.glob("*.*"), key=lambda p: (p.stem != "review", p.name)):
            if path.suffix == ".tex":
                text = path.read_text(encoding="utf-8")
                if not texdoc.is_document(text):
                    continue
                name = texdoc.title(text)
            elif path.suffix == ".md" and path.name != "README.md":
                name = path.read_text(encoding="utf-8").split("\n", 1)[0].lstrip("# ")
            else:
                continue
            out.append((path.name, name.split(" · ")[-1].strip() or path.stem))
        return out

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

    def rate(self, r):
        """正式队通过率，写成百分数。专项题和查不到的写明。"""
        if not r["过题队数"]:
            return "专项" if r["场次"] == DRILL else "—"
        return f"{percent(int(r['过题队数']), int(r['正式队数']))}%"

    def queue_block(self):
        """训练情况总览的补题清单：每人现在做的几道，没过的中档题各人到哪了，每场补了几道新题。"""
        now, names = self.meta["queue"]["now"], " | ".join(self.members)
        lines = {m: self.queue(m)[0] for m in self.members}
        out = ["**现在做**", "", f"| | {names} |", "|---" * (1 + len(lines)) + "|"]
        for i in range(now):
            cells = [
                (
                    f"{self.linked(line[i], self.label(line[i]))}，{self.rate(line[i])}"
                    if i < len(line)
                    else "—"
                )
                for line in lines.values()
            ]
            out.append(f"| 第 {i + 1} 道 | {' | '.join(cells)} |")
        left = [f"{sum(r['场次'] != DRILL for r in line)} 道" for line in lines.values()]
        out.append(f"| 中档题还差 | {' | '.join(left)} |")
        out += ["", "**没过的中档题**，加粗的是现在做的", ""]
        out += [f"| 题 | 正式队通过 | 要会什么 | {names} |", "|---" * (3 + len(lines)) + "|"]
        for r in self.middles():
            cells = [self.linked(r, self.label(r)), self.rate(r), r["要会什么"]]
            for m, line in lines.items():
                text = self.state(m, r)[1]
                cells.append(f"**{text}**" if r in line[:now] else text)
            out.append(f"| {' | '.join(cells)} |")
        out += ["", "**每场补了几道新题**，约定是每人各补 2 道", ""]
        out += [f"| 场次 | 赛时过题 | {names} |", "|---" * (2 + len(lines)) + "|"]
        for c in self.contests:
            solved = self.result(c)["solved"]
            cells = [day(c), f"{len(solved)}/{c['problems']}"]
            for m in lines:
                new = [u["题号"] for u in self.upsolved(m, c["id"]) if u["题号"] not in solved]
                none = "0" if CODEFORCES.fullmatch(c["code"]) else "没记录"
                cells.append(f"{len(new)}：{'、'.join(new)}" if new else none)
            out.append(f"| {' | '.join(cells)} |")
        return "\n".join([*out, "", f"补题记录截至 {self.meta['upsolves_as_of']}。"])

    def member_block(self, member):
        """每个人那一页的补题队列。"""
        (line, late), now = self.queue(member), self.meta["queue"]["now"]
        out = ["| # | 题 | 正式队通过 | 要会什么 | 到哪了 |", "|---|---|---|---|---|"]
        for i, r in enumerate(line[:now], 1):
            title = self.linked(r, f"{self.label(r)} · {r['题名']}")
            out.append(
                f"| {i} | {title} | {self.rate(r)} | {r['要会什么']} | {self.state(member, r)[1]} |"
            )
        for head, rest in (("做完一道就补上下一道", line[now:]), ("放久了，降为选做", late)):
            if rest:
                items = [f"{self.linked(r, self.label(r))}（{self.rate(r)}）" for r in rest]
                out += ["", f"{head}：{'、'.join(items)}。"]
        return "\n".join([*out, "", f"补题记录截至 {self.meta['upsolves_as_of']}。"])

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
        """这一场的每道题：多少队过了，赛时停在哪，谁写的，谁先想到的，赛后谁补了。"""
        rows, t = [r for r in self.probs if r["场次"] == c["id"]], self.result(c)
        if not rows:
            return []
        out = [
            "## 每道题",
            "",
            "| 题 | 大类 | 正式队通过 | 赛时停在 | 思路 | 赛后 |",
            "|---" * 6 + "|",
        ]
        for r in rows:
            p, idea = r["题号"], r["思路依据"] or "—"
            if r["思路"]:
                idea = f"{r['思路'].replace('+', '、')}（{r['思路依据']}）"
            stop = r["赛时停在"] or "—"
            stop += "".join(f"，{m} 写的" for m in self.members if p in t["who"][m]["solved"])
            after = [
                f"{m} {self.state(m, r)[1]}" for m in self.members if (c["id"], m, p) in self.up
            ]
            none = "—" if p in t["solved"] else self.state(self.members[0], r)[1]
            title = self.linked(r, f"{p} · {r['题名']}")
            cells = [title, r["大类"] or "—", self.rate(r), stop, idea, "；".join(after) or none]
            out.append(f"| {' | '.join(cells)} |")
        return [*out, "", "每一列的意思见 [data/README.md](../../data/README.md#problemscsv)。", ""]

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
        if t["detailed"]:
            out += ["<!-- web:timeline -->", ""]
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
        out += ["", *self.problem_table(c), "## 提交", ""]
        if not t["detailed"]:
            return "\n".join(out + [c["manual"]["basis"], ""])
        out += [
            "| 序号 | 赛时 | 题 | 结果 | 测试点 | 作者 | 依据 | 备注 |",
            "|---|---|---|---|---|---|---|---|",
        ]
        out += [
            f"| {r['序号']} | {r['赛时']} | {r['题号']} | {r['结果']} | {r['失败测试点'] or '—'} "
            f"| {r['作者'] or '—'} | {r['依据']} | {r['备注'] or '—'} |"
            for r in self.rows(c["id"])
        ]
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
        """所有生成文件：相对路径 -> 应有的内容。README 只换标记之间的部分。"""
        files = {"data/summary.md": self.summary_page()}
        for c in self.contests:
            files[f"vp/{c['id']}/README.md"] = self.contest_page(c)
        blocks = {
            "results": self.results_block(),
            "metrics": self.metrics_block(),
            "members": self.members_block(),
        }
        # 这几页是手写的，只换标记之间的部分。vp/ 里的链接少一层目录。
        pages = {
            "README.md": blocks,
            "vp/README.md": {k: b.replace("](vp/", "](") for k, b in blocks.items()},
            "training/README.md": {"queue": self.queue_block()},
        }
        pages.update(
            (f"training/{m.lower()}.md", {"queue": self.member_block(m)}) for m in self.members
        )
        for path, blocks in pages.items():
            page = self.root / path
            if not page.exists():
                continue
            text = page.read_text(encoding="utf-8")
            for name, block in blocks.items():
                begin, end = MARK.format("begin", name), MARK.format("end", name)
                if begin in text and end in text:
                    head, rest = text.split(begin, 1)
                    text = f"{head}{begin}\n{block}\n{end}{rest.split(end, 1)[1]}"
            files[path] = text
        return files

    def stale(self):
        return [
            path
            for path, text in self.outputs().items()
            if not (self.root / path).exists()
            or (self.root / path).read_text(encoding="utf-8") != text
        ]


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
    for path, text in ledger.outputs().items():
        target = ledger.root / path
        if not target.exists() or target.read_text(encoding="utf-8") != text:
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(text, encoding="utf-8")
            print("已更新", path)
    return 0


def cmd_show(args):
    ledger = Ledger(args.root)
    if args.head and not args.contest:
        print("开头的数字要指定场次，运行 show <场次 id> --head。", file=sys.stderr)
        return 1
    if args.contest:
        found = [c for c in ledger.contests if c["id"] == args.contest]
        if not found:
            print(
                "没有这一场。可选：" + "、".join(c["id"] for c in ledger.contests), file=sys.stderr
            )
            return 1
        if args.head:
            errors = ledger.errors()
            if errors:
                print("先运行 python3 tools/ledger.py check 处理台账差异。", file=sys.stderr)
                return 1
            print(ledger.score_head(found[0]))
        else:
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
                "备注": "",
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


def pull(ledger):
    """从 Codeforces 取三个人的公开提交，理出每道题的赛后记录：(场次, 账号, 题号) -> 状态、日期、被拒。"""
    rooms, drills, out = {}, {}, {}
    for c in ledger.contests:
        if m := CODEFORCES.fullmatch(c["code"]):
            rooms[int(m[2])] = c["id"]
    for r in ledger.probs:
        if r["场次"] == DRILL and (m := drill.GYM.fullmatch(r["链接"])):
            drills[int(m[1]), m[2]] = r["题号"]
    for member in ledger.members:
        piles = {}
        for s in sorted(cf_pull.of_user("user.status", member), key=lambda s: s["id"]):
            room, p = s.get("contestId"), s["problem"]["index"]
            if room in rooms:
                piles.setdefault((rooms[room], p), []).append(s)
            elif (room, p) in drills and cf_pull.day(s) >= drill.START:
                piles.setdefault((DRILL, drills[room, p]), []).append(s)
        for (cid, p), subs in piles.items():
            u = ledger.up.get((cid, member, p))
            if cid == DRILL and not u:
                continue  # 专项题只记排给这个人的
            if u and u["计入个人"] == "否":  # 那一次不算，只看后来交的
                subs = [s for s in subs if cf_pull.day(s) > u["通过日期"]]
            ok, bad = cf_pull.tried(subs)
            if ok or bad:
                wrong = str(sum(bad.values()))
                out[cid, member, p] = ("已过" if ok else "未过", "".join(ok.values()), wrong)
    return out


def cmd_upsolves(args):
    """刷新全部场次和专项题的补题记录。过了的行不再动，手填的列和这次没拉到的行都留着。"""
    ledger = Ledger(args.root)
    rows = dict(ledger.up)
    try:
        pulled = pull(ledger)
    except RuntimeError as err:
        print(f"没有刷新：{err}", file=sys.stderr)
        return 1
    for (cid, member, p), (state, when, wrong) in pulled.items():
        u = rows.get((cid, member, p), {})
        name = f"{member} 的 {ledger.label({'场次': cid, '题号': p})}"
        if u.get("状态") == "已过":
            if u["计入个人"] == "否" and when:
                print(
                    f"{name}：{when} 又过了一次，之前被拒 {wrong} 发。是自己写的，就把这一行的"
                    "日期和被拒改成这一次的，计入个人改成“是”，备注也跟着改。"
                )
            continue
        new = {**dict.fromkeys(UPS, ""), **u, "计入个人": u.get("计入个人") or "是"}
        new.update(zip(UPS, (cid, member, p, state, when, wrong)))
        if new != u:
            rows[cid, member, p] = new
            print(f"{name}：{when + ' 过了' if when else '还没过'}，被拒 {wrong} 发")
    order = [*ledger.contest, DRILL]
    table = sorted(
        rows.values(),
        key=lambda u: (order.index(u["场次"]), ledger.members.index(u["账号"]), u["题号"]),
    )
    write_table(ledger.root / "data/upsolves.csv", UPS, table)
    path, today = ledger.root / "data/contests.json", cf_pull.day()
    text = path.read_text(encoding="utf-8")
    text = re.sub(r'("upsolves_as_of": ")[^"]*', rf"\g<1>{today}", text, count=1)
    path.write_text(text, encoding="utf-8")
    print(f"补题记录刷新到 {today}，一共 {len(table)} 行。再运行 render 和 check。")
    return 0


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", default=ROOT, help=argparse.SUPPRESS)
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser(
        "check", help="对账：重算成绩，和登记的数比，检查生成的页面是不是最新"
    ).set_defaults(run=cmd_check)
    sub.add_parser(
        "render", help="重新生成 README 的表、data/summary.md、每场的事实页和补题清单"
    ).set_defaults(run=cmd_render)
    show = sub.add_parser("show", help="打印汇总；带场次 id 时打印那一场")
    show.add_argument("contest", nargs="?")
    show.add_argument("--head", action="store_true", help="打印这一场复盘开头的那一行数字")
    show.set_defaults(run=cmd_show)
    add = sub.add_parser("add", help="把 cf_pull.py 导出的 提交记录.csv 并进台账")
    add.add_argument("contest")
    add.add_argument("csv")
    add.set_defaults(run=cmd_add)
    sub.add_parser(
        "upsolves", help="从 Codeforces 拉三个人的公开记录，刷新全部场次和专项题的补题记录"
    ).set_defaults(run=cmd_upsolves)
    args = parser.parse_args(argv)
    try:
        return args.run(args)
    except (OSError, ValueError, KeyError, json.JSONDecodeError) as err:
        print(f"台账读不了：{err}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
