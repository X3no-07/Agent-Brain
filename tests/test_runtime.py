import importlib.util
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("agent_runtime", ROOT / "runtime" / "runtime.py")
rt = importlib.util.module_from_spec(spec)
spec.loader.exec_module(rt)


class RuntimeTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.logs = self.root / "events"

    def test_invalid_lock(self):
        p = self.root / "lock.json"
        p.write_text(json.dumps({"code": "main"}))
        with self.assertRaises(ValueError):
            rt.read_lock(p)

    def test_missing_module(self):
        self.assertEqual(rt.inspect_module("code", self.root, {})["status"], "missing")

    def test_version_and_dirty_detection(self):
        folder = self.root / "Agent-Code"
        folder.mkdir()
        (folder / "PLAYBOOK.md").write_text("test")
        sha = rt.REGISTRY["code"]["commit"]
        for actual, dirty, expected in [(sha, "", "ready"), ("a"*40, "", "version_mismatch"),
                                        (sha, " M PLAYBOOK.md", "dirty")]:
            with self.subTest(expected=expected), patch.object(rt.shutil, "which", return_value="git"), \
                 patch.object(rt, "git", side_effect=[str(folder), actual, "https://github.com/X3no-07/Agent-Code.git", dirty]):
                self.assertEqual(rt.inspect_module("code", self.root, {})["status"], expected)

    def test_approval_and_missing_version_block(self):
        with patch.object(rt, "inspect_module", return_value={"status": "ready"}), \
             patch.object(rt.subprocess, "run") as run:
            event = rt.run_check("code", self.root, {}, self.logs)
            self.assertEqual(event["state"], "blocked")
            run.assert_not_called()
        with patch.object(rt, "inspect_module", return_value={"status": "unpinned"}):
            self.assertEqual(rt.run_check("code", self.root, {}, self.logs, True)["state"], "blocked")

    def test_result_and_logs(self):
        for status, code in [("passed", 0), ("failed", 1)]:
            with patch.object(rt, "inspect_module", return_value={"status": "ready", "actual_commit": "a"*40}), \
                 patch.object(rt.subprocess, "run") as run:
                run.return_value.returncode = code
                event = rt.run_check("code", self.root, {}, self.logs, True)
                self.assertEqual((event["state"], event["exit_code"]), (status, code))
                self.assertEqual(run.call_args.args[0][1:], ["-B", "-m", "unittest", "discover", "-s", "examples", "-v"])
        events = [json.loads(p.read_text()) for p in self.logs.glob("*.json")]
        self.assertEqual(len(events), 6)
        self.assertEqual({e["state"] for e in events}, {"planned", "running", "passed", "failed"})

    def test_plan_exit_code_reflects_readiness(self):
        self.assertEqual(rt.main(["--root", str(self.root), "plan", "code"]), 1)
        with patch.object(rt, "inspect_module",
                          return_value={"module": "code", "status": "ready"}):
            self.assertEqual(rt.main(["--root", str(self.root), "plan", "code"]), 0)

    def test_connector_not_inferred(self):
        self.assertEqual(rt.capabilities()["github_connector"]["status"], "unknown")

    def test_log_event_has_unique_traceable_id(self):
        import re
        first = rt.log_event(self.logs, "task-one", "code", "planned")
        second = rt.log_event(self.logs, "task-one", "code", "running")
        self.assertRegex(first["event_id"], r"^[0-9a-f]{32}$")
        self.assertRegex(second["event_id"], r"^[0-9a-f]{32}$")
        self.assertNotEqual(first["event_id"], second["event_id"])
        # The file name is the event id, so each event is traceable on disk.
        for event in (first, second):
            path = self.logs / (event["event_id"] + ".json")
            self.assertTrue(path.is_file())
            self.assertEqual(json.loads(path.read_text())["event_id"], event["event_id"])
        self.assertEqual(len(list(self.logs.glob("*.json"))), 2)
