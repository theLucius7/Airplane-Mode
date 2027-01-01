# 网页怎么跑、怎么改

这里是[网页](https://thelucius7.github.io/Airplane-Mode/)的程序：把 `data/` 里的表和仓库里的 Markdown 拼成页面，再打印成 PDF。用的是 [Astro](https://docs.astro.build/)，生成出来的都是静态文件，放在 GitHub Pages 上。

只改内容不用看这一页：数字改 `data/`，复盘和说明改 Markdown，写法见 [playbook/report.md](../playbook/report.md)。

## 在本机看

要有 [Node](https://nodejs.org/) 22.23.4 以上（24 也行）和 Python 3.9 以上。第一次先装依赖：

```sh
cd site
npm ci
```

改的时候开着它，浏览器里打开它打印的网址，存一次盘页面就变一次：

```sh
npm run dev
```

改了 `data/` 里的表，另开一个终端跑 `npm run data`，页面才会变。

提交前按发布的样子跑一遍：

```sh
npm run build      # 从头生成到 dist/，有一处不对就停，说明是哪个文件哪一行
npm run pdf        # 打印 PDF 到 dist/pdf/
npm run preview    # 打开生成好的网页，PDF 的链接也能点
```

- `npm run pdf` 用装好的 Chrome 打印。装在别处时写成 `CHROME=/path/to/chrome npm run pdf`，不用另装浏览器和字体。
- `npm run dev` 起不来，多半是某个文件有错。跑 `npm run build` 看是哪一处。

## 生成时会查什么

发布时跑的是同样两步，有一处不对就不发布，网页留着上一版。

| 查什么 | 在哪 |
|---|---|
| 台账：成绩、题目、待办、录屏问题的每一行。规则见 [data/README.md](../data/README.md#对账查什么) | `tools/ledger.py export` |
| 复盘和队员页开头的字段：缺一项、多一项、账号写错 | `src/content.config.ts` |
| Markdown 里会悄悄排错的写法：`**` 没配对、表格里少转义一个竖线、`~` 把字划掉、`*` 变成斜体、`<details>` 没收尾 | `src/lib/strict.mjs` |
| 公式写错 | `src/lib/markdown.mjs` |
| 链接指向不存在的文件、页面或页内位置 | `src/lib/links.mjs`、`src/lib/dead-links.mjs` |

## 想改什么，去哪改

| 想改什么 | 去哪 |
|---|---|
| 颜色、字号、间距 | `src/styles/site.css`。颜色和字体在最前面那一组变量里，一行里前一个是浅色，后一个是深色 |
| PDF 的版面 | `src/styles/print.css`。PDF 是网页按这份样式打印的，不另外排一遍 |
| 一种页面有哪几节、怎么排 | `src/pages/` 下对应的文件，比如一场比赛是 `vp/[id]/index.astro`，一个人是 `members/[m].astro` |
| 页面里的一块 | `src/components/`，比如赛时图是 `Race.astro`，“录屏里发现的”是 `Issues.astro` |
| 复盘开头有哪些字段 | `src/content.config.ts` 和 [templates/review.md](../templates/review.md) 一起改 |
| 网页用到的数 | `tools/ledger.py` 的 `book()` 算好再导出，`src/lib/book.ts` 只取用 |
| 导出里“发到群里的话”和 Markdown | `src/lib/export.ts` |
| 点时间跳录屏 | `src/lib/player.ts` |
| 给一页加 PDF | 那一页写 `<Base pdf="名字">`，打印出来是 `pdf/名字.pdf` |
| “资料”里多收一份 Markdown | `src/lib/paths.mjs` 的 `DOCS` |

文字不写死在页面里：和某一场、某个人有关的话都在 `data/`、`vp/`、`training/` 里。

## 以前的网址

2027-01-01 换过一次网站。以前的页面地址（`某一页.html`）都放了跳转，在 `src/pages/[...old].ts`。以前放在网页旁边的 PDF 没有跳转，新的在每一页的“导出”里。

## 发布

[.github/workflows/pages.yml](../.github/workflows/pages.yml) 在每次合并进 `main` 时跑 `npm run build` 和 `npm run pdf`，都成了才换上新的。没更新就去仓库的 Actions 页看停在哪一步，也可以在那里手动重跑。手动跑时选别的分支，只生成、不发布，用来看那个分支能不能编过。

升级依赖：改 `package.json` 里的版本，跑 `npm install`，把 `package-lock.json` 一起提交，再按上面三步看一遍。
