import io
import textwrap
import unittest
from contextlib import redirect_stdout
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
WORKFLOW = (ROOT / "templates/brain-structure.yml").read_text(encoding="utf-8")
CODE = textwrap.dedent(WORKFLOW.split("<<'PY'\n", 1)[1].rsplit("\n          PY", 1)[0])
# Run the exact embedded program with a fake API, never the network.
scope = {"__name__": "offline"}
exec(compile(CODE, "brain-structure.yml", "exec"), scope)
plan = scope["plan"]
maintain = scope["maintain"]
FILE = "100644"
DIR = "040000"
EXPECTED = {"README.md", "AGENTS.md", "docs/HANDOFF.md", "docs/WORKFLOW.md", "skills/README.md"}


class StructureTests(unittest.TestCase):
    def setUp(self):
        self.root = {"README.md": FILE, "AGENTS.md": FILE, "skills": DIR, "docs": DIR}
        self.docs = {"HANDOFF.md": FILE, "WORKFLOW.md": FILE}

    def test_empty_and_complete(self):
        self.assertEqual(set(plan({}, {})), EXPECTED)
        self.assertEqual(plan(self.root, self.docs), {})
        self.assertEqual(plan({".brain-no-auto": FILE}, {}), {})

    def test_one_missing_and_aliases(self):
        self.docs.pop("HANDOFF.md")
        self.docs["STATUS.md"] = FILE
        out = plan(self.root, self.docs)
        self.assertEqual(set(out), {"docs/HANDOFF.md"})
        self.assertIn("(STATUS.md)", out["docs/HANDOFF.md"])
        out = plan({"HANDOFF.md": FILE, "WORKFLOW.md": FILE, "skills": DIR}, {})
        self.assertIn("(../HANDOFF.md)", out["docs/HANDOFF.md"])
        self.assertIn("(../WORKFLOW.md)", out["docs/WORKFLOW.md"])
        self.assertNotIn("skills/README.md", out)

    def test_conflicts_fail_closed(self):
        for path, mode in [("docs", "120000"), ("skills", "160000"), ("Docs", DIR),
                           ("readme.md", FILE), ("AGENTS.md", DIR)]:
            with self.assertRaises(ValueError):
                plan({path: mode}, {})

    def test_api_single_commit_no_overwrite_and_rerun(self):
        remote = {"head": "first", "base": "t1", "tree": {}, "docs": {}}
        calls = []
        def api(method, path, data=None):
            calls.append((method, path))
            if method == "GET":
                if path == "ref/heads/main":
                    return {"object": {"sha": remote["head"]}}
                if path == "commits/" + remote["head"]:
                    return {"tree": {"sha": remote["base"]}}
                if path in ("trees/" + remote["base"], "trees/docs"):
                    files = remote["docs" if path == "trees/docs" else "tree"]
                    return {"tree": [{"mode": m, "path": p, "sha": p} for p, m in files.items()],
                            "truncated": False}
            if (method, path) == ("POST", "trees"):
                self.assertEqual(data["base_tree"], "t1")
                self.assertEqual({e["path"] for e in data["tree"]}, EXPECTED - {"README.md"})
                return {"sha": "t2"}
            if (method, path) == ("POST", "commits"):
                self.assertEqual(data["parents"], ["first"])
                self.assertEqual(data["tree"], "t2")
                return {"sha": "second"}
            if (method, path) == ("PATCH", "refs/heads/main"):
                self.assertEqual(data, {"force": False, "sha": "second"})
                remote.update(head="second", base="t2", tree=self.root, docs=self.docs)
                return {"object": {"sha": remote["head"]}}
            self.fail((method, path))

        remote["tree"] = {"README.md": FILE}
        with redirect_stdout(io.StringIO()):
            maintain(api, "main", "first")
            self.assertEqual([m for m, _ in calls if m != "GET"], ["POST", "POST", "PATCH"])
            calls.clear()
            maintain(api, "main", "second")
            self.assertTrue(all(m == "GET" for m, _ in calls))
            maintain(api, "main", "first")
            self.assertTrue(all(m == "GET" for m, _ in calls))

    def test_concurrent_edit_and_truncated_tree(self):
        def stub(method, path, data=None):
            self.assertNotEqual(method, "PATCH")
            if path.startswith("ref/"):
                return {"object": {"sha": next(heads)}}
            if path.startswith("commits/"):
                return {"tree": {"sha": "base"}}
            if path.startswith("trees/"):
                return {"tree": [], "truncated": truncated}
            return {"sha": "created"}

        heads = iter(["a", "b"])
        truncated = False
        with self.assertRaises(RuntimeError):
            maintain(stub, "main", "a")
        heads = iter(["a"])
        truncated = True
        with self.assertRaises(ValueError):
            maintain(stub, "main", "a")
