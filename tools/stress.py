#!/usr/bin/env python3
"""本地对拍。仅运行可信代码。临时工作目录不能隔离程序对系统的访问。"""

import argparse
import math
import os
from pathlib import Path
import resource
import shutil
import signal
import subprocess
import sys
import tempfile
from typing import NamedTuple

FLAGS = ["-std=gnu++23", "-O2", "-Wall", "-Wextra"]
LIMIT = 16 * 1024 * 1024


class Result(NamedTuple):
    out: bytes
    err: bytes
    problem: str


def limit_output():
    resource.setrlimit(resource.RLIMIT_FSIZE, (LIMIT, LIMIT))


def run(command, data, timeout):
    # 每次独立工作目录。将输出写入有大小限制的文件，防止死循环耗尽内存。
    with (
        tempfile.TemporaryDirectory() as cwd,
        tempfile.TemporaryFile() as out,
        tempfile.TemporaryFile() as err,
    ):
        problem = ""
        with subprocess.Popen(
            command,
            cwd=cwd,
            stdin=subprocess.PIPE,
            stdout=out,
            stderr=err,
            start_new_session=True,
            preexec_fn=limit_output,
        ) as proc:
            try:
                proc.communicate(data, timeout=timeout)
                if proc.returncode:
                    problem = f"退出码 {proc.returncode}"
            except subprocess.TimeoutExpired:
                problem = f"超时（{timeout:g} 秒）"
                try:
                    os.killpg(proc.pid, signal.SIGKILL)
                except ProcessLookupError:
                    pass
                proc.wait()
        if max(out.tell(), err.tell()) >= LIMIT:
            problem = "输出达到 16 MiB 上限"
        out.seek(0)
        err.seek(0)
        return Result(out.read(LIMIT), err.read(LIMIT), problem)


def compiler(build, requested):
    if requested:
        found = shutil.which(requested)
        if not found:
            raise ValueError(f"未找到编译器 {requested}")
        return str(Path(found).absolute())
    # macOS 的 /usr/bin/g++ 可能指向 Apple Clang。先实际编译并运行探针。
    dirs = [Path("/opt/homebrew/bin"), Path("/usr/local/bin")]
    dirs += [Path(d) for d in os.get_exec_path() if d]
    versions = {
        p.absolute()
        for d in dirs
        for p in d.glob("g++-[0-9]*")
        if p.name[4:].isdigit() and os.access(p, os.X_OK)
    }
    options = sorted(versions, key=lambda p: (-int(p.name[4:]), str(p)))
    if shutil.which("g++"):
        options.append(Path(shutil.which("g++")).absolute())
    probe = build / "probe"
    for cxx in options:
        try:
            compile_cpp(str(cxx), "-", probe, b"#include <bits/stdc++.h>\nint main(){}\n")
            if not run([probe], b"", 5).problem:
                return str(cxx)
        except (OSError, ValueError, subprocess.TimeoutExpired):
            continue
    raise ValueError("未找到能使用 <bits/stdc++.h> 的 g++。请安装 GCC 或用 --cxx 指定编译器。")


def compile_cpp(cxx, source, target, data=None):
    cmd = [cxx, *FLAGS, "-x", "c++", str(source), "-o", str(target)]
    result = subprocess.run(cmd, input=data, capture_output=True, timeout=90, cwd=target.parent)
    if result.returncode:
        raise ValueError(f"编译失败 {source}\n{result.stderr.decode(errors='replace')}")
    if result.stderr:
        sys.stderr.buffer.write(result.stderr)


def prepare(args, build):
    programs = {}
    cxx = None
    for name, source in (("candidate", args.candidate), ("oracle", args.oracle), ("gen", args.gen)):
        if not source:
            continue
        path = source.resolve(strict=True)
        if not path.is_file():
            raise ValueError(f"需要普通文件 {source}")
        if path.suffix == ".py":
            programs[name] = [sys.executable, "-B", str(path)]
        elif path.suffix in (".cpp", ".cc", ".cxx"):
            if not cxx:
                cxx = compiler(build, args.cxx)
                print(f"编译器 {cxx}", file=sys.stderr)
            compile_cpp(cxx, path, build / name)
            programs[name] = [build / name]
        else:
            raise ValueError(f"不支持的程序类型 {source}")
    return programs


def fail(reason, data, results):
    folder = Path(tempfile.mkdtemp(prefix="cp-failure-", dir="/tmp"))
    (folder / "input.txt").write_bytes(data)
    (folder / "failure.txt").write_text(reason + "\n", encoding="utf-8")
    for name, result in results.items():
        (folder / f"{name}.out").write_bytes(result.out)
        (folder / f"{name}.err").write_bytes(result.err)
    print(f"失败，{reason}\n反例保存在 {folder}", file=sys.stderr)
    return 1


def check(args, programs):
    fixed = args.input.read_bytes() if args.input else None
    count = 1 if args.input else (args.iterations or 100)
    for i in range(count):
        seed = args.seed + i
        label = f"第 {i + 1} 组，seed={seed}" if args.gen else str(args.input)
        results = {}
        data = fixed
        if args.gen:
            gen = run([*programs["gen"], str(seed)], b"", args.timeout)
            results["gen"] = gen
            data = gen.out
            if gen.problem:
                return fail(f"{label}，生成器{gen.problem}", data, results)
        for name in ("candidate", "oracle"):
            results[name] = run(programs[name], data, args.timeout)
        errors = [f"{k} {v.problem}" for k, v in results.items() if v.problem]
        if errors:
            return fail(f"{label}，{'，'.join(errors)}", data, results)
        a, b = results["candidate"].out.split(), results["oracle"].out.split()
        if a != b:
            pos = next((j for j, (x, y) in enumerate(zip(a, b)) if x != y), min(len(a), len(b)))
            return fail(f"{label}，第 {pos + 1} 个输出项不同", data, results)
    print(f"通过 {count} 组")
    return 0


def main():
    p = argparse.ArgumentParser(
        description=__doc__,
        epilog=(
            "适用于 macOS / Linux。程序使用 Python 或 C++23，输入从 stdin 读取，"
            "输出按空白分词后逐项精确比较。失败时保存反例到 /tmp，重要反例请另行归档。"
        ),
    )
    p.add_argument("candidate", type=Path, help="待测程序")
    p.add_argument("oracle", type=Path, help="参考程序")
    group = p.add_mutually_exclusive_group(required=True)
    group.add_argument("-i", "--input", type=Path, help="单组输入文件")
    group.add_argument("-g", "--gen", type=Path, help="生成器，第一个命令行参数为当轮种子")
    p.add_argument("-n", "--iterations", type=int, help="生成组数，默认 100")
    p.add_argument("--seed", type=int, default=1, help="起始种子，默认 1，逐轮加 1")
    p.add_argument("--timeout", type=float, default=2, help="每次运行秒数上限，默认 2")
    p.add_argument("--cxx", help="指定 C++ 编译器，默认优先使用版本化 g++")
    args = p.parse_args()
    if args.iterations is not None and (args.iterations < 1 or not args.gen):
        p.error("-n 仅适用于生成模式，且必须为正整数")
    if not math.isfinite(args.timeout) or args.timeout <= 0:
        p.error("--timeout 必须是有限正数")
    try:
        with tempfile.TemporaryDirectory(prefix="cp-build-") as tmp:
            return check(args, prepare(args, Path(tmp)))
    except (OSError, ValueError, subprocess.SubprocessError) as e:
        print(f"无法完成对拍，{e}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
