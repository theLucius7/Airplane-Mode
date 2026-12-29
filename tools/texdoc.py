#!/usr/bin/env python3
"""读飞行模式的 tex，编译它的 PDF。

成果写成 tex，版式在 tex/airplane.cls，写法见 playbook/report.md。这里做两件事：

read 把一份 tex 读成 pandoc 的语法树，样子和从 Markdown 读出来的一样，网页那边不用分两套。
pandoc 认得大部分 LaTeX。它认不得的几样（提示的标题、表格的列、原样的代码）在交给它之前
先换个写法，读回来再还原。它跳过去的命令会报出来，免得网页上悄悄少一段。

compile 用 XeLaTeX 把一份 tex 编成 PDF，图先各自准备好。
"""

import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import unicodedata

CLASS = "airplane"
READER = "latex-smart-auto_identifiers"
ALERTS = {"note": "说明", "tip": "做法", "important": "要点", "warning": "注意", "caution": "警示"}
QUOTES = {"key", "quote", "quotation"}
SMALL = {"aside", "small", "footnotesize"}
PLAIN = {"center", "flushleft", "flushright", "samepage", "minipage"}
CODE = {"lstlisting": None, "Verbatim": "text", "verbatim": "text"}
# listings 里语言的名字 → 网页上代码块的类名
LANGUAGES = {"c++": "cpp", "c": "c", "python": "python", "bash": "sh", "sh": "sh", "java": "java"}
TABLES = {"xltabular": 2, "tabularx": 2, "tabular*": 2, "longtable": 1, "tabular": 1}
# pandoc 跳过也不影响内容的命令：只管 PDF 的版面
LAYOUT = {
    "tightlist", "centering", "raggedright", "raggedleft", "noindent", "par", "clearpage", "newpage",
    "pagebreak", "nopagebreak", "smallskip", "medskip", "bigskip", "vspace", "hspace", "vfill", "hfill",
    "Needspace", "needspace", "allowbreak", "linebreak", "nolinebreak", "sloppy", "small", "footnotesize",
    "normalsize", "large", "Large", "appendix", "maketitle", "tableofcontents", "endhead", "endfirsthead",
    "endfoot", "endlastfoot", "toprule", "midrule", "bottomrule", "hline", "addlinespace", "cmidrule",
    "arraybackslash", "label", "protect", "relax", "quad", "qquad", "enspace", "thinspace", "strut",
    "displaystyle", "textstyle", "bfseries", "sffamily", "ttfamily", "rmfamily", "itshape", "mdseries",
    "upshape", "selectfont", "color", "phantomsection", "leavevmode", "null",
}  # fmt: skip
# 交给 pandoc 之前塞进正文的记号，用私用区的字符，正文里不会有
BREAK, APOS, QUOTE, GRAVE, BLANK, DASH = "\ue000", "\ue001", "\ue002", "\ue003", "\ue004", "\ue005"
OPEN, CLOSE = "\ue010", "\ue011"
MARKS = {APOS: "'", QUOTE: '"', GRAVE: "`", BLANK: " ", DASH: "-"}
# XeLaTeX 排正文时会做的连写，网页照着做，两边才一样
LIGATURES = [
    ("---", "—"),
    ("--", "–"),
    ("``", "“"),
    ("''", "”"),
    ("`", "‘"),
    ("'", "’"),
    ('"', "”"),
]
SPILL = 10  # 一页多出来这么多 pt 就算排到了页面外面：再多就压到页码了
RERUN = re.compile(
    r"Rerun to get|Rerun LaTeX|Label\(s\) may have changed|Table widths have changed"
)


class TexError(Exception):
    pass


def is_document(text):
    """是一份能单独编译的成果，不是被别的文件读进去的片段，也不是版式。"""
    return bool(re.search(r"^[^%\n]*\\documentclass(\[[^\]]*\])?\{" + CLASS + r"\}", text, re.M))


def title(text):
    """\\title 里的标题，只留文字。不用 pandoc，台账和检查脚本列目录时用。"""
    m = re.search(r"^[^%\n]*\\title\s*\{", text.partition("\\begin{document}")[0], re.M)
    if not m:
        return ""
    name = group(text, m.end() - 1)[0]
    name = re.sub(
        r"\\([%#&_{}$])", r"\1", re.sub(r"\\[A-Za-z]+\s*|~", " ", name.replace("\\ ", " "))
    )
    return re.sub(r"\s+", " ", name.replace("{", "").replace("}", "")).strip()


# ---------- 交给 pandoc 之前 ----------


def group(text, i):
    """text[i] 是左花括号。返回括号里的内容和右括号后面的位置。"""
    if i >= len(text) or text[i] != "{":
        raise TexError(f"这里应该是花括号：{text[max(0, i - 30) : i + 10]!r}")
    depth, j = 0, i
    while j < len(text):
        ch = text[j]
        if ch == "\\":
            j += 2
            continue
        if ch == "{":
            depth += 1
        elif ch == "}":
            depth -= 1
            if depth == 0:
                return text[i + 1 : j], j + 1
        j += 1
    raise TexError(f"花括号没有配对：{text[i : i + 40]!r}")


