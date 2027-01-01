#!/usr/bin/env python3
"""按首个账号导出 Codeforces VP 提交。所有账号的赛后 PRACTICE 另存一张表。"""

import argparse
import base64
import csv
import hashlib
import io
import json
import os
from pathlib import Path
import re
import secrets
import sys
import time
import urllib.parse
import urllib.request

SHORT = {
    "OK": "AC",
    "WRONG_ANSWER": "WA",
    "TIME_LIMIT_EXCEEDED": "TLE",
    "MEMORY_LIMIT_EXCEEDED": "MLE",
    "RUNTIME_ERROR": "RE",
    "COMPILATION_ERROR": "CE",
    "PRESENTATION_ERROR": "PE",
    "IDLENESS_LIMIT_EXCEEDED": "ILE",
}
REJECTED = {"WA", "TLE", "MLE", "RE", "PE", "ILE"}
HEADER = [
    "序号",
    "赛时",
    "题号",
    "结果",
    "失败测试点",
    "作者",
    "提交编号",
    "用时 ms",
    "内存 KB",
    "源码文件",
]
PRACTICE = ["账号", "题号", "状态", "通过日期", "通过前被拒"]


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None


def api(method, credentials=None, **params):
    if credentials:
        params.update(apiKey=credentials[0], time=int(time.time()))
    query = urllib.parse.urlencode(sorted(params.items()))
    if credentials:
        prefix = secrets.token_hex(3)
        message = f"{prefix}/{method}?{query}#{credentials[1]}"
        query += "&apiSig=" + prefix + hashlib.sha512(message.encode()).hexdigest()
    try:
        url = f"https://codeforces.com/api/{method}?{query}"
        with urllib.request.build_opener(NoRedirect).open(url, timeout=60) as response:
            data = json.load(response)
        if data["status"] != "OK" or not isinstance(data["result"], list):
            raise ValueError
        return data["result"]
    except Exception:
        # HTTP 错误可能带完整签名 URL。不要回显异常、请求参数或服务端消息。
        raise RuntimeError("API 请求失败，请检查比赛、账号、网络或授权") from None
    finally:
        time.sleep(2.1)


def of_user(method, handle, **params):
    """查一个账号的提交。Codeforces 每年元旦前后能改名，旧名字会查不到，这时换成现在的名字再查一次。"""
    try:
        return api(method, handle=handle, **params)
    except RuntimeError:
        now = api("user.info", handles=handle)[0]["handle"]  # 它认得以前的名字
        if now == handle:
            raise
        print(f"{handle} 在 Codeforces 上现在叫 {now}", file=sys.stderr)
        return api(method, handle=now, **params)


def sources(handle, vp, credentials):
    wanted = {s["id"] for s in vp}
    files, start, previous = {}, 1, None
    while wanted:
        page = of_user(
            "user.status",
            handle,
            credentials=credentials,
            includeSources="true",
            count=100,
            **{"from": start},
        )
        if not page:
            break
        for s in page:
            if s["id"] in wanted and s.get("sourceBase64"):
                files[s["id"]] = base64.b64decode(s["sourceBase64"], validate=True)
                wanted.remove(s["id"])
        oldest = page[-1]["id"]
        if not wanted or oldest <= min(wanted) or (previous is not None and oldest >= previous):
            break
        previous = oldest
        start += len(page)
    return files


def problem(s):
    index = s["problem"]["index"]
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.-]{0,31}", index):
        raise ValueError
    return index


def report(vp, code, practiced=()):
    table, files, solved, wrong, marks, penalty = [HEADER], {}, [], {}, [0], 0
    for i, s in enumerate(vp, 1):
        p, sid = problem(s), int(s["id"])
        minute, second = divmod(int(s["relativeTimeSeconds"]), 60)
        h, m = divmod(minute, 60)
        verdict = s.get("verdict") or "TESTING"
        res = SHORT.get(verdict, verdict)
        if not re.fullmatch(r"[A-Z][A-Z0-9_]{0,47}", res):
            raise ValueError
        test = int(s["passedTestCount"]) + 1 if res in REJECTED and "passedTestCount" in s else ""
        name = ""
        if sid in code:
            language = s.get("programmingLanguage", "").lower()
            ext = ".py" if language.startswith("py") else ".cpp" if "c++" in language else ".txt"
            tag = f"_test{test}" if test else ""
            name = f"{i:02d}_{p}_{res}{tag}_{h:02d}-{m:02d}{ext}"
            files[name] = code[sid]
        table.append(
            [
                i,
                f"{h}:{m:02d}:{second:02d}",
                p,
                res,
                test,
                "",
                sid,
                int(s.get("timeConsumedMillis", 0)),
                int(s.get("memoryConsumedBytes", 0)) // 1024,
                name,
            ]
        )
        if p in solved:
            continue
        if res == "AC":
            penalty += minute + 20 * wrong.get(p, 0)
            marks.append(minute)
            solved.append(p)
        elif res in REJECTED:
            wrong[p] = wrong.get(p, 0) + 1
    buf = io.StringIO(newline="")
    csv.writer(buf).writerows(table)
    files["提交记录.csv"] = buf.getvalue().encode("utf-8-sig")
    buf = io.StringIO(newline="")
    csv.writer(buf).writerows([PRACTICE, *practiced])
    files["赛后练习.csv"] = buf.getvalue().encode("utf-8-sig")
    gap = max((b - a for a, b in zip(marks, marks[1:])), default=0)
    print(f"VP 提交 {len(vp)} 次，源码 {len(code)} 份，过题 {len(solved)}（{' '.join(solved)}）")
    print(
        f"ICPC 估算罚时 {penalty} 分钟，判错 {sum(wrong.values())} 次，"
        f"首次 AC 前无计罚错交  {sum(p not in wrong for p in solved)}/{len(solved)}，"
        f"开赛至末次 AC 内最长无通过 {gap} 分钟"
    )
    return files


