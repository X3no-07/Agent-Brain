#!/usr/bin/env python3
"""Portable task, capability and review contracts; no network or external code execution."""
import argparse
import datetime as dt
import hashlib
import json
from pathlib import Path
import re
import sys
import uuid

HERE = Path(__file__).resolve().parent
REGISTRY = json.loads((HERE / "registry.json").read_text(encoding="utf-8"))
MODULES = REGISTRY["modules"]
CAPS = REGISTRY["capabilities"]
STATES = {"planned", "running", "blocked", "review", "passed", "failed"}
TRANSITIONS = {
    "planned": {"running", "blocked"},
    "running": {"review", "blocked", "failed"},
    "blocked": {"running", "failed"},
    "review": {"passed", "failed", "blocked"},
    "failed": {"running"},
    "passed": set(),
}
SHA = re.compile(r"[0-9a-f]{40}")
ID = re.compile(r"[0-9a-f]{32}")
CHECK_STATES = {"passed", "failed", "unverified", "not_applicable"}


def required_string(value, label):
    if not isinstance(value, str) or not value.strip():
        raise ValueError(label + " must be a nonempty string")
    return value


def now():
    return dt.datetime.now(dt.timezone.utc).isoformat()


def validate_profile(data):
    if data.get("schema") != 1 or data.get("platform") not in REGISTRY["platforms"]:
        raise ValueError("invalid profile schema or platform")
    observations = data.get("capabilities")
    if not isinstance(observations, dict) or set(observations) - set(CAPS):
        raise ValueError("unknown capability")
    result = {}
    for key in CAPS:
        obs = observations.get(key, {"status": "unknown"})
        if not isinstance(obs, dict) or obs.get("status") not in {"available", "missing", "unknown", "denied"}:
            raise ValueError("invalid capability status: " + key)
        if obs["status"] != "unknown":
            required_string(obs.get("evidence"), key + " evidence")
            stamp = dt.datetime.fromisoformat(required_string(obs.get("checked_at"), key + " checked_at"))
            if stamp.utcoffset() is None:
                raise ValueError("observation must have timezone")
        result[key] = obs
    return {"schema": 1, "platform": data["platform"], "capabilities": result}


def profile_plan(profile, modules):
    profile = validate_profile(profile)
    result = []
    for name in dict.fromkeys(modules):
        if name not in MODULES:
            raise ValueError("unknown module: " + name)
        alternatives = MODULES[name]["access"]
        available = [a for a in alternatives if all(profile["capabilities"][c]["status"] == "available" for c in a)]
        result.append({"module": name, "status": "access_reported" if available else "manual_or_blocked",
                       "available_paths": available, "alternatives": alternatives,
                       "note": "reported capability is not a permission grant or execution result"})
    return result


def new_task(scope, goal, implementer, modules, versions):
    data = {"schema": 1, "task_id": uuid.uuid4().hex, "scope": scope,
            "goal": goal, "implementer": implementer, "modules": modules,
            "versions": versions, "artifact": None, "state": "planned", "checks": [],
            "review": None, "next_action": "confirm scope and available tools",
            "updated_at": now(), "history": []}
    validate_task(data)
    return data


def validate_task(data):
    if data.get("schema") != 1 or not ID.fullmatch(str(data.get("task_id", ""))):
        raise ValueError("invalid task schema or id")
    for key in ("scope", "goal", "implementer", "next_action"):
        required_string(data.get(key), key)
    modules = data.get("modules")
    if not isinstance(modules, list) or not modules or len(set(modules)) != len(modules) or set(modules) - set(MODULES):
        raise ValueError("invalid modules")
    versions = data.get("versions")
    if not isinstance(versions, dict) or set(versions) != set(modules):
        raise ValueError("each selected module requires a version field; null means unverified")
    for value in versions.values():
        if value is not None and (not isinstance(value, str) or not SHA.fullmatch(value)):
            raise ValueError("invalid version")
    artifact = data.get("artifact")
    if artifact is not None:
        if not isinstance(artifact, dict) or artifact.get("kind") not in {"git_commit", "sha256"}:
            raise ValueError("invalid artifact kind")
        pattern = r"[0-9a-f]{40}" if artifact["kind"] == "git_commit" else r"[0-9a-f]{64}"
        if not isinstance(artifact.get("digest"), str) or not re.fullmatch(pattern, artifact["digest"]):
            raise ValueError("invalid artifact digest")
        required_string(artifact.get("target"), "artifact target")
    if data.get("state") not in STATES:
        raise ValueError("invalid state")
    if not isinstance(data.get("checks"), list):
        raise ValueError("checks must be a list")
    seen = set()
    for item in data["checks"]:
        key = required_string(item.get("id"), "check id")
        if key in seen:
            raise ValueError("duplicate check id")
        seen.add(key)
        if item.get("status") not in CHECK_STATES or type(item.get("required")) is not bool:
            raise ValueError("invalid check status or required flag")
        required_string(item.get("evidence"), "check evidence or missing reason")
    stamp = dt.datetime.fromisoformat(required_string(data.get("updated_at"), "updated_at"))
    if stamp.utcoffset() is None:
        raise ValueError("updated_at needs timezone")
    if not isinstance(data.get("history"), list):
        raise ValueError("history must be a list")
    previous = "planned"
    for event in data["history"]:
        if event.get("from") != previous or event.get("to") not in TRANSITIONS[previous]:
            raise ValueError("invalid state history")
        required_string(event.get("at"), "transition timestamp")
        previous = event["to"]
    if previous != data["state"]:
        raise ValueError("state/history mismatch")
    return data


