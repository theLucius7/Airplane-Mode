"""仅用合成数据，在临时目录里搭一个小仓库。生成网页的测试要 pandoc，没装就跳过。"""

import contextlib
import csv
import io
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import ledger
import web

from test_ledger import CONTESTS, SUBS, UPS

HOME = """# 示例队 · Sample

<!-- web:tiles -->

<!-- web:trend -->

看 [各场](vp/README.md)、[守则的第二条](team/rules.md#二-交之前)、[脚本](tools/x.py)、[工具目录](tools/) 和 [外面](https://example.org/a)。
"""
VP = "# 各场 VP\n\n- [乙场的事实页](2000-01-02-b/README.md)\n- [乙场的复盘](2000-01-02-b/review.md)\n"
FACTS = "# 01-02 · 乙场\n\n<!-- web:timeline -->\n\n回到 [复盘](review.md)。\n"
REVIEW = """# 01-02 · 乙场 · VP 复盘

## 1 结论

> [!TIP]
> 先写暴力，再写正解。数字以 [事实页](README.md) 为准，$n \\le 10$。

> **自己起的标题**
>
> 普通的引用块不变。

见 [守则](../../team/rules.md#一-开场)、[事实页](README.md)、<a href="../../team/rules.md">原样写的链接</a>。

## 2 每一发

| 序号 | 结果 | 说明 | WA |
|---|---|---|---|
| 1 | WA 2 | 边界 $n = 1$ 没判，这一格的说明写得比较长 | 1 |
| 2 | AC | — | 0 |

![时间线](fig-a.svg)

<small>图 1　示意</small>

<!-- pagebreak -->

## 3 提示

<details><summary>提示 1</summary>

答案是 $a^2 + b^2$。

</details>
"""
RULES = "# 守则\n\n## 一 开场\n\n读题。\n\n## 二 交之前\n\n跑样例。\n"
BAD = """# 坏页

[没有的文件](nope.md)、[没有的位置](rules.md#没有这一节)、[仓库外面](../../outside.md)。

<!-- web:nope -->
"""
SVG = '<svg xmlns="http://www.w3.org/2000/svg" width="400pt" height="100pt" viewBox="0 0 400 100"></svg>\n'


def block(text):
    return {"t": "Para", "c": [{"t": "Str", "c": w} for w in text.split()]}


class Tree(unittest.TestCase):
    """临时目录里的一份小仓库：两场的台账、几页 Markdown、一张图。"""

    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        meta = json.loads(json.dumps(CONTESTS))
        meta["contests"][0]["recorded"]["penalty"] = 120
        meta["contests"][1]["boards"] = [{"name": "丙榜", "rank": 5, "teams": 10, "zone": "", "note": ""}]
        self.put("data/contests.json", json.dumps(meta, ensure_ascii=False))
        self.table("submissions.csv", ledger.SUBS, [("2000-01-02-b", *r, "") for r in SUBS])
        self.table("upsolves.csv", ledger.UPS, UPS)
        self.put("README.md", HOME)
        self.put("CLAUDE.md", "@AGENTS.md\n")
        self.put("vp/README.md", VP)
        self.put("vp/2000-01-02-b/README.md", FACTS)
        self.put("vp/2000-01-02-b/review.md", REVIEW)
        self.put("vp/2000-01-02-b/fig-a.svg", SVG)
        self.put("team/rules.md", RULES)
        self.put("tools/x.py", "print(1)\n")
        self.put("web/style.css", "body { margin: 0; }\n")
        self.put("web/app.js", "// 空\n")

    def put(self, name, text):
        path = self.root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")

    def table(self, name, header, rows):
        (self.root / "data").mkdir(exist_ok=True)
        with (self.root / "data" / name).open("w", encoding="utf-8", newline="") as f:
            csv.writer(f).writerows([header, *rows])

    def site(self, **options):
        return web.Site(self.root, math="mathml", **options)

    def read(self, name):
        return (self.root / "_site" / name).read_text(encoding="utf-8")