def skip_space(text, i):
    while i < len(text) and text[i] in " \t\n":
        i += 1
    return i


def options(text, i):
    """text[i] 是左方括号时，返回可选参数的内容和右方括号后面的位置。花括号里的方括号不算。没有就原地返回。"""
    if i >= len(text) or text[i] != "[":
        return None, i
    depth, j = 0, i + 1
    while j < len(text):
        ch = text[j]
        if ch == "\\":
            j += 2
            continue
        if ch == "{":
            depth += 1
        elif ch == "}":
            depth -= 1
        elif ch == "]" and depth == 0:
            return text[i + 1 : j], j + 1
        j += 1
    raise TexError(f"方括号没有配对：{text[i : i + 40]!r}")


def strip_comments(text):
    """去掉 % 开头的注释。\\% 不是注释。整行都是注释时连这一行一起去掉。"""
    out = []
    for line in text.split("\n"):
        m = re.search(r"(?<!\\)(?:\\\\)*%", line)
        if not m:
            out.append(line)
        elif line[: m.end() - 1].strip():
            out.append(line[: m.end() - 1] + "\ue0ff")  # 行尾的注释把换行吃掉
    return "\n".join(out).replace("\ue0ff\n", "")


def take_code(body, store):
    """把原样的代码整块拿走，留一个记号。pandoc 和后面的改写都不会碰到里面的字符。"""
    names = "|".join(re.escape(n) for n in CODE)
    pattern = re.compile(
        r"\\begin\{(" + names + r")\}(\[[^\]\n]*\])?[ \t]*\n?(.*?)\n?[ \t]*\\end\{\1\}", re.S
    )

    def swap(m):
        lang = CODE[m[1]]
        if m[1] == "lstlisting":
            named = re.search(r"language\s*=\s*\{?(?:\[[^\]]*\])?([A-Za-z+#]+)", m[2] or "")
            lang = LANGUAGES.get(named[1].lower(), named[1].lower()) if named else "text"
        store.append((lang, m[3]))
        return f"\n\n\\begin{{texcode}}{len(store) - 1}\\end{{texcode}}\n\n"

    body = pattern.sub(swap, body)

    def verb(m):
        store.append((None, m[2]))
        return f"{OPEN}{len(store) - 1}{CLOSE}"

    return re.sub(r"\\verb\*?([^\sA-Za-z*])(.*?)\1", verb, body)


def columns(spec):
    """表格的列写法化简成 pandoc 认得的 l、c、r。"""
    out, i = [], 0
    while i < len(spec):
        ch = spec[i]
        if ch in " \t\n|":
            i += 1
        elif ch in "@!><":
            _, i = group(spec, skip_space(spec, i + 1))
        elif ch == "*":
            count, i = group(spec, skip_space(spec, i + 1))
            inner, i = group(spec, skip_space(spec, i))
            out += columns(inner) * int(count)
        elif ch in "lcr":
            out.append(ch)
            i += 1
        elif ch in "XYW":
            out.append("c" if ch == "W" else "l")
            i += 1
        elif ch in "pmbLCRZ":
            out.append({"C": "c", "R": "r"}.get(ch, "l"))
            _, i = group(spec, skip_space(spec, i + 1))
        else:
            raise TexError(f"表格里有不认识的列：{ch}（整个写法是 {spec}）")
    return out


def swap_spans(inner):
    """\\multicolumn{3}{@{}l}{..} 的列写法也化简，pandoc 才认得这一格横跨几列。"""
    out, at = [], 0
    for m in re.finditer(r"\\multicolumn\s*\{(\d+)\}\s*(?=\{)", inner):
        if m.start() < at:
            continue
        spec, i = group(inner, m.end())
        out.append(inner[at : m.end()] + "{" + ("".join(columns(spec)) or "l") + "}")
        at = i
    out.append(inner[at:])
    return "".join(out)


def swap_tables(body):
    names = "|".join(re.escape(n) for n in TABLES)
    start = re.compile(r"\\begin\{(" + names + r")\}")
    out, at = [], 0
    while True:
        m = start.search(body, at)
        if not m:
            break
        name, i = m[1], m.end()
        if TABLES[name] == 2:
            _, i = group(body, skip_space(body, i))
        else:
            _, i = options(body, i)
        spec, i = group(body, skip_space(body, i))
        end = body.find("\\end{" + name + "}", i)
        if end < 0:
            raise TexError(f"\\begin{{{name}}} 没有对应的 \\end")
        inner = body[i:end].replace("\\tabularnewline", "\\\\")
        # 行尾的 \\* 和 \\[2pt] 只管 PDF 里的分页和行距，网页不用
        inner = swap_spans(re.sub(r"\\\\[ \t]*(\*|\[[^\]\n]*\])+", r"\\\\", inner))
        plain = "longtable" if name in ("xltabular", "longtable") else "tabular"
        out.append(body[at : m.start()])
        out.append(f"\\begin{{{plain}}}{{{''.join(columns(spec))}}}{inner}\\end{{{plain}}}")
        at = end + len(name) + 6
    out.append(body[at:])
    return "".join(out)


