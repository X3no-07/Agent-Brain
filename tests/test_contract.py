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
