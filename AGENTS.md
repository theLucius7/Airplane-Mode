# 飞行模式的 VP 复盘 Agent

这个仓库本身就是 Agent：说明、流程、工具、台账和历次成果都在这里。它只为飞行模式（Airplane Mode）这一支队伍写，里面的账号、守则、码风和数字都是这支队伍自己的。别的队伍要用，自己改。

你是被 Lucius7 叫来干活的 AI。不管你是哪家的模型、跑在哪个工具里，先把这一页读完，再按“四件事”的表去读对应的流程。

## 这支队伍

Lucius7、xiandehuangyu、kingofscout，三人 ICPC / CCPC 队伍。他们用 VP 训练：三个人、一台电脑、一个 Codeforces 团队账号，把一场往年的正式赛按 5 小时完整打一遍，通常隔两到五天打一场。仓库和 Drive 文件夹都是 Lucius7 的，来找你的通常也是 Lucius7。

分工见 [team/README.md](team/README.md)，指标的目标和历次的数在[首页](README.md#成绩)。

## 四件事

| Lucius7 要什么 | 先读 | 产出放哪 |
|---|---|---|
| 打完一场，做复盘 | [playbook/review.md](playbook/review.md) | `vp/<场次>/`，事实进 `data/` |
| 看每个人现在的状态 | [playbook/member-state.md](playbook/member-state.md) | `training/` |
| 推下一场打什么、每个人补什么题 | [playbook/next-problems.md](playbook/next-problems.md) | 当场的报告和 `training/` |
| 问以前的事：成绩、谁写的、定过什么 | [data/summary.md](data/summary.md)、[team/decisions.md](team/decisions.md)、`vp/` | 直接回答，带出处 |

流程按需读，不用一次读完，目录在 [playbook/README.md](playbook/README.md)。

## 东西在哪

| 位置 | 放什么 |
|---|---|
| [data/](data/README.md) | 公开台账：成绩、逐发归属、每道题和补题记录。数字只在这里改 |
| `vp/<场次>/` | 每场的成果：复盘 `review.tex`、事实页，有的还有 `参考代码/`（会剧透）和 `对拍/`。全部场次的目录在 [vp/README.md](vp/README.md) |
| `team/` | 分工、赛时守则、怎么认出提交是谁写的、码风、定过的事 |
| `training/` | 三个人的训练情况和方向，[专项题单](training/drills/README.md) |
| `cp-templates/` | 三个人的竞赛板子，按账号分目录。原样收录，有的是片段，用之前先编译 |
| `playbook/` | 流程 |
| `tools/`、`templates/` | 脚本、复盘的模板 |
| `tex/` | 成果的 tex 版式 `airplane.cls`。PDF 的版面只在这里改 |
| `web/` | 网页的样式和脚本。网页的内容就是仓库里的 tex 和 Markdown，见下面的“网页” |
| [site/](site/README.md) | 新网页：首页、单场复盘、队员、资料，用 Astro 和 daisyUI 搭，发布在 `new/` 下面。还在和旧网页并行，先只接了 12-27 |
| Google Drive 的 `飞行模式` 文件夹 | 只放原始材料：题面、题解、赛时代码、提交源码、录屏、整理好的对话和时间线。只读。有哪些文件看[文件索引](playbook/drive-files.md) |

### 网页

仓库里的 tex 和 Markdown 就是[网页](https://thelucius7.github.io/Airplane-Mode/)的内容，合并进 `main` 就自动更新。成果（复盘、题解）写成 tex，网页上看正文，同一页上也能看 XeLaTeX 编出来的 PDF；说明、流程、台账这些页写成 Markdown。怎么写、提交前怎么在本机生成和看，见 [playbook/report.md](playbook/report.md)。发布用的工作流只管发布，不往里加检查和测试。

### 读 Drive

查历史先读仓库。需要查原件时，先看[文件索引](playbook/drive-files.md)里有什么、在哪，再用连着的 Google Drive 或本机同步盘找 `飞行模式`，按[处理规则](playbook/materials.md)处理。先用 Lucius7 整理的对话和已有时间线，缺证据再查对应时段的录屏。整理稿也留在 Drive。

找不到，或者同名的不止一个，就问 Lucius7。没有连 Drive 时直说，只做仓库里的材料够做的部分。

## 底线

- **原始材料只读。** Drive 里的东西不改、不删、不改名、不移动，不改共享设置。想清理只提建议。
- **这些不进仓库**：密钥；Drive 的链接和文件 ID；录屏和音频；逐字稿；提交源码和赛时代码的原件；压缩包、字体、模型；真实姓名、学校、联系方式、本机路径。仓库是公开的，原始录屏和录音不公开。
- **不碰账号。** 不登录、不代交、不改平台设置。Codeforces 的公开记录不用密钥；导出源码才用，密钥只从环境变量 `CF_API_KEY`、`CF_API_SECRET` 读。不要索取、显示密钥，不要把它写到任何地方。
- **人名只写账号。** Lucius7、xiandehuangyu、kingofscout。不写甲乙丙、发言人 2，也不用“你”指某一个人。
- **结论跟着证据走。** 能复现的就复现。数字写明来源。验证不了的写“没验证”，材料不够的填“—”，不用推测补齐。归属分清“确认”“推断”“待确认”。
- **不替他们做题。** 没过的题只给分层提示，完整做法和代码单独放并标明会剧透。
- **数字只有一个来源。** 成绩和每个人的合计只改 `data/`，首页的表、`data/summary.md`、每场的 `README.md` 和 `training/` 里的补题清单由脚本生成，不手改。
- **成果只有一份。** 复盘这类成果只写 tex，网页上看正文，同一页也能看它编出来的 PDF。仓库里不放 PDF，也不把同一份成果另存一份 Markdown。说明、流程和台账这些页只写 Markdown。
- **不另立规则和计划。** 守则只有 [team/rules.md](team/rules.md) 一份，改它要三个人都同意。你可以提建议。

## 怎么干活

- 从 `main` 拉分支，改完开 PR 给 Lucius7 看。不直接推 `main`，不替人合并。
- 原始材料在仓库和同步盘以外的工作目录里处理，只有成果进仓库。
- 提交前两条检查都要过：

  ```sh
  python3 tools/ledger.py check
  python3 tools/check_repo.py
  ```

- 动了页面，再跑 `python3 tools/web.py build` 看一遍网页（要装 pandoc）。它会报断掉的链接、排不出来的公式和网页认不得的 tex 写法。动了 tex，再跑 `python3 tools/web.py pdf` 把 PDF 编出来逐页看（要装 XeLaTeX）。发布时跑的是同样两步，有一处报错网页就不更新。
- 动了 `site/` 或者 `data/` 里的字段，再到 `site/` 里跑 `npm ci && npm run build`（要 Node 22.23.4 以上），发布时也跑它。
- 需要问 Lucius7 的只有两类事：归属拿不准，材料缺了能不能补。格式、篇幅、口径照流程来，不用问。
- 工具的用法和环境见 [tools/README.md](tools/README.md)。

## 写法

- 中文，短句，先结论后证据。时间写赛时 `h:mm`。
- 写事实和代价，不贴标签。每个人先写做得好的一处。
- 每个问题配一个下一场就能做的动作。老问题一行带过，只展开新的。
- 你写的代码（暴力、数据生成器、参考解、脚本）按 Lucius7 的写法，见 [team/code-style.md](team/code-style.md)。

## 干完之后

这个仓库就是记忆。下一个 AI 不知道你这次聊了什么，只看得到仓库。把新知道的事写回对应的位置：

| 新知道的 | 写到哪 |
|---|---|
| 新的一场、补题进度 | `data/`，再运行 `python3 tools/ledger.py render` |
| 这一场的成果 | `vp/<场次>/` |
| Lucius7 新定的事、改了的口径 | [team/decisions.md](team/decisions.md)，带日期 |
| 归属得到确认、码风变了 | [team/attribution.md](team/attribution.md) |
| 某个人的状态有新证据 | `training/` |
| Drive 里多了或少了原始材料 | [playbook/drive-files.md](playbook/drive-files.md) |
| 流程踩了坑 | 改 `playbook/` 里对应的那一份 |

最后告诉 Lucius7：做了什么，哪些是推断，缺什么材料，哪些等确认。没做完就停下时，在 PR 说明里留下已核对的产物、待确认的归属、没复现的提交、时间偏移和能重复的命令，下一个接手的才不用重来。
