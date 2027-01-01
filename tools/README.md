# 工具

只用 Python 3.9+ 标准库，在仓库根目录运行。只有 `web.py` 另外要装 pandoc，出 PDF 还要 XeLaTeX 和 Chrome。处理原始材料（源码、录屏、榜单）时，工作目录放在仓库和同步盘以外，下面用 `REPO` 表示仓库的绝对路径。

| 脚本 | 做什么 |
|---|---|
| [ledger.py](ledger.py) | 台账：对账、出表、把新的一场并进来、刷新补题记录、排每个人的补题队列。说明见 [data/README.md](../data/README.md) |
| [cf_pull.py](cf_pull.py) | 从 Codeforces 拉一场 VP 的提交记录和三个人的赛后练习 |
| [drill.py](drill.py) | 看[专项题单](../training/drills/README.md)做到哪了：每个人过了哪些、是不是一发过。不带参数就是三个人，也可以只写一个账号 |
| [srk_rank.py](srk_rank.py) | 把成绩放回原赛榜单：折合名次、奖牌线、各题通过数、榜上的下一题 |
| [stress.py](stress.py) | 对拍 |
| [check_repo.py](check_repo.py) | 提交前检查：密钥、Drive 链接、原始材料有没有混进仓库 |
| [web.py](web.py) | 把仓库里的 tex 和 Markdown 生成网页，再给每一页出 PDF。发布网页的工作流跑的就是它 |
| [site_data.py](site_data.py) | 给[新网页](../site/README.md)取数：把台账算好的成绩、题目和补题打印成一份 JSON。生成新网页时自动跑，平时不单独运行 |
| [texdoc.py](texdoc.py) | 读成果的 tex、用 XeLaTeX 编译它。`web.py`、`ledger.py` 和 `check_repo.py` 用它，平时不单独运行 |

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

拉完按 [playbook/facts.md](../playbook/facts.md) 并进台账。只想刷新补题进度时不用它，直接运行 `python3 tools/ledger.py upsolves`。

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

查仓库里所有会被提交的文件：像密钥的字符串、Drive 的链接和文件 ID、邮箱、本机路径；录屏、音频、字体、模型、压缩包；提交源码的原件和逐字稿；`vp/` 下的目录是不是台账里的场次；PDF 和编译留下的中间文件（成果的源文件是 tex，PDF 由网页编出来）；tex 是不是放在 `vp/`、`training/`、`playbook/`、`templates/` 下，版式是不是在 `tex/` 下；Markdown 和 tex 里的相对链接，tex 用到的图在不在；单个文件的大小。图片只收在 `vp/`、`training/`、`playbook/` 下，SVG 里不能嵌位图、脚本和外链。它查不到图片里的字，也认不出真实姓名，公开前自己再看一遍。

## 网页和 PDF

