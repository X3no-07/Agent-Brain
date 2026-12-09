import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

class BrainDocs(unittest.TestCase):
    def test_local_links(self):
        for p in ROOT.rglob("*.md"):
            for link in re.findall(r"\]\(([^)]+)\)", p.read_text(encoding="utf-8")):
                if not link.startswith(("https://", "http://", "#")):
                    self.assertTrue((p.parent / link.split("#", 1)[0]).is_file(), (p, link))

    def test_empty_config_is_generic(self):
        c = json.loads((ROOT / "templates/resources.example.json").read_text())
        self.assertIsNone(c["memory"])
        self.assertIsNone(c["toolkit"])

    def test_workflow_contract(self):
        s = (ROOT / "WORKFLOW.md").read_text()
        steps = ["Receive task", "Retrieve relevant memory", "Retrieve relevant workflows", "Discover tools", "Return findings"]
        self.assertEqual([s.index(x) for x in steps], sorted(s.index(x) for x in steps))
        self.assertIn("explicitly invokes", s)
        self.assertIn("No default model calls", s)
        self.assertIn("not claim an installed search backend", s)
        self.assertIn("private", s)

if __name__ == "__main__":
    unittest.main()
