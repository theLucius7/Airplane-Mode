# Airplane Mode · 团队 VP 复盘

一台电脑、一个提交账号的三人队，怎么从提交、录屏和讨论中找出最值得改的一件事？这个仓库提供复盘流程、排版模板与可单独使用的本地工具。示例全部使用合成数据。

## 从哪里开始

| 任务 | 打开 | 完成条件 |
| --- | --- | --- |
| 给 Agent 交接 | [AGENTS.md](AGENTS.md) · [CLAUDE.md](CLAUDE.md) | 分清已确认事实、推断和缺口，接着已有成果做 |
| 开赛前分工 | [分工记录](templates/assignment.md) | 记下读题、主写、验证和交接的赛时 |
| 核算表现 | [复盘提纲](templates/review.md) | 对齐时钟和计分口径，逐发列出能复现的反例 |
| 安排下次训练 | [个人清单](templates/checklist.md) | 每项有题目、验收办法和期限 |
| 输出 PDF | [XeLaTeX 模板](templates/latex/main.tex) | 把个人清单写进正文，解压源码可重建 |

将模板复制到同步盘和仓库之外的本机工作目录再填。队伍的 Drive README 记录比赛状态。原始录屏、账号、提交、反例、文稿和导出结果只放在获授权的位置。不要提交凭据、签名 URL、Drive 清单或实际比赛材料。

可以直接把这段话交给 Agent。

> 先读仓库 AGENTS.md 和队伍 Drive 的 README，按比赛日期找最新一场。核对交接材料，从尚未验证的部分继续。在本机复现错交，列出关键决策的时间、证据和当时可行的替代动作。先在本机编译 PDF 并复查，再通过 Drive 更新原文件，回读 ID 和校验值。归属没有证据时留待确认。

## 在本机验证工具

使用 Python 3.9+ 标准库。对拍示例需要 macOS 或 Linux 与支持 C++17 的编译器。在仓库根目录运行。

```sh
python3 -B -m unittest discover -s tests
python3 -B tools/stress.py examples/sum.cpp examples/oracle.py -i examples/sample.in
python3 -B tools/stress.py examples/sum.cpp examples/oracle.py -g examples/gen.py -n 100 --seed 1 --timeout 2
```

[stress.py](tools/stress.py) 给两个程序相同的标准输入，按空白分词后逐项比较。生成器的第一个参数是种子。失败时按提示到临时目录取回数据。多解、浮点和交互题需自备判题逻辑。可用 `--cxx` 选编译器。仅运行已审核的可信代码，临时目录不提供安全隔离。

## 获取提交与折算名次

以下命令在新建的私有工作目录中执行。`REPO` 指向仓库绝对路径，`CONTEST` 为比赛编号，`VP_HANDLE` 为共用账号，`TEAMMATE` 为可选队友账号。

```sh
python3 "$REPO/tools/cf_pull.py" "$CONTEST" "$VP_HANDLE" "$TEAMMATE"
python3 "$REPO/tools/srk_rank.py" rank.srk.json 4 360
```

- [cf_pull.py](tools/cf_pull.py) 只统计首个账号的 VIRTUAL 提交，另列各账号的 PRACTICE。写入新目录 `比赛编号/提交记录/提交记录.csv`，已有目录不覆盖。作者列留空。按每错加 20 分钟估算 ICPC 罚时，需另查重判、赛制和 CE。
- 仅下载本人获授权的源码时，在首次导出命令末尾加 `--sources`。从本机私有环境提供 `CF_API_KEY` 与 `CF_API_SECRET`。缺少任一变量就停止。服务未返回全部源码时保留已获得的记录并返回状态码 3。测试使用模拟响应，不依赖真实凭据。
- [srk_rank.py](tools/srk_rank.py) 读取 [SRK 榜单](https://github.com/algoux/srk-collection) 与题数、罚时分钟数。适用于按题向下取整到分钟的 ICPC 终榜。核对赛区和正式队标记，缺失的奖牌规则需另行确认。输出为静态折算。

## 检查 macOS 上的 Drive 目录

[drive_index.py](tools/drive_index.py) 只读本机文件元数据与 Drive 的文件 ID 属性。先用已授权的 Drive 接口从项目根目录逐层列完全部分页，导出只含相对路径、ID 和字节数的 JSON 数组。根目录本身不列，目录大小使用 null。下面是虚构示例。

```json
[{"path":"round","id":"folder_example","size":null},{"path":"round/notes.md","id":"file_example","size":100}]
```

```sh
python3 "$REPO/tools/drive_index.py" "$PROJECT_ROOT" --cloud cloud.json --details
python3 "$REPO/tools/drive_index.py" "$PROJECT_ROOT" --json local.json --markdown index.md
```

`PROJECT_ROOT` 是本机已挂载的项目目录。输出文件放在同步目录外，使用新文件名。退出码 0 表示当前检查通过，1 表示存在差异，2 表示参数或读写失败。未传 `--cloud` 时仅检查本机。缺 ID 时先确认挂载和扩展属性。内容一致性另用校验值或读回确认。脚本不修改同步设置，不自动改名或删除文件。

## 离线依赖与 GitHub 协作

GitHub 保存流程、模板、工具、校验值和合成测试。队伍 Drive 保存比赛材料、成果和获授权的共享资源。专有字体、语音模型、题面、个人数据及实际目录链接不提交到公开仓库。

清理前确认重新构建要用什么。凡是需要重新下载或重新提取的资源，保留一个可复用原件或本机持久缓存。不要把它们与编译日志、预览图一起清理。多个场次可共用同一份。需要更新版本时先核对来源，保留仍有旧报告依赖的版本。

### 首次准备和后续复用

1. 将队伍有权使用的 `Kaiti.ttc` 在本机设为离线可用。已存在的 `场次/复盘/fonts/Kaiti.ttc` 可以原地复用。新项目也可在根目录 `fonts/` 存一份。不必每场都复制。
2. 把 `REPO` 设为仓库路径，`PROJECT_ROOT` 设为本机挂载的项目根目录，`BUILD` 指向已复制模板的私有编译目录。编译目录放在同步盘和仓库之外。
3. 在编译前运行下方命令。[prepare_fonts.py](tools/prepare_fonts.py) 优先检查编译目录已存在的文件，再按项目目录查找。只在 SHA-256 匹配时创建本地符号链接。可用 `--source` 指定另一个本机离线副本。

```sh
python3 "$REPO/tools/prepare_fonts.py" "$BUILD" --project "$PROJECT_ROOT"
```

模板按文件加载楷体，不按系统字体名触发下载。缺少指定版本时脚本返回非零并保留原文件。需要原字形时先解决依赖问题。只需通用版时可直接在没有 `fonts/Kaiti.ttc` 的新目录使用 TeX Live 自带的 Fandol。无挂载的云环境只能使用该环境中已提供的资源。归档排版源码时排除本地链接和字体文件，记下依赖的版本和位置。

目录核对仅跳过本机无 Drive ID 的 Finder 元数据文件 `.DS_Store`，其他隐藏目录、云端同名项和缺失 ID 的资料仍会报告。

## 排版

在装有 ctex、TikZ、tcolorbox、xltabular 和 Fandol 字体的 TeX Live 环境中，将 [main.tex](templates/latex/main.tex) 和 [preamble.tex](templates/latex/preamble.tex) 复制到同一空目录，填好内容后在该目录运行两遍。

```sh
xelatex -no-shell-escape -halt-on-error main.tex
xelatex -no-shell-escape -halt-on-error main.tex
```

逐页核对分页、字号、公式、题目链接和自测数据。归档时仅保留重建需要的源文件。