def swap_hints(body):
    """\\begin{hint}{标题} 的标题换成一个环境，pandoc 才分得清哪些字是标题。"""
    out, at = [], 0
    for m in re.finditer(r"\\begin\{hint\}", body):
        if m.start() < at:
            continue
        i = skip_space(body, m.end())
        if i >= len(body) or body[i] != "{":
            continue  # 没写标题：读回来以后再报
        title, i = group(body, i)
        out.append(body[at : m.end()])
        out.append(f"\n\\begin{{hinttitle}}{title}\\end{{hinttitle}}\n\n")
        at = i
    out.append(body[at:])
    return "".join(out)


def swap_code(body):
    """\\texttt 里的引号和连着的短横在 PDF 上照原样印，pandoc 却会读成弯引号和破折号。先换成记号。"""
    out, at = [], 0
    for m in re.finditer(r"\\texttt\s*\{", body):
        if m.start() < at:
            continue
        inner, i = group(body, m.end() - 1)
        out.append(body[at : m.end()])
        inner = re.sub(r"--+", lambda m: DASH * len(m[0]), inner)
        out.append(inner.replace("'", APOS).replace("`", GRAVE) + "}")
        at = i
    out.append(body[at:])
    return "".join(out)


def mark_tight(body):
    """各项之间没有空行的列表是紧的，和 Markdown 一样：在它前面放一个记号，读回来以后照着排。

    只看这一层：里面套着的列表各算各的。写了 \\tightlist 的不管有没有空行都算紧的。
    """
    token = re.compile(
        r"\\(begin|end)\{(?:itemize|enumerate)\}|\\item(?![A-Za-z])|\\tightlist(?![A-Za-z])"
    )
    blank = re.compile(r"\n[ \t]*\n")
    stack, tight = [], []
    for m in token.finditer(body):
        if m[1] == "begin":
            stack.append({"at": m.start(), "from": None, "loose": False, "forced": False})
        elif not stack:
            continue
        elif m[1] == "end":
            top = stack.pop()
            if top["from"] is not None and blank.search(body, top["from"], m.start()):
                top["loose"] = True
            if top["forced"] or (top["from"] is not None and not top["loose"]):
                tight.append(top["at"])
            if stack and stack[-1]["from"] is not None:
                stack[-1]["from"] = m.end()  # 套着的那个列表里的空行不算这一层的
        elif m[0] == "\\tightlist":
            stack[-1]["forced"] = True
        else:
            top = stack[-1]
            if top["from"] is not None and blank.search(body, top["from"], m.start()):
                top["loose"] = True
            top["from"] = m.end()
    out, at = [], 0
    for i in sorted(tight):
        out.append(body[at:i] + "\\begin{texmark}tight\\end{texmark}\n")
        at = i
    return "".join(out) + body[at:]


def prepare(text):
    """把一份 tex 改成 pandoc 读得对的样子。返回改好的全文、拿出来的代码、图的替代文字。"""
    text = text.replace("\r\n", "\n")
    head, sep, body = text.partition("\\begin{document}")
    if not sep:
        raise TexError("没有 \\begin{document}")
    body = body.split("\\end{document}")[0]
    codes, alts = [], []
    body = strip_comments(take_code(body, codes))
    head = strip_comments(head)
    meta = []
    for name in ("title", "subtitle"):
        m = re.search(r"\\" + name + r"\s*\{", head)
        if m:
            meta.append(f"\\{name}{{{group(head, m.end() - 1)[0]}}}")
    body = swap_tables(swap_hints(body))
    body = swap_code(body)
    body = re.sub(r"\\newline\b[ \t]*", BREAK, body)
    for name, mark in (
        ("textquotesingle", APOS),
        ("textquotedbl", QUOTE),
        ("textasciigrave", GRAVE),
    ):
        body = re.sub(r"\\" + name + r"(\{\}|\b[ \t]*)", mark, body)
    body = re.sub(r"\\\\|\\ ", lambda m: m[0] if m[0] == "\\\\" else BLANK, body)
    body = re.sub(r"-\{\}(?=-)", DASH, mark_tight(body))  # a-{}-b：两个短横不连成破折号

    for m in re.finditer(r"\\includegraphics(?![A-Za-z])", body):
        given = options(body, skip_space(body, m.end()))[0] or ""
        found = re.search(r"\balt\s*=\s*\{", given)
        alts.append(group(given, found.end() - 1)[0] if found else "")
    return "\n".join(meta) + "\n\\begin{document}\n" + body + "\n\\end{document}\n", codes, alts


# ---------- pandoc 读回来以后 ----------


def raw(text, block=False):
    return {"t": "RawBlock" if block else "RawInline", "c": ["html", text]}


