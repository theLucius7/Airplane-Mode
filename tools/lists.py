"""补题清单、每个人欠着的题、专项题单和题型表。

都从 data/problems.csv（题目）、data/tasks.csv（待办）和 data/upsolves.csv（补没补）排出来，
由 tools/ledger.py render 写进各页两个标记之间，平时不单独运行。
"""

ROUNDS = ("第一轮", "第二轮", "第三轮", "备选")
MEDALS = ("铜", "银", "金", "防 AK")
SOURCES = ("题解", "自推", "粗标", "复盘")
LIMIT = {"铜": "30", "银": "60", "金": "90"}  # 每档题限时几分钟，见 training/drills/README.md


def table(head, rows):
    """Markdown 表格。空格子写“—”，格子里的竖线转义。"""

    def line(cells):
        return "| " + " | ".join(str(x).replace("|", "\\|") or "—" for x in cells) + " |"

    return "\n".join([line(head), "|" + "---|" * len(head), *map(line, rows)])


def named(text, link):
    return f"[{text}]({link})" if link else text


def title(t):
    """一道题的写法：12-27 B · 梦中星河，带链接。"""
    return named(f"{t['short']} {t['p']}" + (f" · {t['name']}" if t["name"] else ""), t["link"])


def status(t):
    """做没做完：过了写哪天、是不是一发过，交过没过的写几发。"""
    if t["status"] == "过了":
        if t["tries"] == "0":
            return f"{t['date'][5:]} 一发过"
        return f"{t['date'][5:]} 过了" + (f"，被拒 {t['tries']} 发" if t["tries"] else "")
    if t["status"] == "交过没过" and t["tries"]:
        return f"交过 {t['tries']} 发没过"
    return t["status"]


def owed(todo):
    """补题清单上还没做完的。讲题和专项题不算。"""
    return [
        t
        for t in todo
        if t["vp"] and t["level"] in ("必做", "加练", "补题") and t["status"] != "过了"
    ]


def upsolve_block(book):
    """training/README.md 的补题清单：一道题一行，谁补过，还差谁。三个人都补完的不列。"""
    rows = []
    for c in reversed(book.contests):
        todo = [t for t in book.todo() if t["vp"] == c["id"]]

        def hard(p):  # 没过的中档题排前面，再按通过率从高到低
            return not mid(p), -(book.rate(c, p) or 0), p

        def mid(p):
            return book.tier(c, p) == "中档" and p not in book.result(c)["solved"]

        for p in sorted({t["p"] for t in todo}, key=hard):
            mine = [t for t in todo if t["p"] == p]
            lack = [t for t in mine if t["status"] != "过了"]
            if not lack:
                continue
            ups = [(book.upsolve(c, p, m), m) for m in book.members]
            done = sorted(
                (u["通过日期"][5:], m)
                for u, m in ups
                if u and u["状态"] == "已过" and u["计入个人"] == "是"
            )
            need = []
            for t in lack:
                notes = [x for x in (t["status"] != "没做" and status(t), t["note"]) if x]
                who = "讲题：" + t["who"] if t["level"] == "讲题" else t["who"]
                need.append(who + (f"（{'，'.join(notes)}）" if notes else ""))
            bold = "**" if mid(p) else ""
            what = book.problem(c, p)["要会什么"]
            have = "、".join(f"{m}（{when}）" for when, m in done) or "没有"
            rows.append([f"{bold}{title(mine[0])}{bold}", what, have, "、".join(need)])
    return table(["题", "要会什么", "已经补过", "还差谁"], rows)


def member_block(book, member):
    """training/<账号>.md 里“欠着的题”这一节。"""
    todo = book.todo(member)
    now = [t for t in todo if t["level"] in ("必做", "加练")]
    out = []
    if now:
        due = sorted({t["due"][5:] for t in now if t["due"]})
        out += [
            "**现在做这几道**" + (f"　{due[-1]} 之前。" if due else ""),
            "",
            table(
                ["级别", "题", "怎么练", "限时（分钟）", "现在"],
                [
                    [f"{t['level']} {i}", title(t), t["what"], t["limit"], status(t)]
                    for i, t in enumerate(now, 1)
                ],
            ),
            "",
        ]
    lack, groups = owed(todo), []
    for t in lack:
        text = t["p"] + (f"（{t['note']}）" if t["note"] else "")
        if groups and groups[-1][0] == t["short"]:
            groups[-1][1].append(text)
        else:
            groups.append((t["short"], [text]))
    groups.sort(key=lambda g: g[0], reverse=True)
    teach = [
        f"{t['short']} {t['p']}" for t in todo if t["level"] == "讲题" and t["status"] != "过了"
    ]
    out += [
        f"**补题清单上还差 {member} 的 {len(lack)} 道**　"
        + "；".join(f"{day} 的 {'、'.join(ps)}" for day, ps in groups)
        + "。"
        + (f"另外要给队友讲 {'、'.join(teach)}。" if teach else "")
        + "每道要会什么见[总览的补题清单](README.md#补题清单)。",
        "",
    ]
    drill = [t for t in todo if t["round"]]
    done = [t for t in drill if t["status"] == "过了"]
    tried = [t for t in drill if t["status"] == "交过没过"]
    blind = [t for t in drill if t["status"] == "自己记"]
    first = sum(t["tries"] == "0" for t in done)
    out.append(
        f"**[专项题单](drills/README.md#{member.lower()})**　{len(drill)} 题过了 {len(done)} 题"
        + (f"，{first} 题一发过" if done else "")
        + (f"，还有 {len(tried)} 题交过没过" if tried else "")
        + f"。其中 {len(blind)} 题不在 Codeforces 上，做完自己记。"
    )
    return "\n".join(out)