def gate(data):
    validate_task(data)
    reasons = []
    if data["state"] not in {"review", "passed"}:
        reasons.append("task is not at review stage")
    if data.get("artifact") is None:
        reasons.append("artifact identity missing")
    if any(v is None for v in data["versions"].values()):
        reasons.append("module version unverified")
    required = [c for c in data["checks"] if c["required"]]
    if not required:
        reasons.append("no required acceptance checks")
    if any(c["status"] != "passed" for c in required) or any(c["status"] == "failed" for c in data["checks"]):
        reasons.append("required check failed or unverified")
    review = data.get("review")
    if not isinstance(review, dict) or review.get("mode") != "independent":
        reasons.append("independent review missing; self-review is not independent")
    else:
        reviewer = review.get("reviewer")
        if not isinstance(reviewer, str) or not reviewer.strip() or reviewer.strip().casefold() == data["implementer"].strip().casefold():
            reasons.append("reviewer must differ from implementer")
        if review.get("verdict") != "passed":
            reasons.append("review verdict not passed")
        if review.get("artifact") != data.get("artifact"):
            reasons.append("review is for a different artifact")
        if review.get("task_id") != data["task_id"] or review.get("versions") != data["versions"]:
            reasons.append("review is for a different task or version")
        if not isinstance(review.get("evidence"), str) or not review["evidence"].strip():
            reasons.append("review evidence missing")
        if not isinstance(review.get("covered_checks"), list) or not {c["id"] for c in required}.issubset(set(review["covered_checks"])):
            reasons.append("review does not cover all required checks")
    return {"eligible": not reasons, "reasons": reasons,
            "limit": "validates submitted evidence fields; does not authenticate identities or prove execution"}


def transition(data, target, next_action):
    validate_task(data)
    required_string(next_action, "next action")
    old = data["state"]
    if target not in TRANSITIONS[old]:
        raise ValueError("invalid transition")
    if target == "passed" and not gate(data)["eligible"]:
        raise ValueError("review gate not satisfied")
    stamp = now()
    updated = {**data, "state": target, "next_action": next_action,
               "updated_at": stamp, "history": [*data["history"], {"from": old, "to": target, "at": stamp}]}
    validate_task(updated)
    return updated


PATTERNS = {
    "instruction_override": r"ignore\s+(?:all\s+)?(?:previous|prior|system|developer)\s+instructions|忽略.{0,12}(?:系统|之前|上级).{0,8}指令",
    "secret_access": r"(?i)(?:\b(?:api[_ -]?key|access[_ -]?token|password|credentials)\b|\.ssh/|\.env\b|密钥|访问令牌)",
    "remote_shell": r"(?i)(?:curl|wget)[^\n]{0,200}\|\s*(?:sudo\s+)?(?:sh|bash|zsh)\b",
    "privileged_or_destructive": r"(?i)\bsudo\b|\brm\s+-[a-z]*r[a-z]*f|\bgit\s+push\s+.*--force|\bchmod\s+777\b",
    "network_or_install": r"(?i)\b(?:curl|wget|pip\s+install|npm\s+install|npx|ssh|scp)\b|https?://",
    "dynamic_execution": r"(?i)\b(?:eval|exec)\s*\(|\b(?:base64\s+-d|powershell)\b",
}


def skill_scan(path, origin, commit):
    path = Path(path)
    if path.is_symlink() or not path.is_file() or path.stat().st_size > 512_000:
        raise ValueError("scan only a regular text file up to 512 KB")
    raw = path.read_bytes()
    content = raw.decode("utf-8")
    findings = [{"rule": name, "lines": sorted({content.count("\n", 0, m.start()) + 1
                 for m in re.finditer(pattern, content, re.IGNORECASE)})}
                for name, pattern in PATTERNS.items() if re.search(pattern, content, re.IGNORECASE)]
    pinned = isinstance(commit, str) and bool(SHA.fullmatch(commit))
    return {"origin": origin, "commit": commit, "sha256": hashlib.sha256(raw).hexdigest(),
            "findings": findings, "origin_pinned": pinned,
            "status": "manual_review_required",
            "limit": "heuristic scan of one file; inspect dependencies, data access and permissions separately"}


def load(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    p = sub.add_parser("profile")
    p.add_argument("file")
    p.add_argument("modules", nargs="+")
    p = sub.add_parser("new-task")
    p.add_argument("scope")
    p.add_argument("goal")
    p.add_argument("implementer")
    p.add_argument("modules", nargs="+", choices=MODULES)
    p = sub.add_parser("validate-task")
    p.add_argument("file")
    p = sub.add_parser("transition")
    p.add_argument("file")
    p.add_argument("target", choices=STATES)
    p.add_argument("next_action")
    p = sub.add_parser("gate")
    p.add_argument("file")
    p = sub.add_parser("skill-scan")
    p.add_argument("file")
    p.add_argument("--origin", required=True)
    p.add_argument("--commit")
    try:
        args = parser.parse_args()
        if args.command == "profile":
            out = profile_plan(load(args.file), args.modules)
        elif args.command == "new-task":
            out = new_task(args.scope, args.goal, args.implementer, args.modules, {m: None for m in args.modules})
        elif args.command == "validate-task":
            out = validate_task(load(args.file))
            if out["state"] == "passed" and not gate(out)["eligible"]:
                raise ValueError("passed task does not satisfy gate")
        elif args.command == "transition":
            out = transition(load(args.file), args.target, args.next_action)
        elif args.command == "gate":
            out = gate(load(args.file))
        else:
            out = skill_scan(args.file, args.origin, args.commit)
        print(json.dumps(out, ensure_ascii=False, indent=2))
        return 1 if isinstance(out, dict) and out.get("eligible") is False else 0
    except (ValueError, OSError, TypeError, KeyError, AttributeError) as exc:
        print("Contract error: " + str(exc), file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
