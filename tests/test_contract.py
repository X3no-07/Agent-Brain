"""Static checks for the documented Brain routing contract."""

import re
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
MODULES = {
    "Agent-DesignKit": "SKILL.md",
    "Agent-Memory": "PLAYBOOK.md",
    "Agent-Research": "PLAYBOOK.md",
    "Agent-Code": "PLAYBOOK.md",
    "Agent-Review": "PLAYBOOK.md",
}


class DocumentationContractTests(unittest.TestCase):
    def test_personal_skill_index_and_approval_rule_are_routed(self):
        tool_selection = (ROOT / "TOOL-SELECTION.md").read_text(encoding="utf-8")
        self.assertIn("Agent-Memory/blob/main/skills/INDEX.md", tool_selection)
        self.assertIn("先问用户是否保存", tool_selection)
        self.assertIn("用户当次已明确要求创建或保存时直接执行", tool_selection)

    def test_local_markdown_links_resolve(self):
        for source in ROOT.rglob("*.md"):
            text = source.read_text(encoding="utf-8")
            for link in re.findall(r"\]\(([^)]+)\)", text):
                if link.startswith(("https://", "http://", "#")):
                    continue
                with self.subTest(source=source.name, link=link):
                    self.assertTrue((source.parent / link.split("#", 1)[0]).is_file())

    def test_each_module_has_its_actual_entry_and_fallback(self):
        routes = (ROOT / "ROUTES.md").read_text(encoding="utf-8")
        for name, entry in MODULES.items():
            with self.subTest(module=name):
                row = next((line for line in routes.splitlines() if line.startswith(f"| {name} |")), "")
                self.assertIn(f"github.com/X3no-07/{name}/blob/main/{entry}", row)
                self.assertEqual(len(row.split("|")), 6)
                self.assertTrue(row.split("|")[4].strip())

    def test_project_entry_points_connect_the_workflow(self):
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        playbook = (ROOT / "PLAYBOOK.md").read_text(encoding="utf-8")
        for filename in ("MEMORY-PROTOCOL.md", "TOOL-SELECTION.md", "DELIVERY.md"):
            with self.subTest(filename=filename):
                self.assertIn(f"({filename})", readme)
                self.assertIn(f"({filename})", playbook)
        protocol = (ROOT / "MEMORY-PROTOCOL.md").read_text(encoding="utf-8")
        self.assertIn("Agent-Memory/blob/main/PROJECTS.md", protocol)
        self.assertIn("重新读取 `main`", protocol)
        self.assertLess(playbook.index("确认需求"), playbook.index("分项实施并复测"))

    def test_learning_route_has_entry_and_fallback(self):
        routes = (ROOT / "ROUTES.md").read_text(encoding="utf-8")
        rows = [line for line in routes.splitlines() if line.startswith("| Agent-Learn |")]
        self.assertEqual(len(rows), 1)
        _, _, trigger, entry, fallback, _ = (cell.strip() for cell in rows[0].split("|"))
        self.assertTrue(trigger)
        self.assertIn("(agent-learn/SKILL.md)", entry)
        self.assertIn("读取失败", fallback)
        self.assertIn("继续", fallback)
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        self.assertIn("(agent-learn/SKILL.md)", readme)

    def test_learning_skill_has_reusable_sections(self):
        skill = (ROOT / "agent-learn" / "SKILL.md").read_text(encoding="utf-8")
        self.assertRegex(skill, r"\A---\nname: agent-learn\ndescription: [^\n]+\n---\n")
        for heading in ("开始学习", "选择学习模式", "训练", "保存与接力"):
            with self.subTest(heading=heading):
                self.assertRegex(skill, rf"## {heading}\n\n[^\n#]")
        for mode in ("预习模式", "看图讲课", "零基础学习", "费曼学习",
                     "作业辅导", "考前冲刺", "错题复盘", "长期复习"):
            with self.subTest(mode=mode):
                self.assertIn(f"| {mode} |", skill)

    def test_routing_examples_and_missing_access_are_documented(self):
        check = (ROOT / "CHECK.md").read_text(encoding="utf-8")
        self.assertEqual(len(re.findall(r"^\| [1-8] \|", check, re.MULTILINE)), 8)
        self.assertIn("DesignKit 设为不可访问", check)
        self.assertIn("Memory 不可访问", check)
        self.assertIn("不调用 AI", check)

    def test_examples_cover_all_five_modules(self):
        examples = (ROOT / "CHECK.md").read_text(encoding="utf-8")
        for module in MODULES:
            with self.subTest(module=module):
                self.assertIn(module.removeprefix("Agent-"), examples)

    def test_private_access_and_write_conditions_are_explicit(self):
        routes = (ROOT / "ROUTES.md").read_text(encoding="utf-8")
        self.assertIn("私有库", routes)
        self.assertIn("写入需要用户授权", routes)


if __name__ == "__main__":
    unittest.main()