def text_of(node):
    """语法树里的一段压成纯文字。给标题算网页上的位置用，和 pandoc 的算法一致。"""
    if isinstance(node, list):
        return "".join(text_of(x) for x in node)
    if not isinstance(node, dict):
        return ""
    kind, c = node.get("t"), node.get("c")
    if kind == "Str":
        return c
    if kind in ("Space", "SoftBreak", "LineBreak"):
        return " "
    if kind in ("Code", "Math"):
        return c[1]
    if kind == "RawInline":
        return ""
    return text_of(c)


def ident(text, seen):
    """标题在网页上的位置名，算法和 GitHub、pandoc 读 Markdown 时一样，Markdown 改成 tex 以后旧链接还能用。"""
    keep = {"Mn", "Mc", "Me", "Pc"}
    out = []
    for ch in text.lower():
        if ch.isspace():
            out.append("-")
        elif ch in "-_" or unicodedata.category(ch)[0] in "LN" or unicodedata.category(ch) in keep:
            out.append(ch)
    base = "".join(out) or "section"
    name, n = base, 0
    while name in seen:
        n += 1
        name = f"{base}-{n}"
    seen.add(name)
    return name


def untex(text):
    """一小段不带命令的 tex 文字（图的替代文字）还原成它印出来的字。"""
    text = re.sub(r"\\textbackslash(\{\}|\b ?)", "\ue0fe", text)
    text = re.sub(r"\\([%#&_{}$])", r"\1", text.replace("~", " "))
    return text.replace("\ue0fe", "\\")


def wide(ch):
    return unicodedata.east_asian_width(ch) in ("W", "F")


