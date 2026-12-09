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
