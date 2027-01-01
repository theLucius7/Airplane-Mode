# 12-15 · NERC 2026 决赛镜像赛（CF 2296）

<!-- 本页由 tools/ledger.py 生成。要改数字，改 data/ 里的台账，再运行 python3 tools/ledger.py render。 -->

- 日期：2026-12-15，13 题，300 分钟
- 成绩：过 3 题（D E F），罚时 343
- 折合正式榜：168/386，前 44%
- 首交通过 1/3，被拒 10 发，最长无通过（分钟）：181（0:35 到 3:36），末次通过到终场 84 分钟
- 单题最长占机（分钟）：184（A，累计）；第一次看榜：3:28

这一场的复盘：[长复盘](long.md)。全部场次在 [上一级](../README.md)。

## 每道题

| 题 | 榜上通过率 | 大类 | 赛中 | 思路 | Lucius7 | xiandehuangyu | kingofscout |
|---|---|---|---|---|---|---|---|
| [D · DevOps Best Practices 2](https://codeforces.com/contest/2296/problem/D) | 80% | 枚举与模拟 | 0:12 Lucius7 | Lucius7（推断） | 自己写 | 队友过 | 队友过 |
| [E · Enchanted Typewriter](https://codeforces.com/contest/2296/problem/E) | 62% | 构造与交互 | 0:35 xiandehuangyu，被拒 1 | xiandehuangyu（推断） | 队友过 | 自己写 | 队友过 |
| [F · Final Answer](https://codeforces.com/contest/2296/problem/F) | 50% | 贪心与结论 | 3:36 Lucius7，被拒 3 | Lucius7（推断） | 自己写 | 队友过 | 12-16 补过 |
| [A · Arcade Lights](https://codeforces.com/contest/2296/problem/A) | 37% | 贪心与结论 | 交了 6 发没过 | — | 没过 | 12-16 补过 | 12-16 补过 |
| [G · Garland Giveaway](https://codeforces.com/contest/2296/problem/G) | 27% | 树 | 没读 | — | 没补 | 没补 | 12-16 补过 |
| [H · Hannibal's Hammocks](https://codeforces.com/contest/2296/problem/H) | 9.8% | 几何 | 没交 | — | 没补 | 没补 | 没补 |
| [I · Ice Skating](https://codeforces.com/contest/2296/problem/I) | 6.5% | 枚举与模拟 | 没交 | — | 没补 | 没补 | 没补 |
| [B · Broken Log](https://codeforces.com/contest/2296/problem/B) | 6.2% | 图论与搜索 | 没交 | — | 没补 | 没补 | 没补 |
| [M · Matching Skies](https://codeforces.com/contest/2296/problem/M) | 1.6% | 数论与数学 | 没交 | — | — | — | — |
| [C · Cactus Oracle](https://codeforces.com/contest/2296/problem/C) | <1% | 构造与交互 | 没交 | — | — | — | — |
| [J · Janus's Lock](https://codeforces.com/contest/2296/problem/J) | 0% | — | 没交 | — | — | — | — |
| [K · Kirino's Patrol](https://codeforces.com/contest/2296/problem/K) | 0% | 动态规划 | 没交 | — | — | — | — |
| [L · Library of Infinity](https://codeforces.com/contest/2296/problem/L) | 0% | 贪心与结论 | 没交 | — | — | — | — |

## 每个人

| 账号 | 主写通过 | 被拒 | 赛后补过 |
|---|---|---|---|
| Lucius7 | D 0:12（一发过）、F 3:36 | 4：F 3、A 1 | A（不计） |
| xiandehuangyu | E 0:35 | 4：E 1、A 3 | A |
| kingofscout | — | 2：A 2 | A、F、G |

## 录屏里发现的

只抽了要紧的几条，空着不代表没有。

| # | 赛时 | 什么事 | 守则 | 题 | 涉及 | 经过 | 代价 |
|---|---|---|---|---|---|---|---|
| 1 | 0:31 | 没查就交 | 3 | E | xiandehuangyu | 循环里反复拼接整个字符串，百万个字符就超时 | 1 发，罚时 20 分钟 |
| 2 | 0:45–1:35 | 没讲清就上机 | 2 | A | xiandehuangyu | 还没想好做法就开始写，连续写了 48 分钟。同一段时间 F 的样例在纸上算通了 | 48 分钟机时 |
| 3 | 0:45–5:00 | 占机太久 | 5 | A | 全队 | A 累计上屏 184 分钟，其中 3:38–4:14 原地重写，没有提交 | 184 分钟，占全场 61% |
| 4 | 1:41–2:51 | 不验证就交 | 待2 | A | 全队 | 1:41 说出的一个前提没有人检验，两个人的两份代码都错在它上面 | 2 发，赛中没过 A |
| 5 | 1:56–2:28 | 对拍没跑成 | 4 | A | 全队 | 三次有人提出写对拍，没有人写。赛后补写，每份错误代码 15 秒内都有反例 | — |
| 6 | 2:01–4:53 | 说了没人接 | — | A | — | 通向正解的话说过三次：2:01、3:20、4:36。最后一次等了 17 分钟才上机 | 赛后第 17 分钟才过 A |
| 7 | 2:49 | 热门题没人读 | 1 | G | 全队 | 2:49 题单页上 G 的通过数已经排第五，题面整场没在屏幕上出现过。终榜 106 队过了 G | A、G 各值一档名次 |
| 8 | 3:13 | 交错文件 | 3 | F | Lucius7 | 离开编辑器 13 秒后提交，把 D 的代码交到了 F | 1 发，罚时 20 分钟 |
| 9 | 3:13 | 不验证就交 | 待2 | F | Lucius7 | 逐人贪心只过了样例就交。3 个选项、3 个人就有反例，枚举所有分配的暴力只要二十行 | 1 发，罚时 20 分钟 |
| 10 | 3:23 | 没反例又交 | 4 | F | Lucius7 | 上一发还在排队，没等结果，加一个特判又交 | 1 发，罚时 20 分钟 |
| 11 | 3:28 | 看榜晚 | 1 | — | Lucius7 | 第一次认真看榜在 3:28，名次已经掉到 170 上下。全场看榜合计约 90 秒 | — |
| 12 | 4:14–5:00 | 最后一小时分散 | 7 | A | 全队 | 46 分钟里键盘换了 5 次手，三个人改三份互不相通的代码 | 2 发，没有过题 |
| 13 | 4:34 | 赛前没备好 | — | A | kingofscout | 本地是 -O0 且没开警告，7 个变量没初始化也能过样例，交上去第 1 个点就错 | 1 发，占机 11 分钟 |

## 提交

| 序号 | 赛时 | 题 | 结果 | 测试点 | 作者 | 依据 | 错因 | 备注 |
|---|---|---|---|---|---|---|---|---|
| 1 | 0:12:15 | D | AC | — | Lucius7 | 推断 | — | — |
| 2 | 0:31:42 | E | TLE | 27 | xiandehuangyu | 推断 | 复杂度与常数 | — |
| 3 | 0:35:15 | E | AC | — | xiandehuangyu | 推断 | — | — |
| 4 | 1:34:38 | A | WA | 2 | xiandehuangyu | 推断 | — | — |
| 5 | 1:55:41 | A | WA | 2 | xiandehuangyu | 推断 | — | — |
| 6 | 2:07:39 | A | WA | 4 | xiandehuangyu | 推断 | 模型或结论没验证 | — |
| 7 | 2:51:05 | A | WA | 4 | kingofscout | 推断 | 模型或结论没验证 | — |
| 8 | 3:13:12 | F | WA | 1 | Lucius7 | 推断 | 流程 | 把 D 的代码交到了 F |
| 9 | 3:13:32 | F | WA | 2 | Lucius7 | 推断 | — | — |
| 10 | 3:23:02 | F | WA | 2 | Lucius7 | 推断 | — | — |
| 11 | 3:36:01 | F | AC | — | Lucius7 | 推断 | — | — |
| 12 | 4:20:57 | A | WA | 2 | Lucius7 | 推断 | — | — |
| 13 | 4:34:03 | A | WA | 1 | kingofscout | 推断 | 实现与记账 | — |

对账：13 发 = 首次通过 3 + 被拒 10 + 编译错误 0 + 过题后再交 0 + 其他 0。作者一栏写“推断”的是按写法认的，认法见 [team/attribution.md](../../team/attribution.md)。
