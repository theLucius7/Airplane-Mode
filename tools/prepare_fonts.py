#!/usr/bin/env python3
"""在本机私有编译目录链接离线字体。无网络请求，不拷贝或覆盖已有文件。"""

import argparse
import hashlib
import os
from pathlib import Path
import sys

BASENAME = "Kaiti.ttc"
DIGEST = "cfd20ab9514ad926699811cdfc92963478adc65b370965657b56dd1338686570"


def digest(path):
    result = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            result.update(block)
    return result.hexdigest()


def local_file(path):
    if not path.is_file():
        return False
    info = path.stat()
    # 跳过 macOS 中尚未实体化的非空占位文件。
    return not (sys.platform == "darwin" and info.st_size and info.st_blocks == 0)


def candidates(project):
    for directory in sorted(project.iterdir()):
        if directory.is_symlink() or not directory.is_dir():
            continue
        sub = directory / "复盘"
        if not sub.is_symlink():
            yield sub / "fonts" / BASENAME


def prepare(build, project=None, source=None):
    build = build.expanduser().resolve(strict=True)
    if not build.is_dir():
        raise ValueError("请指定已有的编译目录")
    if project is not None:
        project = project.expanduser().resolve(strict=True)
    folder = build / "fonts"
    target = folder / BASENAME
    if folder.is_symlink():
        raise ValueError("拒绝写入链接指向的字体目录")
    if os.path.lexists(target):
        if local_file(target) and digest(target) == DIGEST:
            return "已有字体校验通过"
        raise ValueError("编译目录已有其他版本、占位文件或失效链接，未覆盖")
    if "CloudStorage" in build.parts or (
        project and (project == build or project in build.parents)
    ):
        raise ValueError("请在同步目录外编译")
    if source is not None:
        paths = [source.expanduser()]
    elif project is not None:
        paths = [project / "fonts" / BASENAME, *candidates(project)]
    else:
        raise ValueError("请设置 PROJECT_ROOT 或指定 --project / --source")

    mismatch = False
    for path in paths:
        if path.is_symlink() or path.parent.is_symlink() or not local_file(path):
            continue
        if digest(path) != DIGEST:
            mismatch = True
            continue
        folder.mkdir(exist_ok=True)
        target.symlink_to(path.resolve(strict=True))
        return "已校验 SHA-256 并链接离线字体"
    if mismatch:
        raise ValueError("字体版本与预期 SHA-256 不同，未建立链接")
    raise ValueError("没有可用的本机原件，请检查挂载和离线状态")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("build", type=Path, help="含 LaTeX 源文件的本机私有编译目录")
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--project", type=Path, help="Drive 项目根目录，默认读取 PROJECT_ROOT")
    group.add_argument("--source", type=Path, help="已下载的 Kaiti.ttc 原件路径")
    args = parser.parse_args()
    root = args.project
    if root is None and not args.source and os.environ.get("PROJECT_ROOT"):
        root = Path(os.environ["PROJECT_ROOT"])
    try:
        print(prepare(args.build, root, args.source))
        return 0
    except (ValueError, OSError, RuntimeError) as exc:
        print(
            str(exc) if isinstance(exc, ValueError) else "本地路径或链接不可用，检查权限与文件系统",
            file=sys.stderr,
        )
        return 1


if __name__ == "__main__":
    sys.exit(main())
