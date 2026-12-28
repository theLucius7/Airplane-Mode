# 打完一场，做复盘

一场 VP 打完要交三样东西：这一场记进台账；一份短复盘和一份 LaTeX 排版的 PDF 报告，报告里有三个人各自到下一场 VP 前的清单；把新知道的事写回仓库。报告开头要让全队在十分钟内看懂主要丢分点和下一场的动作，细节和证据放后面。

复盘要回答哪些问题，见 [after-vp.md](after-vp.md)。下面是做的顺序。

## 1. 读现状

- [data/summary.md](../data/summary.md)：历次成绩、指标、三个人的合计和每场明细。
- [team/rules.md](../team/rules.md)：七条守则。
- [training/README.md](../training/README.md)：每个人的老问题和训练方向。
- 上一场的成果：`vp/<上一场>/` 里的 PDF，重点看“下一场优先做的事”和个人清单。

复盘要回答的第一个问题是：上次定的事，这次做到没有。

## 2. 找材料

按 [materials.md](materials.md) 去 Drive 找这一场的文件夹，盘点有什么、缺什么。选最新一场要看实际开赛日期和提交记录，文件夹的修改时间可能来自补题或同步。缺材料先问 Lucius7 能不能补；补不了就按能做到的那一层做，在复盘开头写明缺什么。

原始材料（源码、录屏、转写）在仓库和同步盘以外的工作目录里处理，只有成果进仓库。

接手别人做到一半的复盘时，先盘点已有的成品、交接说明、勘误和待确认项，把已有的结论分成可以直接用的、要复核的、还没做的，优先补缺口。有冲突的数字和归属逐项核对，队员补充的进度要保留。

## 3. 记进台账

按 [facts.md](facts.md)：拉提交记录，并进 `data/submissions.csv`，按 [team/attribution.md](../team/attribution.md) 逐条填作者和依据，对平台榜单核实题数和罚时，再按 [ranking.md](ranking.md) 折合名次。时间一律写赛时；录屏时间和赛时差多少，算一次，写在复盘开头。

## 4. 逐发诊断被拒的提交

按 [diagnosis.md](diagnosis.md)：重编、找反例、归类、写出“交之前哪一步能拦下”。侥幸通过的提交也要指出来。

## 5. 时间线和沟通

有录屏、转写时按 [recording.md](recording.md) 做。只挑转折点：开题、换人、卡住、放弃、看榜。

## 6. 对照

- 七条守则逐条给结论和证据。
- 每个人这一场的表现，和 `training/` 里记的老问题比：是重复、改善，还是新的。
- 和前几场比，哪个指标动了。

## 7. 写和排版

按 [report.md](report.md)：先写短复盘，再排 PDF，逐页检查，放进 `vp/<场次>/`。

## 8. 写回和交代

- 运行 `python3 tools/ledger.py render`，首页的成绩表、[data/summary.md](../data/summary.md) 和这一场的事实页会跟着更新。
- 每个人的状态有新证据，按 [member-state.md](member-state.md) 更新 `training/`；下一场和补题按 [next-problems.md](next-problems.md)。
- Lucius7 这次新定的事记进 [team/decisions.md](../team/decisions.md)。
- 跑完 [AGENTS.md](../AGENTS.md) 里的三条检查，开 PR。
- 告诉 Lucius7：做了什么，哪些是推断，缺哪些材料，哪些等确认。

需要问 Lucius7 的只有两类事：归属拿不准，材料缺了能不能补。格式、篇幅、指标口径照这里的流程来，不用问。
