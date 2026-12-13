"""Check the public example and replay recorded inputs. No model calls."""

import json
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DEMO = ROOT / "examples" / "demo"
EVAL = ROOT / "examples" / "evaluation"


def run_locker(*actions, text=""):
    return subprocess.run(
        [sys.executable, "-B", str(DEMO / "locker.py"), *actions],
        input=text, capture_output=True, text=True, timeout=10, cwd=ROOT,
    )


class Demo(unittest.TestCase):
    def test_public_sources_are_local(self):
        config = json.loads((DEMO / "resources.json").read_text(encoding="utf-8"))
        for key in ("memory", "toolkit"):
            source = (DEMO / config[key]).resolve()
            self.assertEqual(source.parent, DEMO)
            self.assertTrue(source.is_file())
        guide = (DEMO / "README.md").read_text(encoding="utf-8")
        self.assertIn("examples/demo/resources.json", guide)
        self.assertIn("WORKFLOW.md", guide)

    def test_guest_can_finish_interactively(self):
        result = run_locker(text="collect\n042731\n#\npull\n")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertTrue(result.stdout.strip().endswith("PICKED_UP"))

    def test_guest_cannot_use_member_shortcut(self):
        result = run_locker("scan", "pull")
        self.assertEqual((result.returncode, result.stdout.strip()), (2, "REJECTED"))

    def test_light_is_not_pickup(self):
        result = run_locker("collect", "042731", "#")
        self.assertEqual((result.returncode, result.stdout.strip()), (1, "INCOMPLETE"))

    def test_recorded_controller_results(self):
        recorded = json.loads((EVAL / "observations.json").read_text(encoding="utf-8"))
        data = recorded["shared"]
        self.assertTrue(0 < len(data["sign"]) <= 64)
        self.assertRegex(data["sign"], r"^[ -~]+\Z")
        cases = {
            "guest": (data["guest"], 0, "PICKED_UP"),
            "member": (["--member"] + data["member"], 0, "PICKED_UP"),
            "no_confirm": ([x for x in data["guest"] if x != "#"], 2, "REJECTED"),
        }
        for key, (actions, code, status) in cases.items():
            with self.subTest(route=key):
                result = run_locker(*actions)
                self.assertEqual((result.returncode, result.stdout.strip()), (code, status))
                self.assertEqual((data["exits"][key], data["replays"][key]), (code, status))

    def test_decisions_keep_reason_and_limits(self):
        workflow = (ROOT / "WORKFLOW.md").read_text(encoding="utf-8")
        self.assertIn("reason and when to reconsider", workflow)
        self.assertIn("Mark unknowns explicitly", workflow)
        self.assertIn("backfill history by default", workflow)
        memory = (ROOT / "templates/memory/INDEX.md").read_text(encoding="utf-8")
        self.assertIn("| Why | Revisit when |", memory)


if __name__ == "__main__":
    unittest.main()
