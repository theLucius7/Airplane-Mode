# 工具

只用 Python 3.9+ 标准库，在仓库根目录运行。处理原始材料（源码、录屏、榜单）时，工作目录放在仓库和同步盘以外，下面用 `REPO` 表示仓库的绝对路径。

| 脚本 | 做什么 |
|---|---|
| [ledger.py](ledger.py) | 台账：对账，排每个人的补题队列，生成各页，把新的一场并进来，给网页导出数据。每张表的说明见 [data/README.md](../data/README.md) |
| [sync.py](sync.py) | 取三个人在 Codeforces 上的补题进度和[专项题单](../training/drills/README.md)的进度，记进台账，再生成各页 |
| [cf_pull.py](cf_pull.py) | 从 Codeforces 拉一场 VP 的提交记录和三个人的赛后练习 |
| [srk_rank.py](srk_rank.py) | 把成绩放回原赛榜单：折合名次、奖牌线、各题通过数、榜上的下一题 |
| [stress.py](stress.py) | 对拍 |
| [check_repo.py](check_repo.py) | 提交前检查：密钥、Drive 链接、原始材料有没有混进仓库 |
| [lists.py](lists.py) | 补题清单、每个人欠着的题、题单和题型表怎么写出来。`ledger.py render` 用它，平时不单独运行 |
| `web.py`、`texdoc.py` | 2027-01-01 换网站以前的生成脚本，和 `web/`、`tex/` 一起留作退路。新网站用顺一两场以后一起删，不用改它们 |

处理材料时下载的大件（语音模型、榜单快照）留一份在本机，别和中间文件一起清掉，省得每场重下。

改完脚本先用 `python3 -m py_compile tools/*.py` 检查语法，再跑 `python3 tools/ledger.py check` 和 `python3 tools/check_repo.py`。

## 拉提交记录

```sh
mkdir work && cd work        # 仓库和同步盘以外的空目录
python3 "$REPO/tools/cf_pull.py" 106550 Lucius7 xiandehuangyu kingofscout
```

- 第一个参数是比赛编号，后面第一个账号是 VP 用的账号，其余是队友。只导出第一个账号的 `VIRTUAL` 提交；每个账号的赛后 `PRACTICE` 按 UTC+8 单列。
- 写出新目录 `106550/提交记录/`，里面是 `提交记录.csv`（作者一栏留空）和 `赛后练习.csv`。目录已经存在就不覆盖，换一个空目录再跑。
- 打印过题、按每错 20 分钟估的罚时、判错数。重判、别的赛制和编译错误要另查。
- 公开记录不用密钥。只有导出 VP 账号本人的源码才加 `--sources`，这时从环境变量 `CF_API_KEY` 和 `CF_API_SECRET` 读密钥，缺一个就停。不要把值写进文档、源码、聊天或日志。服务没返回全部源码时保留已拿到的记录，返回状态码 3。
- 只有 Codeforces 上的场能拉。网页会被拦，只用 `/api/`。
- 改过名的账号写旧名也能拉，脚本会问 Codeforces 现在叫什么，并打印出来。

拉完按 [playbook/facts.md](../playbook/facts.md) 并进台账。

## 取补题进度

```sh
python3 tools/sync.py              # 取数，更新台账和各页
python3 tools/sync.py --dry-run    # 只看有什么变化
```

三个账号各查一次公开接口，不用密钥。打过的场看赛后练习，记进 `data/upsolves.csv`；专项题单和别的待办记进 `data/tasks.csv`，只算 2026-12-25 排题单以后、一个人交的。平台记的开赛时刻和台账不一样也会说。不是独立写的、查不到的怎么办，见 [data/README.md](../data/README.md#upsolvescsv)。

## 折合名次

```sh
python3 "$REPO/tools/srk_rank.py" rank.srk.json 5 595 --solved "C I F A L"
python3 "$REPO/tools/srk_rank.py" rank.srk.json --problems
```

读 [SRK 终榜](https://github.com/algoux/srk-collection)。适用于逐题向下取整到分钟、每错罚时为整分钟的 ICPC 榜单。输出是静态折算，只和正式队比。算法和核对过的三组结果见 [playbook/ranking.md](../playbook/ranking.md)。

## 对拍

```sh
python3 -B tools/stress.py sol.cpp brute.py -i sample.in
python3 -B tools/stress.py sol.cpp brute.py -g gen.py -n 100 --seed 1 --timeout 2
```

前两个参数是待测程序和参考程序。给两个程序相同的标准输入，按空白分词后逐项比较。`-i` 读单组输入，`-g` 调生成器，生成器的第一个参数是递增的种子。失败时按提示从 `/tmp` 取回数据。支持 macOS 和 Linux。C++ 用 `-std=gnu++23 -O2 -Wall -Wextra` 编译，需要能用 `<bits/stdc++.h>` 的 g++，可用 `--cxx` 指定。多解、浮点和交互题要自备判题逻辑。只运行看过的可信代码，临时目录不提供安全隔离。

## 提交前检查

```sh
python3 tools/check_repo.py
```

查仓库里所有会被提交的文件：像密钥的字符串、Drive 的链接和文件 ID、邮箱、本机路径；录屏、音频、字体、模型、压缩包；提交源码的原件和逐字稿；`data/` 下除了台账还有没有别的表；`vp/` 下的目录是不是台账里的场次；PDF 和 tex（成果写成 Markdown，PDF 由网页打印）；Markdown 里的相对链接；单个文件的大小。图片只收在 `vp/`、`training/`、`playbook/` 下，SVG 里不能嵌位图、脚本和外链。它查不到图片里的字，也认不出真实姓名，公开前自己再看一遍。

## 网页

[网页](https://thelucius7.github.io/Airplane-Mode/)的程序在 [site/](../site/README.md)，怎么在本机看、怎么改版面、怎么发布都写在那一页。它和这里只有一处相接：生成网页前先跑 `python3 tools/ledger.py export`，对过账才把数据交给网页，写成 `site/src/data/book.json`，这个文件不进仓库。

