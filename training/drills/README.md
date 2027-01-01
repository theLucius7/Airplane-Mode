# 专项题单

把 2024–2025 年 18 场邀请赛的题拆开，按每个人要练的东西分给三个人。它不是 VP，也不要求做完。每个人该练什么看[各自的训练情况](../README.md)，这里只负责把题目对上去。

- **排定**　2026-12-25。
- **题型表**　160 题的算法类型、档位和安排在[题型表](types.md)里，会剧透。
- **原题**　题面 PDF（15 场）和题意精简版在 Drive 的 `专项训练 · 2024–2025 邀请赛题库/`。
- **进度**　下面每张表的最后一列，见[进度怎么查](#进度怎么查)。

## 先看这几条

1. 每人 30 题，分成三轮和备选，每轮 8 题。从上往下做，做到哪算哪，排在前面的更该做。
2. [补题清单](../README.md#补题清单)排在这份题单前面。VP 过的三场（12-17、12-19、12-24）剩下的题不在这里重排。
3. 题单里只写这道题练什么，不写做法。做法在题型表里，想自己想的先别看。
4. 每道题只有一个主攻的人。别人想做也可以，讲题会上由主攻的人讲。

## 题库里有什么

18 场，160 题，签到题没有收。档位是精选文档按通过人数估的，不是官方分类。

| 档位 | 题数 | 其中新题 | 我们 VP 时的结果 |
|---|---|---|---|
| 铜 | 32 | 27 | 5 道过了 5 道 |
| 银 | 34 | 28 | 6 道过了 2 道 |
| 金 | 40 | 35 | 5 道过了 0 道 |
| 防 AK | 54 | 45 | 9 道过了 0 道 |

- 新题指还没有 VP 过的 15 场里的题。铜、银、金一共 90 道，就是这次分配的范围，三个人各 30 道。防 AK 的题这轮不排。
- 我们现在卡在银牌题上：铜牌题都能过，银牌题只过了三分之一。所以前两轮用铜牌题练习惯、用银牌题练专题，金牌题放在第三轮和备选。

铜、银、金三档的 106 道题，按类型分：

| 大类 | 铜 | 银 | 金 | 合计 | 这次主要谁练 |
|---|---|---|---|---|---|
| 计数与概率 | 2 | 4 | 8 | 14 | kingofscout |
| 贪心与结论 | 8 | 1 | 4 | 13 | Lucius7、kingofscout |
| 数据结构 | 2 | 4 | 6 | 12 | Lucius7 |
| 图论与搜索 | 3 | 5 | 4 | 12 | xiandehuangyu |
| 枚举与模拟 | 5 | 4 | 1 | 10 | xiandehuangyu |
| 数论与数学 | 4 | 1 | 5 | 10 | kingofscout |
| 树 | 2 | 3 | 4 | 9 | Lucius7 |
| 几何 | 0 | 5 | 3 | 8 | xiandehuangyu |
| 动态规划 | 3 | 3 | 1 | 7 | xiandehuangyu |
| 构造与交互 | 2 | 2 | 3 | 7 | Lucius7 |
| 字符串 | 1 | 2 | 1 | 4 | Lucius7 |

- 铜牌题有四成是贪心结论和枚举模拟，比的是写得快、交得准。
- 银牌题分得很散，最多的是图论和几何，各 5 道。xiandehuangyu 要补的正是这两类。
- 金牌题将近一半是计数概率、数据结构和数论。

## 每个人的题单

题目写成“场次 题号 · 题名”，点开就是原题。25 CCPC 南昌在 QOJ 上，链接只能到比赛页，进去再找题号。

### Lucius7

要练的：交前四问和一发过率，没思路先写暴力，经典模型（值域二分、树的直径和 LCA、前后缀最值、线段树），构造题先写检查器。

前三轮的 24 题当记分题，目标是连续 20 题里 14 题一发过。每做完一道记一笔：一发过，几发过，还是没过。

<!-- ledger:begin drills-lucius7 -->
**第一轮**

| # | 题 | 档 | 练什么 | 现在 |
|---|---|---|---|---|
| 1 | [25 广东 G · Monetary System](https://codeforces.com/gym/105945/problem/G) | 铜 | 旧账，以前的队两发没过。先写暴力对拍，找到当年的错再交 | — |
| 2 | [25 CCPC 南昌 C · 虫洞](https://qoj.ac/contest/2521) | 铜 | 线段树。上机前先讲清每个节点存什么 | 自己记 |
| 3 | [25 东北 H · 王国——迁移](https://codeforces.com/gym/105924/problem/H) | 铜 | 二分答案。判定条件先写在纸上 | — |
| 4 | [25 东北 A · GD 终极节奏实验室](https://codeforces.com/gym/105924/problem/A) | 铜 | 经典模型。交前四问 | — |
| 5 | [25 福建 J · 构造大师周三金](https://codeforces.com/gym/105977/problem/J) | 铜 | 构造，先写检查器 | — |
| 6 | [25 西安 J · Message](https://codeforces.com/gym/106714/problem/J) | 铜 | 没思路就先写小数据暴力打表 | — |
| 7 | [24 西安 F · XOR Game](https://www.luogu.com.cn/problem/P10558) | 铜 | 博弈，先写清双方各要什么，用小数据暴力验证 | 自己记 |
| 8 | [24 昆明 J · The Quest for El Dorado](https://codeforces.com/gym/105386/problem/J) | 银 | 旧账，以前的队交了 8 发没过。先用暴力对拍找反例，再算复杂度 | — |

**第二轮**

| # | 题 | 档 | 练什么 | 现在 |
|---|---|---|---|---|
| 9 | [25 福建 I · 割点](https://codeforces.com/gym/105977/problem/I) | 银 | 构造，先写检查器 | — |
| 10 | [24 西安 B · Turn Off The Lights](https://www.luogu.com.cn/problem/P10554) | 银 | 构造，先写检查器，再找结论 | 自己记 |
| 11 | [24 长春 E · Connected Components](https://codeforces.com/gym/105170/problem/E) | 银 | 前后缀最值 | — |
| 12 | [24 山东 H · Stop the Castle](https://codeforces.com/gym/105385/problem/H) | 银 | 旧账，以前 VP 这场时没做出来。图论建模，还要输出方案 | — |
| 13 | [25 广东 K · Typewriter](https://codeforces.com/gym/105945/problem/K) | 银 | 字符串板子，目标一发过 | — |
| 14 | [25 北京 D · 最近公共祖先](https://codeforces.com/gym/105851/problem/D) | 银 | 树上的数据结构 | — |
| 15 | [24 湖北 I · Colorful Tree](https://codeforces.com/gym/105139/problem/I) | 金 | 树的直径和 LCA | — |
| 16 | [24 东北 H · Meet](https://codeforces.com/gym/105173/problem/H) | 金 | 二分答案加树上倍增 | — |

**第三轮**

| # | 题 | 档 | 练什么 | 现在 |
|---|---|---|---|---|
| 17 | [25 广东 C · Cutting Cards](https://codeforces.com/gym/105945/problem/C) | 金 | 线段树。先证结论再写 | — |
| 18 | [24 山东 E · Sensors](https://codeforces.com/gym/105385/problem/E) | 金 | 线段树 | — |
| 19 | [25 福建 C · 中位数](https://codeforces.com/gym/105977/problem/C) | 金 | 二分答案 | — |
| 20 | [24 昆明 F · Collect the Coins](https://codeforces.com/gym/105386/problem/F) | 金 | 二分答案，注意可行范围的边界 | — |
| 21 | [25 武汉 E · Colorful Graph](https://codeforces.com/gym/105901/problem/E) | 金 | 构造，先写检查器 | — |
| 22 | [24 西安 A · Guess The Tree](https://www.luogu.com.cn/problem/P10553) | 金 | 交互加 LCA，先写本地交互器 | 自己记 |
| 23 | [24 湖北 F · Enchanted](https://codeforces.com/gym/105139/problem/F) | 金 | 线段树的进阶用法 | — |
| 24 | [25 北京 J · 四舍五入](https://codeforces.com/gym/105851/problem/J) | 银 | 倍增和 ST 表 | — |

**备选**

| # | 题 | 档 | 练什么 | 现在 |
|---|---|---|---|---|
| 25 | [25 ICPC 南昌 L · Regnaissance](https://codeforces.com/gym/105911/problem/L) | 金 | LCA 和换根 | — |
| 26 | [25 ICPC 南昌 E · God's String on This Wonderful World](https://codeforces.com/gym/105911/problem/E) | 金 | 离线数据结构 | — |
| 27 | [25 东北 B · 交换](https://codeforces.com/gym/105924/problem/B) | 金 | 分类讨论多，交前四问 | — |
| 28 | [25 北京 F · 腐蚀与膨胀](https://codeforces.com/gym/105851/problem/F) | 金 | 先找性质再写 | — |
| 29 | [25 武汉 J · Dictionary](https://codeforces.com/gym/105901/problem/J) | 金 | 字符串 | — |
| 30 | [25 广西 J · Join the Joint](https://ac.nowcoder.com/acm/contest/110811/J) | 金 | LCA | 自己记 |
<!-- ledger:end drills-lucius7 -->

- 以前和别的队友 VP 过的场里，有三道当时没过的题排在了前面：25 广东 G、24 昆明 J、24 山东 H。另外 25 ICPC 南昌的 F 是签到题，没有收进题库，当时交了 4 发没过，顺手补掉。
- 阶梯线在新题里没有，按补题清单重写 12-19 的 F。
- 这一轮用到的板子（线段树、ST 表、LCA、匈牙利、Z 函数、Manacher），做完就合进队伍模板。

### xiandehuangyu

要练的：限时写中等实现题，交之前口算运算次数、内存和答案最大值，把手推的反例写成暴力加对拍，图论，凸包和旋转卡壳，最长上升子序列和分段 DP。

标了“限时写”的题，想清楚以后计时，目标 20 分钟写完。其余的题，动手前先在纸上写下三个数：运算次数、内存、答案最大值。

<!-- ledger:begin drills-xiandehuangyu -->
**第一轮**

| # | 题 | 档 | 练什么 | 现在 |
|---|---|---|---|---|
| 1 | [24 长春 G · Platform Game](https://codeforces.com/gym/105170/problem/G) | 铜 | 限时写：想清楚后 20 分钟写完 | — |
| 2 | [25 东北 F · 年少的誓约Ⅱ](https://codeforces.com/gym/105924/problem/F) | 铜 | 限时写。并列时取哪个，先把边界列出来 | — |
| 3 | [25 广西 B · Beats](https://ac.nowcoder.com/acm/contest/110811/B) | 铜 | 限时写。交前口算枚举的总次数 | 自己记 |
| 4 | [24 西安 L · Rubbish Sorting](https://www.luogu.com.cn/problem/P10564) | 铜 | 限时写。交前算要存多少个状态 | 自己记 |
| 5 | [24 山东 J · Colorful Spanning Tree](https://codeforces.com/gym/105385/problem/J) | 铜 | 图论：并查集和最小生成树 | — |
| 6 | [25 广东 J · Puzzle Competition](https://codeforces.com/gym/105945/problem/J) | 铜 | 图论：最短路和拓扑序 | — |
| 7 | [24 湖北 H · Genshin Impact Startup Forbidden III](https://codeforces.com/gym/105139/problem/H) | 铜 | BFS，入队时就打标记。先算状态数 | — |
| 8 | [25 东北 L · 澡堂](https://codeforces.com/gym/105924/problem/L) | 银 | 中等实现题，熟悉 set 的接口 | — |

**第二轮**

| # | 题 | 档 | 练什么 | 现在 |
|---|---|---|---|---|
| 9 | [25 武汉 F · Knapsack](https://codeforces.com/gym/105901/problem/F) | 铜 | 先算答案和中间量的上界 | — |
| 10 | [25 ICPC 南昌 G · Exploration](https://codeforces.com/gym/105911/problem/G) | 铜 | 先算最多要走几步 | — |
| 11 | [24 昆明 E · Relearn through Review](https://codeforces.com/gym/105386/problem/E) | 铜 | 先算要枚举多少个位置 | — |
| 12 | [25 西安 M · Kingdom](https://codeforces.com/gym/106714/problem/M) | 铜 | 图论：BFS 加 LCA | — |
| 13 | [25 福建 E · 卡牌游戏](https://codeforces.com/gym/105977/problem/E) | 银 | set 的接口。手推的反例写成对拍 | — |
| 14 | [25 福建 H · 难以控制的滑板火箭](https://codeforces.com/gym/105977/problem/H) | 银 | BFS。分类讨论用暴力对拍验证 | — |
| 15 | [25 广东 A · Matrix Game](https://codeforces.com/gym/105945/problem/A) | 银 | 交前算答案的最大值 | — |
| 16 | [24 昆明 L · Trails](https://codeforces.com/gym/105386/problem/L) | 银 | 最长上升子序列 | — |

**第三轮**

| # | 题 | 档 | 练什么 | 现在 |
|---|---|---|---|---|
| 17 | [24 昆明 M · Italian Cuisine](https://codeforces.com/gym/105386/problem/M) | 银 | 几何：凸多边形上的双指针 | — |
| 18 | [24 东北 M · House](https://codeforces.com/gym/105173/problem/M) | 银 | 几何：叉积和点积。先算运算次数 | — |
| 19 | [24 东北 F · Factor](https://codeforces.com/gym/105173/problem/F) | 银 | 筛和质因数分解。先估搜索量 | — |
| 20 | [24 西安 I · Smart Quality Inspector](https://www.luogu.com.cn/problem/P10561) | 银 | 时限 0.5 秒，先算运算次数 | 自己记 |
| 21 | [25 西安 K · Chess Game](https://codeforces.com/gym/106714/problem/K) | 银 | 图论：并查集 | — |
| 22 | [25 广西 K · Kingdom Rush 5: Alliance](https://ac.nowcoder.com/acm/contest/110811/K) | 银 | 几何：精度和边界 | 自己记 |
| 23 | [24 湖北 G · Genshin Impact Startup Forbidden II](https://codeforces.com/gym/105139/problem/G) | 银 | 大代码题，先分好函数再写 | — |
| 24 | [25 CCPC 南昌 D · 挑战图同构](https://qoj.ac/contest/2521) | 金 | 图论：并查集 | 自己记 |

**备选**

| # | 题 | 档 | 练什么 | 现在 |
|---|---|---|---|---|
| 25 | [25 广西 G · Grand XOR Counting Problem Challenge II](https://ac.nowcoder.com/acm/contest/110811/G) | 金 | 字典树 | 自己记 |
| 26 | [24 湖北 D · MACARON Likes Happy Endings](https://codeforces.com/gym/105139/problem/D) | 金 | 分段 DP 的进阶 | — |
| 27 | [24 山东 M · Palindromic Polygon](https://codeforces.com/gym/105385/problem/M) | 金 | 几何加 DP | — |
| 28 | [25 广西 L · Lost in MST](https://ac.nowcoder.com/acm/contest/110811/L) | 金 | 图论：并查集，先估边数 | 自己记 |
| 29 | [24 西安 G · The Last Cumulonimbus Cloud](https://www.luogu.com.cn/problem/P10559) | 金 | 图论 | 自己记 |
| 30 | [24 西安 E · Dumb Robot](https://www.luogu.com.cn/problem/P10557) | 金 | 几何 | 自己记 |
<!-- ledger:end drills-xiandehuangyu -->

- 字典树在新题里只有备选的 25 广西 G。想先练简单的，可以重写 12-17 的 E，VP 时那题是 kingofscout 写的。凸包先补补题清单里的 12-17 L。
- 做题时用到的结论，顺手记进常用结论清单。

### kingofscout

要练的：贪心先证明再对拍，交前 30 秒造数据，口算复杂度，每周 2 道从头到尾自己做的中档题，概率、组合数、卷积这几个专题。

贪心和结论题一律先写一句证明，再和暴力对拍，随机范围开到 30，对拍过了才交。

<!-- ledger:begin drills-kingofscout -->
**第一轮**

| # | 题 | 档 | 练什么 | 现在 |
|---|---|---|---|---|
| 1 | [24 长春 L · Recharge](https://codeforces.com/gym/105170/problem/L) | 铜 | 贪心，先写证明，再和暴力对拍 | — |
| 2 | [24 山东 D · Hero of the Kingdom](https://codeforces.com/gym/105385/problem/D) | 铜 | 贪心。先口算最多跑几轮 | — |
| 3 | [25 福建 L · 众数](https://codeforces.com/gym/105977/problem/L) | 铜 | 结论题，结论先用暴力验证再交 | — |
| 4 | [24 东北 L · Bracket Generation](https://codeforces.com/gym/105173/problem/L) | 铜 | 计数，用小数据暴力核对 | — |
| 5 | [25 ICPC 南昌 I · Dating Day](https://codeforces.com/gym/105911/problem/I) | 铜 | 组合数和容斥。交前造最小、最大两组数据 | — |
| 6 | [24 西安 D · Make Them Straight](https://www.luogu.com.cn/problem/P10556) | 铜 | 先口算复杂度再写 | 自己记 |
| 7 | [25 广东 H · Loose Subsequences](https://codeforces.com/gym/105945/problem/H) | 铜 | 计数 DP，注意边界和初值 | — |
| 8 | [24 湖北 K · Points on the Number Axis B](https://codeforces.com/gym/105139/problem/K) | 银 | 期望，先打表再推式子 | — |

**第二轮**

| # | 题 | 档 | 练什么 | 现在 |
|---|---|---|---|---|
| 9 | [25 北京 I · 最小LCM](https://codeforces.com/gym/105851/problem/I) | 铜 | 数论。先口算复杂度 | — |
| 10 | [25 北京 H · Link与矩阵除法](https://codeforces.com/gym/105851/problem/H) | 铜 | 线性代数的板子 | — |
| 11 | [24 长春 B · Dfs Order 0.5](https://codeforces.com/gym/105170/problem/B) | 银 | 树形 DP 加贪心，排序的依据要证明 | — |
| 12 | [24 东北 I · Password](https://codeforces.com/gym/105173/problem/I) | 银 | 计数 DP 和容斥 | — |
| 13 | [25 广东 I · Team Naming](https://codeforces.com/gym/105945/problem/I) | 银 | 容斥，把重复算的部分列清楚 | — |
| 14 | [25 广西 E · Elimination](https://ac.nowcoder.com/acm/contest/110811/E) | 银 | 贪心，先证明再对拍 | 自己记 |
| 15 | [25 武汉 G · Path Summing Problem](https://codeforces.com/gym/105901/problem/G) | 银 | 两种做法的复杂度都先口算 | — |
| 16 | [25 CCPC 南昌 B · 精神胜利](https://qoj.ac/contest/2521) | 银 | 随机数据的性质，先估答案上界 | 自己记 |

**第三轮**

| # | 题 | 档 | 练什么 | 现在 |
|---|---|---|---|---|
| 17 | [25 武汉 M · Flight Tracker](https://codeforces.com/gym/105901/problem/M) | 银 | 几何：坐标变换 | — |
| 18 | [24 长春 F · Best Player](https://codeforces.com/gym/105170/problem/F) | 金 | 贪心，先证明再对拍 | — |
| 19 | [25 ICPC 南昌 C · Osiris](https://codeforces.com/gym/105911/problem/C) | 金 | 概率和计数 | — |
| 20 | [25 东北 E · 树上删边](https://codeforces.com/gym/105924/problem/E) | 金 | 树上 DP 加计数 | — |
| 21 | [24 昆明 H · Subarray](https://codeforces.com/gym/105386/problem/H) | 金 | 卷积 | — |
| 22 | [25 武汉 C · One Must Imagine Sisyphus Happy](https://codeforces.com/gym/105901/problem/C) | 金 | 复杂度的估算 | — |
| 23 | [25 CCPC 南昌 E · 魔法阵](https://qoj.ac/contest/2521) | 金 | 计数，从头到尾自己做 | 自己记 |
| 24 | [24 长春 D · Parallel Lines](https://codeforces.com/gym/105170/problem/D) | 金 | 随机化，先算成功概率 | — |

**备选**

| # | 题 | 档 | 练什么 | 现在 |
|---|---|---|---|---|
| 25 | [24 长春 C · Fibonacci Sum](https://codeforces.com/gym/105170/problem/C) | 金 | 推式子 | — |
| 26 | [24 东北 G · Diamond](https://codeforces.com/gym/105173/problem/G) | 金 | 复杂度的平衡 | — |
| 27 | [25 西安 B · LCM Gifts](https://codeforces.com/gym/106714/problem/B) | 金 | 数论加双指针 | — |
| 28 | [25 ICPC 南昌 H · Bingo Game](https://codeforces.com/gym/105911/problem/H) | 金 | 容斥 | — |
| 29 | [25 北京 K · 最小生成树](https://codeforces.com/gym/105851/problem/K) | 金 | 计数 | — |
| 30 | [25 北京 B · 疲配](https://codeforces.com/gym/105851/problem/B) | 金 | 线性代数 | — |
<!-- ledger:end drills-kingofscout -->

- 贪心要连续练十道。主攻的有 6 道：24 长春 L、24 山东 D、25 福建 L、24 长春 B、25 广西 E、24 长春 F。再做别人主攻的 4 道就凑满了：25 武汉 F、25 广东 G、25 西安 J、24 西安 F。
- kingofscout 已经过了 25 东北的 B、H 和 25 福建的 J、C、E，这五道分给了另外两个人，他们卡住时由 kingofscout 给提示。
- 换根 DP、强连通分量和凸包在新题里几乎没有，按[平时练的](../kingofscout.md#平时练的)里给的题练。卷积先补补题清单里的 12-17 K。
- 每道题写的暴力和对拍都留着，攒成队伍的常用暴力。

## 一道题怎么练

练的就是[赛时守则](../../team/rules.md)里的那几个动作，平时做熟了，比赛时才用得出来。

1. **限时，自己做。** 铜牌题 30 分钟，银牌题 60 分钟，金牌题 90 分钟。不看题型表，不问人。
2. **动手前写三行。** 做法、复杂度、两组边界数据的答案（守则 2）。
3. **卡住 10 分钟就写暴力。** 用 n ≤ 7 的暴力打表找规律，这份暴力后面对拍还能用。
4. **交之前过清单**（守则 3），每个人用自己的那一版：Lucius7 是交前四问，xiandehuangyu 是口算三个数，kingofscout 是交前 30 秒造四组数据。
5. **被拒以后先找反例，再改代码**（守则 4）。没有反例，同一题不交第二发。
6. **到时间还没过，分三层看提示。** 先看题型表里这道题的大类，再想 15 分钟。还不行就看“类型”那一格，再想 15 分钟。最后才看题解。看过题解的题，隔一天不看任何东西重写一遍。
7. **过了以后写三行。** 模型是什么，关键的一步是什么，踩了什么坑。写在代码开头的注释里就行。

## 每周怎么排

默认每人每周 4 题，两周一轮，六周做完三轮。时间紧就每周 2 题，顺序不变，不跳题。

| 时间 | 做什么 |
|---|---|
| VP 当天 | 照常 VP，不做专项 |
| VP 之后一到两天 | 先补题，按补题清单，补到赛时过题数加 2 |
| 其余的日子 | 每天 1 道专项题，按上面的流程做 |
| 每周固定一次，30 分钟 | 讲题会：每人讲 1 道这周做的题，3 分钟讲做法，2 分钟讲自己错在哪 |

| 周次 | 日期 | 做什么 | 这一轮结束时看什么 |
|---|---|---|---|
| 第 1、2 周 | 12-28 到 01-10 | 第一轮，以铜牌题为主 | Lucius7：8 题里几题一发过。xiandehuangyu：限时写的 4 题各用了多久。kingofscout：贪心和结论题交之前有没有对拍 |
| 第 3、4 周 | 01-11 到 01-24 | 第二轮，以银牌题为主 | 同上，再加一项：银牌题有几道是 60 分钟内自己做出来的 |
| 第 5、6 周 | 01-25 到 02-07 | 第三轮，银牌难题和金牌题 | 同上 |
| 之后 | | 备选，或者按题型表另挑 | |

- 日期是按现在两到五天一场 VP 的节奏估的，遇到考试周就顺延。
- 这 15 场拆开练过以后，就不适合再整场 VP 了，选场时避开。

## 进度怎么查

- Codeforces 上的 12 场：运行 `python3 tools/sync.py`，不用密钥。它会更新这一页的表：哪天过的，是不是一发过，交过几发没过。
- 24 西安在洛谷，25 广西在牛客，25 CCPC 南昌在 QOJ，这三场查不到，做完自己记进 [data/tasks.csv](../../data/README.md#taskscsv)。
- 25 西安在 Codeforces 上是非官方重现，测试数据由 AI 生成，评测结果只作参考。
- 已经做过的题（截至 2026-12-25）：kingofscout 过了 25 东北的 B、H 和 25 福建的 J、C、E。Lucius7 以前和别的队友过了 24 昆明 E、24 山东 J 和 D、25 武汉 F、25 ICPC 南昌 G 和 I，是不是本人写的没法从记录里看出来。这 11 道都没有分给做过的人。

## 怎么更新

题单排定以后尽量不动。做完一轮，按结果调整下一轮：练到位的方向可以跳过，没练到位的从备选或题型表里补。三个人的训练方向改了，这里跟着改。题型表的“安排”一列也要对上。