class HelperTests(Tree):
    def test_paths_and_names(self):
        self.assertEqual(web.out_path("README.md"), "index.html")
        self.assertEqual(web.out_path("vp/a/README.md"), "vp/a/index.html")
        self.assertEqual(web.out_path("vp/a/review.md"), "vp/a/review.html")
        self.assertEqual(web.tail("12-27 · 2026 江苏省赛、广东省赛 · VP 复盘"), "VP 复盘")
        self.assertEqual(web.tail("守则"), "守则")
        self.assertEqual(
            web.slug("2026-12-27 · Gym 106550 · 2026 江苏省赛、广东省赛 · VP 复盘"),
            "2026-12-27_Gym106550_2026江苏省赛广东省赛_VP复盘",
        )
        self.assertEqual(web.slug("写复盘、上网页、交付"), "写复盘上网页交付")
        self.assertEqual(web.slug(" · "), "page")

    def test_text_inside_a_style_sheet_uses_css_escapes(self):
        self.assertEqual(web.css_text("12-27 · 江苏省赛"), "12-27 · 江苏省赛")
        self.assertEqual(web.css_text('甲 "乙" <丙> & 丁\\'), '甲 \\"乙\\" \\3c 丙\\3e  \\26  丁\\\\')
        self.assertEqual(web.css_text("两\n行"), "两\\a 行")

    def test_links_follow_the_page_they_point_to(self):
        site = self.site()
        page = site.pages["vp/2000-01-02-b/review.md"]
        home = site.pages["README.md"]
        self.assertNotIn("CLAUDE.md", site.pages)
        cases = [
            (page, "README.md", "index.html"),
            (page, "../README.md", "../index.html"),
            (page, "../../team/rules.md#一-开场", "../../team/rules.html#一-开场"),
            (page, "../../README.md", "../../index.html"),
            (page, "fig-a.svg", "fig-a.svg"),
            (page, "#3-提示", "#3-提示"),
            (page, "https://example.org/a.md", "https://example.org/a.md"),
            (page, "mailto:nobody", "mailto:nobody"),
            (home, "vp/", "vp/index.html"),
            (home, "vp", "vp/index.html"),
            (home, "tools/", web.REPO + "/tree/main/tools"),
            (home, "tools/x.py#L1", web.REPO + "/blob/main/tools/x.py#L1"),
            (home, "data/contests.json", web.REPO + "/blob/main/data/contests.json"),
        ]
        for start, target, want in cases:
            self.assertEqual(site.link(start, target), want, target)
        self.assertEqual(site.problems, [])
        self.assertEqual(site.assets, {"vp/2000-01-02-b/fig-a.svg"})
        site.link(page, "nope.md")
        site.link(page, "../../../outside.md")
        self.assertEqual(len(site.problems), 2)
        self.assertIn("不存在的文件", site.problems[0])
        self.assertIn("仓库外面", site.problems[1])

    def test_pretty_links_end_at_the_folder(self):
        site = self.site(pretty=True)
        page = site.pages["vp/2000-01-02-b/review.md"]
        home = site.pages["README.md"]
        self.assertEqual(site.link(page, "README.md"), "./")
        self.assertEqual(site.link(page, "../README.md"), "../")
        self.assertEqual(site.link(page, "../../README.md"), "../../")
        self.assertEqual(site.link(page, "../../README.md#成绩"), "../../#成绩")
        self.assertEqual(site.link(home, "README.md"), "./")
        self.assertEqual(site.link(home, "vp/README.md"), "vp/")
        self.assertEqual(site.link(home, "team/rules.md"), "team/rules.html")

    def test_vector_figures_get_their_own_size(self):
        site = self.site()
        page = site.pages["vp/2000-01-02-b/review.md"]
        self.assertEqual(site.size(page, "fig-a.svg"), [["width", "667"], ["height", "167"]])
        self.put("vp/2000-01-02-b/fig-b.svg", '<svg xmlns="http://www.w3.org/2000/svg" width="200" height="80"/>')
        self.assertEqual(site.size(page, "fig-b.svg"), [["width", "250"], ["height", "100"]])
        self.put("vp/2000-01-02-b/fig-c.svg", '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1 1"/>')
        self.assertEqual(site.size(page, "fig-c.svg"), [])
        self.assertEqual(site.size(page, "missing.svg"), [])
        self.assertEqual(site.size(page, "photo.png"), [])
        self.assertEqual(site.size(page, "https://example.org/a.svg"), [])

    def test_alerts_keep_plain_quotes(self):
        quote = {"t": "BlockQuote", "c": [block("[!TIP] 先写暴力")]}
        (div,) = web.alert(quote)
        self.assertEqual(div["c"][0][1], ["alert", "tip"])
        self.assertIn("做法", div["c"][1][0]["c"][1])
        self.assertEqual(web.plain(div["c"][1][1]["c"]), "先写暴力")
        titled = {"t": "BlockQuote", "c": [{"t": "Para", "c": [{"t": "Str", "c": "[!WARNING]"}]}]}
        titled["c"].append({"t": "Para", "c": [{"t": "Strong", "c": [{"t": "Str", "c": "自己的标题"}]}]})
        (div,) = web.alert(titled)
        self.assertEqual(div["c"][0][1], ["alert", "warning"])
        self.assertEqual(div["c"][1][0]["t"], "Para")          # 第一行是粗体，就不另加标题
        self.assertIsNone(web.alert({"t": "BlockQuote", "c": [block("普通的引用")]}))
        self.assertIsNone(web.alert({"t": "BlockQuote", "c": [block("[!NOPE] 不认识的")]}))
        self.assertIsNone(web.alert({"t": "BlockQuote", "c": []}))

    def test_verdicts_get_a_chip_only_at_the_start_of_a_cell(self):
        def cell(*words):
            inlines = []
            for w in words:
                inlines += [{"t": "Str", "c": w}, {"t": "Space"}]
            return {"t": "Plain", "c": inlines[:-1]}

        for word, kind in (("AC", "ok"), ("WA", "bad"), ("TLE", "bad"), ("CE", "off")):
            (got,) = web.chip(cell(word, "2"))
            self.assertEqual(got["c"][0]["c"][0][1], ["v", "v-" + kind])
            self.assertEqual(web.plain(got["c"]), word + " 2")
        self.assertIsNone(web.chip(cell("ACM", "赛制")))
        self.assertIsNone(web.chip(cell("先", "WA")))
        self.assertIsNone(web.chip({"t": "Plain", "c": []}))
        self.assertIsNone(web.chip({"t": "Para", "c": [{"t": "Str", "c": "AC"}]}))

    def test_print_copy_opens_hints_and_makes_links_absolute(self):
        url = "https://example.org/site/vp/x/review.html"
        text = (
            '<a class="a" href="../../team/rules.html#one">守则</a> <a href="#here">这里</a> '
            '<a href="https://example.org/other">外面</a> <a href="./">事实页</a>'
            "<details><summary>提示</summary></details><details open>"
        )
        got = web.print_copy(text, url)
        self.assertIn('href="https://example.org/site/team/rules.html#one"', got)
        self.assertIn('href="https://example.org/site/vp/x/"', got)
        self.assertIn('href="#here"', got)
        self.assertIn('href="https://example.org/other"', got)
        self.assertEqual(got.count("<details open>"), 2)
        self.assertNotIn("<details>", got)


