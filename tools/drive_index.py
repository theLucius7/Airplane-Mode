#!/usr/bin/env python3
"""只读核对 macOS Google Drive 目录。只读元数据，不打开项目文件。"""

import argparse
from collections import defaultdict
import json
from pathlib import Path
import re
import stat
import subprocess
import sys
import unicodedata

ATTR = "com.google.drivefs.item-id#S"
ID = re.compile(r"[A-Za-z0-9_-]+")


def nfc(value):
    return unicodedata.normalize("NFC", value)


def drive_id(path):
    # -s 不跟随末级符号链接。单文件调用不会混淆带空格、冒号的路径。
    result = subprocess.run(
        ["/usr/bin/xattr", "-sp", ATTR, str(path)],
        capture_output=True,
        timeout=10,
        check=False,
    )
    value = result.stdout.strip().decode("ascii", errors="replace")
    return value if result.returncode == 0 and ID.fullmatch(value) else None


def scan(root, issues):
    rows, pending = [], [root]
    while pending:
        folder = pending.pop()
        try:
            children = list(folder.iterdir())
        except OSError:
            issues["目录不可读"].append(nfc(folder.relative_to(root).as_posix()))
            continue
        for child in children:
            name = nfc(child.relative_to(root).as_posix())
            try:
                info = child.lstat()
                if stat.S_ISLNK(info.st_mode):
                    issues["跳过符号链接"].append(name)
                    continue
                if stat.S_ISDIR(info.st_mode):
                    pending.append(child)
                    size = None
                elif stat.S_ISREG(info.st_mode):
                    size = info.st_size
                else:
                    issues["跳过特殊文件"].append(name)
                    continue
                key = drive_id(child)
                # Finder 浏览目录时生成的本地元数据。已同步的同名文件仍参与比对。
                if child.name == ".DS_Store" and stat.S_ISREG(info.st_mode) and key is None:
                    continue
            except (OSError, subprocess.TimeoutExpired):
                issues["元数据不可读或超时"].append(name)
                continue
            rows.append({"id": key, "path": name, "size": size})
    return sorted(rows, key=lambda r: r["path"])


def read_cloud(source):
    """扁平数组不含根本身。目录 size 为 null，文件为字节数。"""
    rows = json.loads(source.read_text(encoding="utf-8-sig"))
    if not isinstance(rows, list):
        raise ValueError
    for row in rows:
        if not isinstance(row, dict) or not {"id", "path", "size"} <= row.keys():
            raise ValueError
        key, name, size = row["id"], row["path"], row["size"]
        if key is not None and (not isinstance(key, str) or (key and not ID.fullmatch(key))):
            raise ValueError
        if not isinstance(name, str) or any(p in ("", ".", "..") for p in name.split("/")):
            raise ValueError
        row["path"] = nfc(name)
        if isinstance(size, str) and re.fullmatch(r"[0-9]+", size):
            row["size"] = size = int(size)
        if size is not None and (type(size) is not int or size < 0):
            raise ValueError
    return rows


def index(rows, side, issues):
    by_id, by_path = defaultdict(list), defaultdict(list)
    for row in rows:
        by_path[row["path"]].append(row)
        if row["id"]:
            by_id[row["id"]].append(row)
        else:
            issues[side + "缺失或无效 ID"].append(row["path"])
    for group in by_id.values():
        if len(group) > 1:
            issues[side + "重复 ID"].append(" | ".join(r["path"] for r in group))
    for name, group in by_path.items():
        if len(group) > 1:
            issues[side + "重复路径（NFC）"].append(name)
    return by_id, by_path


def compare(local, cloud, issues):
    left, lp = local
    right, rp = cloud
    for name in lp.keys() & rp.keys():
        if len(lp[name]) == len(rp[name]) == 1 and lp[name][0]["id"] != rp[name][0]["id"]:
            issues["同路径不同 ID"].append(name)
    for key in left.keys() | right.keys():
        if key not in right:
            issues["仅本机有此 ID"].extend(r["path"] for r in left[key])
        elif key not in left:
            issues["仅云端有此 ID"].extend(r["path"] for r in right[key])
        elif len(left[key]) == len(right[key]) == 1:
            a, b = left[key][0], right[key][0]
            if a["path"] != b["path"]:
                issues["同 ID 路径不同（本机 → 云端）"].append(a["path"] + " → " + b["path"])
            if (a["size"] is None) != (b["size"] is None):
                issues["同 ID 类型不同"].append(a["path"])
            elif a["size"] != b["size"]:
                issues["同 ID 大小不同（本机 → 云端）"].append(
                    f"{a['path']} ({a['size']} → {b['size']})"
                )


