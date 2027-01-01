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

    return "\n".join([f"| {' | '.join(head)} |", "|" + "---|" * len(head), *map(line, rows)])


def named(text, link):
    return f"[{text}]({link})" if link else text


def turn(text):
    """题单里的先后：“第二轮 9”排在“第一轮 16”后面。"""
    name, n = text.split()
    return ROUNDS.index(name), int(n)


def title(t):
    """一道题的写法：12-27 B · 梦中星河，带链接。"""
    return named(f"{t['short']} {t['p']}" + (f" · {t['name']}" if t["name"] else ""), t["link"])


def status(t):
    """做没做完：过了写哪天、是不是一发过、是不是自己做的，交过没过的写几发。"""
    if done(t):
        n = t["tries"]
        text = t["date"][5:] + (
            f" 过了，被拒 {n} 发" if n and n != "0" else " 一发过" if n else " 过了"
        )
        return text + (f"，{t['how']}" if t["how"] else "")
    if t["status"] == "交过没过" and t["tries"]:
        return f"交过 {t['tries']} 发没过"
    return "过了不计入，要自己重写" if t["status"] == "要重写" else t["status"]


def done(t):
    return t["status"] == "过了"


def brief(t):
    """排成一串时的写法：[12-15 H](…)（10%）。"""
    return named(f"{t['short']} {t['p']}", t["link"]) + f"（{t['share'] or '专项'}）"


def queue_block(book):
    """training/README.md 的补题清单：每人现在做的几道，没过的中档题各人到哪了，每场补了几道新题。"""
    now, lines = book.meta["queue"]["now"], {m: book.queue(m)[0] for m in book.members}
    rows = [
        [f"第 {i + 1} 道", *(brief(x[i]) if i < len(x) else "" for x in lines.values())]
        for i in range(now)
    ]
    rows.append(["VP 的题还差", *(f"{sum(not t['round'] for t in x)} 道" for x in lines.values())])
    out = ["**现在做**", "", table(["", *lines], rows), ""]

    rows = []
    for c, p in book.missed():
        key, cells = c["id"][11:], []
        for m, line in lines.items():
            t = book.item(m, key, p)
            doing = any((x["key"], x["p"]) == (key, p) for x in line[:now])
            cells.append(f"**{status(t)}**" if doing else status(t))
        rows.append([title(t), t["share"], book.problem(c, p)["要会什么"], *cells])
    out += [
        "**赛时没过、5% 以上的队过了的题**，从好过的排起，加粗的是现在做的",
        "",
        table(["题", "通过率", "要会什么", *lines], rows),
        "",
    ]

    rows = []
    for c in book.contests:
        solved, cells = book.result(c)["solved"], []
        for m in lines:
            new = [u["题号"] for u in book.upsolved(m, c["id"]) if u["题号"] not in solved]
            cells.append(
                f"{len(new)}：{'、'.join(new)}" if new else "0" if book.seen(c) else "没记录"
            )
        rows.append([c["date"][5:], f"{len(solved)}/{c['problems']}", *cells])
    return "\n".join(
        [
            *out,
            "**每场补了几道新题**，约定是每人补到赛时过题数加 2",
            "",
            table(["场次", "赛时过题", *lines], rows),
            "",
            f"补题记录截至 {book.meta['upsolves_as_of']}。",
        ]
    )


def member_block(book, member):
    """training/<账号>.md 里“欠着的题”这一节：现在做的几道，后面排着的，不急的，和题单的进度。"""
    (line, late), now = book.queue(member), book.meta["queue"]["now"]
    rows = [
        [i, title(t), t["share"] or "专项", t["what"], t["limit"], status(t)]
        for i, t in enumerate(line[:now], 1)
    ]
    out = [table(["#", "题", "通过率", "怎么练", "限时（分钟）", "现在"], rows), ""]
    for head, items in (("做完一道，按这个顺序补上来", line[now:]), ("放久了，降为选做", late)):
        if items:
            out += [f"{head}：{'、'.join(map(brief, items))}。", ""]
    todo = book.todo(member)
    rest = [t for t in todo if t["level"] in ("选做", "讲题") and not t["late"] and not done(t)]
    if rest:
        rows = [
            [t["level"], title(t), t["share"], "。".join(x for x in (t["what"], t["note"]) if x)]
            for t in rest
        ]
        out += ["不急的：", "", table(["", "题", "通过率", "做什么"], rows), ""]
    drill = [t for t in todo if t["round"]]
    good = [t for t in drill if done(t)]
    tried = [t for t in drill if t["status"] == "交过没过"]
    blind = [t for t in drill if t["status"] == "自己记"]
    first = sum(t["tries"] == "0" for t in good)
    out += [
        f"[专项题单](drills/README.md#{member.lower()})一次做一道，{len(drill)} 题过了 {len(good)} 题"
        + (f"，{first} 题一发过" if good else "")
        + (f"，还有 {len(tried)} 题交过没过" if tried else "")
        + f"。其中 {len(blind)} 题不在 Codeforces 上，做完自己记。",
        "",
        f"补题记录截至 {book.meta['upsolves_as_of']}。",
    ]
    return "\n".join(out)


def drill_block(book, member):
    """专项题单里一个人的四张表。只写练什么，不写做法。"""

    def words(t):
        doing = "**现在做**" if 0 < t["place"] <= book.meta["queue"]["now"] else ""
        return "，".join(x for x in (doing, "" if t["status"] == "没做" else status(t)) if x)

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
                [[n, title(t), t["medal"], w, words(t)] for (n, _, t), w in zip(rows, what)],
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
        "training/README.md": {"queue": queue_block(book)},
        **{f"training/{m.lower()}.md": {"queue": member_block(book, m)} for m in book.members},
        "training/drills/README.md": drills,
        "training/drills/types.md": {
            "counts": count_block(book, topics),
            "topics": topic_block(book, topics),
            **types,
        },
    }
