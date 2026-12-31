# 打完一场，做复盘

一场 VP 打完要交三样东西：这一场记进台账；一份复盘 `vp/<场次>/review.tex`，里面有三个人各自到下一场 VP 前的清单；把新知道的事写回仓库。复盘只写这一份 tex，需要看排版或 PDF 时在本机用 `tools/web.py` 生成网页：正文在网页上看，同一页上也能看它编出来的 PDF。报告开头要让全队在十分钟内看懂主要丢分点和下一场的动作，细节和证据放后面。

复盘要回答哪六个问题、答案写在哪一节，见[一场 VP 打完要学会什么](after-vp/README.md#1-六个问题)。下面是做的顺序。

## 1. 读现状

- [data/summary.md](../data/summary.md)：历次成绩、指标、三个人的合计和每场明细。
- [team/rules.md](../team/rules.md)：七条守则。
- [training/README.md](../training/README.md)：每个人的老问题和训练方向。
- 上一场的成果：`vp/<上一场>/review.tex`，重点看讲下一场的那一节和个人清单。模板里这一节叫“下一场怎么验”，前几场的报告叫“下一场先改这三件事”一类的名字。

复盘要回答的第一个问题是：上次定的事，这次做到没有。

## 2. 找材料

按 [materials.md](materials.md) 找这一场的提交记录、整理好的对话、时间线和分工，并按其中的边界处理原件。选最新一场要看实际开赛日期和提交记录，文件夹的修改时间可能来自补题或同步。缺的材料影响结论时，集中问 Lucius7 能不能补。其余部分照做，在复盘开头写清缺口。

接手别人做到一半的复盘时，先盘点已有的成品、交接说明、勘误和待确认项，把已有的结论分成可以直接用的、要复核的、还没做的，优先补缺口。有冲突的数字和归属逐项核对，队员补充的进度要保留。

## 3. 记进台账

按 [facts.md](facts.md) 对平台榜单核实题数和罚时。有逐发记录的并进 `data/submissions.csv`，按 [team/attribution.md](../team/attribution.md) 填作者和依据。再按 [ranking.md](ranking.md) 折合名次。录屏、对话和屏幕时间线各自对齐到赛时，分段记偏移和缺口。

## 4. 逐发诊断被拒的提交

按 [diagnosis.md](diagnosis.md)：重编、找反例、归类、写出“交之前哪一步能拦下”。侥幸通过的提交也要指出来。

## 5. 时间线和沟通

按 [recording.md](recording.md) 查关键转折。先用整理稿找开题、换人、卡住、放弃和看榜的决定，再核对屏幕和提交。补齐有依据的占机、看榜和归属，重新对账后再写报告。

## 6. 对照

- 七条守则逐条给结论和证据。
- 每个人这一场的表现，和 `training/` 里记的老问题比：是重复、改善，还是新的。
- 和前几场比，哪个指标动了。

## 7. 写和上网页

按 [report.md](report.md)：写 `review.tex`，生成网页，编出 PDF，在网页上和 PDF 里逐页检查，放进 `vp/<场次>/`。

## 8. 写回和交代

- 运行 `python3 tools/ledger.py render`，首页的成绩表、[data/summary.md](../data/summary.md) 和这一场的事实页会跟着更新。
- 每个人的状态有新证据，按 [member-state.md](member-state.md) 更新 `training/`；下一场和补题按 [next-problems.md](next-problems.md)。
- Lucius7 这次新定的事记进 [team/decisions.md](../team/decisions.md)。这一场最该学会的一件，加进[一场 VP 打完要学会什么](after-vp/README.md#2-六场各自最该学会的)的表，上一场的“学会了没有”跟着改。
- 跑完 [AGENTS.md](../AGENTS.md) 里的两条检查，开 PR。
- 告诉 Lucius7：做了什么，哪些是推断，缺哪些材料，哪些等确认。

需要问 Lucius7 的只有两类事：归属拿不准，材料缺了能不能补。格式、篇幅、指标口径照这里的流程来，不用问。
