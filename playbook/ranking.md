# 折合名次

VP 的成绩只有放回原比赛的榜单才有参照：排在第几，离奖牌线多远，再过一题能到哪，榜上的下一题是哪道。

## 榜单从哪来，按这个顺序找

1. **algoux 的榜单合集**（Lucius7 指定，优先用）：仓库 [algoux/srk-collection](https://github.com/algoux/srk-collection)，网页版 [rl.algoux.cn](https://rl.algoux.cn/collection/official)，格式说明 [srk.algoux.org](https://srk.algoux.org)。ICPC、CCPC 的区域赛、邀请赛、省赛基本都有。
2. **原比赛的官方排名页**。合集里没有 UCup 的分站，12-13 用的是这个。
3. **Codeforces 公开接口返回的镜像赛榜单**。12-15 的 NERC 用的是这个。

复盘里写明用的是哪一个来源、取数日期、正式队有多少支、是不是终榜。合办赛的不同赛区分开算（12-27 的江苏榜和广东榜）。

## 在合集里找到对应的榜单

`official/config.yaml` 是整个目录树，里面有每场比赛的日期和中文名，按日期或城市搜。文件在 `official/<类别>/<年份或省份>/<名称>.srk.json`，直接下载的地址是在它前面加上 `https://raw.githubusercontent.com/algoux/srk-collection/master/`。

| VP 的场次 | 对应的榜单 |
|---|---|
| Gym 105143 · 2024 ICPC 武汉邀请赛 | `official/icpc/icpc2024/icpc2024invitational-wuhan.srk.json` |
| Gym 105941 · 2025 CCPC 郑州邀请赛 | `official/ccpc/ccpc2025/ccpc2025invitational-zhengzhou.srk.json` |
| Gym 105158 · 2024 CCPC 郑州邀请赛暨河南省赛 | `official/provincial/ha/haccpc6th.srk.json` |
| Gym 104396 · 2023 江苏省赛、CCPC 湖南邀请赛 | 网页版的 [jscpc8th](https://rl.algoux.cn/ranklist/jscpc8th) 和 [ccpc2023invitational-xiangtan](https://rl.algoux.cn/ranklist/ccpc2023invitational-xiangtan)，仓库里的路径没核对 |
| Gym 106550 · 2026 江苏省赛、广东省赛 | `official/provincial/js/jscpc11th.srk.json`、`official/provincial/gd/gdcpc23rd.srk.json` |

找的时候注意两点：

- 同一场比赛可能有两个名字。邀请赛和省赛合办时，榜单可能只放在省赛目录下（Gym 105158 在 `provincial/ha/` 里叫“第六届 CCPC 河南省大学生程序设计竞赛”）。
- 找到以后用题数、开赛日期和各题通过数的排序核对一遍，确认是同一场。有录屏时还可以回放核对：只算通过时间早于赛时 T 的题，得到 T 时刻的榜，和录屏里那一刻的题数分布对一下。

官方题解里附的各题通过数可能是封榜时的快照，比终榜少（12-24 的 D 在题解里是 23，终榜是 38）。引用时写明是哪一个时刻的数。

榜单文件下载到工作目录用，不放进仓库。

## 算

```sh
python3 tools/srk_rank.py <榜单.srk.json> <题数> <罚时> --solved "<过了的题号，空格隔开>"
```

它打印正式队数、折合名次、再过一题最差第几、奖牌线，各题通过的正式队数，以及榜上的下一题。算法：

- 只和正式队比，打星队不计入。
- 每支队的题数是结果为 `AC` 或 `FB`（一血）的个数；罚时是这些题的通过分钟数（向下取整）加上每错罚时 ×（`tries` − 1）。先看一眼榜单的计时单位和每错罚时。
- 折合名次 = 1 + 严格排在前面的正式队数。题数多的在前，题数相同罚时少的在前。
- 奖牌线看 `series[0].rule.options`。`ratio` 是按比例：比例逐级累加，乘以基数后取整（默认向上）；基数由 `denominator` 决定，`scored` 是有过题的正式队数，`submitted` 是交过题的，缺省是全部正式队。`count` 是固定数量。两种都给了就要同时满足。
- 榜单没给奖牌数时（2024 武汉邀请赛的 `count` 全是 0）只能估算，写进复盘时注明是估算、用的什么比例。页面上显示的奖牌和算出来的不一致时，以页面为准。

写成“第 r 名 / N 支正式队”，同时给百分位、同题数里的罚时位置和再过一题排在该档末尾的名次。结果写进 `data/contests.json` 这一场的 `boards`。

核对过的三组结果，改了脚本拿它们回归：

| 榜单 | 输入 | 输出 |
|---|---|---|
| `icpc2024invitational-wuhan` | 5 题 / 777 | 正式队 220 支，第 46 名；再过一题最差第 27 名；没有奖牌数 |
| `ccpc2025invitational-zhengzhou` | 7 题 / 705 | 正式队 433 支，第 118 名；金牌线第 44 名（8 题 / 891），银牌线第 130 名（7 题 / 769） |
| `haccpc6th` | 9 题 / 910 | 正式队 424 支，第 30 名；金牌线第 43 名（9 题 / 1224）；再过一题最差第 16 名 |

## 掉名次是在哪一段

想看某个时刻排第几，每个时间点只纳入当时已经通过的题和对应的罚时，别的队也一样。只有终榜、没有各题通过时间时，不要倒推当时榜上是什么样。区分全场最好的位置和某几个采样点里最好的位置，别把采样点当成全场极值。

## 写进复盘时带上的限制

- 折合名次是静态估计：只把我们的题数和罚时放进原榜，别的队不变。
- VP 和现场不一样：自己的电脑，没有现场压力，题目可能听说过。折合名次只用来看趋势和差距。
- 各场对手强弱不同，跨场比较只看方向。
