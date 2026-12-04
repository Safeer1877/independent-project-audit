#!/usr/bin/env python3
"""Read-only audit evidence checks. Never execute commands from reports."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import sys

SCHEMA = Path(__file__).resolve().parents[1] / "references" / "findings-v1.1.schema.json"
MAX_FILE = 16 * 1024 * 1024


def fingerprint(identity):
    """Identity is a stable reviewer-selected anchor, not a semantic proof."""
    raw = json.dumps(identity, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()


def relative_parts(value, allow_dot=False):
    if allow_dot and value == ".":
        return []
    parts = value.split("/")
    if any(p in ("", ".", "..", ".git") for p in parts) or any(
        c in value for c in ("\\", ":")
    ) or any(ord(c) < 32 for c in value):
        raise ValueError("unsafe relative path")
    return parts


def local_path(root, value, directory=False):
    path = Path(root).resolve(strict=True)
    if not path.is_dir():
        raise ValueError("root is not a directory")
    for part in relative_parts(value, allow_dot=directory):
        path = path / part
        if path.is_symlink() or getattr(path, "is_junction", lambda: False)():
            raise ValueError("symlink/junction not allowed")
    resolved = path.resolve(strict=True)
    if not resolved.is_relative_to(Path(root).resolve(strict=True)):
        raise ValueError("path escapes root")
    if directory:
        if not resolved.is_dir():
            raise ValueError("not a directory")
    elif not resolved.is_file():
        raise ValueError("not a regular file")
    return resolved


def checked_bytes(root, path, digest):
    p = local_path(root, path)
    # Bound reads and avoid outputting file contents, which may be sensitive.
    with p.open("rb") as f:
        data = f.read(MAX_FILE + 1)
    if len(data) > MAX_FILE:
        raise ValueError("artifact exceeds 16 MiB limit")
    if hashlib.sha256(data).hexdigest() != digest:
        raise ValueError("SHA-256 mismatch")
    return data


def validate(report, project=None, evidence=None, check_files=True):
    """Return error strings. Shape/consistency is not truth or provenance."""
    try:
        import jsonschema
    except ImportError as exc:
        raise ValueError("jsonschema is required; install it explicitly") from exc
    schema = json.loads(SCHEMA.read_text(encoding="utf-8"))
    errs = list(jsonschema.Draft202012Validator(schema).iter_errors(report))
    if errs:
        return ["schema: " + "/".join(map(str, e.absolute_path)) + " (" + str(e.validator) + ")" for e in errs]
    errors = []
    if check_files and (project is None or evidence is None):
        return ["project and evidence roots required"]
    findings = report["findings"]
    ids = [f["id"] for f in findings] + [c["id"] for c in report["claims"]]
    if len(ids) != len(set(ids)):
        errors.append("duplicate finding/claim IDs")
    keys = [f["fingerprint"] for f in findings]
    if len(keys) != len(set(keys)):
        errors.append("duplicate finding fingerprints")
    index = {f["id"]: f for f in findings}
    stages = [v["stage"] for v in report["verdicts"]]
    if len(stages) != len(set(stages)):
        errors.append("duplicate readiness stages")

    def inspect(owner, item):
        try:
            if item["type"] == "source":
                relative_parts(item["path"])
                if item["snapshot"] != report["snapshot"]:
                    raise ValueError("source snapshot mismatch")
                if item["end_line"] < item["start_line"]:
                    raise ValueError("invalid line range")
                if check_files:
                    data = checked_bytes(project, item["path"], item["sha256"])
                    if item["end_line"] > len(data.decode("utf-8").splitlines()):
                        raise ValueError("source line range exceeds file")
            else:
                if report["execution"] == "source_only":
                    raise ValueError("runtime evidence in source-only report")
                relative_parts(item["artifact_path"])
                relative_parts(item["cwd"], allow_dot=True)
                if not item["argv"][0].strip():
                    raise ValueError("empty executable")
                if "probe_path" in item:
                    relative_parts(item["probe_path"])
                if check_files:
                    checked_bytes(evidence, item["artifact_path"], item["sha256"])
                    local_path(project if item["cwd_root"] == "project" else evidence, item["cwd"], directory=True)
                    if "probe_path" in item:
                        checked_bytes(evidence, item["probe_path"], item["probe_sha256"])
        except (OSError, ValueError, UnicodeError) as exc:
            # Do not echo arbitrary paths, raw errors or evidence contents.
            errors.append(owner + ": evidence invalid (" + (str(exc) if type(exc) is ValueError else type(exc).__name__) + ")")

    for i, f in enumerate(findings):
        owner = "finding[" + str(i) + "]"
        try:
            relative_parts(f["identity"]["path"])
        except ValueError:
            errors.append(owner + ": invalid identity path")
        if fingerprint(f["identity"]) != f["fingerprint"]:
            errors.append(owner + ": identity fingerprint mismatch")
        if "prior" in f and f["prior"]["fingerprint"] != f["fingerprint"]:
            errors.append(owner + ": prior fingerprint mismatch")
        if "prior" in f and f["prior"]["run_id"] == report["run_id"]:
            errors.append(owner + ": prior run must differ")
        for item in f["evidence"]:
            inspect(owner, item)
    for i, c in enumerate(report["claims"]):
        for item in c["evidence"]:
            inspect("claim[" + str(i) + "]", item)
    if report["execution"] == "source_only" and any(
        row["runtime"] == "runtime_verified" or row["source"] == "runtime_verified"
        for row in report["coverage"]
    ):
        errors.append("runtime coverage in source-only report")
    for v in report["verdicts"]:
        blockers = v["blocker_ids"]
        if any(b not in index or index[b]["resolution"] == "fixed" or index[b]["kind"] == "strength" for b in blockers):
            errors.append("invalid or resolved readiness blocker")
        if v["status"] == "ready":
            if blockers:
                errors.append("ready verdict has blockers")
            if not report["coverage"]:
                errors.append("ready verdict without coverage")
            if v["stage"] != "internal" and any(
                f["kind"] in ("confirmed_defect", "risk") and f["severity"] == "critical" and f["resolution"] != "fixed"
                for f in findings
            ):
                errors.append("external ready verdict with unresolved critical defect or risk")
    return errors


def compare(previous, current):
    """Compare stable IDs, never equate omission with repair."""
    if previous["run_id"] == current["run_id"]:
        raise ValueError("compare distinct runs")
    old = {f["fingerprint"]: f for f in previous["findings"]}
    new = {f["fingerprint"]: f for f in current["findings"]}
    result = []
    for key in sorted(old.keys() | new.keys()):
        a, b = old.get(key), new.get(key)
        linked = b is not None and b.get("prior") == {"run_id": previous["run_id"], "fingerprint": key}
        if a is None:
            status = "new_finding" if b["resolution"] != "fixed" else "unverified"
        elif b is None or not linked or b["resolution"] == "unverified":
            status = "unverified"
        elif b["resolution"] == "fixed" and b["kind"] == "confirmed_defect":
            # A changed observation with unchanged artifact bytes is not fresh evidence.
            old_hashes = {e["sha256"] for e in a["evidence"]}
            fresh = any(e["sha256"] not in old_hashes for e in b["evidence"])
            status = "reported_fixed" if a["kind"] == "confirmed_defect" and fresh else "unverified"
        elif b["kind"] == "confirmed_defect" and b["resolution"] == "open":
            status = "reported_regression" if a["resolution"] == "fixed" else "reported_persists"
        else:
            status = "unverified"
        result.append({"fingerprint": key, "previous_id": a["id"] if a else None,
                       "current_id": b["id"] if b else None, "status": status})
    return result


def reverify_plan(report):
    return [{"fingerprint": f["fingerprint"], "id": f["id"],
             "acceptance": f["next_step"], "prior_run": report["run_id"],
             "previous_evidence": f["evidence"], "status": "unverified"}
            for f in report["findings"] if f["kind"] == "confirmed_defect"]


def load(path):
    with open(path, "rb") as f:
        raw = f.read(MAX_FILE + 1)
    if len(raw) > MAX_FILE:
        raise ValueError("report exceeds 16 MiB limit")
    def unique(pairs):
        result = {}
        for key, value in pairs:
            if key in result:
                raise ValueError("duplicate JSON object key")
            result[key] = value
        return result
    def reject_constant(value):
        raise ValueError("non-JSON numeric constant")
    return json.loads(raw, object_pairs_hook=unique, parse_constant=reject_constant)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    p = sub.add_parser("fingerprint")
    for field in ("path", "symbol", "invariant_key"):
        p.add_argument(field)
    v = sub.add_parser("validate")
    v.add_argument("report")
    d = sub.add_parser("diff")
    d.add_argument("previous")
    d.add_argument("report")
    r = sub.add_parser("reverify")
    r.add_argument("report")
    for x in (v, d):
        x.add_argument("--project", required=True)
        x.add_argument("--evidence", required=True)
    args = parser.parse_args(argv)
    try:
        if args.command == "fingerprint":
            relative_parts(args.path)
            print(fingerprint({k: getattr(args, k) for k in ("path", "symbol", "invariant_key")}))
            return 0
        report = load(args.report)
        errors = validate(report, getattr(args, "project", None), getattr(args, "evidence", None),
                          check_files=args.command != "reverify")
        if errors:
            print("\n".join(errors), file=sys.stderr)
            return 1
        if args.command == "validate":
            print("PASS: shape, consistency and referenced file bytes checked; truth not established.")
        elif args.command == "diff":
            previous = load(args.previous)
            errors = validate(previous, check_files=False)
            if errors:
                print("\n".join(errors), file=sys.stderr)
                return 1
            print(json.dumps({"previous_artifacts_checked": False, "commands_executed": False,
                              "results": compare(previous, report)}, indent=2))
        else:
            print(json.dumps({"commands_executed": False, "previous_artifacts_checked": False,
                              "warning": "Review and isolate probes; never execute this plan automatically.",
                              "plan": reverify_plan(report)}, indent=2))
        return 0
    except (OSError, ValueError, RecursionError) as exc:
        print("Unable to process report: " + type(exc).__name__, file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