class Shaper:
    """把 pandoc 读 tex 得到的语法树，整理成和读 Markdown 一样的形状。"""

    def __init__(self, codes, alts):
        self.codes, self.alts, self.problems = codes, list(alts), []
        self.pictures = 0

    # ----- 行内 -----

    def code(self, text):
        for mark, ch in MARKS.items():
            text = text.replace(mark, ch)
        return text

    def math(self, text):
        """公式里的记号换回原来的命令：公式照原样交给 KaTeX 和 XeLaTeX。"""
        for mark, command in (
            (BLANK, "\\ "),
            (BREAK, "\\newline "),
            (APOS, "'"),
            (QUOTE, '"'),
            (GRAVE, "`"),
        ):
            text = text.replace(mark, command)
        return text

    def split(self, text):
        """一段文字里的记号还原成换行、引号和行内代码，其余的字做 XeLaTeX 的连写。"""
        out = []
        for part in re.split(f"({BREAK}|{OPEN}\\d+{CLOSE}|[{''.join(MARKS)}])", text):
            if not part:
                continue
            if part == BREAK:
                out.append({"t": "LineBreak"})
            elif part[0] == OPEN:
                out.append({"t": "Code", "c": [["", [], []], self.codes[int(part[1:-1])][1]]})
            elif part in MARKS:
                if out and out[-1]["t"] == "Str" and part != BLANK:
                    out[-1]["c"] += MARKS[part]
                elif part == BLANK:
                    out.append({"t": "Space"})
                else:
                    out.append({"t": "Str", "c": MARKS[part]})
            else:
                for a, b in LIGATURES:
                    part = part.replace(a, b)
                if out and out[-1]["t"] == "Str":
                    out[-1]["c"] += part
                else:
                    out.append({"t": "Str", "c": part})
        return out

    def inlines(self, items):
        out = []
        for el in items:
            kind, c = el["t"], el.get("c")
            if kind == "Str":
                out += self.split(c)
            elif kind == "Span" and c[0] == ["", [], []]:
                out += self.inlines(c[1])  # 一对花括号，没有别的意思
            elif kind == "Code":
                c[1] = self.code(c[1])
                out.append(el)
            elif kind == "Math":
                c[1] = self.math(c[1])
                out.append(el)
            elif kind == "Image":
                self.picture(el)
                out.append(el)
            elif kind == "Link":
                if "uri" in c[0][1]:  # \url：印出来的就是网址本身，不做连写
                    c[0][1].remove("uri")
                    c[1] = [{"t": "Str", "c": c[2][0]}]
                else:
                    c[1] = self.inlines(c[1])
                kinds = dict(c[0][2])
                if kinds.get("reference-type"):
                    self.problems.append(
                        f"\\ref{{{kinds.get('reference', '')}}} 在网页上没有编号可填。"
                        "标题不自动编号，写成 \\hyperref[名字]{第 3 节} 这样"
                    )
                    c[0][2] = []
                out.append(el)
            elif kind in (
                "Strong",
                "Emph",
                "Underline",
                "Strikeout",
                "Superscript",
                "Subscript",
                "SmallCaps",
            ):
                el["c"] = self.inlines(c)
                out.append(el)
            elif kind in ("Span", "Quoted", "Cite"):
                c[-1 if kind != "Cite" else 1] = self.inlines(c[-1 if kind != "Cite" else 1])
                out.append(el)
            elif kind == "Note":
                el["c"] = self.blocks(c)
                out.append(el)
            else:
                out.append(el)
        return self.join(out)

    def join(self, items):
        """换行两边都是汉字时不留空格，和 XeLaTeX 排出来的一样。挨着的两段文字并成一段。"""
        out = []
        for i, el in enumerate(items):
            if el["t"] == "SoftBreak" and out and i + 1 < len(items):
                a, b = out[-1], items[i + 1]
                if (
                    a["t"] == "Str"
                    and b["t"] == "Str"
                    and a["c"]
                    and b["c"]
                    and wide(a["c"][-1])
                    and wide(b["c"][0])
                ):
                    continue
            if el["t"] == "Str" and out and out[-1]["t"] == "Str":
                out[-1]["c"] += el["c"]
            else:
                out.append(el)
        return out

    def picture(self, el):
        attr, alt, target = el["c"]
        given = self.alts[self.pictures] if self.pictures < len(self.alts) else ""
        self.pictures += 1
        attr[2] = [kv for kv in attr[2] if kv[0] not in ("width", "height", "alt", "scale")]
        if given:
            el["c"][1] = self.split(untex(given))
        elif text_of(alt).strip() == "image":
            el["c"][1] = []

    # ----- 块 -----

    def small(self, blocks):
        for b in blocks:
            if b["t"] in ("Para", "Plain"):
                b["c"] = [raw("<small>")] + b["c"] + [raw("</small>")]
        return blocks

    def alert(self, name, blocks):
        lead = blocks[0]["c"][0] if blocks and blocks[0]["t"] == "Para" and blocks[0]["c"] else None
        label = (
            []
            if lead and lead["t"] == "Strong"
            else [raw(f'<p class="alert-title">{ALERTS[name]}</p>', True)]
        )
        return {"t": "Div", "c": [["", ["alert", name], []], label + blocks]}

    def hint(self, blocks):
        title = []
        if blocks and blocks[0]["t"] == "Div" and "hinttitle" in blocks[0]["c"][0][1]:
            for b in blocks[0]["c"][1]:
                title += b.get("c", []) if b["t"] in ("Para", "Plain") else []
            blocks = blocks[1:]
        else:
            self.problems.append("hint 要写标题：\\begin{hint}{第一层 · 方向}")
        summary = {"t": "Plain", "c": [raw("<summary>")] + title + [raw("</summary>")]}
        return [raw("<details>", True), summary] + blocks + [raw("</details>", True)]

    def table(self, el):
        c = el["c"]
        c[2] = [[a, {"t": "ColWidthDefault"}] for a, _ in c[2]]
        rows = (
            [r for r in c[3][1]]
            + [r for body in c[4] for r in body[2] + body[3]]
            + [r for r in c[5][1]]
        )
        for row in rows:
            for cell in row[1]:
                cell[4] = self.blocks(cell[4])
        return el

    def tighten(self, el):
        for item in el["c"][1] if el["t"] == "OrderedList" else el["c"]:
            for b in item:
                if b["t"] == "Para":
                    b["t"] = "Plain"

    def blocks(self, items):
        out, tight = [], False
        for el in items:
            kind, c = el["t"], el.get("c")
            if kind in ("Para", "Plain"):
                el["c"] = self.inlines(c)
                if el["c"]:
                    out.append(el)
            elif kind == "Header":
                c[0] = min(c[0] + 1, 6)
                c[1][1] = [x for x in c[1][1] if x != "unnumbered"]
                c[2] = self.inlines(c[2])
                out.append(el)
            elif kind in ("BulletList", "OrderedList"):
                lists = c[1] if kind == "OrderedList" else c
                lists[:] = [self.blocks(item) for item in lists]
                if kind == "OrderedList":  # 版式里编号都是 1. 2. 3.
                    c[0][1:] = [{"t": "Decimal"}, {"t": "Period"}]
                if tight:
                    self.tighten(el)
                out.append(el)
            elif kind == "BlockQuote":
                el["c"] = self.blocks(c)
                out.append(el)
            elif kind == "Table":
                out.append(self.table(el))
            elif kind == "Figure":
                body = self.blocks(c[2])
                caption = self.blocks(c[1][1])
                for b in body:
                    out.append({"t": "Para", "c": b["c"]} if b["t"] == "Plain" else b)
                out += self.small(
                    [{"t": "Para", "c": b["c"]} for b in caption if b["t"] in ("Para", "Plain")]
                )
            elif kind == "Div":
                names, inner = c[0][1], c[1]
                name = names[0] if names else ""
                if name == "texcode":
                    lang, text = self.codes[int(text_of(inner).strip())]
                    out.append({"t": "CodeBlock", "c": [["", [lang] if lang else [], []], text]})
                elif name == "texmark":
                    tight = True
                    continue
                elif name in ALERTS:
                    out.append(self.alert(name, self.blocks(inner)))
                elif name in QUOTES:
                    out.append({"t": "BlockQuote", "c": self.blocks(inner)})
                elif name == "hint":
                    out += self.hint(self.blocks(inner))
                elif name == "hinttitle":
                    el["c"][1] = self.blocks(inner)
                    out.append(el)
                elif name in SMALL:
                    out += self.small(self.blocks(inner))
                elif name in PLAIN:
                    out += self.blocks(inner)
                else:
                    self.problems.append(f"网页不认识 \\begin{{{name}}}，里面的内容照普通段落排了")
                    out += self.blocks(inner)
            elif kind == "DefinitionList":
                for term, defs in c:
                    term[:] = self.inlines(term)
                    defs[:] = [self.blocks(d) for d in defs]
                out.append(el)
            else:
                out.append(el)
            tight = False
        return out


