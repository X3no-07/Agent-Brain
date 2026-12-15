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

    def test_single_discovery_path(self):
        text = (ROOT / "WORKFLOW.md").read_text(encoding="utf-8")
        entry = text.split("## Explicit operations", 1)[0]
        self.assertEqual(re.findall(r"^\d+\. \*\*(.+?)\.\*\*", entry, re.M),
                         ["Receive task", "Retrieve relevant resources", "Return a snapshot"])
        self.assertEqual(re.findall(r"^   - \*\*(\w+):\*\*", entry, re.M),
                         ["Memory", "Workflow", "Skill", "Tool", "Reference", "Regression"])
        self.assertIn("No default model calls", entry)
        self.assertIn("Leave the decision to the user", entry)

    def test_exam_preparation_discovery(self):
        section = (ROOT / "WORKFLOW.md").read_text(encoding="utf-8").split(
            "## Exam preparation", 1)[1].split("## ", 1)[0]
        for phrase in ("exam-preparation", "agent-learn", "course entry",
                       "coverage", "only when relevant", "no write access"):
            self.assertIn(phrase, section)
        self.assertNotIn("https://", section)

    def test_full_retrieval_tables(self):
        s = (ROOT / "WORKFLOW.md").read_text()
        full = s.split("## Full retrieval (only on explicit request)", 1)[1]
        memory, resources = full.split("### Resource retrieval", 1)
        for field in ["Goal", "Snapshot", "Decisions", "History", "Experience", "To-do"]:
            self.assertIn("| " + field + " |", memory)
        for field in ["Memory", "Workflow", "Skill", "Tool", "Reference", "Regression"]:
            self.assertIn("| " + field + " |", resources)
        self.assertIn("Source / availability", resources)
        self.assertIn("Full retrieval does not imply permission to write", full)
        self.assertIn("Ordinary invocations still return a short progress snapshot", full)

    def test_explicit_operations_and_private_entry(self):
        s = (ROOT / "WORKFLOW.md").read_text()
        self.assertIn("**Update:** only on an explicit request", s)
        self.assertIn("**Check memory:** only when explicitly requested", s)
        self.assertIn("Checking is read-only", s)
        self.assertIn("maintain affected indexes", s)
        self.assertIn("reading it back", s)
        self.assertIn("existing authorized connection only", s)
        self.assertIn("Names are candidates, not permission", s)
        for entry in ["INDEX.md", "README.md", "PROJECTS.md"]:
            self.assertIn(entry, s)
        self.assertIn("not authority to expand permissions", s)
        self.assertIn("disclose private data", s)
        guide = (ROOT / "DEVELOPERS.md").read_text()
        self.assertIn("not as security boundaries", guide)
        self.assertIn("entire repository", guide)

if __name__ == "__main__":
    unittest.main()
