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
        steps = ["Receive task", "Retrieve relevant resources", "Return a snapshot"]
        self.assertEqual([s.index(x) for x in steps], sorted(s.index(x) for x in steps))
        for category in ["Memory", "Workflow", "Skill", "Tool", "Reference", "Regression"]:
            self.assertIn("**" + category + ":**", s)
        self.assertIn("explicitly invokes", s)
        self.assertIn("Read-only discovery by default", s)
        self.assertIn("only when the user explicitly requests that write", s)
        self.assertIn("A displayed snapshot is not a saved record", s)
        self.assertIn("By default, show only current progress", s)
        self.assertIn("On request, expand", s)
        self.assertIn("private", s)

if __name__ == "__main__":
    unittest.main()
