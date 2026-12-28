# 工具

只用 Python 3.9+ 标准库，在仓库根目录运行。处理原始材料（源码、录屏、榜单）时，工作目录放在仓库和同步盘以外，下面用 `REPO` 表示仓库的绝对路径。

| 脚本 | 做什么 |
|---|---|
| [ledger.py](ledger.py) | 台账：对账、出表、把新的一场并进来。说明见 [data/README.md](../data/README.md) |
| [cf_pull.py](cf_pull.py) | 从 Codeforces 拉一场 VP 的提交记录和三个人的赛后练习 |
| [srk_rank.py](srk_rank.py) | 把成绩放回原赛榜单：折合名次、奖牌线、各题通过数、榜上的下一题 |
| [stress.py](stress.py) | 对拍 |
| [check_repo.py](check_repo.py) | 提交前检查：密钥、Drive 链接、原始材料有没有混进仓库 |
| [drive_index.py](drive_index.py) | 在 macOS 上核对本机 Drive 同步目录和云端清单 |
| [prepare_fonts.py](prepare_fonts.py) | 给 LaTeX 编译目录接上本机离线保留的楷体 |

改完脚本跑测试：`python3 -B -m unittest discover -s tests`。测试只用合成数据，不联网。

## 拉提交记录

```sh
mkdir work && cd work        # 仓库和同步盘以外的空目录
python3 "$REPO/tools/cf_pull.py" 106550 Lucius7 xiandehuangyu imper0r
```

- 第一个参数是比赛编号，后面第一个账号是 VP 用的账号，其余是队友。只导出第一个账号的 `VIRTUAL` 提交；每个账号的赛后 `PRACTICE` 按 UTC+8 单列。
- 写出新目录 `106550/提交记录/`，里面是 `提交记录.csv`（作者一栏留空）和 `赛后练习.csv`。目录已经存在就不覆盖，换一个空目录再跑。
- 打印过题、按每错 20 分钟估的罚时、判错数。重判、别的赛制和编译错误要另查。
- 公开记录不用密钥。只有导出 VP 账号本人的源码才加 `--sources`，这时从环境变量 `CF_API_KEY` 和 `CF_API_SECRET` 读密钥，缺一个就停。不要把值写进文档、源码、聊天或日志。服务没返回全部源码时保留已拿到的记录，返回状态码 3。
- 只有 Codeforces 上的场能拉。网页会被拦，只用 `/api/`。

拉完按 [playbook/facts.md](../playbook/facts.md) 并进台账。

## 折合名次

```sh
python3 "$REPO/tools/srk_rank.py" rank.srk.json 5 595 --solved "C I F A L"
python3 "$REPO/tools/srk_rank.py" rank.srk.json --problems
```

读 [SRK 终榜](https://github.com/algoux/srk-collection)。适用于逐题向下取整到分钟、每错罚时为整分钟的 ICPC 榜单。输出是静态折算，只和正式队比。算法和核对过的三组结果见 [playbook/ranking.md](../playbook/ranking.md)。

## 对拍

```sh
python3 -B tools/stress.py examples/sum.cpp examples/oracle.py -i examples/sample.in
python3 -B tools/stress.py examples/sum.cpp examples/oracle.py -g examples/gen.py -n 100 --seed 1 --timeout 2
```

前两个参数是待测程序和参考程序。给两个程序相同的标准输入，按空白分词后逐项比较。`-i` 读单组输入，`-g` 调生成器，生成器的第一个参数是递增的种子。失败时按提示从 `/tmp` 取回数据。支持 macOS 和 Linux。C++ 用 `-std=gnu++23 -O2 -Wall -Wextra` 编译，需要能用 `<bits/stdc++.h>` 的 g++，可用 `--cxx` 指定。多解、浮点和交互题要自备判题逻辑。只运行看过的可信代码，临时目录不提供安全隔离。

`examples/` 里是一组能直接跑的例子，C++ 按 [team/code-style.md](../team/code-style.md) 写。

## 提交前检查

```sh
python3 tools/check_repo.py
```

查仓库里所有会被提交的文件：像密钥的字符串、Drive 的链接和文件 ID、邮箱、本机路径；录屏、音频、字体、模型、压缩包；提交源码的原件和逐字稿；`vp/` 下的目录是不是台账里的场次、PDF 的文件名有没有带这一场的日期；PDF 里的链接；Markdown 里的相对链接；单个文件的大小。PDF 和图片只收在 `vp/`、`training/`、`playbook/` 下。它查不到 PDF 正文和图片里的字，公开前自己再看一遍。

## 核对 Drive 目录（macOS）

`drive_index.py` 只读本机文件的元数据和 Drive 文件 ID 属性。先用 Drive 接口从 `飞行模式` 根目录逐层列完全部分页，导出只含相对路径、ID 和字节数的 JSON 数组（根目录本身不列，目录的大小用 `null`）。下面是虚构的例子。

```json
[{"path":"round","id":"folder_example","size":null},{"path":"round/notes.md","id":"file_example","size":100}]
```

```sh
python3 "$REPO/tools/drive_index.py" "$PROJECT_ROOT" --cloud cloud.json --details
python3 "$REPO/tools/drive_index.py" "$PROJECT_ROOT" --json local.json --markdown index.md
```

`PROJECT_ROOT` 是本机挂载的 `飞行模式` 目录。不传 `--cloud` 时只查本机。只跳过没有 Drive ID 的本机 `.DS_Store`；别的文件缺 ID 时检查挂载和扩展属性。输出文件放在同步目录和仓库以外，用新文件名，里面有文件 ID，不要提交。退出码 0 表示所查的项通过，1 表示有差异，2 表示参数或读写失败。目录对上了不代表内容一致，重要的文件还要核对校验值或读回内容。脚本不改同步设置，不改名，不删文件。

## 排版

需要装有 ctex、TikZ、tcolorbox、xltabular 和 Fandol 字体的 TeX Live。按 [交付流程](../playbook/report.md) 在仓库和同步盘以外的空目录准备 `main.tex` 和 `preamble.tex`。

在仓库根目录运行 `python3 tools/ledger.py show <场次 id> --tex`，输出的 `\scoreline` 整行替换进 `main.tex`。四项依次是通过题数 / 总题数、罚时、首交通过 / 通过、最长无通过分钟数。命令不读 Drive，不改历史报告。回排版目录编译两遍。

```sh
xelatex -no-shell-escape -halt-on-error main.tex
xelatex -no-shell-escape -halt-on-error main.tex
```

模板默认用 TeX Live 自带的 Fandol。12-19 的两份报告用的是楷体 `Kaiti.ttc`，原件在 Drive 上 12-19 那一场的 `复盘/fonts/`，本机设成离线可用后这样接进编译目录：

```sh
python3 "$REPO/tools/prepare_fonts.py" "$BUILD" --project "$PROJECT_ROOT"
```

脚本依次找编译目录、项目根目录和各场 `复盘/` 下的 `fonts/Kaiti.ttc`，也可以用 `--source` 代替 `--project` 指定本机的原件。只在 SHA-256 对得上时建立本地符号链接，找不到指定版本就返回非零，不覆盖已有文件。模板按文件加载字体，不会按系统字体名触发下载。字体不进仓库，也不要每场复制一份。凡是清理后要重新下载的东西（字体、语音模型、榜单快照）都留一份可复用的原件或本机缓存，别和编译日志一起清掉。没有挂载 Drive 的云端环境直接用 Fandol，并在报告里写明用的字体。
