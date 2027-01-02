# 飞行模式 · Airplane Mode

Lucius7、xiandehuangyu、kingofscout，三个人的 ICPC / CCPC 队伍。我们用 VP 训练：三个人、一台电脑、一个团队账号，把往年的正式赛按 5 小时打一遍，打完做复盘。

这个仓库是我们的复盘 Agent。把它交给任意一个 AI，它读 [AGENTS.md](AGENTS.md) 就知道怎么帮我们做四件事：每次打完做总结，看每个人的状态，推下一次的题，记住以前的事。原始材料（代码、录屏、题面）在我们自己的 Google Drive 里，AI 用连着的 Drive 去读；做出来的成果放在这里。

仓库里的守则、码风和数字都是我们自己的，不是通用模板。想拿去用，自己改。

## 成绩

<!-- ledger:begin results -->
| 日期 | 比赛 | 过题，按通过先后 | 罚时 | 折合正式榜 | 这一场 |
|---|---|---|---|---|---|
| 12-13 | UCup 第 5 赛季第 10 站 | 6/14：F I D H J E | 1053 | 33/63，前 52% | [事实页](vp/2026-12-13-ucup-s5-stage10/README.md)、[长复盘](vp/2026-12-13-ucup-s5-stage10/long.md) |
| 12-15 | NERC 2026 决赛镜像赛（CF 2296） | 3/13：D E F | 343 | 168/386，前 44% | [事实页](vp/2026-12-15-cf2296/README.md)、[长复盘](vp/2026-12-15-cf2296/long.md) |
| 12-17 | 2025 CCPC 郑州邀请赛（Gym 105941） | 7/13：D J H M G E F | 705 | 118/433，前 27%，银牌区 | [事实页](vp/2026-12-17-gym105941/README.md)、[长复盘](vp/2026-12-17-gym105941/long.md) |
| 12-19 | 2024 ICPC 武汉邀请赛（Gym 105143） | 5/13：I K B F M | 777 | 46/220，前 21%，银牌区（估） | [事实页](vp/2026-12-19-gym105143/README.md)、[长复盘](vp/2026-12-19-gym105143/long.md)、[题解](vp/2026-12-19-gym105143/solutions.md) |
| 12-24 | 2024 CCPC 郑州邀请赛暨河南省赛（Gym 105158） | 9/13：F M J B A H L K C | 910 | 30/424，前 7%，金牌区 | [事实页](vp/2026-12-24-gym105158/README.md)、[长复盘](vp/2026-12-24-gym105158/long.md) |
| 12-27 | 2026 江苏省赛、广东省赛（Gym 106550） | 5/12：C I F A L | 595 | 江苏榜 62/178，前 35%，铜牌区 | [事实页](vp/2026-12-27-gym106550/README.md)、[复盘](vp/2026-12-27-gym106550/review.md)、[分层提示](vp/2026-12-27-gym106550/hints.md)、[长复盘](vp/2026-12-27-gym106550/long.md) |
| 12-30 | 2023 江苏省赛、CCPC 湖南邀请赛（Gym 104396） | 6/12：I J H A K F | 601 | 江苏榜 42/169，前 25% | [事实页](vp/2026-12-30-gym104396/README.md)、[复盘](vp/2026-12-30-gym104396/review.md)、[分层提示](vp/2026-12-30-gym104396/hints.md) |

12-27 同一套题还有广东榜 73/233，前 31%。
12-30 同一套题还有湖南榜 50/264，前 19%。
<!-- ledger:end results -->

折合正式榜是把我们的题数和罚时放回原比赛的榜单，只和正式队比，别的队成绩不变。VP 和现场不一样，各场对手强弱也不同，只看方向。

<!-- ledger:begin metrics -->
| 场次 | 首交通过 | 被拒（发） | 最长无通过（分钟） | 单题最长占机（分钟） | 第一次看榜 |
|---|---|---|---|---|---|
| 目标 | 六成以上 | 3 以内 | 60 以内 | 连续 30 以内 | 0:30 以内 |
| 12-13 | 2/6 | 14 | 108 | — | — |
| 12-15 | 1/3 | 10 | 181 | 184（A，累计） | 3:28 |
| 12-17 | 3/7 | 11 | 89 | 150（F，累计） | — |
| 12-19 | 1/5 | 10 | 103 | 88（F，连续） | 3:31 |
| 12-24 | 5/9 | 6 | 125 | 42（L，累计） | 0:42 |
| 12-27 | 1/5 | 11 | 206 | 108（B，累计） | 1:34 |
| 12-30 | 2/6 | 7 | 68 | — | — |
<!-- ledger:end metrics -->

首交通过指过的题里第一发就过的。被拒是通过前被拒的加上没过的题上被拒的。占机是屏幕上同一道题的代码的时间。“—”表示那一场没有能算它的材料。

