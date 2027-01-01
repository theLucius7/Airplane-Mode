#!/usr/bin/env python3
"""给 site/ 的网页取数：把台账算好的成绩、题目和补题整理成一份 JSON，打印出来。

只读，不改任何文件。网页只管排版，不自己算分，也不自己排补题队列。数字要改，改 data/ 里的台账。
"""

import datetime
import json
import re

import ledger

DRILLS = "training/drills/README.md"
DRILL_ROW = re.compile(r"\| \d+ \| \[([^\]]+) · ([^\]]+)\]\(([^)]+)\) \| (\S) \| (.*) \|")


def contest_url(c):
    m = ledger.CODEFORCES.fullmatch(c.get("code", ""))
    return f"https://codeforces.com/{'contest' if m[1] == 'CF' else 'gym'}/{m[2]}" if m else ""


class Data:
    def __init__(self, root=ledger.ROOT):
        self.book = ledger.Ledger(root)
        self.members = self.book.members
        self.queues = {m: self.book.queue(m) for m in self.members}

    # ---------- 题 ----------

    def info(self, cid, letter):
        """题目本身。题目表里还没有这道题的，各项留空。"""
        r = self.book.problem.get((cid, letter))
        if not r:
            keys = ("label", "name", "kind", "know", "stop", "idea", "url")
            return {**dict.fromkeys(keys, ""), "passed": 0, "rate": None}
        passed, teams = int(r["过题队数"] or 0), int(r["正式队数"] or 0)
        return {
            "label": self.book.label(r),
            "name": r["题名"],
            "kind": r["大类"],
            "know": r["要会什么"],
            "stop": r["赛时停在"],
            "idea": r["思路"].replace("+", "、"),
            "url": self.book.url(r),
            "passed": passed,
            "rate": ledger.percent(passed, teams) if r["过题队数"] else None,
        }

    def progress(self, cid, letter, member):
        """一道题在一个人那里到哪了。没有记录的，Codeforces 上的是没交，别处的查不到。"""
        u = self.book.up.get((cid, member, letter))
        if not u:
            r = self.book.problem.get((cid, letter))
            status = self.book.state(member, r)[1] if r else "没记录"
            return {"status": status, "date": "", "rejected": 0, "own": True, "how": ""}
        return {
            "status": u["状态"],
            "date": u["通过日期"],
            "rejected": int(u["通过前被拒"] or 0),
            "own": u["计入个人"] != "否",
            "how": u["怎么过的"],
        }

    # ---------- 一场 ----------

    def cells(self, c):
        """这一场的每道题：过没过，谁写的，什么时候过，通过前被拒几发。"""
        t, out = self.book.result(c), []
        letters = [r["题号"] for r in self.book.probs if r["场次"] == c["id"]]
        for p in letters or [chr(65 + i) for i in range(c["problems"])]:
            by, rejected = [m for m in self.members if p in t["who"][m]["solved"]], 0
            if t["detailed"]:
                wrong = {m: w["rejected"][p] for m, w in t["who"].items() if p in w["rejected"]}
                rejected = sum(wrong.values())
                if p not in t["solved"]:
                    by = [m for m in wrong if m in self.members]
            out.append(
                {
                    "letter": p,
                    "state": "ok" if p in t["solved"] else "bad" if rejected else "none",
                    "time": ledger.hm(t["times"][p]) if p in t["times"] else "",
                    "minute": t["times"].get(p),
                    "by": "、".join(by),
                    "rejected": rejected,
                    "onScreen": (c.get("screen") or {}).get("minutes", {}).get(p, ""),
                    **self.info(c["id"], p),
                }
            )
        return out

    def mine(self, cid, cells, member):
        """一个人在这一场每道题上的状态：自己赛中写过、赛后补过、队里赛中过、还欠着、不用管。"""
        out, owes = [], [(r["场次"], r["题号"]) for r in self.queues[member][0]]
        for q in cells:
            p = self.progress(cid, q["letter"], member)
            if q["state"] == "ok" and member in q["by"].split("、"):
                out.append("ok")
            elif p["status"] == "已过" and p["own"]:
                out.append("up")
            elif q["state"] == "ok":
                out.append("mate")
            else:
                out.append("owe" if (cid, q["letter"]) in owes else "none")
        return out

    def pending(self, c):
        """还有几发没认出作者。"""
        return sum(r["依据"] == "待确认" for r in self.book.rows(c["id"]))

    def people(self, c):
        """每个人主写过了几题、被拒几发。还有提交没认出作者的场，没认到的写 None，不写 0。"""
        t, out = self.book.result(c), {}
        empty = None if self.pending(c) else 0
        for m in self.members:
            w = t["who"][m]
            rejected = sum(w["rejected"].values()) if t["detailed"] else w["rejected"]
            out[m] = {"solved": len(w["solved"]) or empty, "rejected": rejected or empty}
        return out

    def board(self, b):
        """一张榜。没写奖牌区、但有三条牌线的，照牌线算出来；牌线是估的，奖牌区也写“（估）”。"""
        zone = b["zone"]
        if not zone and b.get("medals"):
            lines = zip(b["medals"], ("金牌区", "银牌区", "铜牌区"))
            zone = next((name for last, name in lines if b["rank"] <= last), "牌线以外")
            zone += "（估）" if b.get("medals_estimated") else ""
        return {**b, "zone": zone, "percent": ledger.percent(b["rank"], b["teams"])}

    def contest(self, c):
        t, cells, docs = self.book.result(c), self.cells(c), self.book.docs(c)
        subs = [
            {
                "no": int(r["序号"]),
                "minute": ledger.seconds(r["赛时"]) / 60,
                "letter": r["题号"],
                "verdict": r["结果"],
                "test": r["失败测试点"],
                "by": r["作者"],
            }
            for r in self.book.rows(c["id"])
        ]
        first = docs[0][0].split(".")[0] if docs else "index"
        return {
            "id": c["id"],
            "date": c["date"],
            "name": c["name"],
            "code": c["code"],
            "url": contest_url(c),
            "page": f"vp/{c['id']}/{first}.html",
            "written": bool(docs),
            "minutes": c["minutes"],
            "detailed": t["detailed"],
            "checked": bool(c["recorded"]),
            "pending": self.pending(c),
            "solved": t["solved"],
            "penalty": t["penalty"],
            "rejected": t["rejected"],
            "first": t["first_try"],
            "gap": t["gap"],
            "span": t["span"],
            "boards": [self.board(b) for b in c.get("boards") or []],
            "screen": c.get("screen") or {},
            "recording": c.get("recording"),
            "cells": cells,
            "subs": subs,
            "people": self.people(c),
            "mine": {m: self.mine(c["id"], cells, m) for m in self.members},
            "ups": {
                q["letter"]: {m: self.progress(c["id"], q["letter"], m) for m in self.members}
                for q in cells
            },
        }

    # ---------- 补题 ----------

    def task(self, r, member):
        return {
            "contest": r["场次"],
            "letter": r["题号"],
            "extra": r["场次"] == ledger.DRILL,
            **self.info(r["场次"], r["题号"]),
            "progress": self.progress(r["场次"], r["题号"], member),
        }

    def mid(self):
        """没过的中档题，按正式队通过率从高到低，和三个人各到哪了。"""
        return [
            {
                "contest": r["场次"],
                "letter": r["题号"],
                **self.info(r["场次"], r["题号"]),
                "who": {m: self.progress(r["场次"], r["题号"], m) for m in self.members},
            }
            for r in self.book.middles()
        ]

    def ups_in_time(self, days=2):
        """赛后补过的题里，几天之内补的有几道，更晚才补的有几道。"""
        day = datetime.date.fromisoformat
        gaps = [
            (day(u["通过日期"]) - day(self.book.contest[u["场次"]]["date"])).days
            for m in self.members
            for u in self.book.upsolved(m)
        ]
        late = sum(g > days for g in gaps)
        return {"days": days, "within": len(gaps) - late, "later": late}

    # ---------- 一个人 ----------

    def kinds(self, member):
        """每个大类：赛时写出、赛时想出、赛后补过的新题各几道。"""
        out = {k: [0, 0, 0] for k in ledger.KINDS}
        for r in self.book.probs:
            c = self.book.contest.get(r["场次"])
            if not c or not r["大类"]:
                continue
            p = self.progress(r["场次"], r["题号"], member)
            new = p["status"] == "已过" and p["own"] and r["赛时停在"] != "过了"
            wrote = r["题号"] in self.book.result(c)["who"][member]["solved"]
            for i, x in enumerate((wrote, member in r["思路"].split("+"), new)):
                out[r["大类"]][i] += x
        return out

    def drills(self, member):
        """专项题单第一轮。"""
        text = (self.book.root / DRILLS).read_text(encoding="utf-8")
        part = text.split(f"\n### {member}\n", 1)[1].split("**第一轮**", 1)[1].split("\n**", 1)[0]
        keys = ("code", "name", "url", "tier", "note")
        return [dict(zip(keys, m)) for m in DRILL_ROW.findall(part)]

    def person(self, member):
        solved, rejected, first, base, ups = self.book.totals(member)
        line, late = self.queues[member]
        return {
            "main": solved,
            "rejected": rejected,
            "first": first,
            "firstOf": base,
            "upsolved": ups,
            "kinds": self.kinds(member),
            "left": sum(r["场次"] != ledger.DRILL for r in line),
            "queue": [self.task(r, member) for r in line],
            "late": [self.task(r, member) for r in late],
            "drills": self.drills(member),
        }

    def everything(self):
        meta = self.book.meta
        return {
            "members": self.members,
            "targets": meta["targets"],
            "upsolvesAsOf": meta["upsolves_as_of"],
            "atOnce": meta["queue"]["now"],
            "contests": [self.contest(c) for c in self.book.contests],
            "mid": self.mid(),
            "upsolveSpeed": self.ups_in_time(),
            "people": {m: self.person(m) for m in self.members},
        }


if __name__ == "__main__":
    print(json.dumps(Data().everything(), ensure_ascii=False))