def anchors(blocks, reserved=()):
    """给每个标题定位置名，把 \\label 起的名字换成它，\\hyperref 的链接跟着改。

    reserved 是页面自己要用的位置名，标题不能占。
    """
    seen, names, links = set(reserved), {}, []

    def visit(node):
        if isinstance(node, list):
            for x in node:
                visit(x)
        elif isinstance(node, dict):
            if node.get("t") == "Header":
                label = node["c"][1][0]
                node["c"][1][0] = ident(text_of(node["c"][2]).strip(), seen)
                if label:
                    names[label] = node["c"][1][0]
            elif node.get("t") == "Link":
                links.append(node)
            elif node.get("t") == "Span" and node["c"][0][0]:
                seen.add(node["c"][0][0])  # 正文里的 \label：留着原名
            visit(node.get("c"))

    visit(blocks)
    missing = []
    for link in links:
        target = link["c"][2][0]
        if target.startswith("#"):
            if target[1:] in names:
                link["c"][2][0] = "#" + names[target[1:]]
            elif target[1:] not in seen:
                missing.append(target[1:])
    return missing


def skipped(log):
    """pandoc 跳过去的命令里，会让网页少内容的那些。"""
    out = []
    for m in re.finditer(r"\[INFO\] Skipped '(.*?)' at .*? line \d+ column \d+", log, re.S):
        what = m[1].strip()
        name = re.match(r"\\([A-Za-z@]+)", what)
        if name and name[1] in LAYOUT:
            continue
        if what.startswith(("\\begin{", "\\end{")):
            continue  # 不认识的环境在整理语法树时报，这里不重复
        if re.fullmatch(r"\[[^\]]*\]", what):
            continue  # 环境的可选参数
        out.append(what)
    return list(dict.fromkeys(out))


def unsupported(text):
    """写法上网页排不对、PDF 却照样编得过的地方。交给 pandoc 之前先在原文里查一遍。"""
    out = []
    if not title(text):
        out.append("没有写 \\title{…}：网页的标题、PDF 的文件名和页眉都从它来")
    head, found, _ = text.partition("\\begin{document}")
    head = strip_comments(head) if found else ""
    head = re.sub(r"\\documentclass(\[[^\]]*\])?\{[^{}]*\}", "", head, count=1)
    for name in ("title", "subtitle"):
        m = re.search(r"\\" + name + r"\s*\{", head)
        if m:
            head = head[: m.start()] + head[group(head, m.end() - 1)[1] :]
    if head.strip():
        out.append(
            "\\begin{document} 前面只写 \\title 和 \\subtitle。别的命令和宏包网页读不到，"
            f"版式要改就改 tex/{CLASS}.cls"
        )
    for m in commands(text, r"\\(input|include|subfile|import)\b"):
        out.append(f"\\{m[1]} 读进别的文件，网页读不到。一份成果只写一个 tex 文件")
    for m in commands(text, r"\\begin\{(tabularx|xltabular)\}"):
        end = text.find("\\end{" + m[1] + "}", m.end())
        if re.search(r"\\verb\*?[^A-Za-z\s]", text[m.end() : end if end > 0 else len(text)]):
            out.append(
                f"{m[1]} 的格子里不能用 \\verb，XeLaTeX 编不过。写成 \\texttt{{…}}，里面的 \\ {{ }} % # & _ 要转义"
            )
    if any(target.startswith("#") for target in hrefs(text)):
        out.append(
            "页内的链接写成 \\hyperref[名字]{文字}，名字是标题后面 \\label 起的。\\href{#…} 在 PDF 里点不动"
        )
    return out


