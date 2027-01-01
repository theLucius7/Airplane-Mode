#!/usr/bin/env python3
"""飞行模式的 VP 台账。

从 data/ 的逐条提交重算每场成绩，和登记的数字对账，生成 README 的成绩表、
data/summary.md 和 vp/<场次>/README.md。数字只在 data/ 里改，别的地方都由这里生成。
"""

import argparse
import csv
import json
from pathlib import Path
import re
import sys

import texdoc

ROOT = Path(__file__).resolve().parents[1]
REJECTED = {"WA", "TLE", "MLE", "RE", "PE", "ILE"}
SUBS = ["场次", "序号", "赛时", "题号", "结果", "失败测试点", "提交编号", "作者", "依据", "备注"]
UPS = ["场次", "账号", "题号", "状态", "通过日期", "通过前被拒", "计入个人", "备注"]
PULLED = ["账号", "题号", "状态", "通过日期", "通过前被拒"]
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
        self.ups = read_table(self.root / "data/upsolves.csv", UPS)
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
        for i, u in enumerate(self.ups, 2):
            where = f"upsolves.csv 第 {i} 行"
            if u["场次"] not in ids or u["账号"] not in self.members:
                errs.append(f"{where}：场次或账号不认识")
            if u["状态"] not in ("已过", "未过") or u["计入个人"] not in ("是", "否"):
                errs.append(f"{where}：状态写“已过”或“未过”，计入个人写“是”或“否”")
            if (u["状态"] == "已过") != bool(re.fullmatch(r"\d{4}-\d\d-\d\d", u["通过日期"])):
                errs.append(f"{where}：已过的题要有通过日期，未过的不填")
            if not u["通过前被拒"].isdigit():
                errs.append(f"{where}：通过前被拒要填数字")
        keys = [(u["场次"], u["账号"], u["题号"]) for u in self.ups]
        if len(set(keys)) != len(keys):
            errs.append("upsolves.csv 里同一场、同一账号、同一题出现了两行")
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
                else "0"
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
        out += ["", "## 提交", ""]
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
        # 首页和 vp/ 的首页是手写的，只换标记之间的表。vp/ 里的链接少一层目录。
        for path, cut in (("README.md", ""), ("vp/README.md", "vp/")):
            page = self.root / path
            if not page.exists():
                continue
            text = page.read_text(encoding="utf-8")
            for name, block in blocks.items():
                begin, end = MARK.format("begin", name), MARK.format("end", name)
                if begin in text and end in text:
                    head, rest = text.split(begin, 1)
                    block = block.replace("](vp/", "](") if cut else block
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


def cmd_upsolves(args):
    """用 cf_pull.py 导出的赛后练习刷新一场的补题记录，保留手填的“计入个人”和备注。"""
    ledger = Ledger(args.root)
    if args.contest not in [c["id"] for c in ledger.contests]:
        print("没有这一场。")
        return 1
    old = {(u["账号"], u["题号"]): u for u in ledger.ups if u["场次"] == args.contest}
    new = []
    for r in read_table(Path(args.csv), PULLED):
        r["账号"] = ledger.now(r["账号"])
        if r["账号"] not in ledger.members:
            continue
        kept = old.get((r["账号"], r["题号"]), {})
        new.append(
            {
                "场次": args.contest,
                **{k: r[k] for k in PULLED},
                "计入个人": kept.get("计入个人", "是"),
                "备注": kept.get("备注", ""),
            }
        )
    rows, done = [], False
    for u in ledger.ups:
        if u["场次"] != args.contest:
            rows.append(u)
        elif not done:
            rows, done = rows + new, True
    write_table(ledger.root / "data/upsolves.csv", UPS, rows if done else rows + new)
    print(
        f"{args.contest} 的补题记录已刷新：{len(new)} 行。把 contests.json 的 upsolves_as_of 改成今天，再运行 render。"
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
        "render", help="重新生成 README 的表、data/summary.md 和每场的事实页"
    ).set_defaults(run=cmd_render)
    show = sub.add_parser("show", help="打印汇总；带场次 id 时打印那一场")
    show.add_argument("contest", nargs="?")
    show.add_argument("--head", action="store_true", help="打印这一场复盘开头的那一行数字")
    show.set_defaults(run=cmd_show)
    add = sub.add_parser("add", help="把 cf_pull.py 导出的 提交记录.csv 并进台账")
    add.add_argument("contest")
    add.add_argument("csv")
    add.set_defaults(run=cmd_add)
    ups = sub.add_parser("upsolves", help="用 cf_pull.py 导出的 赛后练习.csv 刷新一场的补题记录")
    ups.add_argument("contest")
    ups.add_argument("csv")
    ups.set_defaults(run=cmd_upsolves)
    args = parser.parse_args(argv)
    try:
        return args.run(args)
    except (OSError, ValueError, KeyError, json.JSONDecodeError) as err:
        print(f"台账读不了：{err}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