[网页](https://thelucius7.github.io/Airplane-Mode/)由 [.github/workflows/pages.yml](../.github/workflows/pages.yml) 发布：每次合并进 `main`，在 GitHub 上跑一遍下面的 `build` 和 `pdf`，再生成放在 `new/` 下的[新网页](../site/README.md)，都成了才换上新的，出错就留着旧的。它只管发布，不带检查和测试。没更新就去仓库的 Actions 页看是哪一步停的，也可以在那里手动重跑。

提交前在本机先看一遍：

```sh
python3 tools/web.py build                                    # 生成 _site/
python3 -m http.server -d _site 8000                          # 在本机看
python3 tools/web.py pdf                                      # 给每一页出 PDF，放在网页旁边
python3 tools/web.py pdf vp/2026-12-27-gym106550/review.html  # 只出一页
```

网页上有两种页面。成果（复盘、题解）的源文件是 tex，说明、流程、台账这些页是 Markdown。tex 怎么写见 [playbook/report.md](../playbook/report.md#tex-的写法)。

- `build` 把仓库里每一份用 `\documentclass{airplane}` 的 tex 和每一份 Markdown 各生成一页，目录里的 `README.md` 是那个目录的首页。画图用的 `fig-*.tex` 不是页面。只读仓库，结果写在 `_site/`，这个目录不进仓库。每次生成前会清空输出目录；目录里要是有别的东西（不是上次生成的网页），它会停下不动。
- tex 的页面在标题下面有三个按钮：“正文”是网页排的，“PDF”把编好的 PDF 嵌在页面里，“tex”是源文件。网址后面加 `#pdf`、`#tex` 可以直接打开那一栏。
- 每页的“更新于”是这一页最后一次提交的日期，按北京时间算，不看提交里记的是哪个时区。
- 需要 pandoc（`apt install pandoc` 或 `brew install pandoc`）。有 node 和 npm 时公式用 KaTeX 排，第一次会联网装到 `.cache/web/`；没有就交给浏览器自带的 MathML。成果里有 tex 画的图时，`build` 还要 XeLaTeX 和 `pdftocairo`。
- `build` 顺便检查：链接指向不存在的文件，页内和跨页的 `#位置` 对不上，公式排不出来，tex 里有网页排不出来的命令、找不到的 `\label`。有一处就返回 1，先修好再导出或查看。
- `pdf` 对两种页面做的事不一样。
  - tex 的成果用 XeLaTeX 编译，版式是 [tex/airplane.cls](../tex/airplane.cls)。站内链接写成完整的网址（前面的地址用 `--url` 改），折叠的提示全部展开。编不过、缺字、`\label` 找不到、有内容排到页面外面，都算没出来，返回 1。有一行字伸出版心 12pt 以上时照样出，另外打印一行“！”开头的提示。
  - Markdown 的页面用 Chrome 打印。导出以后，页面上的“导出 PDF”变成直接下载；没导出时它调用浏览器的打印。
- PDF 的文件名写清场次和内容，比如 `2026-12-27_Gym106550_2026江苏省赛广东省赛_VP复盘.pdf`。
- 编译用的临时文件在 `.cache/web/tex/` 和 `.cache/web/fig/`，按内容起名：tex、版式和图都没变时，下次直接用上次编好的。这个目录不进仓库，删掉只是下次重编。
- XeLaTeX 用 TeX Live。Ubuntu 上装 `texlive-xetex texlive-lang-chinese texlive-fonts-recommended fonts-lmodern poppler-utils`，macOS 上装 MacTeX。Chrome 或 Chromium 也要有，也可以用环境变量 `CHROME` 指到它：Markdown 的页面靠它打印，成果里的 SVG 图靠它转成 PDF。
- 字体：成果的 PDF 用 Noto Serif / Sans CJK SC、Latin Modern 和 JetBrains Mono，这几种里没有的符号用 DejaVu Sans（Ubuntu 上是 `fonts-noto-cjk`、`fonts-lmodern`、`fonts-jetbrains-mono`、`fonts-dejavu-core`）。没有 Noto 时版式改用 TeX Live 自带的 Fandol，分页会不一样。Markdown 页面的 PDF 用 Inter、Noto CJK 和 JetBrains Mono（另装 `fonts-inter`）。
- 样式和脚本在 `web/`。Markdown 页面认得哪些写法，见下面的“Markdown 页面的写法”。

凡是清理后要重新下载的东西（语音模型、榜单快照、`.cache/` 里装好的 KaTeX）都留一份可复用的原件或本机缓存，别和中间文件一起清掉。

### Markdown 页面的写法

说明、流程和台账这些页写的是 GitHub 认得的 Markdown，在 GitHub 上直接看也是对的。

| 要什么 | 怎么写 |
|---|---|
| 带颜色的提示框 | `> [!NOTE]`、`> [!TIP]`、`> [!IMPORTANT]`、`> [!WARNING]`、`> [!CAUTION]`，下一行起写内容。第一行是一句加粗的话时，它就是框的标题 |
| 折叠的内容 | `<details>`、`<summary>标题</summary>`，空一行再写内容。导出的 PDF 里全部展开 |
| 公式 | `$n \le 10^5$`，独占一行的用 `$$`。汉字和 `$` 之间留一个空格 |
| 代码和输入输出 | 三个反引号的代码块，写上语言（`cpp`、`python`、`sh`、`text`） |
| 图 | `![替代文字](fig-timeline.svg)`，下面一行 `<small>图 1　图注</small>`。图自己画成 SVG，深色和浅色底上都要看得清 |
| 小一号的说明 | `<small>…</small>` |
| PDF 里另起一页 | 单独一行 `<!-- pagebreak -->` |
| 台账画的图 | 单独一行 `<!-- web:trend -->`（走势）、`<!-- web:tiles -->`（首页的数字）、`<!-- web:timeline -->`（这一场的提交时间线）。网页照台账画，GitHub 上不显示 |
| 表格里的判定 | 一格以 `AC`、`WA`、`TLE` 这些词开头，网页会加上颜色，不用自己标 |

加粗的两个星号里面不要以标点结尾再紧跟文字，GitHub 认不出来：写成 `**结论**：后面的话`。指到成果的链接写它的源文件（`vp/<场次>/review.tex`），网页上会换成那一页。
