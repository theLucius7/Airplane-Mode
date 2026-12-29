#!/usr/bin/env python3
"""飞行模式的网页。

底稿有两种：复盘、题解这类成果是 tex，说明、流程、台账是 Markdown。build 把它们生成一个
静态网站。pdf 给每一页出一份 PDF：tex 用 XeLaTeX 编译，Markdown 用浏览器打印，文件名写清
是哪一场、什么内容。成果的页面上能在正文、PDF 和 tex 源文件之间切换。
两步都不改仓库里的文件，结果写在 _site/ 里，编译用的临时文件在 .cache/web/ 里。

build 需要 pandoc。装了 node 和 npm 时公式用 KaTeX 排，否则交给浏览器自带的 MathML。
pdf 需要 Chrome 或 Chromium；有 tex 的页面还需要 XeLaTeX。
"""

import argparse
from concurrent.futures import ThreadPoolExecutor
import datetime
import hashlib
import html
import json
import os
from pathlib import Path
import posixpath
import re
import shutil
import subprocess
import sys
import tempfile
import threading
from urllib.parse import quote, unquote, urljoin

sys.path.insert(0, str(Path(__file__).resolve().parent))
import ledger
import texdoc

ROOT = Path(__file__).resolve().parents[1]
REPO = "https://github.com/theLucius7/Airplane-Mode"
URL = "https://thelucius7.github.io/Airplane-Mode/"
NAME = "飞行模式"
NAME_EN = "Airplane Mode"
KATEX = "0.19.4"
SKIP = {"CLAUDE.md"}
PICTURES = {".svg", ".png", ".jpg", ".jpeg", ".gif", ".webp"}
# 顶栏的栏目：名字、归它管的目录、点进去先到哪一页。
SECTIONS = [
    ("战绩", ["vp"], "vp/README.md"),
    ("队伍", ["team"], "team/README.md"),
    ("训练", ["training"], "training/README.md"),
    ("流程", ["playbook", "templates", "tools"], "playbook/README.md"),
    ("台账", ["data"], "data/summary.md"),
]
HOME_SECTION = "流程"  # AGENTS.md 这类放在仓库根目录的页面归到这一栏
REJECTED = ledger.REJECTED
VERDICTS = {"AC": "ok", "CE": "off", **{v: "bad" for v in REJECTED}}
ALERTS = {"NOTE": "说明", "TIP": "做法", "IMPORTANT": "要点", "WARNING": "注意", "CAUTION": "警示"}
READER = "gfm+tex_math_dollars+east_asian_line_breaks-emoji"
FIGURE_ZOOM = 1.25  # 图里的字在纸上是小字，放到屏幕上放大这么多
WIDE_FIGURE = 480  # 比这宽的图，在手机上不缩小，横着滑动看
ZONE = datetime.timezone(datetime.timedelta(hours=8))  # 页面上的“更新于”按北京时间算
VIEWS = {"pdf": "PDF", "tex": "tex"}  # 成果除了正文还能怎么看：网址里的 # 后面写什么 → 按钮上的字
KATEX_JS = r"""
const katex = require(process.argv[1]);
const items = JSON.parse(require("fs").readFileSync(0, "utf8"));
const out = items.map(([display, tex]) => {
  try {
    return { html: katex.renderToString(tex, { displayMode: display, throwOnError: true, strict: "ignore" }) };
  } catch (err) {
    return { error: String(err.message || err) };
  }
});
process.stdout.write(JSON.stringify(out));
"""

esc = html.escape


class BuildError(Exception):
    pass


def run(cmd, text=None, timeout=300):
    return subprocess.run(
        cmd, input=text, capture_output=True, text=True, encoding="utf-8", timeout=timeout
    )


def pandoc(args, text):
    proc = run(["pandoc", *args], text)
    if proc.returncode != 0:
        raise BuildError("pandoc 报错：" + proc.stderr.strip()[-400:])
    return proc.stdout


def tracked(root):
    """会被提交的文件。不在 git 里时退回到目录里的全部文件。"""
    cmd = ["git", "-C", str(root), "ls-files", "-z", "--cached", "--others", "--exclude-standard"]
    try:
        out = subprocess.run(cmd, capture_output=True, check=True).stdout
        names = [n for n in out.decode("utf-8").split("\0") if n]
    except (OSError, subprocess.CalledProcessError):
        names = [
            p.relative_to(root).as_posix()
            for p in root.rglob("*")
            if p.is_file() and not {".git", "_site", ".cache"} & set(p.relative_to(root).parts)
        ]
    return sorted(n for n in names if (root / n).is_file())


def out_path(src):
    """底稿的路径换成网页的路径。README.md 是那个目录的首页。"""
    folder, name = posixpath.split(src)
    name = "index.html" if name == "README.md" else posixpath.splitext(name)[0] + ".html"
    return posixpath.join(folder, name)


def slug(text):
    """能当文件名用的标题：分隔号换成下划线，去掉空格和标点。"""
    text = re.sub(r"\s*[·｜|/／:：]\s*", "_", text.strip())
    text = re.sub(r"[\s、，,。；;（）()《》“”\"'‘’!?！？<>\\*]+", "", text)
    return re.sub(r"_+", "_", text).strip("_.") or "page"


# ---------- pandoc 的语法树 ----------


def walk(node, fn):
    """走一遍语法树。fn 拿到每个元素，返回 None 表示不动，返回列表表示换成这几个。"""
    if isinstance(node, list):
        out = []
        for item in node:
            new = fn(item) if isinstance(item, dict) and "t" in item else None
            if new is None:
                walk(item, fn)
                out.append(item)
            else:
                out.extend(new)
        node[:] = out
    elif isinstance(node, dict):
        for value in node.values():
            walk(value, fn)


def plain(node):
    """语法树里的一段内容压成纯文字。"""
    if isinstance(node, list):
        return "".join(plain(x) for x in node)
    if not isinstance(node, dict):
        return ""
    kind, content = node.get("t"), node.get("c")
    if kind == "Str":
        return content
    if kind in ("Space", "SoftBreak", "LineBreak"):
        return " "
    if kind in ("Code", "Math", "RawInline"):
        return "" if kind == "RawInline" else content[1]
    return plain(content)


def raw(text, block=True):
    return {"t": "RawBlock" if block else "RawInline", "c": ["html", text]}


def css_text(text):
    """写进样式表里一对引号中间的文字。<style> 里不认 &lt; 这类写法，要用样式表自己的转义。"""
    marks = {"\\": "\\\\", '"': '\\"', "\n": "\\a ", "<": "\\3c ", ">": "\\3e ", "&": "\\26 "}
    return "".join(marks.get(ch, ch) for ch in text)


def tail(title):
    """标题里最后一段：“12-27 · 江苏省赛 · VP 复盘”取“VP 复盘”。"""
    return re.split(r"\s+·\s+", title.strip())[-1]


# ---------- 图：都从台账算，不手画 ----------


