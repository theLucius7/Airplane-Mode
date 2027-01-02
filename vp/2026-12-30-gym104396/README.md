# 12-30 · 2023 江苏省赛、CCPC 湖南邀请赛（Gym 104396）

<!-- 本页由 tools/ledger.py 生成。要改数字，改 data/ 里的台账，再运行 python3 tools/ledger.py render。 -->

- 日期：2026-12-30，12 题，300 分钟
- 成绩：过 6 题（I J H A K F），罚时 601
- 折合正式榜：江苏榜 42/169，前 25%；湖南榜 50/264，前 19%
- 榜单说明：江苏榜，algoux 榜单合集，没有给奖牌数；再过一题最差第 15 名
- 榜单说明：湖南榜，algoux 榜单合集，没有给奖牌数；再过一题最差第 13 名
- 首交通过 2/6，被拒 7 发，最长无通过（分钟）：68（1:22 到 2:30），末次通过到终场 129 分钟
- 单题最长占机（分钟）：—；第一次看榜：—。录屏还没看

这一场的复盘：[复盘](review.md)、[分层提示](hints.md)。全部场次在 [上一级](../README.md)。

## 每道题

| 题 | 正式队通过率 | 大类 | 赛中 | 思路 | Lucius7 | xiandehuangyu | kingofscout |
|---|---|---|---|---|---|---|---|
| [I · Elevator](https://codeforces.com/gym/104396/problem/I) | 100% 签到 | 贪心与结论 | 0:03 xiandehuangyu | 待确认 | 队友过 | 自己写 | 队友过 |
| [H · Neil's Machine](https://codeforces.com/gym/104396/problem/H) | 91% 签到 | 枚举与模拟 | 0:34 xiandehuangyu，被拒 1 | 待确认 | 队友过 | 自己写 | 队友过 |
| [J · Similarity (Easy Version)](https://codeforces.com/gym/104396/problem/J) | 89% 签到 | 字符串 | 0:21 kingofscout | 待确认 | 队友过 | 队友过 | 自己写 |
| [A · Today's Word](https://codeforces.com/gym/104396/problem/A) | 78% 签到 | 枚举与模拟 | 1:22 Lucius7，被拒 1 | 待确认 | 自己写 | 队友过 | 队友过 |
| [K · Similarity (Hard Version)](https://codeforces.com/gym/104396/problem/K) | 46% 中档 | 构造与交互 | 2:30 kingofscout，被拒 2 | 待确认 | 队友过 | 队友过 | 自己写 |
| [F · Timaeus](https://codeforces.com/gym/104396/problem/F) | 40% 中档 | 计数与概率 | 2:51 Lucius7，被拒 3 | 待确认 | 自己写 | 队友过 | 队友过 |
| [E · LCM Plus GCD](https://codeforces.com/gym/104396/problem/E) | 5.9% 中档 | 数论与数学 | 写了没交 | — | 没补 | 没补 | 12-31 补过 |
| [L · Architect](https://codeforces.com/gym/104396/problem/L) | 5.3% 中档 | 几何 | 没交 | — | 没补 | 没补 | 01-01 补过 |
| [G · Moving Boxes](https://codeforces.com/gym/104396/problem/G) | <1% 难 | 贪心与结论 | 没交 | — | — | — | — |
| [B · Honkai in TAIKULA](https://codeforces.com/gym/104396/problem/B) | 0% 难 | 图论与搜索 | 写了没交 | — | 12-30 补过 | — | — |
| [C · GG and YY's Game](https://codeforces.com/gym/104396/problem/C) | 0% 难 | 贪心与结论 | 没交 | — | — | — | — |
| [D · Star Rail](https://codeforces.com/gym/104396/problem/D) | 0% 难 | 几何 | 没交 | — | — | — | — |

## 每个人

| 账号 | 主写通过 | 被拒 | 赛后补过 |
|---|---|---|---|
| Lucius7 | A 1:22、F 2:51 | 4：A 1、F 3 | B |
| xiandehuangyu | I 0:03（一发过）、H 0:34 | 1：H 1 | — |
| kingofscout | J 0:21（一发过）、K 2:30 | 2：K 2 | E、L |

## 录屏里发现的

录屏还没看，只记了提交和源码看得出的，空着不代表没有。

| # | 赛时 | 什么事 | 守则 | 题 | 涉及 | 经过 | 代价 |
|---|---|---|---|---|---|---|---|
| 1 | 0:20 | 没查就交 | 3 | H | xiandehuangyu | 比较两个位移时没有对 26 取模，有跨过 z 的字母就会多算。样例里没有跨过 z 的 | 1 发，罚时 20 分钟 |
| 2 | 1:01–1:26 | 没查就交 | 3 | K | kingofscout | 构造已经对了，无解的条件没写全。留下来的两版都把 m 等于 k 当成有解 | 2 发，罚时 40 分钟。K 晚过 89 分钟 |
| 3 | 1:01–2:30 | 对拍没跑成 | 4 | K | kingofscout | 想到拿 J 的代码验 K。留下来的脚本数据文件名对不上，比较那行少个空格，比不出错。几点写的看不出 | — |
| 4 | 2:23 | 没查就交 | 3 | F | Lucius7 | B = 1 时用掉一个材料可能又还回一个，转移回到自己，递归停不下来。按留下来的代码倒推 | 1 发，罚时 20 分钟 |
| 5 | 2:25–2:46 | 没反例又交 | 4 | F | Lucius7 | 第一发被拒 2 分钟后又交，21 分钟后再交，三发都错在第 11 个测试点 | 2 发，罚时 40 分钟 |
| 6 | 2:51 | 没查就交 | 3 | F | Lucius7 | 留下来的这一版 B = 1 时只输出 6 位有效数字，1 1 0 1 差百万分之一，题目要十亿分之一 | 没丢分。过的要是这一版，就是数据没查到 |

## 提交

| 序号 | 赛时 | 题 | 结果 | 测试点 | 作者 | 依据 | 错因 | 备注 |
|---|---|---|---|---|---|---|---|---|
| 1 | 0:03:10 | I | AC | — | xiandehuangyu | 推断 | — | 只有三行，把握小 |
| 2 | 0:20:11 | H | WA | 6 | xiandehuangyu | 推断 | 实现与记账 | 按留下来的错误版本推断 |
| 3 | 0:21:49 | J | AC | — | kingofscout | 推断 | — | — |
| 4 | 0:34:26 | H | AC | — | xiandehuangyu | 推断 | — | — |
| 5 | 1:01:19 | K | WA | 7 | kingofscout | 推断 | 边界 | 没有这一发的源码，作者和错因按留下来的两版推断 |
| 6 | 1:03:46 | A | WA | 3 | Lucius7 | 推断 | — | 没有这一发的源码，作者按最后一版推断。未复现，错因不知道 |
| 7 | 1:22:25 | A | AC | — | Lucius7 | 推断 | — | — |
| 8 | 1:26:04 | K | WA | 7 | kingofscout | 推断 | 边界 | 没有这一发的源码，作者和错因按留下来的两版推断 |
| 9 | 2:23:14 | F | RE | 11 | Lucius7 | 推断 | 边界 | 没有这一发的源码，作者和错因按最后一版推断 |
| 10 | 2:25:23 | F | RE | 11 | Lucius7 | 推断 | 边界 | 没有这一发的源码，作者和错因按最后一版推断 |
| 11 | 2:30:10 | K | AC | — | kingofscout | 推断 | — | — |
| 12 | 2:46:03 | F | MLE | 11 | Lucius7 | 推断 | 边界 | 没有这一发的源码，作者和错因按最后一版推断 |
| 13 | 2:51:33 | F | AC | — | Lucius7 | 推断 | — | — |

对账：13 发 = 首次通过 6 + 被拒 7 + 编译错误 0 + 过题后再交 0 + 其他 0。作者一栏写“推断”的是按写法认的，认法见 [team/attribution.md](../../team/attribution.md)。