@unittest.skipUnless(shutil.which("git"), "没有装 git")
class DateTests(Tree):
    """“更新于”按北京时间算，不看提交里记的是哪个时区。"""

    def git(self, *args, when=None):
        cmd = ["git", "-C", str(self.root), "-c", "user.name=t", "-c", "user.email=t@example.invalid"]
        cmd += ["-c", "commit.gpgsign=false", "-c", "core.hooksPath=/dev/null", *args]
        env = {**os.environ, "GIT_AUTHOR_DATE": when, "GIT_COMMITTER_DATE": when} if when else None
        subprocess.run(cmd, check=True, capture_output=True, env=env)

    def commit(self, when, name):
        self.git("add", "--", name)
        self.git("commit", "-q", "-m", "x", when=when)

    def test_the_day_is_the_one_in_beijing(self):
        self.git("init", "-q")
        self.commit("2000-01-01T12:00:00+0800", "README.md")
        self.commit("2000-01-02T18:07:00+0000", "team/rules.md")  # 北京时间 3 日 02:07
        self.commit("2000-01-05T07:30:00+0800", "vp/README.md")  # 这时 UTC 还是 4 日
        self.commit("2000-01-06T20:00:00-0800", "vp/2000-01-02-b/README.md")  # 北京时间 7 日 12:00
        self.put("README.md", HOME + "\n又改了一次。\n")
        self.commit("2000-01-08T16:30:00+0000", "README.md")  # 北京时间 9 日 00:30
        site = self.site()
        site.dates()
        days = {name: page.updated for name, page in site.pages.items()}
        self.assertEqual(days["team/rules.md"], "2000-01-03")
        self.assertEqual(days["vp/README.md"], "2000-01-05")
        self.assertEqual(days["vp/2000-01-02-b/README.md"], "2000-01-07")
        self.assertEqual(days["README.md"], "2000-01-09")  # 改过两次，取后一次
        self.assertEqual(days["vp/2000-01-02-b/review.md"], "")  # 没提交过的页不写日期

    def test_no_dates_outside_a_repository(self):
        site = self.site()
        site.dates()
        self.assertEqual({page.updated for page in site.pages.values()}, {""})


