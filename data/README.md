# 公开台账

成绩、指标和每个人的合计只在这里改。首页的成绩表、[summary.md](summary.md) 和每场的 `vp/<场次>/README.md` 都由 `tools/ledger.py` 生成。如何从 Drive 查找、核对和处理原始材料，见 [playbook/materials.md](../playbook/materials.md)。

| 文件 | 是什么 |
|---|---|
| `contests.json` | 每场一条：比赛、题数、登记的成绩、折合名次、从录屏得到的占机和看榜。还有成员名单和指标目标 |
| `submissions.csv` | 赛中的每一发提交一行：赛时、题号、结果、作者、依据 |
| `upsolves.csv` | 三个人各自账号上的赛后提交，每人每题一行 |
| [summary.md](summary.md) | 生成的跨场汇总。逐发细节查各场事实页 |

## 常用命令

```sh
python3 tools/ledger.py show                 # 打印汇总
python3 tools/ledger.py show 2026-12-27-gym106550
python3 tools/ledger.py show 2026-12-27-gym106550 --head  # 复盘开头的那一行数字
python3 tools/ledger.py check                # 对账
python3 tools/ledger.py render               # 重新生成各页
```

新的一场怎么记进来，见 [playbook/facts.md](../playbook/facts.md)。`show <场次 id> --head` 只打印一行，不写文件，不需要访问 Drive。把这一行放在[复盘的开头](../templates/review.tex)，台账改过就重新取。

## 对账查什么

`check` 提交前跑，查这些：

- 从 `submissions.csv` 重算每场的过题顺序、罚时、被拒、首交通过和最长无通过，必须等于 `contests.json` 里 `recorded` 登记的数。登记的数是和平台榜单核对过、写进复盘报告的数；两边不等，说明有一边被改错了。
- 每条提交只进一个分组：首次通过、被拒、编译错误、过题后再交、其他，加起来等于总数。
- 序号连续、赛时不倒退、提交编号不重复、作者是队里的账号、依据只有三种。
- 没有逐条提交的场（`source` 是 `manual`），三个人的拆分要和登记的总数对得上。
- 生成的页面是最新的。

没做完的地方只提示、不算错：`recorded` 还没填全、有提交的作者待确认、还没有折合名次。复盘做到一半时 `check` 也能过，交付前把提示清掉或在报告里写明。

## `submissions.csv`

| 列 | 说明 |
|---|---|
| 场次 | `contests.json` 里的 id |
| 序号 | 这一场里第几发，从 1 起 |
| 赛时 | `h:mm:ss`，以平台开赛为零点 |
| 题号、结果、失败测试点 | 结果用缩写：AC、WA、TLE、MLE、RE、CE、PE、ILE |
| 提交编号 | Codeforces 的提交编号，用来去重 |
| 作者 | 写这一发的人的账号。`团队` 表示只计入团队、不记在个人名下。认不出就留空 |
| 依据 | `确认`、`推断` 或 `待确认`。作者留空时写 `待确认` |
| 备注 | 接手、合写、交错文件之类 |

怎么认作者见 [team/attribution.md](../team/attribution.md)。把“推断”改成“确认”要有 Lucius7 或本人的话，在那一页的“确认过的归属”里记一行。

## `upsolves.csv`

状态是“已过”或“未过”。“计入个人”写“否”的不算进这个人的赛后补过。比如 12-15 的 A，Lucius7 账号上通过的那一次是 kingofscout 的代码。账号通过和独立完成分开核实。

`upsolves` 会替换这一场的全部补题记录。只有新旧都在的“账号、题号”才保留手填的“计入个人”和备注。先核对三个人的导出是否齐全。空表、漏人、缺旧行时先查原因，别直接覆盖。

## `contests.json` 里一场的写法

- `source`：`submissions` 表示有逐条提交；`manual` 表示没有，数字是人确认的，`manual.basis` 写清谁在哪天确认了什么（12-13 的 UCup 是这样）。
- `recorded`：过题顺序、罚时、被拒、首交通过的题数、最长无通过的分钟数。
- `boards`：折合名次，可以有多张榜，第一张显示在首页。`zone` 是奖牌区，估算的写明“（估）”。
- `screen`：`occupancy` 是单题最长占机（分钟、哪道题、连续还是累计），`first_board_look` 是第一次看榜的赛时。没有材料填 `null`。
- `upsolves_as_of`（文件开头）：补题记录取到哪一天。
- `former_names`（文件开头）：改过名的账号，旧名对现在的名字。`add` 和 `upsolves` 读到旧名会换成现在的。
