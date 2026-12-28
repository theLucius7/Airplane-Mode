# Airplane Mode · 团队 VP 复盘

给共用一台电脑、一个提交账号的队伍使用。**Agent 先读[工作指南](AGENTS.md)**，再按任务取用模板。队伍成绩、账号、原始材料和产物只放在获授权的私有位置。

| 任务 | 入口 |
| --- | --- |
| 记录分工、交接和时间锚点 | [分工记录](templates/assignment.md) |
| 对账、复现错交、核对七条守则 | [复盘提纲](templates/review.md) |
| 约定下场动作和验收方式 | [个人清单](templates/checklist.md) |
| 输出可重建的 PDF | [正文](templates/latex/main.tex) · [排版设置](templates/latex/preamble.tex) |

## 离线自检与对拍

工具只用 Python 3.9+ 标准库。在仓库根目录运行以下命令。对拍支持 macOS 和 Linux，C++ 示例需要能使用 `<bits/stdc++.h>` 的 C++17 编译器。

```sh
REPO="$PWD"
python3 -B -m unittest discover -s tests
python3 -B tools/stress.py examples/sum.cpp examples/oracle.py -i examples/sample.in
python3 -B tools/stress.py examples/sum.cpp examples/oracle.py -g examples/gen.py -n 100 --seed 1 --timeout 2
```

[stress.py](tools/stress.py) 的前两个参数为待测程序和参考程序。`-i` 读取单组输入，`-g` 调用生成器，首个参数为递增种子。可用 `--cxx` 选编译器。只运行可信代码，失败数据按提示从 `/tmp` 另存。

以下命令在仓库和同步盘之外的**私有工作区**运行。`REPO` 为仓库绝对路径，`PROJECT_ROOT` 为本机挂载的队伍项目根目录。

## 导出提交

```sh
python3 "$REPO/tools/cf_pull.py" "$CONTEST" "$VP_HANDLE"
```

[cf_pull.py](tools/cf_pull.py) 接受比赛编号和 VP 账号，后面可追加队友账号。只导出首个账号的 `VIRTUAL`，各账号的 `PRACTICE` 按 UTC+8 单列。新建 `比赛编号/提交记录/提交记录.csv`，作者留空，已有目录不覆盖。罚时按每错 20 分钟估算，详见[计分口径](AGENTS.md#核算成绩)。

仅在明确获准下载本人源码时，首次导出加 `--sources`，从私有环境读取 `CF_API_KEY` 和 `CF_API_SECRET`。缺任一变量即停止。源码不完整时保留 CSV 与已取得的源码，返回 `3`。

## 折算名次

```sh
python3 "$REPO/tools/srk_rank.py" rank.srk.json 4 360
```

[srk_rank.py](tools/srk_rank.py) 的参数依次为 [SRK 终榜](https://github.com/algoux/srk-collection)、过题数和罚时分钟数。适用于逐题向下取整到分钟、每错罚时为整分钟的 ICPC 榜单。示例按 4 题、360 分钟静态折算。

## 核对 Drive 目录

[drive_index.py](tools/drive_index.py) 只读 macOS 挂载目录的元数据。云端清单 `cloud.json` 用相对路径、ID 和字节数，不列根目录，文件夹大小为 `null`。

```json
[
  {"path": "round", "id": "folder_example", "size": null},
  {"path": "round/notes.md", "id": "file_example", "size": 100}
]
```

```sh
python3 "$REPO/tools/drive_index.py" "$PROJECT_ROOT" --cloud cloud.json --details
python3 "$REPO/tools/drive_index.py" "$PROJECT_ROOT" --json local.json --markdown index.md
```

不传 `--cloud` 时只查本机。清单和导航须用同步盘外的新文件名。仅跳过没有 Drive ID 的本机 `.DS_Store` 普通文件。缺 ID 时检查挂载和扩展属性。退出码 `0` 表示所查项通过，`1` 表示有差异，`2` 表示参数或读写失败。

## 排版与重建

把 `templates/latex/` 的两个源文件复制到空的私有编译目录 `BUILD`，填好正文。TeX Live 需包含 ctex、TikZ、tcolorbox、xltabular 和 Fandol。

- **通用版**　空目录默认使用 Fandol。模板不会按系统字体名触发下载。
- **离线楷体版**　先将获授权的 `Kaiti.ttc` 设为离线可用。运行下方命令后再编译。若需原字形，校验失败时先解决依赖问题。

```sh
python3 "$REPO/tools/prepare_fonts.py" "$BUILD" --project "$PROJECT_ROOT"
```

[prepare_fonts.py](tools/prepare_fonts.py) 依次检查编译目录、项目根目录和各场 `复盘/` 下的 `fonts/Kaiti.ttc`。也可用 `--source` 替代 `--project` 指定本机原件。仅在 SHA-256 匹配时建立链接，失败不覆盖。保留旧报告依赖的版本，字体和本机链接不进源码包。

```sh
cd "$BUILD" &&
  xelatex -no-shell-escape -halt-on-error main.tex &&
  xelatex -no-shell-escape -halt-on-error main.tex
```

将 `main.pdf` 按场次约定命名，按[交付清单](AGENTS.md#交付与交接)逐页检查并试编源码包。
