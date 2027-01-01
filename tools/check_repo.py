#!/usr/bin/env python3
"""提交前检查：不该公开的东西有没有混进仓库。只读，不改任何文件。

查会被提交的每个文件：像密钥的字符串、Drive 的链接和文件 ID、邮箱、本机路径；
录屏、音频、字体、模型、压缩包；提交源码、字幕和整理稿；data/ 下的表和 vp/ 下的命名；
PDF 和编译的中间文件（成果的源文件是 tex，PDF 由网页编出来）；tex 和版式放的位置；
矢量图里嵌的位图、脚本和外链；Markdown 和 tex 里的相对链接、tex 用到的图；文件大小。
查不到图片里的字。
"""

import argparse
import json
from pathlib import Path
import posixpath
import re
import subprocess
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import texdoc

ROOT = Path(__file__).resolve().parents[1]
LIMIT = 20 * 1024 * 1024
LEDGER = {
    "data/contests.json",
    "data/submissions.csv",
    "data/problems.csv",
    "data/upsolves.csv",
}
BANNED = {
    "录屏或音频": {".mov", ".mp4", ".mkv", ".webm", ".m4a", ".mp3", ".wav", ".aac", ".flac"},
    "字幕": {".srt", ".vtt"},
    "压缩包": {".zip", ".7z", ".rar", ".tar", ".gz", ".tgz", ".xz"},
    "字体": {".ttf", ".ttc", ".otf", ".woff", ".woff2"},
    "模型或二进制": {
        ".safetensors",
        ".gguf",
        ".onnx",
        ".pt",
        ".pth",
        ".ckpt",
        ".bin",
        ".exe",
        ".o",
        ".so",
        ".dylib",
    },
    "编译的中间文件": {".aux", ".toc", ".xdv", ".fls", ".fdb_latexmk", ".synctex"},
}
SOURCE = {".cpp", ".cc", ".cxx", ".c", ".h", ".hpp", ".py", ".java", ".rs", ".go", ".kt"}
CODE_DIRS = {"参考代码", "对拍"}
# 成果的源文件是 tex，版式在 tex/ 下。PDF 由网页从同一份 tex 编出来，不放进来。
TEX_HOMES = ("vp", "training", "playbook", "templates")
STYLES = {".cls", ".sty"}
STYLE_HOME = "tex"
PICTURE_HOMES = ("vp", "training", "playbook")
IMAGES = {".png", ".jpg", ".jpeg", ".gif", ".webp"}
SVG_EMBED = re.compile(
    r"<\s*(?:image|script|foreignObject)\b|\b(?:href|src)\s*=\s*[\"'](?!#)", re.I
)
VERDICTS = "AC|WA|TLE|MLE|RE|CE|PE|ILE"

HEX40 = re.compile(r"(?<![0-9A-Fa-f])[0-9A-Fa-f]{40}(?![0-9A-Fa-f])")
DRIVE_ID = re.compile(
    r"(?<![A-Za-z0-9_-])1[A-Za-z0-9_-]{32}(?:[A-Za-z0-9_-]{11})?(?![A-Za-z0-9_-])"
)
# npm 锁定文件里每个包的校验和，随机的一长串，里面有一截会长得像 Drive 的文件 ID
CHECKSUM = re.compile(r"sha512-[A-Za-z0-9+/]{86}==")
PATTERNS = [
    (
        "Drive 或 Google 文档的链接",
        re.compile(
            r"(?:drive|docs)\.google\.com/[^\s)\"'<>]*(?:/d/|/folders/|[?&]id=)[A-Za-z0-9_-]{10,}"
        ),
    ),
    ("私钥", re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----")),
    (
        "像访问令牌",
        re.compile(r"\b(?:ghp_|gho_|github_pat_|hf_|sk-ant-|sk-|AIza)[A-Za-z0-9_-]{24,}"),
    ),
    (
        "写死的 Codeforces 密钥",
        re.compile(r"CF_API_(?:KEY|SECRET)[\"']?\s*[=:]\s*[\"']?[A-Za-z0-9]{16,}"),
    ),
    ("带签名的接口地址", re.compile(r"apiSig=[0-9A-Fa-f]{16,}")),
    ("本机路径", re.compile(r"(?:/Users|[A-Za-z]:\\Users)[/\\][^/\\\s\"'<>|()\[\]]+[/\\]")),
]
EMAIL = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)*\.[A-Za-z]{2,}")
EMAIL_OK = re.compile(r"noreply|@example\.|^git@github\.com$")
LINK = re.compile(r"\]\(\s*<?([^)\s>]+)>?(?:\s+\"[^\"]*\")?\s*\)")
FENCE = re.compile(r"^(```|~~~).*?^\1[^\n]*$", re.S | re.M)
INLINE = re.compile(r"`[^`\n]*`")


