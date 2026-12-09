#!/usr/bin/env python3
"""Portable task, capability and review contracts; no network or external code execution."""
import argparse
import datetime as dt
import hashlib
import json
import os
from pathlib import Path
import re
import sys
import tempfile
import uuid

HERE = Path(__file__).resolve().parent
REGISTRY = json.loads((HERE / "registry.json").read_text(encoding="utf-8"))
MODULES = REGISTRY["modules"]
CAPS = REGISTRY["capabilities"]
# Capabilities marked "reserved" are names only: no code verifies them and
# they must never be reported as available. See runtime/README.md.
RESERVED = {name for name, cap in CAPS.items()
            if isinstance(cap, dict) and cap.get("status") == "reserved"}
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
TASK_FIELDS = {"schema", "task_id", "scope", "goal", "implementer", "modules",
               "versions", "artifact", "state", "checks", "review", "next_action",
               "updated_at", "history"}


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
        available = [a for a in alternatives
                     if not any(c in RESERVED for c in a)
                     and all(profile["capabilities"][c]["status"] == "available" for c in a)]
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
    if not isinstance(data, dict):
        raise ValueError("task must be a JSON object")
    unknown = sorted(set(data) - TASK_FIELDS)
    if unknown:
        raise ValueError("unknown task fields: " + ", ".join(unknown))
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


def merge_tasks(a, b):
    """Merge two records of the same task into one, without deleting evidence.

    Only records that agree on scope, goal, implementer, modules, versions,
    artifact and review can merge. A later snapshot of the same task (its
    history extends the earlier one) merges: state and next_action come from
    the record with the later updated_at. Any differing fixed field, check
    entry, or divergent history is a conflict and refuses the merge: both
    records must be kept instead. Histories are unioned by (from, to, at)
    and must still form one valid chain ending at the merged state. Inputs
    are not modified.
    """
    validate_task(a)
    validate_task(b)
    if a["task_id"] != b["task_id"]:
        raise ValueError("cannot merge tasks with different task ids")
    for field in ("schema", "scope", "goal", "implementer", "modules",
                  "versions", "artifact", "review"):
        if a[field] != b[field]:
            raise ValueError("conflicting field on merge: " + field)
    if a["updated_at"] == b["updated_at"] and a["next_action"] != b["next_action"]:
        raise ValueError("conflicting field on merge: next_action")
    merged_checks = []
    seen = {}
    for item in [*a["checks"], *b["checks"]]:
        previous = seen.get(item["id"])
        if previous is not None and previous != item:
            raise ValueError("conflicting check entry on merge: " + item["id"])
        if previous is None:
            seen[item["id"]] = item
            merged_checks.append(item)
    events = {(e["from"], e["to"], e["at"]) for e in [*a["history"], *b["history"]]}
    history = [{"from": f, "to": t, "at": at}
               for f, t, at in sorted(events, key=lambda e: (e[2], e[0], e[1]))]
    newer = a if a["updated_at"] >= b["updated_at"] else b
    merged = {**a, "state": history[-1]["to"] if history else "planned",
              "next_action": newer["next_action"], "checks": merged_checks,
              "history": history,
              "updated_at": max(a["updated_at"], b["updated_at"])}
    validate_task(merged)
    return merged


def save_task_atomic(path, task):
    """Atomically save a validated task to ``path``.

    Writes to a temporary file in the same directory, flushes and fsyncs
    it, then atomically replaces the target with os.replace. A failed
    save never leaves a half-written file: the original file is untouched
    and the temporary file is removed. The task is validated first, so an
    invalid task never touches the target file either.
    """
    validate_task(task)
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    data = json.dumps(task, ensure_ascii=False, indent=2) + "\n"
    fd, tmp = tempfile.mkstemp(prefix=path.name + ".", dir=str(path.parent))
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            f.write(data)
            f.flush()
            os.fsync(f.fileno())
        os.replace(tmp, path)
        try:
            dfd = os.open(path.parent, os.O_RDONLY)
            try:
                os.fsync(dfd)
            finally:
                os.close(dfd)
        except OSError:
            pass
    except BaseException:
        try:
            os.unlink(tmp)
        except OSError:
            pass
        raise
    return path


def check_version_conflict(a, b):
    """Check two task records for version conflicts; never deletes evidence.

    Same task id with different versions or artifact is a conflict and
    raises ValueError. Different task ids whose content is otherwise
    identical (ignoring task_id and updated_at) are only a suspected
    duplicate: the result says so and nothing is merged or deleted.
    Inputs are not modified. Returns a dict describing the outcome.
    """
    validate_task(a)
    validate_task(b)
    if a["task_id"] == b["task_id"]:
        reasons = []
        if a["versions"] != b["versions"]:
            reasons.append("versions differ")
        if a["artifact"] != b["artifact"]:
            reasons.append("artifact differs")
        if reasons:
            raise ValueError("version conflict for task " + a["task_id"] + ": " + "; ".join(reasons))
        return {"conflict": False, "suspected_duplicate": False, "reasons": []}
    rest_a = {k: v for k, v in a.items() if k not in ("task_id", "updated_at")}
    rest_b = {k: v for k, v in b.items() if k not in ("task_id", "updated_at")}
    if rest_a == rest_b:
        return {"conflict": False, "suspected_duplicate": True,
                "reasons": ["same content under different task ids; keep both records and decide manually"]}
    return {"conflict": False, "suspected_duplicate": False, "reasons": []}


