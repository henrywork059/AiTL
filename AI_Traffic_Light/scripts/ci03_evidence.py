"""CI03 advisory evidence foundation. Never executes native/research jobs or grants reuse."""
from __future__ import annotations
import argparse
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import platform
import re
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[2]
INVENTORY = "AI_Traffic_Light/docs/CI03_NATIVE_INVENTORY.json"
SHA = re.compile(r"[0-9a-f]{40}")
TEXT = {".py", ".md", ".yml", ".yaml", ".ino", ".h", ".ini", ".cpp",
        ".json", ".txt", ".html", ".tsx", ".ts", ".css", ".cjs", ".mjs", ".ps1", ".svg"}
STATIC_BINARY = {
    "AI_Traffic_Light/apps/pc-studio/frontend/public/fonts/lato/Lato-Bold.woff2",
    "AI_Traffic_Light/apps/pc-studio/frontend/public/fonts/lato/Lato-Medium.woff2",
    "AI_Traffic_Light/apps/pc-studio/frontend/public/fonts/lato/Lato-Regular.woff2",
    "AI_Traffic_Light/apps/pc-studio/frontend/public/fonts/lato/Lato-Semibold.woff2",
}
# Inputs are source/config text plus four explicitly approved bundled font assets. Unknown data inputs are blocked,
# not silently omitted. Never retrieve external evidence or reserved captures.
MAX_BLOB = 2 * 1024 * 1024
MAX_TOTAL = 32 * 1024 * 1024


def git(repo: Path, *args: str, data: bytes | None = None) -> bytes:
    return subprocess.check_output(["git", "-C", str(repo), *args], input=data)


def canonical(value: object) -> bytes:
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=True,
                      allow_nan=False).encode("ascii")