def tip(lines):
    return esc("\n".join(lines), quote=True).replace("\n", "&#10;")


def figure(title, note, svg, scroll=False):
    body = f'<div class="chart-scroll">{svg}</div>' if scroll else svg
    return (
        f'<figure class="chart"><figcaption><b>{esc(title)}</b><span>{esc(note)}</span>'
        f"</figcaption>{body}</figure>"
    )


def first_board(c):
    return (c.get("boards") or [None])[0]


def trend(book):
    """折合名次的走势。一条线，纵轴是“前百分之几”，越靠上越好。"""
    points = [(c, first_board(c)) for c in book.contests if first_board(c)]
    if len(points) < 2:
        return ""
    W, H, L, R, T, B = 720, 258, 58, 28, 40, 36
    when = [datetime.date.fromisoformat(c["date"]) for c, _ in points]
    span = max(1, (when[-1] - when[0]).days)
    share = [ledger.percent(b["rank"], b["teams"]) for _, b in points]
    top = max(20, -(-max(share) // 20) * 20)
    xs = [L + (W - L - R) * (d - when[0]).days / span for d in when]
    ys = [T + (H - T - B) * p / top for p in share]
    out = [f'<svg class="plot" viewBox="0 0 {W} {H}" role="img" aria-label="折合名次的走势">']
    for p in range(0, top + 1, 20):
        y = T + (H - T - B) * p / top
        out.append(f'<line class="grid" x1="{L}" x2="{W - R}" y1="{y:.1f}" y2="{y:.1f}"/>')
        label = "榜首" if p == 0 else f"前 {p}%"
        out.append(
            f'<text class="tick" x="{L - 10}" y="{y + 4:.1f}" text-anchor="end">{label}</text>'
        )
    path = " ".join(f"{x:.1f},{y:.1f}" for x, y in zip(xs, ys))
    out.append(f'<polyline class="line" points="{path}"/>')
    best, last = share.index(min(share)), len(share) - 1
    for i, ((c, b), x, y) in enumerate(zip(points, xs, ys)):
        t = book.result(c)
        lines = [
            f"{ledger.day(c)} {ledger.title(c)}",
            book.board(c),
            f"过 {len(t['solved'])}/{c['problems']} 题，罚时 {t['penalty']}",
        ]
        out.append(f'<circle class="dot" cx="{x:.1f}" cy="{y:.1f}" r="5.5"/>')
        out.append(
            f'<text class="tick" x="{x:.1f}" y="{H - B + 20}" text-anchor="middle">{ledger.day(c)}</text>'
        )
        if i in (best, last):
            zone = f" · {b['zone']}" if b.get("zone") else ""
            # 字放在线不经过的一侧：两边的点都比它低就放上面，否则放下面
            near = [ys[j] for j in (i - 1, i + 1) if 0 <= j < len(ys)]
            up = all(n >= y for n in near) or y + 22 > H - B - 6
            anchor = "end" if x > W - R - 60 else "start" if x < L + 60 else "middle"
            out.append(
                f'<text class="label" x="{x:.1f}" y="{y - 13 if up else y + 22:.1f}" '
                f'text-anchor="{anchor}">前 {share[i]}%{esc(zone)}</text>'
            )
        out.append(
            f'<circle class="hit" cx="{x:.1f}" cy="{y:.1f}" r="14" tabindex="0" data-tip="{tip(lines)}"/>'
        )
    out.append("</svg>")
    note = "把每场的题数和罚时放回原比赛的榜单，只和正式队比。各场对手强弱不同，只看方向。"
    return figure("折合正式榜的位置", note, "".join(out))


def timeline(book, c):
    """一场的提交时间线：横轴是赛时，每行一道题。没有逐条提交的场不画。"""
    t = book.result(c)
    rows = book.rows(c["id"])
    if not t["detailed"] or not rows:
        return ""
    order = list(dict.fromkeys(r["题号"] for r in rows))
    W, L, R, T, B, ROW = 720, 44, 168, 44, 30, 26
    H, total = T + ROW * len(order) + B, c["minutes"] * 60
    bottom = T + ROW * len(order)

    def x(sec):
        return L + (W - L - R) * min(sec, total) / total

    out = [f'<svg class="plot" viewBox="0 0 {W} {H}" role="img" aria-label="提交时间线">']
    if t["span"] and t["solved"] and t["gap"]:
        a, b = x(t["span"][0] * 60), x(t["span"][1] * 60)
        out.append(
            f'<rect class="band" x="{a:.1f}" y="{T}" width="{b - a:.1f}" height="{bottom - T}"/>'
        )
        mid = min(max((a + b) / 2, L + 70), W - R - 70)
        out.append(
            f'<text class="tick" x="{mid:.1f}" y="{T - 8}" text-anchor="middle">'
            f"最长无通过 {t['gap']} 分钟</text>"
        )
    for m in range(0, c["minutes"] + 1, 60):
        out.append(
            f'<line class="grid" x1="{x(m * 60):.1f}" x2="{x(m * 60):.1f}" y1="{T}" y2="{bottom}"/>'
        )
        out.append(
            f'<text class="tick" x="{x(m * 60):.1f}" y="{bottom + 18}" text-anchor="middle">{m // 60}:00</text>'
        )
    out.append(f'<line class="axis" x1="{L}" x2="{W - R}" y1="{bottom}" y2="{bottom}"/>')
    kinds = set()
    for i, p in enumerate(order):
        y = T + ROW * i + ROW / 2
        mine = [r for r in rows if r["题号"] == p]
        who = "、".join(dict.fromkeys(r["作者"] for r in mine if r["作者"])) or "—"
        if i:
            out.append(
                f'<line class="row" x1="{L}" x2="{W - R}" y1="{y - ROW / 2}" y2="{y - ROW / 2}"/>'
            )
        out.append(
            f'<text class="name" x="{L - 16}" y="{y + 4.5}" text-anchor="middle">{esc(p)}</text>'
        )
        out.append(f'<text class="tick" x="{W - R + 14}" y="{y + 4}">{esc(who)}</text>')
        for r in mine:
            cx, kind = x(ledger.seconds(r["赛时"])), VERDICTS.get(r["结果"], "off")
            kinds.add(kind)
            out.append(mark(kind, cx, y))
            lines = [
                f"第 {r['序号']} 发 · {r['赛时']} · {p} 题",
                r["结果"] + (f"，错在测试点 {r['失败测试点']}" if r["失败测试点"] else ""),
                f"{r['作者'] or '作者待确认'}（{r['依据']}）",
            ]
            out.append(
                f'<circle class="hit" cx="{cx:.1f}" cy="{y}" r="12" tabindex="0" data-tip="{tip(lines)}"/>'
            )
    at = L
    for kind, label in (("ok", "通过"), ("bad", "被拒"), ("off", "编译错误或其他")):
        if kind in kinds:
            out.append(mark(kind, at + 6, 13))
            out.append(f'<text class="tick" x="{at + 18}" y="17">{label}</text>')
            at += 30 + 13 * len(label)
    out.append("</svg>")
    note = "每行一道题，按第一次提交的先后排，右边是写这道题的人。没有提交的题不画。"
    return figure("提交时间线", note, "".join(out), scroll=True)


def mark(kind, x, y):
    if kind == "ok":
        return f'<circle class="m-ok" cx="{x:.1f}" cy="{y}" r="6"/>'
    if kind == "bad":
        d = 4.2
        cross = f"M{x - d:.1f} {y - d}L{x + d:.1f} {y + d}M{x - d:.1f} {y + d}L{x + d:.1f} {y - d}"
        return f'<path class="m-ring" d="{cross}"/><path class="m-bad" d="{cross}"/>'
    return f'<circle class="m-off" cx="{x:.1f}" cy="{y}" r="4"/>'


def tiles(book):
    """首页的三个数：打了几场，最近一场，最靠前的一场。"""
    if not book.contests:
        return ""
    last = book.contests[-1]
    t = book.result(last)
    items = [
        (
            "打过的 VP",
            f"{len(book.contests)} 场",
            f"{book.contests[0]['date']} 到 {last['date']}",
        ),
        (
            "最近一场",
            f"{len(t['solved'])}/{last['problems']} 题",
            f"{ledger.day(last)} · {last['name']}，{book.board(last)}",
        ),
    ]
    ranked = [c for c in book.contests if first_board(c)]
    if ranked:
        best = min(ranked, key=lambda c: first_board(c)["rank"] / first_board(c)["teams"])
        b = first_board(best)
        zone = f"，{b['zone']}" if b.get("zone") else ""
        items.append(
            (
                "最靠前的一场",
                f"前 {ledger.percent(b['rank'], b['teams'])}%",
                f"{ledger.day(best)} · {best['name']}，{b['rank']}/{b['teams']}{zone}",
            )
        )
    cells = "".join(
        f'<div class="tile"><span class="tile-label">{esc(a)}</span>'
        f'<span class="tile-value">{esc(b)}</span><span class="tile-note">{esc(c)}</span></div>'
        for a, b, c in items
    )
    return f'<div class="tiles">{cells}</div>'


# ---------- 一页 ----------


class Page:
    def __init__(self, src):
        self.src, self.out = src, out_path(src)
        self.tex = src.endswith(".tex")
        self.title, self.short, self.intro = "", "", ""
        self.doc, self.heads, self.links, self.math = None, [], [], False
        self.text, self.hrefs = "", {}  # tex 的原文，和它里面每个链接在网站上的位置
        self.ids, self.targets = set(), []
        self.html, self.updated = "", ""

    @property
    def depth(self):
        return self.out.count("/")


class Site:
    def __init__(self, root=ROOT, url=URL, pretty=False, math="auto"):
        self.root, self.url, self.pretty, self.math = Path(root), url, pretty, math
        self.names = tracked(self.root)
        self.files = set(self.names)
        self.pages = {n: Page(n) for n in self.names if self.is_page(n)}
        self.problems, self.reported, self.assets, self.katex = [], set(), set(), None
        self.drawn = {}  # 由 tex 画出来的图：网站里的路径 → 编译好的 SVG
        taken = {}
        for page in self.pages.values():
            if page.out in taken:
                self.problems.append(f"{page.src}：和 {taken[page.out]} 会生成同一页，只留一份")
            taken[page.out] = page.src
        try:
            self.book = ledger.Ledger(self.root)
            self.contests = {c["id"]: c for c in self.book.contests}
        except (OSError, ValueError, KeyError):
            self.book, self.contests = None, {}

    def is_page(self, name):
        """Markdown 都是页面。tex 只有能单独编译的成果才是，图和被读进去的片段不是。"""
        if name.endswith(".md"):
            return name not in SKIP
        if not name.endswith(".tex"):
            return False
        try:
            return texdoc.is_document((self.root / name).read_text(encoding="utf-8"))
        except (OSError, UnicodeDecodeError):
            return False

    # ----- 链接 -----

    def href(self, page, target, frag=""):
        """从 page 这一页指到网站里的另一个文件。"""
        folder = self.pretty and posixpath.basename(target) == "index.html"
        if folder:
            target = posixpath.dirname(target)
        rel = posixpath.relpath(target or ".", posixpath.dirname(page.out) or ".")
        return quote(rel + "/" if folder else rel) + frag

    def link(self, page, target):
        """底稿里的链接换成网页上的地址。指到仓库里别的文件的，换成 GitHub 上的地址。"""
        if not target or target.startswith("#") or re.match(r"[a-z][a-z0-9+.-]*:", target, re.I):
            return target
        path, _, frag = target.partition("#")
        path = path.split("?", 1)[0]
        frag = "#" + frag if frag else ""
        rel = posixpath.normpath(posixpath.join(posixpath.dirname(page.src), path))
        if rel.startswith(".."):
            self.problems.append(f"{page.src}：链接指到了仓库外面：{target}")
            self.reported.add((page.src, unquote(target)))
            return target
        rel = "" if rel == "." else rel
        if rel in self.pages:
            return self.href(page, self.pages[rel].out, frag)
        if (self.root / rel).is_dir():
            index = posixpath.join(rel, "README.md")
            if index in self.pages:
                return self.href(page, self.pages[index].out, frag)
            return f"{REPO}/tree/main/{quote(rel)}"
        if rel in self.files or rel in self.drawn:
            if posixpath.splitext(rel)[1].lower() in PICTURES:
                self.assets.add(rel)
                return self.href(page, rel)
            return f"{REPO}/blob/main/{quote(rel)}{frag}"
        self.problems.append(f"{page.src}：链接指向不存在的文件：{target}")
        self.reported.add((page.src, unquote(target)))
        return target

    def site_path(self, page, target):
        """这一页上的一个链接落在网站的哪里，从网站的根算起。站外的地址原样返回。给 PDF 里的链接用。"""
        href = self.link(page, target)
        if not href or href.startswith("#") or re.match(r"[a-z][a-z0-9+.-]*:", href, re.I):
            return href
        return urljoin("/" + page.out, href)[1:]

    # ----- 读 -----

    def parse(self, page):
        text = (self.root / page.src).read_text(encoding="utf-8")
        if page.tex:
            try:
                page.title, page.doc, problems = texdoc.read(text, reserved=VIEWS)
            except texdoc.TexError as err:
                raise BuildError(f"{page.src}：{err}")
            self.problems += [f"{page.src}：{p}" for p in problems]
            page.text = text
            page.links = [
                posixpath.normpath(posixpath.join(posixpath.dirname(page.src), m))
                for m in texdoc.links(text)
            ]
        else:
            page.doc = json.loads(pandoc(["-f", READER, "-t", "json"], text))
            page.links = [
                posixpath.normpath(posixpath.join(posixpath.dirname(page.src), m))
                for m in re.findall(r"\]\(\s*<?([^)\s>#]+\.(?:md|tex))", text)
            ]
        blocks = page.doc["blocks"]
        for i, b in enumerate(blocks):
            if b["t"] == "Header" and b["c"][0] == 1 and not page.tex:
                page.title = plain(b["c"][2]).strip()
                del blocks[i]
                break
        page.title = page.title or posixpath.splitext(posixpath.basename(page.src))[0]
        page.short = tail(page.title)
        for b in blocks:
            if b["t"] == "Para":
                page.intro = plain(b["c"]).strip()[:140]
                break
        return page

    def picture(self, page, name):
        """tex 里的 \\includegraphics{fig-x} 没写扩展名。找到那张图；图是 tex 画的就先编译出来。"""
        if posixpath.splitext(name)[1].lower() in PICTURES or re.match(
            r"[a-z][a-z0-9+.-]*:", name, re.I
        ):
            return name
        rel = posixpath.normpath(posixpath.join(posixpath.dirname(page.src), name))
        for ext in sorted(PICTURES):
            if rel + ext in self.files:
                return name + ext
        if rel + ".tex" in self.files:
            try:
                self.drawn[rel + ".svg"] = draw(self.root, rel + ".tex")[1]
            except texdoc.TexError as err:
                self.problems.append(f"{rel}.tex：{err}")
            return name + ".svg"
        self.problems.append(f"{page.src}：找不到图 {name}（要有 {name}.svg 或 {name}.tex）")
        self.reported.add((page.src, name))
        return name

    def size(self, page, target):
        """矢量图按它自己的尺寸定宽高：比印在纸上放大一些，窄屏上跟着缩。"""
        if not target.lower().endswith(".svg") or re.match(r"[a-z][a-z0-9+.-]*:", target, re.I):
            return []
        rel = posixpath.normpath(posixpath.join(posixpath.dirname(page.src), target))
        path = self.drawn.get(rel) or self.root / rel
        try:
            with open(path, encoding="utf-8", errors="replace") as f:
                head = f.read(2000)
        except OSError:
            return []
        m = re.search(r"<svg\b[^>]*>", head, re.S)
        w = re.search(r'\bwidth="([\d.]+)(pt|px)?"', m[0]) if m else None
        h = re.search(r'\bheight="([\d.]+)(pt|px)?"', m[0]) if m else None
        if not w or not h:
            return []
        zoom = FIGURE_ZOOM * (4 / 3 if w[2] == "pt" else 1)
        return [
            ["width", str(round(float(w[1]) * zoom))],
            ["height", str(round(float(h[1]) * zoom))],
        ]

    def contest_of(self, page):
        parts = page.src.split("/")
        return self.contests.get(parts[1]) if len(parts) > 2 and parts[0] == "vp" else None

    def widget(self, page, name, args):
        """<!-- web:名字 参数 --> 换成从台账算出来的图。台账读不了时留空。"""
        if not self.book:
            return ""
        if name == "trend":
            return trend(self.book)
        if name == "tiles":
            return tiles(self.book)
        if name == "timeline":
            c = self.contests.get(args[0]) if args else self.contest_of(page)
            if not c:
                self.problems.append(
                    f"{page.src}：web:timeline 要写场次 id，或者放在 vp/<场次>/ 里"
                )
                return ""
            return timeline(self.book, c)
        self.problems.append(f"{page.src}：不认识的 web:{name}，可以用 trend、tiles、timeline")
        return ""

    def transform(self, page):
        """改语法树：链接、图、提示框、判定的小标签，并收集小标题和公式。"""
        formulas = []

        def fix_html(text):
            def swap(m):
                return f'{m[1]}="{esc(self.link(page, html.unescape(m[2])), quote=True)}"'

            return re.sub(r'\b(href|src)="([^"]*)"', swap, text)

        def visit(el):
            kind, c = el["t"], el.get("c")
            if kind in ("Link", "Image"):
                if kind == "Image":
                    if page.tex:
                        c[2][0] = self.picture(page, c[2][0])
                    size = self.size(page, c[2][0])
                    c[0][2] = size + c[0][2]
                    if size and int(size[0][1]) > WIDE_FIGURE:
                        c[0][1].append("wide")
                c[2][0] = self.link(page, c[2][0])
            elif kind == "Header":
                if 2 <= c[0] <= 3:
                    page.heads.append((c[0], c[1][0], plain(c[2]).strip()))
            elif kind == "Math":
                page.math = True
                formulas.append(el)
            elif kind in ("RawBlock", "RawInline") and c[0] == "html":
                m = re.fullmatch(r"<!--\s*web:([a-z]+)((?:\s+\S+)*?)\s*-->", c[1].strip())
                if m:
                    return [raw(self.widget(page, m[1], m[2].split()), kind == "RawBlock")]
                if re.fullmatch(r"<!--\s*pagebreak\s*-->", c[1].strip()):
                    return [raw('<div class="page-break"></div>')]
                c[1] = fix_html(c[1])
            elif kind == "BlockQuote":
                box = alert(el)
                if box:
                    walk(box, visit)  # 框里的链接、图和公式也要处理
                return box
            elif kind == "Table":
                walk(c[4], chip)  # 只给表身的格子加：表头里的 WA 是栏目名
                tidy_table(c)
            return None

        walk(page.doc["blocks"], visit)
        if page.tex:
            page.hrefs = {t: self.site_path(page, t) for t in texdoc.hrefs(page.text)}
        return formulas

    # ----- 公式 -----

    def katex_home(self):
        """找到或装好 KaTeX。回来的是包的目录，用不了就是 None。"""
        if self.math == "mathml" or not shutil.which("node"):
            return None
        base = self.root / ".cache/web"
        home = base / "node_modules/katex"
        try:
            if json.loads((home / "package.json").read_text(encoding="utf-8"))["version"] == KATEX:
                return home
        except (OSError, ValueError, KeyError):
            pass
        if not shutil.which("npm"):
            return None
        base.mkdir(parents=True, exist_ok=True)
        cmd = ["npm", "install", "--no-save", "--no-audit", "--no-fund", "--prefix", str(base)]
        proc = run(cmd + [f"katex@{KATEX}"], timeout=600)
        return home if proc.returncode == 0 and (home / "package.json").exists() else None

    def typeset(self, jobs):
        """把收集到的公式一次交给 KaTeX。jobs 是 (页, 公式元素) 的列表。"""
        if not jobs:
            return
        self.katex = self.katex_home()
        if not self.katex:
            if self.math == "katex":
                raise BuildError("KaTeX 用不了：需要 node 和 npm，第一次还要联网下载。")
            return
        keys = list(dict.fromkeys((el["c"][0]["t"] == "DisplayMath", el["c"][1]) for _, el in jobs))
        proc = run(["node", "-e", KATEX_JS, str(self.katex)], json.dumps(keys), timeout=600)
        if proc.returncode != 0:
            raise BuildError("KaTeX 没跑起来：" + proc.stderr.strip()[-400:])
        done = dict(zip(keys, json.loads(proc.stdout)))
        for page, el in jobs:
            got = done[(el["c"][0]["t"] == "DisplayMath", el["c"][1])]
            if "error" in got:
                self.problems.append(f"{page.src}：公式排不出来：{el['c'][1]}（{got['error']}）")
            else:
                el["t"], el["c"] = "RawInline", ["html", got["html"]]

    # ----- 写 -----

    def render(self, page):
        body = pandoc(
            ["-f", "json", "-t", "html5", "--mathml", "--wrap=none"],
            json.dumps(page.doc, ensure_ascii=False),
        )
        body = body.replace("<table", '<div class="table-wrap"><table').replace(
            "</table>", "</table></div>"
        )
        page.ids = set(html.unescape(x) for x in re.findall(r'\bid="([^"]+)"', body))
        if page.tex:
            page.ids |= set(VIEWS)
        page.targets = [html.unescape(x) for x in re.findall(r'\b(?:href|src)="([^"]*)"', body)]
        page.html = self.frame(page, body)

    def check_links(self):
        """正文里的站内链接都要落在网站里的一页或一张图上，带 # 的还要真有那个位置。"""
        by_out = {p.out: p for p in self.pages.values()}
        for page in self.pages.values():
            for target in page.targets:
                if re.match(r"[a-z][a-z0-9+.-]*:|//", target, re.I):
                    continue
                if (page.src, unquote(target)) in self.reported:
                    continue
                path, _, frag = target.partition("#")
                path, other = unquote(path.split("?", 1)[0]), page
                if path:
                    where = posixpath.normpath(posixpath.join(posixpath.dirname(page.out), path))
                    where = "" if where == "." else where
                    other = by_out.get(where) or by_out.get(posixpath.join(where, "index.html"))
                    if not other and where not in self.assets:
                        self.problems.append(f"{page.src}：链接没有落在网站里：{unquote(target)}")
                        continue
                if other and frag and unquote(frag) not in other.ids:
                    self.problems.append(f"{page.src}：链接里的位置找不到：{unquote(target)}")

    def section(self, page):
        top = page.src.split("/")[0] if "/" in page.src else ""
        for name, folders, _ in SECTIONS:
            if top in folders or (not top and name == HOME_SECTION and page.src != "README.md"):
                return name
        return ""

    def nav(self, page):
        here = self.section(page)
        links = []
        for name, _, first in SECTIONS:
            if first in self.pages:
                on = ' class="on" aria-current="true"' if name == here else ""
                links.append(f'<a href="{self.href(page, self.pages[first].out)}"{on}>{name}</a>')
        return "".join(links)

    def ordered(self, folder):
        """一个目录里的页面：先是首页，再按首页里提到的先后，剩下的按名字。"""
        mine = [p for p in self.pages.values() if posixpath.dirname(p.src) == folder]
        index = self.pages.get(posixpath.join(folder, "README.md"))
        seen = list(index.links) if index else []
        rank = {src: i for i, src in enumerate(seen)}
        mine.sort(key=lambda p: (p is not index, rank.get(p.src, len(rank)), p.src))
        return mine

    def side(self, page):
        """左边的栏目目录。"""
        here = self.section(page)
        folders = next((f for name, f, _ in SECTIONS if name == here), [])
        if not folders:
            return ""
        out = []

        def item(p, label):
            on = ' class="on" aria-current="page"' if p is page else ""
            return f'<li><a href="{self.href(page, p.out)}"{on}>{esc(label)}</a></li>'

        def group(folder, top):
            pages = self.ordered(folder)
            index = self.pages.get(posixpath.join(folder, "README.md"))
            subs = sorted(
                {
                    posixpath.dirname(p.src)
                    for p in self.pages.values()
                    if posixpath.dirname(posixpath.dirname(p.src)) == folder
                }
            )
            if not pages and not subs:
                return
            c = self.contests.get(posixpath.basename(folder)) if folder.startswith("vp/") else None
            head = f"{ledger.day(c)} {c['name']}" if c else (index.title if index else folder)
            if not top:
                out.append(f'<li class="group"><span>{esc(head)}</span><ul>')
            for p in pages:
                label = "事实页" if c and p is index else p.title if top or p is index else p.short
                if not top and p is index and not c:
                    label = "总览"
                out.append(item(p, label))
            for sub in subs:
                group(sub, False)
            if not top:
                out.append("</ul></li>")

        for folder in folders:
            group(folder, True)
        if here == HOME_SECTION:
            for p in self.pages.values():
                if "/" not in p.src and p.src != "README.md":
                    out.append(item(p, p.title))
        return "<ul>" + "".join(out) + "</ul>"

    def crumbs(self, page):
        if page.src == "README.md":
            return ""
        home = self.pages.get("README.md")
        trail = [f'<a href="{self.href(page, home.out)}">首页</a>'] if home else []
        here = self.section(page)
        first = next((f for name, _, f in SECTIONS if name == here), None)
        if first in self.pages and self.pages[first] is not page:
            trail.append(f'<a href="{self.href(page, self.pages[first].out)}">{here}</a>')
        folder = posixpath.dirname(page.src)
        index = self.pages.get(posixpath.join(folder, "README.md"))
        if index and index is not page and index.src != first:
            trail.append(f'<a href="{self.href(page, index.out)}">{esc(index.title)}</a>')
        return " / ".join(trail)

    def toc(self, page):
        if len(page.heads) < 3:
            return ""
        items = "".join(
            f'<li class="l{level}"><a href="#{quote(ident)}">{esc(text)}</a></li>'
            for level, ident, text in page.heads
        )
        return f"<ul>{items}</ul>"

    def pdf_name(self, page):
        """导出的 PDF 叫什么。场次的页面写清日期、编号、比赛和内容。"""
        c = self.contest_of(page)
        if c:
            kind = "事实页" if page.src.endswith("/README.md") else page.short
            return slug(f"{c['date']} · {c.get('code', '')} · {c['name']} · {kind}") + ".pdf"
        return slug(page.title) + ".pdf"

    def frame(self, page, body):
        root = "../" * page.depth
        home = page.src == "README.md"
        side, toc, crumbs = self.side(page), self.toc(page), self.crumbs(page)
        title = page.title if home else f"{page.title} · {NAME}"
        header = css_text(f"{NAME} {NAME_EN}　/　{page.title}")
        stamp = f"更新于 {page.updated}" if page.updated else ""
        math = (
            f'<link rel="stylesheet" href="{root}assets/katex/katex.min.css">'
            if page.math and self.katex
            else ""
        )
        # 手填的表要一面排满一页，页边距收窄一些
        tight = "margin: 15mm 15mm 14mm; " if 'class="sheet"' in body else ""
        layout = (
            "home" if home else "doc" + (" has-side" if side else "") + (" has-toc" if toc else "")
        )
        source = f"{REPO}/blob/main/{quote(page.src)}"
        home_href = self.href(page, "index.html")
        name = esc(self.pdf_name(page)[:-4], quote=True)
        marks = ""
        if page.tex:
            # 三种看法靠网址里的 #pdf、#tex 切换：这两个记号排在最前面，样式表照着它们显示
            marks = "".join(f'<span class="at" id="{v}"></span>' for v in VIEWS)
            tabs = "".join(
                f'<a href="#{v}" data-view="{v or "text"}">{label}</a>'
                for v, label in [("", "正文"), *VIEWS.items()]
            )
            meta = f'<span class="views" role="group" aria-label="换一种看法">{tabs}</span>'
            file = quote(posixpath.basename(page.src))
            body = f"""<div class="pane pane-text">
{body}
</div>
<section class="pane pane-pdf" aria-label="PDF">
<!--pdf--><p class="pane-note">这一页的 PDF 还没有编译。运行 <code>python3 tools/web.py pdf</code>，它用 XeLaTeX 从同一份 tex 排出来。</p><!--/pdf-->
</section>
<section class="pane pane-tex" aria-label="tex 源文件">
<p class="pane-bar"><a class="btn" href="{file}" download>下载 tex</a><a class="btn quiet" href="{source}">在 GitHub 上看</a><span>正文和 PDF 都从这一份排出来，版式在 <a href="{REPO}/blob/main/tex/{texdoc.CLASS}.cls">tex/{texdoc.CLASS}.cls</a></span></p>
<pre class="tex-source"><code>{esc(page.text)}</code></pre>
</section>"""
        else:
            meta = (
                f'<!--pdf--><button class="btn" type="button" data-print="{name}">导出 PDF</button>'
                f'<!--/pdf--><a class="btn quiet" href="{source}">看源文件</a>'
            )
        return f"""<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)}</title>
<meta name="description" content="{esc(page.intro, quote=True)}">
{math}<link rel="stylesheet" href="{root}assets/style.css">
<style>@page {{ {tight}@top-left {{ content: "{header}"; }} @bottom-left {{ content: "{css_text(stamp)}"; }} }}</style>
<script>try{{var t=localStorage.getItem("theme");if(t)document.documentElement.dataset.theme=t}}catch(e){{}}</script>
</head>
<body class="{layout}">
<a class="skip" href="#main">跳到正文</a>
<header class="top">
<a class="brand" href="{home_href}" aria-label="{NAME} 首页"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M21.5 2.5 2.8 9.6c-.6.2-.6 1 0 1.2l6.9 2.5 2.5 6.9c.2.6 1 .6 1.2 0L21.5 2.5Zm-11.3 10 6.5-5.2-5.2 6.5-.5 3.1-1.3-3.9Z"/></svg><b>{NAME}</b><span>{NAME_EN}</span></a>
<nav class="nav" aria-label="栏目">{self.nav(page)}</nav>
<div class="tools"><button class="theme" type="button" aria-label="切换深色和浅色" title="切换深色和浅色"></button><a href="{REPO}" aria-label="GitHub 上的仓库">GitHub</a></div>
</header>
<div class="shell">
{f'<nav class="side" aria-label="本栏目">{side}</nav>' if side else ''}
<main id="main">
{f'<details class="menu"><summary>本栏目的页面</summary>{side}</details>' if side else ''}
<article>
{marks}<header class="head">
{f'<p class="crumbs">{crumbs}</p>' if crumbs else ''}
<h1>{esc(page.title)}</h1>
<p class="meta">{meta}{f'<span class="stamp">{esc(stamp)}</span>' if stamp else ''}</p>
</header>
{body}
</article>
<footer class="foot">{NAME} {NAME_EN} · 这一页由仓库里的 <a href="{source}">{esc(page.src)}</a> 生成</footer>
</main>
{f'<aside class="toc" aria-label="本页目录"><b>本页目录</b>{toc}</aside>' if toc else ''}
</div>
<script src="{root}assets/app.js" defer></script>
</body>
</html>
"""

    def dates(self):
        """每一页最后一次改动的日期，从 git 里取。取不到就不写。

        提交里记的时区各不相同，云端做的提交记的是 UTC。所以只取提交的时刻，自己换成北京时间的日期。
        """
        try:
            out = subprocess.run(
                ["git", "-C", str(self.root), "log", "--format=%x00%ct", "--name-only", "-z"],
                capture_output=True,
                check=True,
            ).stdout.decode("utf-8")
        except (OSError, subprocess.CalledProcessError):
            return
        day = ""
        for token in out.split("\0"):
            token = token.strip("\n")
            if re.fullmatch(r"\d{9,}", token):
                day = datetime.datetime.fromtimestamp(int(token), ZONE).date().isoformat()
            elif token in self.pages and not self.pages[token].updated:
                self.pages[token].updated = day

    def build(self, out):
        if not shutil.which("pandoc"):
            raise BuildError(
                "没有找到 pandoc。先装上：apt install pandoc，或 brew install pandoc。"
            )
        out = Path(out)
        if out.exists() and (
            not out.is_dir() or (any(out.iterdir()) and not (out / "pages.json").exists())
        ):
            raise BuildError(f"{out} 里有别的东西，不是上次生成的网页。换一个目录，或者先清空它。")
        pages = list(self.pages.values())
        with ThreadPoolExecutor(max_workers=os.cpu_count() or 2) as pool:
            list(pool.map(self.parse, pages))
            jobs = []
            for page in pages:
                jobs += [(page, el) for el in self.transform(page)]
            self.typeset(jobs)
            self.dates()
            list(pool.map(self.render, pages))
        self.check_links()
        if out.exists():
            shutil.rmtree(out)
        for page in pages:
            target = out / page.out
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(page.html, encoding="utf-8")
        for name in sorted(self.assets):
            target = out / name
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(self.drawn.get(name) or self.root / name, target)
        for page in pages:
            if page.tex:  # tex 原样放一份，页面上能下载
                shutil.copyfile(self.root / page.src, out / page.src)
        shutil.copytree(self.root / "web", out / "assets")
        if self.katex:
            (out / "assets/katex/fonts").mkdir(parents=True)
            shutil.copyfile(self.katex / "dist/katex.min.css", out / "assets/katex/katex.min.css")
            for font in (self.katex / "dist/fonts").glob("*.woff2"):
                shutil.copyfile(font, out / "assets/katex/fonts" / font.name)
        (out / ".nojekyll").write_text("", encoding="utf-8")
        (out / "pages.json").write_text(
            json.dumps(
                [
                    {"html": p.out, "pdf": self.pdf_name(p), "title": p.title, "src": p.src}
                    | ({"links": p.hrefs} if p.tex else {})
                    for p in sorted(pages, key=lambda p: p.out)
                ],
                ensure_ascii=False,
                indent=1,
            ),
            encoding="utf-8",
        )
        return pages


def alert(el):
    """> [!NOTE] 这类 GitHub 的提示框换成带颜色的框。普通引用块不动。"""
    blocks = el["c"]
    if not blocks or blocks[0]["t"] != "Para" or not blocks[0]["c"]:
        return None
    first = blocks[0]["c"]
    m = re.fullmatch(r"\[!([A-Z]+)\]", first[0].get("c", "") if first[0]["t"] == "Str" else "")
    if not m or m[1] not in ALERTS:
        return None
    rest = first[1:]
    while rest and rest[0]["t"] in ("SoftBreak", "LineBreak", "Space"):
        rest = rest[1:]
    body = ([{"t": "Para", "c": rest}] if rest else []) + blocks[1:]
    lead = body[0]["c"][0] if body and body[0]["t"] == "Para" and body[0]["c"] else None
    label = (
        []
        if lead and lead["t"] == "Strong"
        else [raw(f'<p class="alert-title">{ALERTS[m[1]]}</p>')]
    )
    return [{"t": "Div", "c": [["", ["alert", m[1].lower()], []], label + body]}]


def chip(el):
    """表格的格子以判定（AC、WA 这些）开头的，给这个词加上颜色。"""
    if el["t"] != "Plain" or not el["c"] or el["c"][0]["t"] != "Str":
        return None
    kind = VERDICTS.get(el["c"][0]["c"])
    if not kind or (len(el["c"]) > 1 and el["c"][1]["t"] != "Space"):
        return None
    first = {"t": "Span", "c": [["", ["v", "v-" + kind], []], el["c"][:1]]}
    return [{"t": "Plain", "c": [first] + el["c"][1:]}]


def tidy_table(c):
    """没有表头的表不留一行空表头；很短的格子不折行（日期、时间、账号）。"""
    head = c[3][1]
    if head and not any(plain(cell[4]).strip() for row in head for cell in row[1]):
        c[3][1] = []
    rows = [row for body in c[4] for row in body[3]] + c[3][1]
    for row in rows:
        for cell in row[1]:
            blocks = cell[4]
            if len(blocks) != 1 or blocks[0]["t"] != "Plain":
                continue
            text = plain(blocks[0]["c"]).strip()
            short = len(text) <= 10 or (len(text) <= 20 and text.isascii() and " " not in text)
            if (
                text
                and short
                and not any(x["t"] in ("LineBreak", "RawInline") for x in blocks[0]["c"])
            ):
                blocks[0]["c"] = [{"t": "Span", "c": [["", ["nw"], []], blocks[0]["c"]]}]


# ---------- 导出 PDF ----------


def cached(root, kind, *parts):
    """按内容起名的工作目录。内容没变，上次编译的结果就还能用。"""
    digest = hashlib.sha256()
    for part in parts:
        digest.update(part if isinstance(part, bytes) else str(part).encode("utf-8"))
        digest.update(b"\0")
    return Path(root) / ".cache/web" / kind / digest.hexdigest()[:20]


def style(root):
    """版式文件的内容。它一改，所有的 PDF 都要重编。"""
    try:
        return (Path(root) / "tex" / f"{texdoc.CLASS}.cls").read_bytes()
    except OSError:
        return b""


def draw(root, src):
    """编译一张 tex 画的图。返回 (PDF, SVG)：PDF 放进成果的 PDF，SVG 放到网页上。"""
    root = Path(root)
    text = (root / src).read_text(encoding="utf-8")
    work = cached(root, "fig", text, style(root))
    pdf, svg = work / "main.pdf", work / "main.svg"
    if not (pdf.exists() and svg.exists()):
        shutil.rmtree(work, ignore_errors=True)
        folder = root / posixpath.dirname(src)
        made, problems = texdoc.compile(text, work, inputs=[root / "tex", folder], runs=2)
        if not made or problems:
            raise texdoc.TexError("；".join(problems) or "没有编译出来")
        texdoc.pdf_to_svg(made, svg)
    return pdf, svg


def browser():
    """找一个能无界面打印的 Chrome 或 Chromium。"""
    names = ["google-chrome", "google-chrome-stable", "chromium", "chromium-browser", "chrome"]
    paths = [
        os.environ.get("CHROME", ""),
        *names,
        "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
        "/Applications/Chromium.app/Contents/MacOS/Chromium",
        "/opt/pw-browsers/chromium",
    ]
    for p in paths:
        found = shutil.which(p) if p else None
        if found:
            return found
    return None


def print_copy(text, page_url):
    """给打印用的一份：折叠的内容全部展开，站内链接写成完整地址。"""

    def absolute(m):
        target = html.unescape(m[2])
        if target.startswith("#") or re.match(r"[a-z][a-z0-9+.-]*:", target, re.I):
            return m[0]
        return f'{m[1]}href="{esc(urljoin(page_url, target), quote=True)}"'

    text = re.sub(r"<details(?![^>]*\bopen\b)", "<details open", text)
    return re.sub(r'(<a\b[^>]*?\s)href="([^"]*)"', absolute, text)


FIGURES = threading.Lock()


def typeset(root, out, p, url, chrome, no_sandbox, notes):
    """一份 tex 成果用 XeLaTeX 编成 PDF，放到网页旁边，再把页面上 PDF 那一栏填好。"""
    root = Path(root)
    folder = (root / p["src"]).parent
    text = (root / p["src"]).read_text(encoding="utf-8")
    base = url.rstrip("/") + "/"

    def absolute(target):
        to = p.get("links", {}).get(target, target)
        if to and not to.startswith("#") and not re.match(r"[a-z][a-z0-9+.-]*:", to, re.I):
            to = urljoin(base, to)
        return quote(to, safe="%:/?#[]@!$&'()*+,;=-._~")

    source = texdoc.relink(text, absolute)
    figures = []  # (tex 里写的名字, 准备好的 PDF, 它的内容)
    for name in dict.fromkeys(texdoc.pictures(text)):
        ext = posixpath.splitext(name)[1].lower()
        if ext == ".svg" or ext == ".tex":
            return f"{p['src']}：\\includegraphics{{{name}}} 不写扩展名，网页用 SVG，PDF 用转好的那一份"
        if ext:
            continue  # 位图 XeLaTeX 自己放得进去
        if (folder / f"{name}.svg").exists():
            seed = (folder / f"{name}.svg").read_bytes()
            made = cached(root, "fig", seed) / "main.pdf"
            with FIGURES:  # 两份成果用同一张图时，只准备一次
                if not made.exists():
                    made.parent.mkdir(parents=True, exist_ok=True)
                    texdoc.svg_to_pdf(folder / f"{name}.svg", made, chrome, sandbox=not no_sandbox)
        elif (folder / f"{name}.tex").exists():
            seed = (folder / f"{name}.tex").read_bytes()
            with FIGURES:
                made = draw(root, posixpath.join(posixpath.dirname(p["src"]), f"{name}.tex"))[0]
        elif any((folder / f"{name}{e}").exists() for e in PICTURES):
            continue
        else:
            return f"{p['src']}：找不到图 {name}"
        figures.append((name, made, seed))
    work = cached(root, "tex", source, style(root), *[seed for _, _, seed in figures])
    if not (work / "done").exists():
        shutil.rmtree(work, ignore_errors=True)
        for name, made, _ in figures:
            (work / name).parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(made, work / f"{name}.pdf")
        made, problems = texdoc.compile(source, work, inputs=[root / "tex", folder])
        if not made or problems:
            return f"{p['src']}：" + ("；".join(problems) or "没有编译出来")
        (work / "done").write_text("", encoding="utf-8")
    count, (over, worst) = texdoc.page_count(work), texdoc.overfull(work)
    if over:
        notes.append(f"{p['src']}：PDF 里有 {over} 处超出版心，最多 {worst:.0f}pt，打开看一眼")
    page = out / p["html"]
    shutil.copyfile(work / "main.pdf", page.with_name(p["pdf"]))
    file = quote(p["pdf"])
    viewer = (
        f'<p class="pane-bar"><a class="btn" href="{file}" target="_blank" rel="noopener">'
        f'在新标签页打开</a><a class="btn quiet" href="{file}" '
        f'download="{esc(p["pdf"], quote=True)}">下载 PDF</a>'
        f"<span>{count} 页，由同一份 tex 用 XeLaTeX 排版</span></p>"
        f'<div class="pdf-frame" data-pdf="{file}" data-title="{esc(p["title"], quote=True)}">'
        '<p class="pane-note">这个浏览器不在页面里显示 PDF，点上面的按钮打开。</p></div>'
    )
    text = page.read_text(encoding="utf-8")
    text = re.sub(r"<!--pdf-->.*?<!--/pdf-->", lambda m: viewer, text, count=1, flags=re.S)
    page.write_text(text, encoding="utf-8")
    return None


def export(out, url=URL, only=None, jobs=4, root=ROOT):
    """给 _site/ 里的每一页出一份 PDF，放在网页旁边，再把页面上的按钮换成它。

    tex 写的成果用 XeLaTeX 编译，Markdown 的页面用浏览器打印。
    返回 (出了几份, 没出来的, 出来了但要看一眼的)。
    """
    out = Path(out).resolve()
    chrome = browser()
    if not chrome:
        raise BuildError("没有找到 Chrome 或 Chromium。装一个，或者用环境变量 CHROME 指到它。")
    pages = json.loads((out / "pages.json").read_text(encoding="utf-8"))
    if only:
        pages = [p for p in pages if p["html"] in only]
    sandbox = (
        ["--no-sandbox"] if os.environ.get("CI") or getattr(os, "geteuid", lambda: 1)() == 0 else []
    )
    notes = []

    def one(p):
        if p.get("src", "").endswith(".tex"):
            try:
                return typeset(root, out, p, url, chrome, bool(sandbox), notes)
            except (texdoc.TexError, OSError) as err:
                return f"{p['src']}：{err}"
        source = out / p["html"]
        copy = source.with_name(source.name[:-5] + ".print.html")
        target = source.with_name(p["pdf"])
        text = source.read_text(encoding="utf-8")
        copy.write_text(print_copy(text, posixpath.join(url, p["html"])), encoding="utf-8")
        try:
            with tempfile.TemporaryDirectory() as profile:
                cmd = [chrome, "--headless", "--disable-gpu", *sandbox, "--no-pdf-header-footer"]
                cmd += ["--generate-pdf-document-outline", f"--user-data-dir={profile}"]
                cmd += [f"--print-to-pdf={target}", copy.as_uri()]
                proc = subprocess.run(cmd, capture_output=True, timeout=180)
        except subprocess.TimeoutExpired:
            return f"{p['html']}：打印超时"
        finally:
            copy.unlink(missing_ok=True)
        if proc.returncode != 0 or not target.exists() or target.stat().st_size < 1000:
            return f"{p['html']}：没有打印出来"
        link = (
            f'<a class="btn" href="{quote(p["pdf"])}" download="{esc(p["pdf"], quote=True)}">'
            "导出 PDF</a>"
        )
        text = re.sub(r"<!--pdf-->.*?<!--/pdf-->", lambda m: link, text, count=1, flags=re.S)
        source.write_text(text, encoding="utf-8")
        return None

    with ThreadPoolExecutor(max_workers=jobs) as pool:
        errors = [e for e in pool.map(one, pages) if e]
    return len(pages) - len(errors), errors, notes


# ---------- 命令 ----------


def cmd_build(args):
    site = Site(args.root, args.url, args.pretty, args.math)
    pages = site.build(args.out)
    for p in dict.fromkeys(site.problems):
        print("✗", p)
    if site.problems:
        print(f"{len(dict.fromkeys(site.problems))} 处要处理，网页先不要发布。")
        return 1
    how = "KaTeX" if site.katex else "MathML"
    print(f"已生成 {len(pages)} 页，在 {args.out}/。公式用 {how} 排。")
    print(f"本机看：python3 -m http.server -d {args.out} 8000，再打开 http://localhost:8000/")
    return 0


def cmd_pdf(args):
    done, errors, notes = export(args.out, args.url, set(args.pages), args.jobs, args.root)
    for e in errors:
        print("✗", e)
    for n in notes:
        print("！", n)
    print(f"已出 {done} 份 PDF，和网页放在一起。")
    return 1 if errors else 0


def main(argv=None):
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument("--root", default=ROOT, help=argparse.SUPPRESS)
    sub = parser.add_subparsers(dest="command", required=True)
    build = sub.add_parser("build", help="把仓库里的 tex 和 Markdown 生成网页")
    build.add_argument("--out", default="_site", help="写到哪个目录，默认 _site")
    build.add_argument("--url", default=URL, help="网站部署后的地址")
    build.add_argument("--pretty", action="store_true", help="目录首页的链接不带 index.html")
    build.add_argument("--math", choices=["auto", "katex", "mathml"], default="auto")
    build.set_defaults(run=cmd_build)
    pdf = sub.add_parser(
        "pdf", help="给生成好的每一页出 PDF：tex 用 XeLaTeX 编译，其余用浏览器打印"
    )
    pdf.add_argument("pages", nargs="*", help="只出这几页，写网页的相对路径；不写就是全部")
    pdf.add_argument("--out", default="_site")
    pdf.add_argument("--url", default=URL, help="PDF 里的站内链接指到这个地址")
    pdf.add_argument("--jobs", type=int, default=4, help="同时开几个浏览器")
    pdf.set_defaults(run=cmd_pdf)
    args = parser.parse_args(argv)
    try:
        return args.run(args)
    except (BuildError, OSError, ValueError, KeyError) as err:
        print(f"网页没有生成：{err}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