def tracked(root):
    try:
        out = subprocess.run(
            [
                "git",
                "-C",
                str(root),
                "ls-files",
                "-z",
                "--cached",
                "--others",
                "--exclude-standard",
            ],
            capture_output=True,
            check=True,
        ).stdout
        names = [n for n in out.decode("utf-8").split("\0") if n]
    except (OSError, subprocess.CalledProcessError):
        names = [
            str(p.relative_to(root))
            for p in root.rglob("*")
            if p.is_file() and ".git" not in p.parts
        ]
    return sorted(n for n in names if (root / n).is_file())


def contest_ids(root):
    try:
        meta = json.loads((root / "data/contests.json").read_text(encoding="utf-8"))
        return {c["id"] for c in meta["contests"]}
    except (OSError, ValueError, KeyError, TypeError):
        return None


def check_name(name, ids):
    parts = Path(name).parts
    suffix, stem = Path(name).suffix.lower(), Path(name).name
    for label, group in BANNED.items():
        if suffix in group:
            yield f"{label}不进仓库"
    if parts[0] == "data" and suffix in {".csv", ".json"} and name not in LEDGER:
        yield "data/ 下的 CSV 和 JSON 只收四份公开台账，导出表留在工作目录"
    if {"赛场讨论", "VP记录"} & set(parts[:-1]) or re.search(
        r"逐字稿|转写|赛场讨论|讨论节选|对话记录|对话整理稿|transcript|^trans(?:[_.-]|$)",
        stem,
        re.I,
    ):
        yield "逐字稿、转写和对话整理稿不进仓库"
    if (
        re.match(rf"\d{{2}}_[A-Za-z0-9]{{1,3}}_(?:{VERDICTS})(?:[_.-]|$)", stem)
        or re.search(r"_\d{9}\.[A-Za-z0-9]+$", stem)
        or {"提交记录", "赛时代码", "submissions"} & set(parts[:-1])
    ):
        yield "像提交源码或赛时代码的原件，原件留在 Drive"
    if parts[0] == "vp" and len(parts) > 2:
        if ids is not None and parts[1] not in ids:
            yield f"vp/{parts[1]} 不是台账里的场次，先在 data/contests.json 登记"
        if suffix in SOURCE and not CODE_DIRS & set(parts[2:-1]):
            yield "vp/ 下的代码只放在 参考代码/ 或 对拍/ 里"
    if suffix == ".pdf":
        yield "PDF 不进仓库：成果的源文件是 tex，PDF 由网页从它编出来"
    if suffix == ".tex" and parts[0] not in TEX_HOMES:
        yield "tex 是成果的源文件或成果里的图，只放在 vp/、training/、playbook/ 或 templates/ 下"
    if suffix in STYLES and parts[0] != STYLE_HOME:
        yield "版式文件只放在 tex/ 下"
    if suffix in IMAGES | {".svg"} and (parts[0] not in PICTURE_HOMES or len(parts) < 2):
        yield "图片只放在 vp/、training/ 或 playbook/ 下"