def digest(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def source_path(path: str) -> bool:
    p = PurePosixPath(path)
    if p.is_absolute() or any(x in ("", ".", "..") for x in p.parts) or "\\" in path:
        return False
    if any(ord(c) < 32 for c in path):
        return False
    # Source references to the holdout are permitted, capture/data payloads are not.
    low = path.lower()
    if any(word in low for word in ("holdout", "reserved", "cohort")):
        if p.suffix.lower() not in {".py", ".md", ".yml", ".yaml"}:
            return False
    return p.suffix.lower() in TEXT or path in STATIC_BINARY or p.name in ("VERSION", ".gitignore")


def tree_entries(repo: Path, commit: str) -> tuple[str, list[dict]]:
    if not SHA.fullmatch(commit) or git(repo, "rev-parse", "--verify", commit + "^{commit}").decode().strip() != commit:
        raise ValueError("exact commit required")
    tree = git(repo, "rev-parse", commit + "^{tree}").decode().strip()
    raw = git(repo, "ls-tree", "-r", "-z", "--full-tree", "-l", commit)
    entries = []
    total = 0
    for item in raw.split(b"\0"):
        if not item:
            continue
        header, path_raw = item.split(b"\t", 1)
        mode, kind, oid, size = header.decode("ascii").split()
        path = path_raw.decode("utf-8", errors="strict")
        if kind != "blob" or mode not in ("100644", "100755") or not SHA.fullmatch(oid) or not source_path(path):
            raise ValueError("unsupported tracked input; qualification blocked: " + path)
        n = int(size)
        total += n
        if n < 0 or n > MAX_BLOB or total > MAX_TOTAL:
            raise ValueError("input size exceeds reviewed bounds")
        entries.append({"path": path, "mode": mode, "git_blob": oid, "size": n})
    if not entries or len({x["path"] for x in entries}) != len(entries):
        raise ValueError("empty or ambiguous tree")
    return tree, sorted(entries, key=lambda x: x["path"])


def fingerprint(repo: Path, commit: str) -> dict:
    tree, entries = tree_entries(repo, commit)
    # Batch all exact Git object IDs; use committed bytes, not checkout EOLs.
    raw = git(repo, "cat-file", "--batch",
              data=b"".join(x["git_blob"].encode("ascii") + b"\n" for x in entries))
    offset = 0
    for entry in entries:
        stop = raw.index(b"\n", offset)
        header = raw[offset:stop].decode("ascii").split()
        if header != [entry["git_blob"], "blob", str(entry["size"])]:
            raise ValueError("Git blob identity mismatch")
        start = stop + 1
        end = start + entry["size"]
        data = raw[start:end]
        if len(data) != entry["size"] or raw[end:end+1] != b"\n":
            raise ValueError("truncated Git blob")
        if entry["path"] not in STATIC_BINARY:
            if b"\0" in data:
                raise ValueError("binary input unsupported: " + entry["path"])
            try:
                data.decode("utf-8", errors="strict")
            except UnicodeDecodeError:
                try:
                    data.decode("cp1252", errors="strict")
                except UnicodeDecodeError as exc:
                    raise ValueError("unsupported text encoding: " + entry["path"]) from exc
        entry["sha256"] = digest(data)
        offset = end + 1
    if offset != len(raw):
        raise ValueError("unexpected Git batch output")
    return {"commit": commit, "tree": tree, "scope": "all-tracked-source-config-text-and-approved-static-fonts",
            "input_count": len(entries), "input_sha256": digest(canonical(entries)), "inputs": entries}


def inventory_check(repo: Path) -> dict:
    inventory = json.loads((repo / INVENTORY).read_text(encoding="utf-8"))
    if inventory["schema_version"] != 1:
        raise ValueError("inventory schema")
    workflow = (repo / inventory["workflow"]).read_text(encoding="utf-8")
    native = workflow.split("\n  prospective-verify:\n", 1)[0]
    labels = re.findall(r"^      - ((?:name|uses): .+)$", native, re.MULTILINE)
    rows = inventory["steps"]
    if labels != [r["label"] for r in rows]:
        raise ValueError("native inventory does not match workflow step order")
    seen = set()
    for row in rows:
        if row["id"] in seen or not set(row["dependencies"]) <= seen:
            raise ValueError("unknown or forward dependency")
        if row["retain_existing"] is not True or not set(row["scope"]) <= {"core", "compatibility", "research", "shared"}:
            raise ValueError("unsafe inventory scope")
        seen.add(row["id"])
    detectors = inventory["detector_workflows"]
    expected = {p.relative_to(repo).as_posix() for p in (repo / ".github/workflows").glob("native-detector-*.yml")}
    expected.add(".github/workflows/native-reference-detector.yml")
    if {d["path"] for d in detectors} != expected or len(detectors) != len(expected):
        raise ValueError("detector workflow inventory incomplete")
    for d in detectors:
        text = (repo / d["path"]).read_text(encoding="utf-8")
        if d["new_execution_authorized"] is not False or "  push:" not in text or "    paths:" not in text:
            raise ValueError("research trigger or authorization drift")
    return inventory


def research_decision(action: str, claimed_authorization: object = None) -> dict:
    # Candidate content, event inputs and manifests cannot authorize research.
    # Even a claimed approval is not trusted here. No action can execute via this layer.
    return {"action": action, "authorized": False, "reason": "research frozen; trusted approval not implemented",
            "holdout_access": False, "execution": "blocked"}


def observation(repo: Path, commit: str) -> dict:
    if git(repo, "rev-parse", "HEAD").decode().strip() != commit:
        raise ValueError("checkout mismatch")
    if git(repo, "status", "--porcelain", "-z", "--untracked-files=all"):
        raise ValueError("dirty checkout")
    inventory = inventory_check(repo)
    source = fingerprint(repo, commit)
    # These describe this observer only, not the environment of a native run.
    env = {"os": platform.system(), "arch": platform.machine(),
           "python": platform.python_version()}
    suites = {}
    for suite in ("core", "compatibility", "research"):
        steps = [r["id"] for r in inventory["steps"] if suite in r["scope"] or "shared" in r["scope"]]
        suites[suite] = {"steps": steps, "state": "not_run_by_observer",
                         "source_input_sha256": source["input_sha256"], "reuse_allowed": False,
                         "external_inputs": "unverified", "runtime_identity": "unverified",
                         "commands": "existing workflow; execution not attested",
                         "outputs": [], "verifier": "not independently qualified"}
    return {"schema_version": 1, "repository": os.environ.get("GITHUB_REPOSITORY", ""),
            "observer_run_id": os.environ.get("GITHUB_RUN_ID", ""),
            "observer_attempt": os.environ.get("GITHUB_RUN_ATTEMPT", ""),
            "observer_environment": env, "source": source, "suites": suites,
            "evidence_class": "advisory_input_observation", "trusted_provenance_verified": False,
            "release_authority": False, "reuse_allowed": False, "migration_authorized": False,
            "research": research_decision("all new exploratory work"),
            "limitations": inventory["limitations"]}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    report = observation(ROOT, os.environ.get("GITHUB_SHA", ""))
    args.output.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print("CI03 advisory input observation:", report["source"]["input_count"],
          report["source"]["input_sha256"], "reuse disabled; research blocked")


if __name__ == "__main__":
    main()