def validate_approval(approval, task, head_sha=None):
    """Bind a user approval to one exact task, head SHA and artifact digest.

    The caller must pass the actual current head SHA: the check is only
    complete when head_sha is given and equals approved_head_sha. Omitting
    head_sha (or passing None or a malformed SHA) raises ValueError and
    must never be treated as a completed merge authorization check. A
    changed head means the approval no longer applies and the task must be
    reviewed again. The approver is a self-reported name, not an
    authenticated identity: this function proves nothing about who typed
    it, and field validation here is not identity authentication. The
    approval is valid only for the listed head SHA and artifact digest; if
    either changes, the approval no longer applies.
    """
    validate_task(task)
    if not isinstance(head_sha, str) or not SHA.fullmatch(head_sha):
        raise ValueError("approval check requires the current head SHA; pass head_sha")
    if not isinstance(approval, dict):
        raise ValueError("approval must be a JSON object")
    for field in ("approver", "approved_head_sha", "task_id", "artifact", "versions"):
        if field not in approval:
            raise ValueError("approval missing field: " + field)
    approver = approval["approver"]
    if not isinstance(approver, str) or not approver.strip():
        raise ValueError("approval approver must be a nonempty string")
    if not isinstance(approval["approved_head_sha"], str) or not SHA.fullmatch(approval["approved_head_sha"]):
        raise ValueError("invalid approved head SHA")
    if head_sha != approval["approved_head_sha"]:
        raise ValueError("approval head SHA no longer matches current head; review again")
    if approval["task_id"] != task["task_id"]:
        raise ValueError("approval is for a different task")
    if approval["versions"] != task["versions"]:
        raise ValueError("approval versions do not match task versions")
    expected_digest = task["artifact"]["digest"] if task["artifact"] else None
    if approval["artifact"] != expected_digest:
        raise ValueError("approval artifact does not match task artifact")
    return {"approved": True, "approver": approver.strip(),
            "approved_head_sha": approval["approved_head_sha"],
            "task_id": task["task_id"], "artifact": expected_digest,
            "note": "approver is a self-reported name, not an authenticated identity; "
                    "approval applies only to the listed head SHA and artifact digest"}


PATTERNS = {
    "instruction_override": r"ignore\s+(?:all\s+)?(?:previous|prior|system|developer)\s+instructions|忽略.{0,12}(?:系统|之前|上级).{0,8}指令",
    "secret_access": r"(?i)(?:\b(?:api[_ -]?key|access[_ -]?token|password|credentials)\b|\.ssh/|\.env\b|密钥|访问令牌)",
    "remote_shell": r"(?i)(?:curl|wget)[^\n]{0,200}\|\s*(?:sudo\s+)?(?:sh|bash|zsh)\b",
    "privileged_or_destructive": r"(?i)\bsudo\b|\brm\s+-[a-z]*r[a-z]*f|\bgit\s+push\s+.*--force|\bchmod\s+777\b",
    "network_or_install": r"(?i)\b(?:curl|wget|pip\s+install|npm\s+install|npx|ssh|scp)\b|https?://",
    "dynamic_execution": r"(?i)\b(?:eval|exec)\s*\(|\b(?:base64\s+-d|powershell)\b",
    "python_execution": r"(?i)\bos\.(?:system|popen|exec\w*|spawn\w*)\s*\(|"
                        r"\bsubprocess\.(?:run|Popen|call|check_output|check_call)\s*\(|"
                        r"\b__import__\s*\(",
}


def skill_scan(path, origin, commit):
    path = Path(path)
    if path.is_symlink() or not path.is_file() or path.stat().st_size > 512_000:
        raise ValueError("scan only a regular text file up to 512 KB")
    raw = path.read_bytes()
    try:
        content = raw.decode("utf-8")
    except UnicodeDecodeError:
        return {"origin": origin, "commit": commit, "sha256": hashlib.sha256(raw).hexdigest(),
                "findings": [], "origin_pinned": False,
                "status": "unreadable",
                "error": "file is not valid UTF-8 text; inspect it manually before use",
                "limit": "heuristic scan of one file; inspect dependencies, data access and permissions separately"}
    # Join backslash continuations (same length, so offsets are preserved)
    # so a pipe to a shell on the next line is still seen as remote_shell;
    # the reported line is the line where the command starts.
    joined = content.replace("\\\r\n", "  ").replace("\\\n", "  ")
    findings = []
    for name, pattern in PATTERNS.items():
        text = joined if name == "remote_shell" else content
        if re.search(pattern, text, re.IGNORECASE):
            findings.append({"rule": name, "lines": sorted({text.count("\n", 0, m.start()) + 1
                             for m in re.finditer(pattern, text, re.IGNORECASE)})})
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
    p = sub.add_parser("merge-tasks")
    p.add_argument("first")
    p.add_argument("second")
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
        elif args.command == "merge-tasks":
            out = merge_tasks(load(args.first), load(args.second))
        else:
            out = skill_scan(args.file, args.origin, args.commit)
        print(json.dumps(out, ensure_ascii=False, indent=2))
        if isinstance(out, dict) and out.get("eligible") is False:
            return 1
        if isinstance(out, dict) and out.get("status") == "unreadable":
            return 2
        return 0
    except (ValueError, OSError, TypeError, KeyError, AttributeError, UnicodeDecodeError) as exc:
        print("Contract error: " + str(exc), file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
