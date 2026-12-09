#!/usr/bin/env python3
"""Local execution helpers; no model API, shell, auto-install or automatic pushes."""
import argparse
import datetime as dt
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import uuid

HERE = Path(__file__).resolve().parent
REGISTRY = json.loads((HERE / "registry.json").read_text(encoding="utf-8"))["modules"]
SHA = re.compile(r"[0-9a-f]{40}")
STATES = {"planned", "running", "passed", "failed", "blocked"}


def capabilities():
    # Presence is not proof of credentials, permissions or readiness.
    return {
        "python": {"status": "available", "version": sys.version.split()[0]},
        **{name: {"status": "detected" if shutil.which(name) else "missing"}
           for name in ("git", "node", "tesseract", "pdftoppm", "playwright")},
        "github_connector": {"status": "unknown"},
        "browser": {"status": "unknown"},
        "remote_write": {"status": "not_granted_by_runtime"},
    }


def read_lock(path):
    if path is None:
        return {}
    value = json.loads(Path(path).read_text(encoding="utf-8"))
    if not isinstance(value, dict):
        raise ValueError("lock must be a JSON object")
    for key, sha in value.items():
        if key not in REGISTRY or not isinstance(sha, str) or not SHA.fullmatch(sha):
            raise ValueError("invalid module or commit in lock")
    return value


def git(path, *args):
    result = subprocess.run(["git", "-C", str(path), *args], capture_output=True,
                            text=True, timeout=10, check=True)
    return result.stdout.strip()


def inspect_module(name, root, lock):
    module = REGISTRY[name]
    path = Path(root) / module["repository"]
    expected = lock.get(name, module.get("commit"))
    out = {"module": name, "repository": module["repository"],
           "entry": module["entry"], "expected_commit": expected}
    if not (path / module["entry"]).is_file():
        return {**out, "status": "missing"}
    if not shutil.which("git"):
        return {**out, "status": "unverified", "reason": "git missing"}
    try:
        if Path(git(path, "rev-parse", "--show-toplevel")).resolve() != path.resolve():
            return {**out, "status": "unverified", "reason": "not repository root"}
        actual = git(path, "rev-parse", "HEAD")
        remote = git(path, "remote", "get-url", "origin").lower().rstrip("/")
        slug = "x3no-07/" + module["repository"].lower()
        accepted = {prefix + slug + suffix
                    for prefix in ("https://github.com/", "git@github.com:", "ssh://git@github.com/")
                    for suffix in ("", ".git")}
        if remote not in accepted:
            return {**out, "status": "unverified", "reason": "unexpected origin"}
        dirty = bool(git(path, "status", "--porcelain", "--untracked-files=all"))
    except (OSError, subprocess.SubprocessError):
        return {**out, "status": "unverified", "reason": "git inspection failed"}
    out.update(actual_commit=actual, dirty=dirty)
    if dirty:
        return {**out, "status": "dirty"}
    if expected is None:
        return {**out, "status": "unpinned"}
    return {**out, "status": "ready" if actual == expected else "version_mismatch"}


def plan(modules, root, lock):
    names = list(dict.fromkeys(modules))
    return {"task_id": uuid.uuid4().hex, "state": "planned",
            "modules": [inspect_module(n, root, lock) for n in names],
            "note": "Modules are selected by the assistant/user; no semantic routing is claimed."}


def log_event(folder, task_id, module, state, **details):
    if state not in STATES:
        raise ValueError("invalid state")
    folder = Path(folder).expanduser()
    folder.mkdir(mode=0o700, parents=True, exist_ok=True)
    event_id = uuid.uuid4().hex
    event = {"event_id": event_id, "task_id": task_id, "module": module, "state": state,
             "at": dt.datetime.now(dt.timezone.utc).isoformat(), **details}
    # One file per event, no raw prompts, environment variables or process output.
    # The file name is the event id, so every event is uniquely traceable.
    path = folder / (event_id + ".json")
    with os.fdopen(os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600),
                   "w", encoding="utf-8") as f:
        json.dump(event, f, ensure_ascii=False)
        f.write("\n")
    return event


def run_check(name, root, lock, log_dir, approved=False, timeout=120):
    task = uuid.uuid4().hex
    module = REGISTRY[name]
    report = inspect_module(name, root, lock)
    log_event(log_dir, task, name, "planned")
    reason = None
    if not approved:
        reason = "explicit local execution approval required"
    elif report["status"] != "ready":
        reason = "module not ready: " + report["status"]
    elif not module.get("check"):
        reason = "no registered executable check"
    if reason:
        return log_event(log_dir, task, name, "blocked", reason=reason)
    log_event(log_dir, task, name, "running", commit=report["actual_commit"])
    path = Path(root) / module["repository"]
    command = [sys.executable, "-B", "-m", "unittest", "discover", "-s", module["check"], "-v"]
    try:
        result = subprocess.run(command, cwd=path, timeout=timeout)
        return log_event(log_dir, task, name,
                         "passed" if result.returncode == 0 else "failed",
                         exit_code=result.returncode)
    except subprocess.TimeoutExpired:
        return log_event(log_dir, task, name, "failed", reason="timeout")
    except OSError:
        return log_event(log_dir, task, name, "failed", reason="execution error")


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=HERE.parent.parent)
    parser.add_argument("--lock", type=Path)
    parser.add_argument("--log-dir", type=Path,
                        default=Path.home() / ".agent-runtime" / "events")
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("doctor")
    p = sub.add_parser("plan")
    p.add_argument("modules", nargs="+", choices=REGISTRY)
    c = sub.add_parser("run-check")
    c.add_argument("module", choices=REGISTRY)
    c.add_argument("--approve-local-execution", action="store_true")
    try:
        args = parser.parse_args(argv)
        lock = read_lock(args.lock)
        if args.command == "doctor":
            result = capabilities()
        elif args.command == "plan":
            result = plan(args.modules, args.root, lock)
        else:
            result = run_check(args.module, args.root, lock, args.log_dir,
                               args.approve_local_execution)
        print(json.dumps(result, ensure_ascii=False, indent=2))
        if result.get("state") in {"failed", "blocked"}:
            return 1
        if args.command == "plan" and any(m.get("status") != "ready" for m in result["modules"]):
            return 1
        return 0
    except (ValueError, OSError) as exc:
        print("Runtime error: " + str(exc), file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
