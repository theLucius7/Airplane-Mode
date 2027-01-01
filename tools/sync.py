#!/usr/bin/env python3
"""从 Codeforces 的公开记录取三个人的补题进度，记进台账，再把各页重新生成。不用密钥。

打过的场看赛后练习，记在 data/upsolves.csv。专项题单和别的待办记在 data/tasks.csv。
手填的“计入个人”“怎么过的”和备注不动。洛谷、牛客、QOJ 上的查不到，做完自己在 tasks.csv 里记。
"""

import argparse
import calendar
import re
import sys
import time

import cf_pull
from cf_pull import beijing
import ledger


def line(book, key, p, member, day, tries):
    """打印用的一行：Lucius7  12-27 B · 梦中星河：01-02 过了，被拒 2 发。"""
    name = book.prob.get((key, p), {}).get("题名", "")
    what = f"{day[5:]} 过了" + (f"，被拒 {tries} 发" if tries else "，一发过") if day else ""
    return f"  {member}  {book.short(key)} {p}{f' · {name}' if name else ''}：{what or f'交了 {tries} 发没过'}"


def upsolves(book, got):
    """补题台账该写成什么样：旧行在原来的位置上更新，新的接在这个人后面。

    另外返回有变化的、查不到的，和不计入的题里后来又过了的。
    """
    rows, news, lost, again = [], [], [], []
    for c in book.contests:
        key = c["id"][11:]
        old = [u for u in book.ups if u["场次"] == c["id"]]
        if c["source"] != "submissions":
            rows += old
            continue
        for m in book.members:
            subs = [s for s in got[m] if s.get("contestId") == ledger.cf_number(key)]
            now = cf_pull.practice(subs)
            for u in (u for u in old if u["账号"] == m):
                day, tries = now.pop(u["题号"], ("", 0))
                if (
                    u["计入个人"] == "否" and u["状态"] == "已过"
                ):  # 那一次不算，看以后有没有自己重写
                    later = [
                        s
                        for s in subs
                        if beijing("%Y-%m-%d", s["creationTimeSeconds"]) > u["通过日期"]
                    ]
                    day, tries = cf_pull.practice(later).get(u["题号"], ("", 0))
                    if day:
                        again.append(line(book, key, u["题号"], m, day, tries))
                    rows.append(u)
                    continue
                if u["状态"] == "已过" and not day or not day and not tries:
                    lost.append(f"  {m}  {book.short(key)} {u['题号']}")
                    rows.append(u)
                    continue
                new = {"状态": "已过" if day else "未过", "通过日期": day, "通过前被拒": str(tries)}
                if any(u[k] != v for k, v in new.items()):
                    news.append(line(book, key, u["题号"], m, day, tries))
                rows.append({**u, **new})
            for p, (day, tries) in now.items():
                news.append(line(book, key, p, m, day, tries))
                pulled = (m, p, "已过" if day else "未过", day, str(tries))
                blank = {"场次": c["id"], "计入个人": "是", "怎么过的": "", "备注": ""}
                rows.append({**blank, **dict(zip(ledger.PULLED, pulled))})
    return rows, news, lost, again


def tasks(book, got):
    """待办表该写成什么样。只看排题单那天以后、一个人交的，以前的旧账和组队交的不算。"""
    since = calendar.timegm(time.strptime(book.meta["tasks_since"], "%Y-%m-%d")) - 28800
    rows, news = [], []
    for t in book.tasks:
        number, m = ledger.cf_number(t["比赛"]), t["账号"]
        rows.append(t)
        if not number or t["比赛"] in book.vp:  # 打过的场看 upsolves.csv
            continue
        subs = (
            s
            for s in got[m]
            if (s.get("contestId"), s["problem"]["index"]) == (number, t["题号"])
            and s["creationTimeSeconds"] >= since
            and len(s["author"]["members"]) == 1
        )
        day, tries = cf_pull.outcome(subs).get(t["题号"], ("", 0))
        if not day and (not tries or t["状态"] == "已过"):
            continue
        new = {"状态": "已过" if day else "未过", "通过日期": day, "通过前被拒": str(tries)}
        if any(t[k] != v for k, v in new.items()):
            news.append(line(book, t["比赛"], t["题号"], m, day, tries))
            rows[-1] = {**t, **new}
    return rows, news