def read(text, reserved=()):
    """读一份 tex。返回 (标题, pandoc 的语法树, 要处理的问题)。reserved 见 anchors。"""
    source, codes, alts = prepare(text)
    proc = subprocess.run(
        ["pandoc", "-f", READER, "-t", "json", "--verbose"],
        input=source,
        capture_output=True,
        text=True,
        encoding="utf-8",
        timeout=300,
    )
    if proc.returncode != 0:
        raise TexError("pandoc 读不了这份 tex：" + proc.stderr.strip()[-400:])
    doc = json.loads(proc.stdout)
    shaper = Shaper(codes, alts)
    meta = doc.get("meta", {})
    title = text_of(shaper.inlines(meta["title"]["c"])).strip() if "title" in meta else ""
    blocks = shaper.blocks(doc["blocks"])
    if "subtitle" in meta:
        blocks.insert(
            0, shaper.small([{"t": "Para", "c": shaper.inlines(meta["subtitle"]["c"])}])[0]
        )
    problems = unsupported(text) + shaper.problems
    problems += [
        f"\\hyperref[{name}] 指的 \\label{{{name}}} 找不到" for name in anchors(blocks, reserved)
    ]
    problems += [f"网页排不出 {what}，换成版式里有的写法" for what in skipped(proc.stderr)]
    doc["meta"], doc["blocks"] = {}, blocks
    return title, doc, list(dict.fromkeys(problems))


def quiet(text):
    """不算正文的那几段在哪里，是一串 (起, 止)：原样照排的代码、\\verb，还有注释。"""
    names = "|".join(re.escape(n) for n in CODE)
    pattern = r"\\begin\{(" + names + r")\}.*?\\end\{\1\}|\\verb\*?([^\sA-Za-z*]).*?\2"
    spans = [m.span() for m in re.finditer(pattern, text, re.S)]
    for m in re.finditer(r"(?<!\\)(?:\\\\)*(%.*)$", text, re.M):
        if not any(a <= m.start(1) < b for a, b in spans):
            spans.append(m.span(1))
    return spans


def commands(text, pattern):
    """正文里某个命令出现的地方。代码和注释里的不算。"""
    spans = quiet(text)
    for m in re.finditer(pattern, text):
        if not any(a <= m.start() < b for a, b in spans):
            yield m


def pictures(text):
    """一份 tex 里用到的图，写的是 \\includegraphics 里的名字。"""
    out = []
    for m in commands(text, r"\\includegraphics(?![A-Za-z])"):
        i = skip_space(text, options(text, skip_space(text, m.end()))[1])
        if i < len(text) and text[i] == "{":
            out.append(group(text, i)[0].strip())
    return out


def unescape(url):
    """\\href 里的地址去掉 tex 的转义。"""
    return re.sub(r"\\([%#&_{}~])", r"\1", url)


def escape(url):
    return re.sub(r"([%#&{}])", r"\\\1", url)


def hrefs(text):
    """一份 tex 里 \\href 的地址，照出现的先后。"""
    return [unescape(group(text, m.end() - 1)[0]) for m in commands(text, r"\\href\s*\{")]


def links(text):
    """一份 tex 里 \\href 指到的仓库里的文件，给目录排先后用。"""
    found = [target.partition("#")[0] for target in hrefs(text)]
    return [t for t in found if t and not re.match(r"[a-z][a-z0-9+.-]*:", t, re.I)]


def relink(text, fn):
    """把 \\href 的地址逐个交给 fn 换掉。PDF 里的站内链接要写成完整的网址。"""
    out, at = [], 0
    for m in commands(text, r"\\href\s*\{"):
        target, i = group(text, m.end() - 1)
        out.append(text[at : m.end()])
        out.append(escape(fn(unescape(target))) + "}")
        at = i
    out.append(text[at:])
    return "".join(out)


# ---------- 编译 ----------


def engine():
    return shutil.which("xelatex")


def compile(source, workdir, inputs=(), jobname="main", runs=4, timeout=600):
    """用 XeLaTeX 编译 source 这段 tex，在 workdir 里做。返回 (PDF 的路径或 None, 要处理的问题)。

    inputs 是找版式、图和被读进去的文件的目录。引用和长表的宽度要多跑几遍才稳定。
    """
    xelatex = engine()
    if not xelatex:
        raise TexError(
            "没有找到 xelatex。装 TeX Live：apt install texlive-xetex texlive-lang-chinese，见 tools/README.md。"
        )
    workdir = Path(workdir)
    workdir.mkdir(parents=True, exist_ok=True)
    (workdir / f"{jobname}.tex").write_text(source, encoding="utf-8")
    env = dict(os.environ)
    env["TEXINPUTS"] = os.pathsep.join(
        [str(Path(p).resolve()) for p in inputs] + [env.get("TEXINPUTS", "")]
    )
    env["max_print_line"] = "1000"
    cmd = [
        xelatex,
        "-interaction=nonstopmode",
        "-halt-on-error",
        "-no-shell-escape",
        f"{jobname}.tex",
    ]
    log = ""
    for _ in range(runs):
        try:
            proc = subprocess.run(cmd, cwd=workdir, env=env, capture_output=True, timeout=timeout)
        except subprocess.TimeoutExpired:
            return None, ["编译超时"]
        log = (workdir / f"{jobname}.log").read_text(encoding="utf-8", errors="replace")
        if proc.returncode != 0:
            return None, errors(log) or [
                "XeLaTeX 没有编译出来，看 " + str(workdir / f"{jobname}.log")
            ]
        if not RERUN.search(log):
            break
    pdf = workdir / f"{jobname}.pdf"
    return (pdf if pdf.exists() else None), warnings(log)


