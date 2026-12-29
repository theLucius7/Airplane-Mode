# 工具

只用 Python 3.9+ 标准库，在仓库根目录运行。只有 `web.py` 另外要装 pandoc。处理原始材料（源码、录屏、榜单）时，工作目录放在仓库和同步盘以外，下面用 `REPO` 表示仓库的绝对路径。

| 脚本 | 做什么 |
|---|---|
| [ledger.py](ledger.py) | 台账：对账、出表、把新的一场并进来。说明见 [data/README.md](../data/README.md) |
| [cf_pull.py](cf_pull.py) | 从 Codeforces 拉一场 VP 的提交记录和三个人的赛后练习 |
| [srk_rank.py](srk_rank.py) | 把成绩放回原赛榜单：折合名次、奖牌线、各题通过数、榜上的下一题 |
| [stress.py](stress.py) | 对拍 |
| [check_repo.py](check_repo.py) | 提交前检查：密钥、Drive 链接、原始材料有没有混进仓库 |
| [drive_index.py](drive_index.py) | 在 macOS 上核对本机 Drive 同步目录和云端清单 |
| [web.py](web.py) | 把仓库里的 Markdown 生成网页，再把每一页导出成 PDF |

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

查仓库里所有会被提交的文件：像密钥的字符串、Drive 的链接和文件 ID、邮箱、本机路径；录屏、音频、字体、模型、压缩包；提交源码的原件和逐字稿；`vp/` 下的目录是不是台账里的场次；PDF 和 LaTeX 源文件（成果只留 Markdown）；Markdown 里的相对链接；单个文件的大小。图片只收在 `vp/`、`training/`、`playbook/` 下，SVG 里不能嵌位图、脚本和外链。它查不到图片里的字，也认不出真实姓名，公开前自己再看一遍。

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

## 网页和 PDF

```sh
python3 tools/web.py build                                    # 生成 _site/
python3 -m http.server -d _site 8000                          # 在本机看
python3 tools/web.py pdf                                      # 每一页导出一份 PDF，放在网页旁边
python3 tools/web.py pdf vp/2026-12-27-gym106550/review.html  # 只导出一页
```

- `build` 把仓库里的每一份 Markdown 生成一页，目录里的 `README.md` 是那个目录的首页。只读仓库，结果写在 `_site/`，这个目录不进仓库。每次生成前会清空输出目录；目录里要是有别的东西（不是上次生成的网页），它会停下不动。
- 每页的“更新于”是这一页最后一次提交的日期，按北京时间算，不看提交里记的是哪个时区。
- 需要 pandoc（`apt install pandoc` 或 `brew install pandoc`）。有 node 和 npm 时公式用 KaTeX 排，第一次会联网装到 `.cache/web/`；没有就交给浏览器自带的 MathML。
- `build` 顺便检查：链接指向不存在的文件，页内和跨页的 `#位置` 对不上，公式排不出来。有一处就返回 1，网页先不要发布。
- `pdf` 需要 Chrome 或 Chromium，也可以用环境变量 `CHROME` 指到它。PDF 的文件名写清场次和内容，比如 `2026-12-27_Gym106550_2026江苏省赛广东省赛_VP复盘.pdf`。折叠的提示在 PDF 里全部展开，站内链接写成网站上的完整地址。导出以后，页面上的“导出 PDF”变成直接下载；没导出时它调用浏览器的打印。
- PDF 用的字体是 Inter、Noto Sans / Serif CJK SC 和 JetBrains Mono（Ubuntu 上是 `fonts-inter`、`fonts-noto-cjk`、`fonts-jetbrains-mono`）。本机没有就用系统字体，分页会和网站上的略有出入。这几种里都没有的字由系统挑字体，现在只有 12-13 复盘图例里的叉号（U+2715），Ubuntu 上落在 DejaVu Sans。
- 样式和脚本在 `web/`。网页认得哪些写法，见 [playbook/report.md](../playbook/report.md#网页认得的写法)。
- 推到 `main` 以后，`.github/workflows/pages.yml` 会生成网页和全部 PDF，发布到 <https://thelucius7.github.io/Airplane-Mode/>。PR 上只生成不发布，用来查错。仓库设置里 Pages 的来源要选“GitHub Actions”，只用设一次。
- 这个流程装 pandoc 和字体的安装包（94 MB）下过一次就留在 GitHub 的缓存里，以后不碰镜像站。没有缓存又碰上镜像站慢，它等几分钟就换 Ubuntu 的官方源重下。这一步出了问题，按日志里的那句话去看 `pages.yml` 里这一步的注释。
- `tests/test_web.py` 里生成网页的测试要 pandoc，没装就跳过；上面这个流程装了 pandoc，会把它们跑一遍。

凡是清理后要重新下载的东西（语音模型、榜单快照、`.cache/` 里装好的 KaTeX）都留一份可复用的原件或本机缓存，别和中间文件一起清掉。
