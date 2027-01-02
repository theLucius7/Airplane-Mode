# 打完一场，做复盘

一场 VP 打完要交三样东西：这一场记进台账，包括录屏里发现的问题和每个人到下一场之前做哪几道；一份复盘 `vp/<场次>/review.md`；把新知道的事写回仓库。网页会把它们拼成一页，开头要让全队在十分钟内看懂主要丢分点和下一场的动作。

每一样写在哪、网页上出现在哪，见 [report.md](report.md#写在哪几处)。

复盘要回答哪六个问题、答案写在哪一节，见[一场 VP 打完要学会什么](after-vp/README.md#1-六个问题)。下面是做的顺序。

## 1. 读现状

- [data/summary.md](../data/summary.md)：历次成绩、指标、三个人的合计和每场明细。
- [team/rules.md](../team/rules.md)：七条守则。
- [training/README.md](../training/README.md)：每个人的老问题和训练方向。
- 上一场的复盘：`vp/<上一场>/review.md` 开头的 `next`，更早的看 `long.md` 里讲下一场的那一节。
- [补题清单](../training/README.md#补题清单)：每个人上次在做的 3 道。先跑一遍 `python3 tools/sync.py`，看哪些做了。

复盘要回答的第一个问题是：上次定的事，这次做到没有。

## 2. 找材料

按 [materials.md](materials.md) 找这一场的提交记录、整理好的对话、时间线和分工，并按其中的边界处理原件。选最新一场要看实际开赛日期和提交记录，文件夹的修改时间可能来自补题或同步。缺的材料影响结论时，集中问 Lucius7 能不能补。其余部分照做，在复盘的“依据和缺口”里写清。

录屏或对话还没有时，先写代码、提交和榜单看得出的，材料到了再补进同一份，写法照 [12-30 那一份](../vp/2026-12-30-gym104396/review.md)：`data/contests.json` 的 `issues_note` 说明没看什么，看不出的守则写“看不出”，`next` 只写有依据的。

接手别人做到一半的复盘时，先盘点已有的成品、交接说明、勘误和待确认项，把已有的结论分成可以直接用的、要复核的、还没做的，优先补缺口。有冲突的数字和归属逐项核对，队员补充的进度要保留。

## 3. 记进台账

按 [facts.md](facts.md) 对平台榜单核实题数和罚时。有逐发记录的并进 `data/submissions.csv`，按 [team/attribution.md](../team/attribution.md) 填作者和依据。再按 [ranking.md](ranking.md) 折合名次，把每道题登记进 `data/problems.csv`。录屏、对话和屏幕时间线各自对齐到赛时，分段记偏移和缺口。做到这一步，网页上就已经有这一场了。

## 4. 逐发诊断被拒的提交

按 [diagnosis.md](diagnosis.md)：重编、找反例、归类、写出“交之前哪一步能拦下”，填进 `data/submissions.csv` 的后三列。侥幸通过的提交也要指出来。

## 5. 时间线和沟通

按 [recording.md](recording.md) 查关键转折。先用整理稿找开题、换人、卡住、放弃和看榜的决定，再核对屏幕和提交。查清的一件事一行，记进 `data/issues.csv`，做得好的也记。补齐有依据的占机、看榜和归属，重新对账后再写复盘。

## 6. 对照

- 七条守则逐条给结论和证据。
- 每个人这一场的表现，和 `training/` 里记的老问题比：是重复、改善，还是新的。网页“比赛”那一栏下面有各场问题的对照表，哪些在反复出现一眼能看到。
- 和前几场比，哪个指标动了。

## 7. 写和上网页

按 [next-problems.md](next-problems.md) 看一遍每个人接下来做的 3 道，要插队的、怎么练记进 `data/tasks.csv`。再按 [report.md](report.md) 写 `review.md` 和 `hints.md`，在本机生成网页和 PDF，看过再交。

## 8. 写回和交代

- 运行 `python3 tools/ledger.py render`，首页的成绩表、[data/summary.md](../data/summary.md)、这一场的事实页和补题清单会跟着更新。
- 每个人的状态有新证据，按 [member-state.md](member-state.md) 更新 `training/`。
- Lucius7 这次新定的事记进 [team/decisions.md](../team/decisions.md)。这一场最该学会的一件，加进[一场 VP 打完要学会什么](after-vp/README.md#2-每一场最该学会的)的表，上一场的“学会了没有”跟着改。
- 跑完 [AGENTS.md](../AGENTS.md) 里的两条检查，开 PR。
- 告诉 Lucius7：做了什么，哪些是推断，缺哪些材料，哪些等确认。

需要问 Lucius7 的只有两类事：归属拿不准，材料缺了能不能补。格式、篇幅、指标口径照这里的流程来，不用问。