def page_count(workdir, jobname="main"):
    """编出来的 PDF 有几页，从编译记录里读。"""
    log = (Path(workdir) / f"{jobname}.log").read_text(encoding="utf-8", errors="replace")
    found = re.findall(r"Output written on .*?\((\d+) pages?", log, re.S)
    return int(found[-1]) if found else 0


def overfull(workdir, jobname="main", limit=12):
    """编译出来的版面里超出版心的地方：有几处，最多超出多少 pt。不算错，但要看一眼。"""
    log = (Path(workdir) / f"{jobname}.log").read_text(encoding="utf-8", errors="replace")
    sizes = [float(x) for x in re.findall(r"Overfull \\hbox \(([\d.]+)pt too wide\)", log)]
    return sum(1 for x in sizes if x > limit), max(sizes, default=0.0)


def errors(log):
    out = []
    for m in re.finditer(r"^! (.*)$(?:\n(?!l\.\d).*)*?\n(l\.\d+ .*)$", log, re.M):
        out.append(f"{m[1].strip()}（{m[2].strip()[:120]}）")
    return out[:5]


def warnings(log):
    """编译通过了，但内容不全的地方：缺字、引用找不到。"""
    out = []
    missing = sorted(
        set(re.findall(r"Missing character: There is no (\S+) \((U\+[0-9A-F]+)\)", log))
    )
    if missing:
        out.append(
            "字体里没有这些字，PDF 上是空的："
            + "、".join(f"{ch}（{code}）" for ch, code in missing)
        )
    undefined = sorted(set(re.findall(r"Reference `([^']+)' on page", log)))
    if undefined:
        out.append("这些 \\label 找不到：" + "、".join(undefined))
    tall = re.findall(r"Overfull \\vbox \(([\d.]+)pt too high\) has occurred while \\output", log)
    boxed = "tcolorbox Warning: The upper box part has become overfull" in log
    if boxed or any(float(x) > SPILL for x in tall):
        out.append(
            "有内容排到了页面外面，PDF 上看不到。多半是一张比一页还高的表：把它换成能跨页的 xltabular"
        )
    return out


# ---------- 图 ----------


def svg_size(path):
    """矢量图的宽和高，单位是 pt。没写单位的按 pt 算：这些图是从 PDF 转出来的。"""
    with open(path, encoding="utf-8", errors="replace") as f:
        head = f.read(4000)
    m = re.search(r"<svg\b[^>]*>", head, re.S)
    size = []
    for name in ("width", "height"):
        found = re.search(rf'\b{name}="([\d.]+)(pt|px)?"', m[0]) if m else None
        if not found:
            box = re.search(r'\bviewBox="[\d.\s-]*?([\d.]+)\s+([\d.]+)"', m[0]) if m else None
            if not box:
                raise TexError(f"{path} 没有写宽高")
            return float(box[1]), float(box[2])
        size.append(float(found[1]) * (0.75 if found[2] == "px" else 1))
    return size[0], size[1]


def svg_to_pdf(svg, pdf, chrome, sandbox=True):
    """用浏览器把一张 SVG 打印成同样大小的 PDF，XeLaTeX 才放得进去。"""
    svg, pdf = Path(svg).resolve(), Path(pdf).resolve()
    w, h = svg_size(svg)
    page = pdf.with_suffix(".html")
    page.write_text(
        "<!doctype html><meta charset='utf-8'><style>"
        f"@page{{size:{w}pt {h}pt;margin:0}}html,body{{margin:0;padding:0}}"
        f"img{{display:block;width:{w}pt;height:{h}pt}}</style><img src='{svg.as_uri()}'>",
        encoding="utf-8",
    )
    profile = pdf.with_suffix(".profile")
    cmd = [
        chrome,
        "--headless",
        "--disable-gpu",
        "--no-pdf-header-footer",
        f"--user-data-dir={profile}",
    ]
    cmd += ([] if sandbox else ["--no-sandbox"]) + [f"--print-to-pdf={pdf}", page.as_uri()]
    try:
        proc = subprocess.run(cmd, capture_output=True, timeout=120)
    finally:
        page.unlink(missing_ok=True)
        shutil.rmtree(profile, ignore_errors=True)
    if proc.returncode != 0 or not pdf.exists():
        raise TexError(f"{svg.name} 没有转成 PDF")
    return pdf


def pdf_to_svg(pdf, svg):
    """把编译出来的一张图转成 SVG，给网页用。"""
    tool = shutil.which("pdftocairo")
    if not tool:
        raise TexError("没有找到 pdftocairo。装 poppler：apt install poppler-utils。")
    proc = subprocess.run(
        [tool, "-svg", "-f", "1", "-l", "1", str(pdf), str(svg)], capture_output=True, timeout=120
    )
    if proc.returncode != 0 or not Path(svg).exists():
        raise TexError(f"{Path(pdf).name} 没有转成 SVG")
    return Path(svg)
