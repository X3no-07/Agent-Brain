import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REG = json.loads((ROOT / "runtime" / "registry.json").read_text())


class RegistryTests(unittest.TestCase):
    def test_modules_and_pins(self):
        self.assertEqual(REG["schema"], 1)
        self.assertEqual(set(REG["modules"]), {"brain", "memory", "design", "code", "research", "review", "learn"})
        for name, module in REG["modules"].items():
            with self.subTest(module=name):
                self.assertTrue(module["entry"])
                self.assertTrue(module["access"])
                for alternative in module["access"]:
                    self.assertTrue(alternative and set(alternative) <= set(REG["capabilities"]))
                if module.get("private") or module["repository"] == "Agent-Brain":
                    self.assertIsNone(module["commit"])
                else:
                    self.assertRegex(module["commit"], r"^[0-9a-f]{40}$")
                if module["repository"] == "Agent-Brain":
                    self.assertTrue((ROOT / module["entry"]).is_file())

    def test_reserved_capabilities(self):
        caps = REG["capabilities"]
        reserved = {name for name, cap in caps.items()
                    if isinstance(cap, dict) and cap.get("status") == "reserved"}
        self.assertEqual(reserved, {"local_python", "git", "github_write", "web",
                                    "browser", "image", "independent_review"})
        active = {name for name, cap in caps.items()
                  if isinstance(cap, dict) and cap.get("status") == "active"}
        self.assertEqual(active, {"local_files", "github_read"})
        for name, cap in caps.items():
            with self.subTest(capability=name):
                self.assertIsInstance(cap, dict)
                self.assertTrue(cap.get("description"))
                self.assertIn(cap.get("status"), {"active", "reserved"})
        # A reserved capability must not be part of any module's access path.
        for module_name, module in REG["modules"].items():
            for alternative in module["access"]:
                self.assertFalse(set(alternative) & reserved,
                                 "%s access lists reserved capability" % module_name)
