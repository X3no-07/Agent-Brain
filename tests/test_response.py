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
        check("lookup", example("lookup").replace("样例", r"文稿\|校对"))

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

    def test_cli_only_releases_valid_text(self):
        cmd = [sys.executable, "-B", str(ROOT / "scripts/check_response.py"), "full"]
        valid = example("full").encode()
        result = subprocess.run(cmd, input=valid, capture_output=True)
        self.assertEqual((result.returncode, result.stdout), (0, valid))
        bad = subprocess.run(cmd, input=valid.replace(b"001", b""), capture_output=True)
        self.assertNotEqual(bad.returncode, 0)
        self.assertEqual(bad.stdout, b"")
        self.assertNotIn(b"projects/example", bad.stderr)
