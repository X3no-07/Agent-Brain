import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PROTOCOL = (ROOT / "WORKFLOW.md").read_text(encoding="utf-8")


class BrainDocs(unittest.TestCase):
    def test_links(self):
        for p in ROOT.rglob("*.md"):
            for link in re.findall(r"\]\(([^)]+)\)", p.read_text(encoding="utf-8")):
                if not link.startswith(("https://", "http://", "#")):
                    self.assertTrue((p.parent / link.split("#", 1)[0]).is_file(), (p, link))

    def test_private_config(self):
        cfg = json.loads((ROOT / "templates/resources.example.json").read_text())
        self.assertEqual(cfg, {"schema": 3, "repository": None, "ref": None})
        for name in ["README.md", "WORKFLOW.md", "AGENTS.md", "DEVELOPERS.md"]:
            content = (ROOT / name).read_text()
            self.assertNotRegex(content, r"(?i)toolkit|github\.com/|exam-preparation|agent-learn|[A-Z]:\\")
        for word in ["用户主动调用", "已有授权连接", "不能扩大授权", "不得将私有内容"]:
            self.assertIn(word, PROTOCOL)

    def test_operations(self):
        rows = [r.split("|")[1:-1] for r in PROTOCOL.splitlines() if r.startswith("| ")]
        ops = rows[2:7]
        self.assertEqual([r[-1].strip() for r in ops], ["只读"] * 4 + ["仅确认项"])
        for row, key in zip(ops, ["普通检索", "完整检索", "建议", "核对", "保存"]):
            self.assertIn(key, row[0])
        for rule in ["不留档", "回读验证", "保留旧版", "任意长度", "也可省略", "每次操作都返回表格"]:
            self.assertIn(rule, PROTOCOL)

    def test_full_tables(self):
        for target in ["README.md", "AGENTS.md", "docs/STATUS.md"]:
            self.assertIn(target, PROTOCOL)
        template = (ROOT / "templates/memory/INDEX.md").read_text()
        self.assertNotIn("## 正式快照目录", template)
        self.assertIn("先只读", PROTOCOL)
        self.assertIn("未批准不写", PROTOCOL)
        self.assertIn("合并重复项", PROTOCOL)
        for label in ["项目全表", "资源表", "建议新增", "保存结果", "核对"]:
            block = template.split("## " + label + "\n", 1)[1].split("## ", 1)[0]
            rows = [line for line in block.splitlines() if line.startswith("|")]
            self.assertGreaterEqual(len(rows), 3)
            self.assertEqual(len(set(line.count("|") for line in rows)), 1)
        for key in ["目标", "进度", "决定", "历史", "经验", "待办", "来源", "版本"]:
            self.assertIn(key, PROTOCOL)
