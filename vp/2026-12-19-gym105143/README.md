# 12-19 · 2024 ICPC 武汉邀请赛（Gym 105143）

<!-- 本页由 tools/ledger.py 生成。要改数字，改 data/ 里的台账，再运行 python3 tools/ledger.py render。 -->

- 日期：2026-12-19，13 题，300 分钟
- 成绩：过 5 题（I K B F M），罚时 777
- 折合正式榜：46/220，前 21%，银牌区（估）
- 榜单说明：正式榜（algoux 榜单合集），榜单没有给奖牌数，奖牌区是估的
- 首交通过 1/5，被拒 10 发，最长无通过（分钟）：103（1:37 到 3:20），末次通过到终场 66 分钟
- 单题最长占机（分钟）：88（F，连续）；第一次看榜：3:31

这一场的复盘：[长复盘](long.md)、[题解](solutions.md)。全部场次在 [上一级](../README.md)。

## 每道题

| 题 | 正式队通过率 | 大类 | 赛中 | 思路 | Lucius7 | xiandehuangyu | kingofscout |
|---|---|---|---|---|---|---|---|
| [I · 循环苹果串](https://codeforces.com/gym/105143/problem/I) | 99% 签到 | 字符串 | 0:20 Lucius7，被拒 1 | Lucius7（确认） | 自己写 | 队友过 | 队友过 |
| [K · 派对游戏](https://codeforces.com/gym/105143/problem/K) | 98% 签到 | 贪心与结论 | 0:26 xiandehuangyu | xiandehuangyu（推断） | 队友过 | 自己写 | 队友过 |
| [B · 无数的我](https://codeforces.com/gym/105143/problem/B) | 81% 签到 | 贪心与结论 | 1:37 xiandehuangyu，被拒 3 | xiandehuangyu（推断） | 队友过 | 自己写 | 没过 |
| [F · 订制服装（Custom-Made Clothes）](https://codeforces.com/gym/105143/problem/F) | 46% 中档 | 构造与交互 | 3:20 Lucius7，被拒 4 | Lucius7（确认） | 自己写 | 队友过 | 12-19 补过 |
| [E · 回旋镖（Boomerang）](https://codeforces.com/gym/105143/problem/E) | 18% 中档 | 树 | 读了没写 | xiandehuangyu（推断） | 01-01 补过 | 12-24 补过 | 没补 |
| [D · 国际大胃王锦标赛（ICPC）](https://codeforces.com/gym/105143/problem/D) | 16% 中档 | 枚举与模拟 | 写了没交 | — | 没补 | 没补 | 没补 |
| [M · 合并（Merge）](https://codeforces.com/gym/105143/problem/M) | 10% 中档 | 贪心与结论 | 3:54 kingofscout，被拒 2 | xiandehuangyu（推断） | 队友过 | 队友过 | 自己写 |
| [C · 书包与最长上升子序列（TreeBag and LIS）](https://codeforces.com/gym/105143/problem/C) | 4.5% 难 | 构造与交互 | 没读 | — | — | — | 没补 |
| [G · 包装（Pack）](https://codeforces.com/gym/105143/problem/G) | 3.6% 难 | 数论与数学 | 没读 | — | — | — | 没补 |
| [J · 幻想乡高速公路（Gensokyo Autobahn）](https://codeforces.com/gym/105143/problem/J) | <1% 难 | 计数与概率 | 没读 | — | — | — | — |
| [A · 摇啊摇（Shaking Trees）](https://codeforces.com/gym/105143/problem/A) | 0% 难 | 计数与概率 | 没读 | — | — | — | — |
| [H · 结晶之翼（Wings of Crystals）](https://codeforces.com/gym/105143/problem/H) | 0% 难 | 动态规划 | 没读 | — | — | — | — |
| [L · 魔法妖精（Magic Fairies）](https://codeforces.com/gym/105143/problem/L) | 0% 难 | 数据结构 | 没读 | — | — | — | — |

## 每个人

| 账号 | 主写通过 | 被拒 | 赛后补过 |
|---|---|---|---|
| Lucius7 | I 0:20、F 3:20 | 5：I 1、F 4 | E |
| xiandehuangyu | K 0:26（一发过）、B 1:37 | 0 | E |
| kingofscout | M 3:54 | 4：B 2、M 2 | F |

## 录屏里发现的

只抽了要紧的几条，空着不代表没有。

| # | 赛时 | 什么事 | 守则 | 题 | 涉及 | 经过 | 代价 |
|---|---|---|---|---|---|---|---|
| 1 | 0:12 | 交错文件 | 3 | B | 全队 | 提交框里选中的是上一场留下的空模板 | 1 发，罚时 20 分钟 |
| 2 | 0:13 | 没查就交 | 3 | I | Lucius7 | 只测了样例，输入 10 就错 | 1 发，罚时 20 分钟 |
| 3 | 0:13–0:50 | 不验证就交 | 待2 | B | kingofscout | 两版没证过的贪心错在同一个测试点，n = 3 就有反例 | 2 发，罚时 40 分钟 |
| 4 | 0:24–0:26 | 做得好：先讲一遍 | 2 | K | xiandehuangyu | 先说出结论再上机，2 分钟写完，一发过 | — |
| 5 | 0:50–1:37 | 对拍没跑成 | 4 | B | kingofscout、xiandehuangyu | 想对拍搭不起来：找的模板网页打不开，手头的脚本是 Windows 版，最后靠肉眼比两张表 | 约 47 分钟 |
| 6 | 1:38–3:06 | 占机太久 | 5 | F | Lucius7 | F 连续占机 88 分钟。M 从 2:49 起可以上机，等了 17 分钟 | 88 分钟，M 等 17 分钟 |
| 7 | 2:24–2:27 | 赛前没备好 | — | F | Lucius7 | 写完才发现终端里的编译器用不了，现场改配置 | 3 分钟 |
| 8 | 2:40–3:17 | 没反例又交 | 4 | F | Lucius7 | 四发错的是同一个 bug。首交前只手测了 n = 2，后三发没有反例就改 | 4 发，罚时 80 分钟 |
| 9 | 3:06–3:20 | 做得好：换人接手 | 5 | F M | Lucius7、kingofscout | Lucius7 把键盘让给 M，离开后 10 分钟找到 F 的 bug | — |
| 10 | 3:21–3:54 | 做得好：请人看代码 | 4 | M | xiandehuangyu、kingofscout | 一人写一人看，M 的几处错都是看的人发现的 | — |
| 11 | 3:24 | 热门题没人读 | 1 | D E | 全队 | D、E 的通过数都比过掉的 M 多，E 到 3:24 才有人读 | 多过一题约第 27 名，实际第 46 |
| 12 | 3:30–3:48 | 没查就交 | 3 | M | kingofscout、xiandehuangyu | 样例一过就交，两发都把同一个数用了两次。输出的总和对不上就能发现 | 2 发，罚时 40 分钟 |
| 13 | 3:31 | 看榜晚 | 1 | — | Lucius7 | 第一次看榜在 3:31 | — |
| 14 | 3:40 | 过了的题又交 | 7 | F | Lucius7 | M 还没过的时候，把已经过了的 F 拿去试着再交一次 | — |
| 15 | 3:55–5:00 | 没讲清就上机 | 2 | D | kingofscout、xiandehuangyu | 先后写了两份三层循环，n = 5000 必然超时，写之前没有在纸上算运算量 | 49 分钟机时 |

## 提交

| 序号 | 赛时 | 题 | 结果 | 测试点 | 作者 | 依据 | 错因 | 备注 |
|---|---|---|---|---|---|---|---|---|
| 1 | 0:12:21 | B | WA | 1 | 团队 | 确认 | 流程 | 空模板交到了 B，只计入团队 |
| 2 | 0:13:08 | B | WA | 7 | kingofscout | 推断 | 模型或结论没验证 | — |
| 3 | 0:13:13 | I | WA | 3 | Lucius7 | 推断 | — | — |
| 4 | 0:20:18 | I | AC | — | Lucius7 | 推断 | — | — |
| 5 | 0:26:35 | K | AC | — | xiandehuangyu | 推断 | — | — |
| 6 | 0:50:19 | B | WA | 7 | kingofscout | 推断 | 模型或结论没验证 | — |
| 7 | 1:37:31 | B | AC | — | xiandehuangyu | 确认 | — | Lucius7 2026-12-25 确认 |
| 8 | 2:40:47 | F | WA | 6 | Lucius7 | 推断 | — | — |
| 9 | 2:49:14 | F | WA | 6 | Lucius7 | 推断 | — | — |
| 10 | 3:05:39 | F | WA | 6 | Lucius7 | 推断 | — | — |
| 11 | 3:17:14 | F | WA | 6 | Lucius7 | 推断 | — | — |
| 12 | 3:20:03 | F | AC | — | Lucius7 | 推断 | — | — |
| 13 | 3:30:59 | M | WA | 4 | kingofscout | 推断 | 实现与记账 | — |
| 14 | 3:40:15 | F | AC | — | Lucius7 | 推断 | — | 过题后再交，不计罚时 |
| 15 | 3:48:36 | M | WA | 34 | kingofscout | 推断 | 实现与记账 | — |
| 16 | 3:54:43 | M | AC | — | kingofscout | 推断 | — | — |

对账：16 发 = 首次通过 5 + 被拒 10 + 编译错误 0 + 过题后再交 1 + 其他 0。作者一栏写“推断”的是按写法认的，认法见 [team/attribution.md](../../team/attribution.md)。