def check_text(text):
    text = CHECKSUM.sub("", text)
    for label, pattern in PATTERNS:
        if pattern.search(text):
            yield f"里面有{label}"
    if HEX40.search(text):
        yield "里面有 40 位十六进制串，像密钥"
    for m in DRIVE_ID.finditer(text):
        token = m.group(0)
        if (
            re.search(r"[a-z]", token)
            and re.search(r"[A-Z]", token)
            and re.search(r"\d", token)
            and not re.fullmatch(r"[0-9A-Fa-f]+", token)
        ):
            yield "里面有像 Drive 文件 ID 的字符串"
            break
    for m in EMAIL.finditer(text):
        if not EMAIL_OK.search(m.group(0)):
            yield "里面有邮箱地址"
            break


def check_svg(text):
    if SVG_EMBED.search(text):
        yield "SVG 里嵌了位图、脚本或外链：图只收自己画的矢量图"


def check_targets(root, name, targets, names):
    """相对链接指到的文件要在仓库里。"""
    here = (root / name).parent
    for target in targets:
        target = target.split("#", 1)[0].split("?", 1)[0]
        if not target or re.match(r"[a-z][a-z0-9+.-]*:", target, re.I):
            continue
        path = (here / target).resolve()
        try:
            rel = path.relative_to(root.resolve()).as_posix()
        except ValueError:
            yield f"链接指到了仓库外面：{target}"
            continue
        if not path.exists() and rel not in names:
            yield f"链接指向不存在的文件：{target}"


def check_links(root, name, text, names):
    return check_targets(root, name, LINK.findall(INLINE.sub("", FENCE.sub("", text))), names)


def check_tex(root, name, text, names):
    """tex 里 \\href 的相对链接，和 \\includegraphics 用到的图。图不写扩展名时，要有同名的 SVG、tex 或位图。"""
    yield from check_targets(root, name, texdoc.hrefs(text), names)
    folder = posixpath.dirname(name)
    for picture in texdoc.pictures(text):
        rel = posixpath.normpath(posixpath.join(folder, picture))
        named = (
            [rel]
            if posixpath.splitext(picture)[1]
            else [rel + e for e in sorted({".svg", ".tex"} | IMAGES)]
        )
        if not any(n in names for n in named):
            yield f"找不到图：{picture}"


def scan(root):
    root = Path(root)
    names = tracked(root)
    known, ids = set(names), contest_ids(root)
    errors, notes = [], []
    for name in names:
        path = root / name
        problems = list(check_name(name, ids))
        size = path.stat().st_size
        if size > LIMIT:
            problems.append(
                f"{size // (1024 * 1024)} MB，单个文件不超过 {LIMIT // (1024 * 1024)} MB"
            )
        data = path.read_bytes() if size <= 4 * LIMIT else b""
        suffix = Path(name).suffix.lower()
        if suffix == ".pdf":
            pass  # 文件名那一条已经拦下了，里面不用再看
        elif suffix in IMAGES:
            # 图片里的字查不了，只提醒一句。录屏截图和原件一样不公开。
            notes.append(f"{name}：图片，公开前确认不是录屏截图，里面没有姓名和聊天内容")
        else:
            try:
                text = data.decode("utf-8")
            except UnicodeDecodeError:
                text = None
                if not any(suffix in group for group in BANNED.values()):
                    problems.append("不是文本：二进制文件不进仓库")
            if text is not None:
                problems += check_text(text)
                if suffix == ".svg":
                    problems += check_svg(text)
                if name.lower().endswith(".md"):
                    problems += check_links(root, name, text, known)
                if suffix == ".tex":
                    problems += check_tex(root, name, text, known)
        errors += [f"{name}：{p}" for p in dict.fromkeys(problems)]
    return names, errors, notes


def main(argv=None):
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument("--root", default=ROOT, help=argparse.SUPPRESS)
    args = parser.parse_args(argv)
    names, errors, notes = scan(args.root)
    for note in dict.fromkeys(notes):
        print("提示", note)
    for error in errors:
        print("✗", error)
    if errors:
        print(f"{len(errors)} 处要处理。规则见 AGENTS.md 的“底线”。")
        return 1
    print(f"检查通过：{len(names)} 个文件里没有发现不该公开的东西。")
    return 0


if __name__ == "__main__":
    sys.exit(main())
