# 新网页

首页、单场复盘、队员、资料，四种页面。用 [Astro](https://docs.astro.build/zh-cn/) 生成，样子用组件库 [daisyUI](https://daisyui.com/components/) 搭。合并进 `main` 就和旧网页一起发布，地址是 <https://thelucius7.github.io/Airplane-Mode/new/>。

旧网页还在原来的地址，由 [tools/web.py](../tools/README.md#网页和-pdf) 生成，两边互不影响。新网页先只接了 12-27 这一场复盘，别的场次、守则、题单和流程还指到旧网页。

复盘用什么格式还没定。定下来以前，新的场次照旧写 `vp/<场次>/review.tex`，不往这里加。12-27 暂时有两份，原来的 `review.tex` 和这里的 `review.md`，改一处就要改两处，格式定了只留一份。

## 在本机看

要 Node 22.23.4 以上和 Python 3。在 `site/` 里运行：

```sh
npm ci           # 第一次，或者 package.json 改过
npm run dev      # 边改边看，开 http://localhost:4321/Airplane-Mode/new/
npm run build    # 生成 dist/，提交前跑一遍。发布时跑的也是它
```

改 `src/` 和 `review.md`，刷新就能看到。改 `data/`、`content/members/` 和 `content/plan.yaml`，要停下来重新 `npm run dev`。

## 内容从哪来

数字只在 [data/](../data/README.md) 里改。[tools/site_data.py](../tools/site_data.py) 把台账算好的成绩和补题队列交给网页，网页只管排，不自己算。

| 页面上的 | 在哪改 |
|---|---|
| 成绩、名次、每道题的状态、补题、每人现在做哪三道 | `data/` |
| 专项题单 | [training/drills/README.md](../training/drills/README.md) |
| 下一场打什么 | `content/plan.yaml` |
| 每个人的一句话、做得好的、要改的、老问题、主攻哪几类 | `content/members/<账号>.yaml`。是从 [training/](../training/README.md) 里缩写的，两边要一起改 |
| 一场的复盘 | `content/reviews/<场次 id>/review.md` |
| 录屏里的时刻 | 同一个目录的 `issues.csv` |
| 名次曲线，谁的文件什么时候在屏幕上 | 同一个目录的 `timeline.json`，没有就不画。12-27 这一份是从原来的图里量出来的，还没有脚本能直接生成 |
| 资料页的目录 | `src/pages/docs.astro` |

首页最上面是最近一场有 `review.md` 的。复盘里 `<!-- data:begin … -->` 和 `<!-- data:end … -->` 之间的表是写复盘那天的数，网页上改用台账现在的数。

### 复盘怎么变成网页

每一节的标题写成 `## 编号 节名：这一场的一句发现`。下面七个节名有专门的排法，别的节照普通 Markdown 排，不会丢。

| 节名 | 排成什么 | 要写什么 |
|---|---|---|
| 结论 | 五个指标，几处丢分各配一个动作 | 有序列表：加粗一句，说明，下一段以“**下一场**”开头。另起一段“**做得好的**” |
| 赛中情况 | 时间线、每道题、上次定的事 | 小节“每道题”（按题号的列表）、“上次定的事”（表：结果、事情） |
| 表现和名次 | 名次标尺、被拒的每一发、每个人、七条守则 | 小节“名次差在哪”“被拒的……”“每个人”“七条守则”，各一张表，列的顺序照 12-27 |
| 录屏里的问题 | 播放器和时刻 | 时刻写在 `issues.csv`，正文只写录屏的说明 |
| 欠缺的算法和补题 | 补题表 | 一张表，第一列是题号 |
| 下一场之前 | 每人改一件事、做三道题，问题表 | 小节“三个人”（表：账号、改什么、怎么算做到、主攻） |
| 没过的题 | 一题一块，提示分层折叠 | 小节写成 `### B 梦中星河`，提示用 `<details>` |

正文里写 `（[6](#p6)）`，会变成带圈的编号，点了跳到录屏里的第 6 个时刻。

录屏不上传。页面上选本机的文件播放，位置 = 赛时 + `data/contests.json` 里 `recording` 的 `offset`。

## 样子在哪改

| 要改什么 | 在哪 |
|---|---|
| 颜色、圆角、字体、三个人各自的颜色 | `src/styles/site.css` 开头的两段。改一处全站跟着变 |
| 表格、列表、折叠、题格的样子 | `src/styles/site.css` 里的 `@utility` |
| 顶栏和页脚 | `src/layouts/Site.astro` |
| 某一块怎么排 | `src/components/`，单场复盘的各节在 `contest/` |
| 图 | `src/lib/figures.ts`。构建时画成 SVG，宽、中、窄各画一张 |
| 打印和导出的 PDF | `src/styles/print.css`。某一块不打印或另起一页，写在零件的 `print:` 类名里 |

加弹窗、标签页这些，先到 [daisyUI](https://daisyui.com/components/) 找现成的，照抄它的类名，颜色会自己跟上。

“导出 PDF”用的是浏览器的打印，在打印的窗口里选“另存为 PDF”。折叠的内容会全部摊开，自检数据除外。

## 踩过的坑

- `katex` 留在 0.16.47，和 `rehype-katex` 自带的一样。升上去以后上下标会变得和正文一样大，构建不报错。
- 分电脑和手机用 `desk:`、`narrow:`，不用 `lg:`。打印也按 `desk:` 排，用 `lg:` 的地方打印出来是手机的样子。
- 图里直接用网页的颜色变量，所以主题那一段写 `@theme static`。去掉 `static`，没当类名用过的颜色会丢，图变成黑的。
- 中文里加粗的字紧挨标点，要靠 `remark-cjk-friendly` 才认得出来，别删。
- CSS 里 `font: … inherit` 是无效的写法，压缩时会把后面几句一起弄丢。