def drill_block(book, member):
    """专项题单里一个人的四张表。只写练什么，不写做法。"""
    out = []
    for name in ROUNDS:
        rows = [(int(t["round"].split()[1]), t) for t in book.todo(member) if t["round"]]
        rows = sorted((n, t["key"], t) for n, t in rows if t["round"].startswith(name))
        what = [book.prob[t["key"], t["p"]]["要会什么"] for _, _, t in rows]
        out += [
            f"**{name}**",
            "",
            table(
                ["#", "题", "档", "练什么", "现在"],
                [
                    [n, title(t), t["medal"], w, "" if t["status"] == "没做" else status(t)]
                    for (n, _, t), w in zip(rows, what)
                ],
            ),
            "",
        ]
    return "\n".join(out[:-1])


def library(book):
    """题库里的题，按档排好，同一档里过的队多的在前。没写档的没收进题库。"""
    rows = [r for r in book.problems if r["档"]]
    return sorted(rows, key=lambda r: (MEDALS.index(r["档"]), -int(r["过题队数"] or 0)))


def count_block(book, topics):
    """题型表：每个大类在每一档各有几题。"""
    lib = library(book)
    rows = []
    for k in topics:
        n = [sum(r["大类"] == k and r["档"] == m for r in lib) for m in MEDALS]
        rows.append([k, *n, sum(n)])
    rows.sort(key=lambda r: -r[-1])
    rows.append(["合计", *(sum(r[i] for r in rows) for i in range(1, len(MEDALS) + 2))])
    return table(["大类", *MEDALS, "合计"], rows)


def topic_block(book, topics):
    """题型表：按大类找题，只列铜、银、金。"""
    out = []
    for k in topics:
        out += [f"### {k}", ""]
        for m in MEDALS[:3]:
            found = [r for r in library(book) if r["大类"] == k and r["档"] == m]
            found.sort(key=lambda r: r["场名"])
            if found:
                links = "、".join(named(f"{r['场名']} {r['题号']}", r["链接"]) for r in found)
                out.append(f"- {m}：{links}")
        out.append("")
    return "\n".join(out[:-1])


def contest_block(book, key):
    """题型表：一场比赛的题，谁主攻、排在第几轮。会剧透。"""
    plan = {(t["比赛"], t["题号"]): t for t in book.tasks if t["专项"]}
    rows = []
    for r in library(book):
        if r["比赛"] != key:
            continue
        t = plan.get((key, r["题号"]))
        who = f"{t['账号']} {t['专项'].split()[0]}" if t else "这轮不排"
        who = "按补题清单" if key in book.vp else who
        note = f"。{r['备注']}" if r["备注"] else ""
        what = named(f"{r['题号']} · {r['题名']}", r["链接"])
        rows.append([what, r["档"], r["大类"], r["类型"], r["依据"], who + note])
    return table(["题", "档", "大类", "类型", "依据", "安排"], rows)


def blocks(book, topics):
    """每一页里要换掉的几块：{页面: {标记的名字: 内容}}。"""
    drills = {f"drills-{m.lower()}": drill_block(book, m) for m in book.members}
    keys = dict.fromkeys(r["比赛"] for r in library(book))
    types = {f"types-{k}": contest_block(book, k) for k in keys}
    return {
        "training/README.md": {"upsolves": upsolve_block(book)},
        **{f"training/{m.lower()}.md": {"todo": member_block(book, m)} for m in book.members},
        "training/drills/README.md": drills,
        "training/drills/types.md": {
            "counts": count_block(book, topics),
            "topics": topic_block(book, topics),
            **types,
        },
    }