def markdown(rows):
    lines = [
        "# Google Drive 项目导航",
        "",
        "本机目录快照。链接按 Drive ID 定位，仍需原访问权限。",
        "",
    ]
    for row in rows:
        path, key = row["path"], row["id"]
        label = re.sub(r"([\\\[\]*_`<>~&|])", r"\\\1", " ".join(path.splitlines()))
        folder = row["size"] is None
        if folder:
            label += "/"
        url = "https://drive.google.com/" + ("drive/folders/" if folder else "open?id=")
        lines.append(f"- [{label}]({url}{key})" if key else f"- {label}（无 ID）")
    return "\n".join(lines) + "\n"


def save(destination, root, content):
    destination = destination.expanduser()
    target = destination.parent.resolve() / destination.name
    if root == target or root in target.parents or "CloudStorage" in target.parts:
        raise ValueError
    with target.open("x", encoding="utf-8") as stream:
        stream.write(content)


def main():
    parser = argparse.ArgumentParser(
        description="核对 macOS Google Drive 目录元数据。默认只输出汇总，不下载媒体。",
        add_help=False,
        epilog="明细、导航和清单可能包含私人文件名或 ID，请保留在本机。退出码 0 正常，1 有差异，2 参数或读写失败。",
    )
    parser.add_argument("-h", "--help", action="help", help="显示帮助并退出")
    parser.add_argument("root", type=Path, help="已挂载的项目根目录")
    parser.add_argument(
        "--cloud",
        type=Path,
        help="云端 JSON 数组，每项含 id、相对 path、字节 size（目录为 null），不含根",
    )
    parser.add_argument("--details", action="store_true", help="显示差异的相对路径")
    parser.add_argument("--markdown", type=Path, help="在本机新建 Markdown 导航，不覆盖现有文件")
    parser.add_argument("--json", type=Path, help="在本机新建同格式 JSON 清单，不覆盖现有文件")
    args = parser.parse_args()
    issues = defaultdict(list)
    try:
        root = args.root.expanduser().resolve(strict=True)
        if not root.is_dir() or not Path("/usr/bin/xattr").is_file():
            parser.error("需要 macOS 的 /usr/bin/xattr 及已挂载的目录")
        cloud = read_cloud(args.cloud.expanduser()) if args.cloud else None
        rows = scan(root, issues)
        local = index(rows, "本机", issues)
        if cloud is not None:
            compare(local, index(cloud, "云端", issues), issues)
        folders = sum(r["size"] is None for r in rows)
        print(f"本机 {folders} 个子目录，{len(rows) - folders} 个文件，{len(local[0])} 个不同 ID。")
        if cloud is not None:
            print(f"云端 {len(cloud)} 项。")
        for kind, values in sorted(issues.items()):
            print(f"{kind} × {len(values)}")
            if args.details:
                for value in sorted(values):
                    print("  " + json.dumps(value, ensure_ascii=False))
        if not issues:
            print(
                "ID、路径、类型、大小一致。未核验文件内容。"
                if cloud is not None
                else "本机未发现异常。未比对云端。"
            )
        if args.markdown:
            save(args.markdown, root, markdown(rows))
        if args.json:
            save(args.json, root, json.dumps(rows, ensure_ascii=False, indent=2) + "\n")
    except (OSError, ValueError, RuntimeError) as exc:
        print(
            f"操作失败（{type(exc).__name__}）。检查挂载、清单格式和输出位置。输出须为项目和 CloudStorage 外的新文件。",
            file=sys.stderr,
        )
        return 2
    return int(bool(issues))


if __name__ == "__main__":
    sys.exit(main())
