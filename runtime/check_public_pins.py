"""Check public module entry files at their exact pinned commits; never access private repositories."""
import json
import sys
import urllib.error
import urllib.request
from pathlib import Path
import re

REGISTRY_PATH = Path(__file__).resolve().parent / "registry.json"


def check_pin(name, module, opener=None):
    """Fetch one pinned entry and validate its full body; return (ok, detail)."""
    if opener is None:
        opener = urllib.request.urlopen
    if module.get("private") or module["repository"] == "Agent-Brain":
        return None
    sha = module.get("commit")
    if not isinstance(sha, str) or not re.fullmatch(r"[0-9a-f]{40}", sha):
        raise ValueError("invalid pin: " + name)
    if module["repository"] not in {"Agent-Code", "Agent-Research", "Agent-Review"}:
        raise ValueError("unrecognized public repository")
    if module.get("entry") != "PLAYBOOK.md":
        raise ValueError("unexpected public entry")
    url = "https://raw.githubusercontent.com/X3no-07/" + module["repository"] + "/" + sha + "/PLAYBOOK.md"
    try:
        with opener(url, timeout=20) as response:
            if response.status != 200:
                raise RuntimeError("entry missing: " + name + " (HTTP " + str(response.status) + ")")
            body = response.read()
    except urllib.error.HTTPError as exc:
        raise RuntimeError("entry missing: " + name + " (HTTP " + str(exc.code) + ")") from exc
    except urllib.error.URLError as exc:
        raise RuntimeError("entry unreachable: " + name + " (" + str(exc.reason) + ")") from exc
    try:
        text = body.decode("utf-8")
    except UnicodeDecodeError:
        raise RuntimeError("entry is not valid UTF-8 text: " + name) from None
    first = next((line for line in text.splitlines() if line.strip()), "")
    if len(body) < 100 or not first.startswith("#"):
        raise RuntimeError("entry body is empty or not a Markdown manual: " + name)
    return name + ": pinned public entry reachable (" + str(len(body)) + " bytes)"


def main(argv=None):
    registry = json.loads(REGISTRY_PATH.read_text())
    try:
        for name, module in registry["modules"].items():
            detail = check_pin(name, module)
            if detail is not None:
                print(detail)
    except (ValueError, RuntimeError) as exc:
        print("Pin check failed: " + str(exc), file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
