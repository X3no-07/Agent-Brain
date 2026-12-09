import importlib.util
import io
import json
import urllib.error
from pathlib import Path
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("check_public_pins", ROOT / "runtime" / "check_public_pins.py")
pins = importlib.util.module_from_spec(spec)
spec.loader.exec_module(pins)


class FakeResponse:
    def __init__(self, status, body):
        self.status = status
        self.body = body

    def read(self):
        return self.body

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        return False


class PinCheckTests(unittest.TestCase):
    def module(self, commit="a" * 40):
        return {"repository": "Agent-Code", "entry": "PLAYBOOK.md", "commit": commit}

    def test_full_body_required(self):
        body = "# Code manual\n" + "x" * 200
        with patch.object(pins.urllib.request, "urlopen",
                          return_value=FakeResponse(200, body.encode())) as opener:
            detail = pins.check_pin("code", self.module(), opener=opener)
        self.assertIn("code: pinned public entry reachable", detail)
        with patch.object(pins.urllib.request, "urlopen",
                          return_value=FakeResponse(200, b"#")) as opener:
            with self.assertRaises(RuntimeError):
                pins.check_pin("code", self.module(), opener=opener)

    def test_http_error_is_clean_runtime_error(self):
        error = urllib.error.HTTPError("http://x", 404, "Not Found", None, io.BytesIO())
        with patch.object(pins.urllib.request, "urlopen", side_effect=error) as opener:
            with self.assertRaises(RuntimeError) as ctx:
                pins.check_pin("code", self.module(), opener=opener)
        self.assertIn("404", str(ctx.exception))

    def test_invalid_pin_rejected(self):
        with self.assertRaises(ValueError):
            pins.check_pin("code", self.module(commit="main"))

    def test_main_reports_failure_without_traceback(self):
        registry = {"modules": {"code": self.module(commit="0" * 40)}}
        path = Path(__file__).resolve().parent / "tmp-registry.json"
        path.write_text(json.dumps(registry))
        error = urllib.error.HTTPError("http://x", 404, "Not Found", None, io.BytesIO())
        with patch.object(pins, "REGISTRY_PATH", path), \
             patch.object(pins.urllib.request, "urlopen", side_effect=error):
            self.assertEqual(pins.main(), 1)
        path.unlink()


if __name__ == "__main__":
    unittest.main()
