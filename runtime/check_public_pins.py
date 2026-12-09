"""Check public module entry files at their exact pinned commits; never access private repositories."""
import json
from pathlib import Path
import re
import urllib.request

registry = json.loads((Path(__file__).resolve().parent / "registry.json").read_text())
for name, module in registry["modules"].items():
    if module.get("private") or module["repository"] == "Agent-Brain":
        continue
    sha = module["commit"]
    if not re.fullmatch(r"[0-9a-f]{40}", sha):
        raise ValueError("invalid pin: " + name)
    if module["repository"] not in {"Agent-Code", "Agent-Research", "Agent-Review"}:
        raise ValueError("unrecognized public repository")
    entry = module["entry"]
    if entry != "PLAYBOOK.md":
        raise ValueError("unexpected public entry")
    url = "https://raw.githubusercontent.com/X3no-07/" + module["repository"] + "/" + sha + "/" + entry
    with urllib.request.urlopen(url, timeout=20) as response:
        if response.status != 200 or not response.read(1):
            raise RuntimeError("entry missing: " + name)
    print(name + ": pinned public entry reachable")