def beijing(pattern, moment):
    return time.strftime(pattern, time.gmtime(int(moment) + 28800))


def outcome(rows):
    """题号 -> (哪天过的，过之前被拒几发)。日期按北京时间，没过就是空的。过了的在前，按通过的先后排。"""
    ok, bad = {}, {}
    for s in sorted(rows, key=lambda s: s["id"]):
        p = problem(s)
        if p in ok:
            continue
        if s.get("verdict") == "OK":
            ok[p] = beijing("%Y-%m-%d", s["creationTimeSeconds"])
        elif SHORT.get(s.get("verdict")) in REJECTED:
            bad[p] = bad.get(p, 0) + 1
    return {p: (ok.get(p, ""), bad.get(p, 0)) for p in [*ok, *(p for p in bad if p not in ok)]}


def practice(rows):
    """一场比赛的提交里赛后自己练的那部分。"""
    return outcome(s for s in rows if s["author"]["participantType"] == "PRACTICE")


def save(parent, files):
    # 只创建新目录，禁止跟随比赛目录或目标目录的符号链接。
    parent.mkdir(mode=0o700, exist_ok=True)
    if parent.is_symlink():
        raise FileExistsError
    out = parent / "提交记录"
    out.mkdir(mode=0o700)
    for name, data in files.items():
        with (out / name).open("xb") as f:
            f.write(data)
    print("已写到", out)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("contest", type=int, help="比赛编号")
    parser.add_argument("handles", nargs="+", help="首个为 VP 账号，其余为队友")
    parser.add_argument(
        "--sources",
        action="store_true",
        help="另拉首账号本人的源码，需同时配置 CF_API_KEY 与 CF_API_SECRET",
    )
    args = parser.parse_args(argv)
    if args.contest <= 0 or any(not re.fullmatch(r"[A-Za-z0-9_.-]{1,64}", h) for h in args.handles):
        parser.error("请提供正整数比赛编号与合法账号")
    credentials = None
    if args.sources:
        credentials = tuple(os.environ.get(k, "").strip() for k in ("CF_API_KEY", "CF_API_SECRET"))
        if not all(credentials):
            parser.error("--sources 需要同时配置 CF_API_KEY 与 CF_API_SECRET")
    parent = Path(str(args.contest))
    if parent.is_symlink() or os.path.lexists(parent / "提交记录"):
        print("目标目录已存在或为链接，未覆盖。请改在新的工作目录中运行。", file=sys.stderr)
        return 2
    try:
        rows = {}
        for handle in dict.fromkeys(args.handles):
            entries = of_user("contest.status", handle, contestId=args.contest)
            rows[handle] = sorted(
                (s for s in entries if s.get("contestId") == args.contest), key=lambda s: s["id"]
            )
        owner = args.handles[0]
        vp = [s for s in rows[owner] if s["author"]["participantType"] == "VIRTUAL"]
        practiced = []
        for handle, entries in rows.items():
            done = practice(entries)
            practiced += [[handle, p, "已过" if d else "未过", d, n] for p, (d, n) in done.items()]
            items = [
                f"{p} 已过（{d}）" if d else f"{p} 交了 {n} 次未过" for p, (d, n) in done.items()
            ]
            print(f"PRACTICE 单列（UTC+8） · {handle}：" + ("，".join(items) or "没有提交"))
        if not vp:
            print("首账号没有 VIRTUAL 提交，未创建目录。", file=sys.stderr)
            return 1
        if "startTimeSeconds" in vp[0]["author"]:
            begin = beijing("%Y-%m-%d %H:%M:%S", vp[0]["author"]["startTimeSeconds"])
            print(f"开赛 {begin}（北京时间），把钟点填进 contests.json 的 start，依据写“确认”")
        code = {}
        if credentials:
            try:
                code = sources(owner, vp, credentials)
            except (RuntimeError, KeyError, TypeError, ValueError):
                pass
        save(parent, report(vp, code, practiced))
        if credentials and len(code) != len(vp):
            print("源码未全部取得，CSV 已保存，缺失项留空。", file=sys.stderr)
            return 3
        return 0
    except (OSError, RuntimeError, KeyError, TypeError, ValueError, OverflowError):
        print("导出失败，请检查网络、API 数据、目录及权限。未覆盖已有文件。", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
