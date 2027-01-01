# 12-17 · 2025 CCPC 郑州邀请赛（Gym 105941）

<!-- 本页由 tools/ledger.py 生成。要改数字，改 data/ 里的台账，再运行 python3 tools/ledger.py render。 -->

- 日期：2026-12-17，13 题，300 分钟
- 成绩：过 7 题（D J H M G E F），罚时 705
- 折合正式榜：118/433，前 27%，银牌区
- 榜单说明：正式榜（algoux 榜单合集），金牌线第 44 名（8 题 / 891），银牌线第 130 名（7 题 / 769）
- 首交通过 3/7，被拒 11 发，最长无通过（分钟）：89（1:56 到 3:25），末次通过到终场 95 分钟
- 单题最长占机（分钟）：150（F，累计）；第一次看榜：—。录屏里没有看到看榜

这一场的复盘：[长复盘](long.md)。全部场次在 [上一级](../README.md)。

## 每道题

| 题 | 正式队通过率 | 大类 | 赛中 | 思路 | Lucius7 | xiandehuangyu | kingofscout |
|---|---|---|---|---|---|---|---|
| [D · 2025](https://codeforces.com/gym/105941/problem/D) | 99% 签到 | — | 0:06 xiandehuangyu | xiandehuangyu（推断） | 队友过 | 自己写 | 队友过 |
| [J · Ring Trick](https://codeforces.com/gym/105941/problem/J) | 99% 签到 | 枚举与模拟 | 0:14 Lucius7 | Lucius7（推断） | 自己写 | 队友过 | 队友过 |
| [M · 川陀航空学院](https://codeforces.com/gym/105941/problem/M) | 92% 签到 | 图论与搜索 | 0:31 kingofscout，被拒 1 | Lucius7、kingofscout（推断） | 队友过 | 队友过 | 自己写 |
| [H · 树论函数](https://codeforces.com/gym/105941/problem/H) | 85% 签到 | 数论与数学 | 0:16 xiandehuangyu | xiandehuangyu（推断） | 队友过 | 自己写 | 队友过 |
| [F · 幻形之路](https://codeforces.com/gym/105941/problem/F) | 64% 签到 | 图论与搜索 | 3:25 xiandehuangyu，被拒 8 | xiandehuangyu（推断） | 12-17 补过 | 自己写 | 队友过 |
| [G · 直径与最大独立集](https://codeforces.com/gym/105941/problem/G) | 63% 签到 | 构造与交互 | 1:37 Lucius7，被拒 1 | Lucius7（推断） | 自己写 | 队友过 | 队友过 |
| [E · 双生魔咒](https://codeforces.com/gym/105941/problem/E) | 42% 中档 | 字符串 | 1:56 kingofscout，被拒 1 | xiandehuangyu（推断） | 队友过 | 队友过 | 自己写 |
| [C · Toxel 与宝可梦图鉴](https://codeforces.com/gym/105941/problem/C) | 8.1% 中档 | 数据结构 | 读了没写 | xiandehuangyu（推断） | 没补 | 没补 | 12-18 补过 |
| [B · 随机栈 II](https://codeforces.com/gym/105941/problem/B) | 6% 中档 | 计数与概率 | 写了没交 | kingofscout（推断） | 没过 | 没补 | 12-18 补过 |
| [K · Ring Trick II](https://codeforces.com/gym/105941/problem/K) | 1.8% 难 | 计数与概率 | 没交 | — | — | — | 没补 |
| [I · 有的兄弟，有的](https://codeforces.com/gym/105941/problem/I) | <1% 难 | 构造与交互 | 没交 | — | — | 没补 | — |
| [L · Astral Decay](https://codeforces.com/gym/105941/problem/L) | <1% 难 | 几何 | 没交 | — | — | 没补 | — |
| [A · Toxel 与独一无二的序列](https://codeforces.com/gym/105941/problem/A) | 0% 难 | 动态规划 | 没交 | — | — | — | — |

## 每个人

| 账号 | 主写通过 | 被拒 | 赛后补过 |
|---|---|---|---|
| Lucius7 | J 0:14（一发过）、G 1:37 | 6：G 1、F 5 | F；B 交了 3 发没过 |
| xiandehuangyu | D 0:06（一发过）、H 0:16（一发过）、F 3:25 | 3：F 3 | — |
| kingofscout | M 0:31、E 1:56 | 2：M 1、E 1 | B、C |

## 录屏里发现的

只抽了要紧的几条，空着不代表没有。

| # | 赛时 | 什么事 | 守则 | 题 | 涉及 | 经过 | 代价 |
|---|---|---|---|---|---|---|---|
| 1 | 0:00–5:00 | 对拍没跑成 | 4 | — | 全队 | 录屏里全场没有对拍。11 发被拒都能用小数据或一组最大数据提前发现 | — |
| 2 | 0:11 | 不验证就交 | 待2 | M | kingofscout | 第一发只想到自环和重边，没想到环。一个三角形加一个孤立点就能推翻 | 1 发，罚时 20 分钟 |
| 3 | 0:21–0:31 | 做得好：先讲一遍 | 2 | M | Lucius7、kingofscout | M 卡住时，Lucius7 一句话讲清怎么判断两个点已经连通，0:31 过 | — |
| 4 | 0:32–3:26 | 占机太久 | 5 | F | xiandehuangyu、Lucius7 | F 累计用机 150 分钟，中间只挤出 24 分钟过了 G 和 E | 150 分钟 |
| 5 | 0:33–1:34 | 说了没人接 | — | E | xiandehuangyu | E 的方向 0:33 就说了，1:34 才完整讲给 kingofscout。这段时间另外两个人没有题可写 | — |
| 6 | 1:10–1:14 | 做得好：请人看代码 | 4 | F | xiandehuangyu、kingofscout | xiandehuangyu 开口求助，kingofscout 4 分钟就看出写错的一个词 | — |
| 7 | 1:17–1:26 | 没反例又交 | 4 | F | xiandehuangyu | 爆内存后改一处再交，又超时、又爆内存，原因没有找到 | 2 发，罚时 40 分钟 |
| 8 | 1:34–1:56 | 做得好：先讲一遍 | 2 | E | xiandehuangyu、kingofscout | 三分多钟讲清，有人追问，拿小例子算过。讲的人和写的人分开，十来分钟写完 | — |
| 9 | 1:35 | 没查就交 | 3 | G | Lucius7 | 把 n = 2 也判成了无解 | 1 发，罚时 20 分钟 |
| 10 | 1:51–2:31 | 不验证就交 | 待2 | F | Lucius7、xiandehuangyu | 给题目多加了一条限制，1:51 和 2:31 两次讲给队友，没有人反对。一行五格就能推翻 | 3 发，罚时 60 分钟 |
| 11 | 1:54 | 没查就交 | 3 | E | kingofscout | 数组按单个串的上限开，总长是它的两倍 | 1 发，罚时 20 分钟 |
| 12 | 1:58–3:23 | 没反例又交 | 4 | F | Lucius7 | 没查出爆内存的原因就决定重写，代码最后没有用上。原来那版只差一处 | 85 分钟机时，5 发 |
| 13 | 2:00–2:52 | 说了没人接 | — | C | xiandehuangyu | C 的关键观察说了三次，话题都马上转走。三次说让 Lucius7 做 C，到结束没有代码 | — |
| 14 | 2:54–3:21 | 没人喊停 | 5 | F | 全队 | 2:54、2:58、3:00 三次有人想换人，3:21 才换，4 分钟后过 | 晚约 20 分钟，多 2 发 |
| 15 | 3:26–4:10 | 过题后没重排 | 6 | — | 全队 | 过 F 后 44 分钟没写一行代码，其中 11 分半三个人都没说话 | 44 分钟 |

## 提交

| 序号 | 赛时 | 题 | 结果 | 测试点 | 作者 | 依据 | 错因 | 备注 |
|---|---|---|---|---|---|---|---|---|
| 1 | 0:06:22 | D | AC | — | xiandehuangyu | 推断 | — | — |
| 2 | 0:11:31 | M | WA | 11 | kingofscout | 推断 | — | — |
| 3 | 0:14:21 | J | AC | — | Lucius7 | 推断 | — | — |
| 4 | 0:16:12 | H | AC | — | xiandehuangyu | 推断 | — | — |
| 5 | 0:31:51 | M | AC | — | kingofscout | 推断 | — | — |
| 6 | 1:17:15 | F | MLE | 19 | xiandehuangyu | 推断 | — | — |
| 7 | 1:23:11 | F | TLE | 2 | xiandehuangyu | 推断 | — | — |
| 8 | 1:26:11 | F | MLE | 19 | xiandehuangyu | 推断 | — | — |
| 9 | 1:35:45 | G | WA | 2 | Lucius7 | 推断 | — | — |
| 10 | 1:37:49 | G | AC | — | Lucius7 | 推断 | — | — |
| 11 | 1:54:24 | E | WA | 24 | kingofscout | 推断 | 边界 | — |
| 12 | 1:56:46 | E | AC | — | kingofscout | 推断 | — | — |
| 13 | 2:16:40 | F | WA | 2 | Lucius7 | 推断 | 模型或结论没验证 | 重写的版本 |
| 14 | 2:24:17 | F | WA | 2 | Lucius7 | 推断 | 模型或结论没验证 | 重写的版本 |
| 15 | 2:29:21 | F | WA | 2 | Lucius7 | 推断 | 模型或结论没验证 | 重写的版本 |
| 16 | 3:14:18 | F | WA | 2 | Lucius7 | 推断 | — | 重写的版本 |
| 17 | 3:19:07 | F | TLE | 5 | Lucius7 | 推断 | — | 重写的版本 |
| 18 | 3:25:29 | F | AC | — | xiandehuangyu | 推断 | — | 改好的原版 |

对账：18 发 = 首次通过 7 + 被拒 11 + 编译错误 0 + 过题后再交 0 + 其他 0。作者一栏写“推断”的是按写法认的，认法见 [team/attribution.md](../../team/attribution.md)。