@unittest.skipUnless(shutil.which("pandoc"), "没有装 pandoc")
class BuildTests(Tree):
    def build(self, **options):
        site = self.site(**options)
        site.build(self.root / "_site")
        return site

    def test_every_page_and_what_it_needs_is_written(self):
        site = self.build()
        self.assertEqual(site.problems, [])
        out = self.root / "_site"
        for name in (
            "index.html",
            "vp/index.html",
            "vp/2000-01-02-b/index.html",
            "vp/2000-01-02-b/review.html",
            "vp/2000-01-02-b/fig-a.svg",
            "team/rules.html",
            "assets/style.css",
            "assets/app.js",
        ):
            self.assertTrue((out / name).is_file(), name)
        self.assertFalse((out / "CLAUDE.html").exists())
        self.assertFalse((out / "tools/x.py").exists())
        names = {p["html"]: p["pdf"] for p in json.loads(self.read("pages.json"))}
        self.assertEqual(names["vp/2000-01-02-b/review.html"], "2000-01-02_Gym2_乙场_VP复盘.pdf")
        self.assertEqual(names["vp/2000-01-02-b/index.html"], "2000-01-02_Gym2_乙场_事实页.pdf")
        self.assertEqual(names["index.html"], "示例队_Sample.pdf")
        self.assertEqual(names["team/rules.html"], "守则.pdf")

    def test_markdown_turns_into_the_page(self):
        self.build()
        page = self.read("vp/2000-01-02-b/review.html")
        self.assertIn("<title>01-02 · 乙场 · VP 复盘 · 飞行模式</title>", page)
        self.assertIn("<h1>01-02 · 乙场 · VP 复盘</h1>", page)
        self.assertEqual(page.count("<h1"), 1)
        self.assertIn('<a href="../../team/rules.html#一-开场">守则</a>', page)
        self.assertIn('<a href="../../team/rules.html">原样写的链接</a>', page)
        self.assertIn('<a href="index.html">事实页</a>', page)
        self.assertIn('<div class="alert tip">', page)
        self.assertIn('<p class="alert-title">做法</p>', page)
        box = page.split('<div class="alert tip">')[1].split("</div>")[0]
        self.assertIn('<a href="index.html">事实页</a>', box)          # 框里的链接也换了
        self.assertIn("<math", box)
        self.assertNotIn('href="README.md"', page)
        self.assertIn("<blockquote>", page)                 # 没写 [!…] 的引用块还是引用块
        self.assertIn('<span class="v v-bad">WA</span>', page)
        self.assertIn('<span class="v v-ok">AC</span>', page)
        self.assertIn('<th><span class="nw">WA</span></th>', page)      # 表头里的是栏目名，不加颜色
        self.assertIn('<div class="table-wrap"><table', page)
        self.assertRegex(page, r'<img[^>]*src="fig-a\.svg"')
        self.assertRegex(page, r'<img[^>]*class="wide"')
        self.assertRegex(page, r'<img[^>]*width="667"')
        self.assertIn('<div class="page-break"></div>', page)
        self.assertIn("<details>", page)
        self.assertIn("<math", page)
        self.assertIn('<aside class="toc"', page)
        self.assertIn('href="#3-%E6%8F%90%E7%A4%BA"', page)
        self.assertIn('data-print="2000-01-02_Gym2_乙场_VP复盘"', page)
        self.assertIn("vp/2000-01-02-b/review.md", page)     # 页脚指回源文件

    def test_charts_come_from_the_ledger(self):
        self.build()
        home = self.read("index.html")
        self.assertIn('<div class="tiles">', home)
        self.assertIn("2 场", home)
        self.assertIn('aria-label="折合名次的走势"', home)
        self.assertIn("前 38% · 银牌区", home)
        facts = self.read("vp/2000-01-02-b/index.html")
        self.assertIn('aria-label="提交时间线"', facts)
        self.assertIn("第 2 发 · 0:10:59 · A 题", facts)
        self.assertIn('class="m-ok"', facts)
        self.assertIn('class="m-bad"', facts)
        self.assertIn("最长无通过 60 分钟", facts)
        self.assertNotIn("web:timeline", facts)

    def test_side_menu_lists_the_section(self):
        self.build()
        page = self.read("vp/2000-01-02-b/review.html")
        self.assertIn('<a href="../index.html">各场 VP</a>', page)
        self.assertIn('<li class="group"><span>01-02 乙场</span>', page)
        self.assertIn('<a href="index.html">事实页</a>', page)
        self.assertIn('<a href="review.html" class="on" aria-current="page">VP 复盘</a>', page)
        self.assertIn('<a href="../index.html" class="on" aria-current="true">战绩</a>', page)
        self.assertIn('<a href="../../team/rules.html">', self.read("vp/2000-01-02-b/index.html") + page)

    def test_pretty_build_links_to_folders(self):
        site = self.build(pretty=True)
        self.assertEqual(site.problems, [])
        self.assertIn('href="vp/"', self.read("index.html"))
        page = self.read("vp/2000-01-02-b/review.html")
        self.assertIn('<a class="brand" href="../../"', page)
        self.assertIn('<a href="./">事实页</a>', page)

    def test_odd_titles_are_escaped_everywhere(self):
        self.put("team/odd.md", '# 甲 & "乙" <丙>\n\n正文。\n')
        self.build()
        page = self.read("team/odd.html")
        self.assertIn("<h1>甲 &amp; &quot;乙&quot; &lt;丙&gt;</h1>", page)
        self.assertIn("<title>甲 &amp; &quot;乙&quot; &lt;丙&gt; · 飞行模式</title>", page)
        self.assertIn('content: "飞行模式 Airplane Mode　/　甲 \\26  \\"乙\\" \\3c 丙\\3e "', page)
        names = {p["html"]: p["pdf"] for p in json.loads(self.read("pages.json"))}
        self.assertEqual(names["team/odd.html"], "甲&乙丙.pdf")

    def test_build_only_clears_a_folder_it_made(self):
        out = self.root / "elsewhere"
        out.mkdir()
        (out / "notes.txt").write_text("留着", encoding="utf-8")
        with self.assertRaises(web.BuildError):
            self.site().build(out)
        self.assertEqual((out / "notes.txt").read_text(encoding="utf-8"), "留着")
        (out / "notes.txt").unlink()
        self.site().build(out)                               # 空目录可以用
        (out / "stale.html").write_text("旧的", encoding="utf-8")
        self.site().build(out)                               # 上次生成的可以重来，旧文件清掉
        self.assertFalse((out / "stale.html").exists())
        self.assertTrue((out / "index.html").is_file())

    def test_broken_links_stop_the_build(self):
        self.put("team/bad.md", BAD)
        log = io.StringIO()
        with contextlib.redirect_stdout(log), contextlib.redirect_stderr(log):
            status = web.main(["--root", str(self.root), "build", "--out", str(self.root / "_site"), "--math", "mathml"])
        text = log.getvalue()
        self.assertEqual(status, 1, text)
        self.assertIn("team/bad.md：链接指向不存在的文件：nope.md", text)
        self.assertIn("team/bad.md：链接里的位置找不到：rules.html#没有这一节", text)
        self.assertIn("team/bad.md：链接指到了仓库外面：../../outside.md", text)
        self.assertIn("team/bad.md：不认识的 web:nope", text)
        self.assertIn("4 处要处理", text)
        (self.root / "team/bad.md").unlink()
        log = io.StringIO()
        with contextlib.redirect_stdout(log), contextlib.redirect_stderr(log):
            status = web.main(["--root", str(self.root), "build", "--out", str(self.root / "_site"), "--math", "mathml"])
        self.assertEqual(status, 0, log.getvalue())
        self.assertIn("已生成 5 页", log.getvalue())

    @unittest.skipUnless(web.browser(), "没有装 Chrome 或 Chromium")
    def test_pdf_sits_next_to_the_page(self):
        self.build()
        done, errors = web.export(self.root / "_site", "https://example.org/site/", {"team/rules.html"}, jobs=1)
        self.assertEqual((done, errors), (1, []))
        pdf = self.root / "_site/team/守则.pdf"
        self.assertTrue(pdf.read_bytes().startswith(b"%PDF-"))
        self.assertFalse((self.root / "_site/team/rules.print.html").exists())
        page = self.read("team/rules.html")
        self.assertIn('<a class="btn" href="%E5%AE%88%E5%88%99.pdf" download="守则.pdf">导出 PDF</a>', page)
        self.assertNotIn("data-print", page)
        self.assertIn("data-print", self.read("index.html"))     # 没导出的页还是浏览器自己打印


if __name__ == "__main__":
    unittest.main()