def starts(book, rows):
    """平台记着 VP 是几点开的。和台账不一样就说一声，录屏对时间靠它。"""
    for c in book.contests:
        number, mine = ledger.cf_number(c["id"][11:]), c.get("start") or {}
        for s in rows:
            who = s["author"]
            if (s.get("contestId"), who["participantType"]) != (number, "VIRTUAL"):
                continue
            at = beijing("%H:%M:%S", who["startTimeSeconds"]) if "startTimeSeconds" in who else ""
            if at and (mine.get("at"), mine.get("basis")) != (at, "确认"):
                yield f"  {ledger.day(c)}：Codeforces 记的是 {at}，台账写的是 {mine.get('at', '空的')}"
            break


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("-n", "--dry-run", action="store_true", help="只看有什么变化，不写文件")
    parser.add_argument("--root", default=ledger.ROOT, help=argparse.SUPPRESS)
    args = parser.parse_args(argv)
    try:
        book = ledger.Ledger(args.root)
        errs = book.errors()
        if errs:
            print(*("✗ " + e for e in errs), "台账有对不上的地方，先改好再取。", sep="\n")
            return 1
        stamp, got = beijing("%Y-%m-%d %H:%M", time.time()), {}
        for m in book.members:
            got[m] = cf_pull.of_user("user.status", m)
            if not got[m]:
                raise RuntimeError(f"{m} 一条提交都没有，多半是接口出了问题")
            print(f"{m}：取到 {len(got[m])} 条提交")
        ups, fresh, lost, again = upsolves(book, got)
        todo, drilled = tasks(book, got)
        late = list(starts(book, got[book.meta["team"]["vp_account"]]))
        book.ups, book.tasks, book.meta["upsolves_as_of"] = ups, todo, stamp
        errs = book.errors()
        if errs:
            print(*("✗ " + e for e in errs), "取到的记录并不进台账，什么都没写。", sep="\n")
            return 1
        pages = book.stale()
    except (RuntimeError, OSError, ValueError, KeyError, TypeError) as err:
        print(f"没取成，台账没动：{err}", file=sys.stderr)
        return 1

    for head, rows in (
        ("\n补题有变化：", fresh),
        ("\n专项题单有变化：", drilled),
        (
            "\n以前写了不计入，后来又过了。是自己写的，就把 data/upsolves.csv 那一行的日期和被拒"
            "改成这一次的，“计入个人”改成“是”：",
            again,
        ),
        ("\n台账里记着，Codeforces 上没查到，原样留着，去看一眼为什么：", lost),
        ("\n开赛时刻对不上，改 contests.json 的 start，依据写“确认”：", late),
    ):
        if rows:
            print(head, *rows, sep="\n")
    if not fresh and not drilled:
        print("\n没有新的补题。")
    if args.dry_run:
        print("\n只是看看，什么都没写。")
        return 0
    print()
    ledger.write_table(book.root / "data/upsolves.csv", ledger.UPS, ups)
    ledger.write_table(book.root / "data/tasks.csv", ledger.TASKS, todo)
    meta = book.root / "data/contests.json"
    text = meta.read_text(encoding="utf-8")
    text = re.sub(r'("upsolves_as_of": ")[^"]*', rf"\g<1>{stamp}", text, count=1)
    meta.write_text(text, encoding="utf-8")
    ledger.save_pages(pages, book.root)
    print(f"\n记好了，截至 {stamp}。")
    if fresh or drilled:
        print(
            "新过的先按自己做的算。问一声怎么过的，填进“怎么过的”：独立、看提示、看题解。"
            "照别人代码写的，把 data/upsolves.csv 那一行的“计入个人”改成“否”，备注写原因。"
            "改完运行 python3 tools/ledger.py render。"
        )
    return 0


if __name__ == "__main__":
    sys.exit(main())
