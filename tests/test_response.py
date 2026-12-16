import subprocess
import sys
import unittest
from pathlib import Path
from scripts.check_response import MODES, check

ROOT = Path(__file__).resolve().parents[1]
DOC = (ROOT / "templates/memory/INDEX.md").read_text(encoding="utf-8")


def example(mode):
    return "\n".join("## " + name + "\n" + DOC.split("## " + name + "\n")[1].split("## ")[0]
                     for name in MODES[mode])


class ResponseTests(unittest.TestCase):
    def test_examples_and_notes(self):
        for mode in MODES:
            check(mode, example(mode))
            check(mode, example(mode) + "\n### AI 备注\n" + "说明"*5000)
        check("lookup", example("lookup").replace("文稿", r"文稿\|校对"))

    def test_missing_table_column_value_or_category(self):
        x = example("full")
        for bad in [example("resource"), x.replace("| 经验 ", ""), x.replace("旧稿缺页码"," "),
                    x.replace("| 工作流 |", "| Skill |"), x.replace("保留原顺序", "—"),
                    "~~~md\n" + x + "\n~~~", x.replace("## 项目全表", "备注"),
                    x.replace("初版", "初版 | 多余列"), x.replace("---", "x", 1)]:
            with self.assertRaises(ValueError):
                check("full", bad)

    def test_mismatched_operations(self):
        for mode in MODES:
            with self.assertRaises(ValueError):
                check(mode, "只有说明")
            with self.assertRaises(ValueError):
                check(mode, example("save" if mode != "save" else "suggest"))

    def test_full_is_two_tables_and_starts_with_progress(self):
        x = example("full")
        self.assertEqual(MODES["full"], ("项目全表", "资源表"))
        for bad in [x + example("resource"), x + "\n## 正式快照目录\n",
                    x + "\n| 多 | 表 |\n| --- | --- |\n| 1 | 2 |\n",
                    x.replace("当前进度", "备注"), x.replace("重要决定", "历史"),
                    x.replace("技术方案", "缺失"), "先长篇介绍\n" + x]:
            with self.assertRaises(ValueError):
                check("full", bad)
        check("full", x.replace("| 目标 |", "| 插图 | 有两张 |\n| 目标 |"))

    def test_full_limits_visible_text_only(self):
        x = example("full").replace("example.org", "example.org/" + "a"*100)
        check("full", x.replace("旧稿缺页码", "字"*48))
        for value in ("字"*49, "第一行<br>第二行", "https://example.org"):
            for old in ("旧稿缺页码", "正文及插图"):
                with self.assertRaises(ValueError):
                    check("full", x.replace(old, value))

    def test_snapshot_sequence_and_links(self):
        x = example("full")
        check("full", x, latest=2)
        for bad in [x.replace("快照 002", "快照 001"), x.replace("002.md", "001.md"),
                    x.replace("2026-01-01", "2026-02-30"), x.replace("初稿 · ", ""),
                    x.replace("002", "003"), x.replace("[原表]", "原表")]:
            with self.assertRaises(ValueError):
                check("full", bad)
        without = "\n".join(s for s in x.splitlines() if not s.startswith("| 快照 "))
        project, resources = without.split("## 资源表")
        missing = project.rstrip() + "\n| 快照 | 无权限 |\n\n## 资源表" + resources
        check("full", missing)
        for bad in [without, missing, "\n".join(s for s in x.splitlines() if "002" not in s)]:
            with self.assertRaises(ValueError):
                check("full", bad, latest=2)
        with self.assertRaises(ValueError):
            check("full", without)

    def test_receipts_match_approval_and_numbers_are_unique(self):
        check("save", example("save"), approved=[1])
        for numbers in ([], [2], [1, 3]):
            with self.assertRaises(ValueError):
                check("save", example("save"), approved=numbers)
        for mode in ("suggest", "save"):
            x = example(mode).strip()
            with self.assertRaises(ValueError):
                check(mode, x + "\n" + x.splitlines()[-1])

    def test_duplicate_suggestion_for_the_same_destination(self):
        x = example("suggest").strip()
        other = x.splitlines()[-1].replace("| 1 |", "| 2 |")
        with self.assertRaises(ValueError):
            check("suggest", x + "\n" + other)
        check("suggest", x + "\n" + other.replace("文稿项目", "其他项目"))

    def test_cli_only_releases_valid_text(self):
        cmd = [sys.executable, "-B", str(ROOT / "scripts/check_response.py"), "full"]
        valid = example("full").encode()
        result = subprocess.run(cmd, input=valid, capture_output=True)
        self.assertEqual((result.returncode, result.stdout), (0, valid))
        bad = subprocess.run(cmd, input=valid.replace(b"001", b""), capture_output=True)
        self.assertNotEqual(bad.returncode, 0)
        self.assertEqual(bad.stdout, b"")
        self.assertNotIn(b"example.org", bad.stderr)
