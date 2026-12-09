import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class ReviewWorkflowTests(unittest.TestCase):
    def test_workflow_is_discoverable(self):
        for name in ("README.md", "WORKFLOWS.md", "PLAYBOOK.md", "DELIVERY.md"):
            self.assertIn("workflows/independent-review.md", (ROOT / name).read_text(encoding="utf-8"))

    def test_workflow_contains_review_boundaries(self):
        text = (ROOT / "workflows/independent-review.md").read_text(encoding="utf-8")
        for term in ("完整 head SHA", "用户明确批准", "只读", "自查", "未验证"):
            self.assertIn(term, text)
        self.assertIn("重新审查", text)
        self.assertIn("不强制切换 AI", text)
