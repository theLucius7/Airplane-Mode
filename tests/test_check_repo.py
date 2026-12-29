"""仅用合成数据。会被拦下的字符串都在运行时拼出来，免得这份测试自己被拦。"""

import contextlib
import io
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import check_repo as check

DRIVE = "https://drive.google" + ".com/file/d/"
FAKE_ID = "1" + "AbCdEfGhIjKlMnOpQrStUvWxYz012345"     # 33 位，样子像 Drive 文件 ID


class CheckTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.put("data/contests.json", json.dumps({"contests": [{"id": "2000-01-02-b"}]}))
        self.put("README.md", "见 [台账](data/contests.json) 和 [外面](https://example.org/x)。\n")

    def put(self, name, content):
        path = self.root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(content if isinstance(content, bytes) else content.encode("utf-8"))

    def errors(self):
        return check.scan(self.root)[1]

    def assert_flagged(self, name, content, reason):
        self.put(name, content)
        found = [e for e in self.errors() if e.startswith(name + "：")]
        self.assertTrue(any(reason in e for e in found), (name, found))
        (self.root / name).unlink()
        self.assertEqual(self.errors(), [])

    def test_clean_tree_passes(self):
        log = io.StringIO()
        with contextlib.redirect_stdout(log):
            self.assertEqual(check.main(["--root", str(self.root)]), 0)
        self.assertIn("检查通过：2 个文件", log.getvalue())

    def test_secrets_links_and_personal_details(self):
        cases = [
            (DRIVE + FAKE_ID + "/view", "Drive 或 Google 文档的链接"),
            ("文件夹 " + FAKE_ID + " 里", "像 Drive 文件 ID"),
            ("key = " + "0123456789abcdef" * 2 + "01234567", "40 位十六进制串"),
            ("CF_API" + "_KEY=" + "A1b2C3d4E5f6G7h8", "写死的 Codeforces 密钥"),
            ("-----BEGIN RSA " + "PRIVATE KEY-----", "私钥"),
            ("gh" + "p_" + "a1B2" * 8, "像访问令牌"),
            ("联系 someone" + "@" + "mail.example-school.edu", "邮箱地址"),
            ("/Us" + "ers/somebody/Desktop/a.cpp", "本机路径"),
        ]
        for text, reason in cases:
            self.assert_flagged("notes.md", text + "\n", reason)
        self.put("ok.md", "环境变量 CF_API_KEY 和 CF_API_SECRET；noreply" + "@" + "example.com；"
                          + "a" * 64 + "；1" + "0" * 32 + "\n")
        self.assertEqual(self.errors(), [])

    def test_raw_material_stays_out(self):
        for name, reason in [("vp/2000-01-02-b/录屏.mov", "录屏或音频"), ("a/latex源文件.zip", "压缩包"),
                             ("fonts/Kaiti.ttc", "字体"), ("vp/2000-01-02-b/VP交流逐字稿.md", "逐字稿"),
                             ("x/01_C_AC_00-09.cpp", "原件"), ("x/F_WA_13-42_402772536.cpp", "原件"),
                             ("提交记录/a.txt", "原件"), ("blob.dat", "二进制文件")]:
            self.assert_flagged(name, b"\xff\xfe\x00binary" if name.endswith((".mov", ".dat", ".ttc", ".zip")) else "x\n",
                                reason)

    def test_dialogue_exports_stay_out(self):
        for name in ["notes.srt", "clip.VTT"]:
            self.assert_flagged(name, "x", "字幕")
        for name in [
            "赛场讨论/notes.txt",
            "VP记录/摘录.md",
            "2000_赛场讨论.html",
            "对话记录.txt",
            "vp/2000-01-02-b/latex/对话整理稿.md",
        ]:
            self.assert_flagged(name, "x", "对话整理稿")

    def test_data_tables_are_limited_to_the_ledger(self):
        self.put("data/submissions.csv", "合成记录")
        self.put("data/upsolves.csv", "合成记录")
        self.put("data/README.md", "说明整理稿如何使用")
        self.assertEqual(self.errors(), [])
        for name in ["data/屏幕时间线.csv", "data/导出.JSON", "data/临时/submissions.csv"]:
            self.assert_flagged(name, "x", "公开台账")

    def test_vp_layout_and_one_format(self):
        self.assert_flagged("vp/1999-01-01-z/review.md", "x\n", "不是台账里的场次")
        self.assert_flagged("vp/2000-01-02-b/B.cpp", "int main() {}\n", "参考代码/ 或 对拍/")
        for name in ["vp/2000-01-02-b/2000-01-02_Gym2_乙场_VP复盘.pdf", "training/a.PDF", "docs/x.pdf"]:
            self.assert_flagged(name, b"%PDF-1.5\n\xff\xfe", "成果只留 Markdown")
        for name in ["vp/2000-01-02-b/latex/main.tex", "templates/preamble.sty"]:
            self.assert_flagged(name, "\\documentclass{article}\n", "成果只留 Markdown")
        self.put("vp/2000-01-02-b/参考代码/B_brute.cpp", "int main() {}\n")
        self.put("vp/2000-01-02-b/review.md", "# 01-02 · 乙场 · VP 复盘\n\n![图](fig-a.svg)\n")
        self.put("vp/2000-01-02-b/fig-a.svg", '<svg xmlns="http://www.w3.org/2000/svg"><use xlink:href="#g1"/></svg>\n')
        self.put("vp/README.md", "索引\n")
        self.assertEqual(self.errors(), [])

    def test_vector_figures_hold_no_bitmaps_or_scripts(self):
        head = '<svg xmlns="http://www.w3.org/2000/svg">'
        for body in ['<image href="data:image/png;base64,AAAA"/>', "<script>alert(1)</script>",
                     '<a href="https://example.org/">x</a>', "<foreignObject><p>x</p></foreignObject>"]:
            self.assert_flagged("training/fig-b.svg", head + body + "</svg>\n", "SVG 里嵌了")
        self.assert_flagged("tools/fig-c.svg", head + "</svg>\n", "图片只放在")

    def test_images_only_with_results(self):
        png = b"\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR"
        self.assert_flagged("tools/截图.png", png, "图片只放在")
        self.put("training/走势.png", png)
        names, errors, notes = check.scan(self.root)
        self.assertEqual(errors, [])
        self.assertTrue(any("training/走势.png：图片" in n for n in notes), notes)

    def test_markdown_links(self):
        self.put("a/b.md", "[好](../README.md) [锚](../README.md#x) [目录](../data/)\n```\n[代码里的](nowhere.md)\n```\n"
                         "写法是 `![图](fig-x.svg)`。\n")
        self.put("a/c.md", "[没了](gone.md) [出界](../../etc/passwd) [目录没了](../training/)\n")
        names, errors, notes = check.scan(self.root)
        self.assertEqual(errors, ["a/c.md：链接指向不存在的文件：gone.md", "a/c.md：链接指到了仓库外面：../../etc/passwd",
                                  "a/c.md：链接指向不存在的文件：../training/"])
        self.assertEqual(notes, [])

    def test_size_limit(self):
        with patch.object(check, "LIMIT", 200):          # 夹在样例文件和下面这个文件之间
            self.assert_flagged("big.md", "很长的一行\n" * 40, "单个文件不超过")


if __name__ == "__main__":
    unittest.main()