## 三个人

<!-- ledger:begin members -->
| 账号 | 主写通过（其中确认） | 被拒，发（其中确认） | 一发过 | 赛后补过 |
|---|---|---|---|---|
| Lucius7 | 19（11） | 28（8） | 6/15 | 3 |
| xiandehuangyu | 13（8） | 10（2） | 6/12 | 7 |
| kingofscout | 9（6） | 30（20） | 1/8 | 14 |

括号里是 Lucius7 或本人确认过归属的，其余是按写法推断的。另有 1 发被拒只计入团队（12-19 的 B）。一发过只统计有逐条提交的 6 场，分母是这几场里主写通过的题数。赛后补过按各人自己账号在 Codeforces 上的赛后提交算，截至 2027-01-02 00:35。主写多的人被拒自然多，这张表只看走势。
<!-- ledger:end members -->

三个人用同一个团队账号交题，哪一发是谁写的靠确认和码风认，办法见 [team/attribution.md](team/attribution.md)。每个人每一场的明细在 [data/summary.md](data/summary.md)，训练情况和方向在 [training/](training/README.md)，分工和赛时守则在 [team/](team/README.md)。

## 成果怎么看

都在[网页](https://thelucius7.github.io/Airplane-Mode/)上看，合并进 `main` 就自动更新。

| 想看什么 | 在哪一栏 |
|---|---|
| 打过的每一场：名次、赛时图、录屏里发现的问题、被拒的原因、每道题谁补了 | [比赛](https://thelucius7.github.io/Airplane-Mode/vp/) |
| 每个人：现在做哪几道、擅长什么、专攻什么、哪些问题在反复出现 | [队员](https://thelucius7.github.io/Airplane-Mode/members/) |
| 赛中没过的每一道题，谁补了、谁还差，可以按人、难度和大类筛 | [补题](https://thelucius7.github.io/Airplane-Mode/upsolve/) |
| 守则、流程、题单、台账 | [资料](https://thelucius7.github.io/Airplane-Mode/docs/) |

比赛和队员的页上有“导出”：下载 PDF，复制一段发到群里的话，或者复制整页的 Markdown。比赛页上点“选本机的录屏”，再点问题旁边的时间，会从那一刻放起；录屏只在自己电脑上打开，不上传。

在 GitHub 上看也行：每场一个目录，在 [vp/](vp/README.md) 下，有一页事实和一份复盘。

一场 VP 打完要学会什么，见 [playbook/after-vp/](playbook/after-vp/README.md)，赛后当场填的[整理单](playbook/after-vp/sheet.md)也在那里。

## 怎么用

1. 让 AI 能读到这个仓库，并连上放着 `飞行模式` 文件夹的 Google Drive。
2. 对它说要做什么。Claude Code、Codex 这类会自己读 `AGENTS.md`（`CLAUDE.md` 只有一行，指向它）；别的工具第一句话让它先读 `AGENTS.md`。

   > 读 AGENTS.md，然后复盘 12-27 这一场。
   >
   > 读 AGENTS.md，看看三个人现在的状态。
   >
   > 读 AGENTS.md，推下一场打什么，每个人补哪几道。
   >
   > 读 AGENTS.md，12-19 的 F 是谁写的，错在哪？

3. 它在分支上干活，开 PR。Lucius7 看过再合并。

## 仓库里有什么

| 目录 | 内容 |
|---|---|
| [AGENTS.md](AGENTS.md) | AI 的入口：这支队伍、四件事、底线、怎么干活 |
| [data/](data/README.md) | 公开台账：成绩、逐发归属、录屏里发现的问题、题目、待办和补题记录。上面三张表由台账生成 |
| [vp/](vp/README.md) | 每场的成果 |
| [team/](team/README.md) | 分工、赛时守则、怎么认人、码风、定过的事 |
| [cp-templates/](cp-templates/) | 三个人的竞赛板子，按账号分目录 |
| [training/](training/README.md) | 三个人的训练情况和方向，[专项题单](training/drills/README.md) |
| [playbook/](playbook/README.md) | 流程：复盘、找材料、算成绩、折合名次、逐发找原因、写报告、看状态、推题 |
| [tools/](tools/README.md) | 脚本：台账、取补题进度、拉提交、折合名次、对拍、提交前检查 |
| [site/](site/README.md) | 网页的程序。内容就是上面这些目录里的表和 Markdown |
| `templates/` | 复盘的模板 |
| `web/`、`tex/` | 换网站以前的样式和版式，新网站用顺了就删 |

录屏、音频、对话整理稿、逐字稿、提交的源码和题面留在 Drive，有哪些、在哪看[文件索引](playbook/drive-files.md)。Drive 的链接不进仓库。
