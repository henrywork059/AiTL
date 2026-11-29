"""Bounded archive verification; run only with independently acquired GitHub metadata/source.

This verifies observations, not independent retrieval of every installed dependency.
Never use a candidate-supplied source/step list as an approval or reuse policy.
"""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
import io
import json
from pathlib import Path, PurePosixPath
import re
from zipfile import ZipFile

from ci03_evidence import canonical, digest
from ci03_native_runtime import OUTPUTS
from ci03_provenance import BRANCH, REPO_ID, REPOSITORY, HEX40, HEX64, require, unique_json, utc

WORKFLOW = ".github/workflows/sumo-evaluation-trial.yml"
WORKFLOW_ID = 431025413
ARTIFACT = "sumo-1.28.0-synthetic-evidence"
PHASES = ("native", "application", "final")
AUTH = ("reuse_allowed", "release_authority", "migration_authorized", "research_authorized", "holdout_access")
COHORT = "Freeze fresh unscored detector cohort (no model access)"
BLOCK = "Reserved cohort authorization — explicit BLOCK (not qualification)"
MAX_ARCHIVE = 64 * 1024 * 1024
MAX_UNPACKED = 256 * 1024 * 1024


def identity(data):
    return {"size": len(data), "sha256": digest(data)}


def parse(data):
    def reject(value):
        raise ValueError("Nonfinite JSON: " + value)
    return json.loads(data, object_pairs_hook=unique_json, parse_constant=reject)


def wheel_pins(text):
    result = {}
    for line in text.splitlines():
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        match = re.fullmatch(r"([a-z-]+)==1\.28\.0((?: --hash=sha256:[0-9a-f]{64})+)", line)
        require(match is not None and match[1] not in result, "unexpected native lock")
        result[match[1]] = set(re.findall(r"sha256:([0-9a-f]{64})", match[2]))
    require(set(result) == {"eclipse-sumo", "sumo-data", "traci", "sumolib", "libsumo"}, "native lock closure")
    return result


def verify_packages(report):
    block = report["packages"]
    rows = block["distributions"]
    require(rows and rows == sorted(rows, key=lambda p: (p["name"].lower(), p["version"])), "package ordering")
    require(len({p["name"].lower() for p in rows}) == len(rows), "ambiguous distributions")
    require(block["sha256"] == digest(canonical(rows)), "package digest")
    issues = 0
    for package in rows:
        require(package["files_sha256"] == digest(canonical(package["files"])), "package file manifest")
        for f in package["files"]:
            require(HEX64.fullmatch(f["sha256"]) and type(f["size"]) is int and f["size"] >= 0,
                    "invalid installed file identity")
        issues += len(package["issues"])
    require(block["record_issues"] == issues, "record issue mismatch")
    return issues


def verify_outputs(z, final, members):
    rows = final["outputs"]["files"]
    names = [r["path"] for r in rows]
    require(names == sorted(names) and len(set(names)) == len(names), "output manifest order or duplicate")
    require(set(names) == members, "output member set mismatch")
    require({PurePosixPath(n).parts[0] for n in names} == set(OUTPUTS), "output roots incomplete")
    require(final["outputs"]["sha256"] == digest(canonical(rows)), "output manifest digest")
    for r in rows:
        require(r == {"path": r["path"], **identity(z.read(r["path"]))}, "output bytes mismatch: " + r["path"])


def verify_runtime(archive, *, run, jobs, artifact, source, approved_workflow_blob, inventory, lock, now, prospective=False):
    commit = source["commit"]
    run_id = run["id"]
    require(HEX40.fullmatch(commit) and HEX40.fullmatch(approved_workflow_blob), "invalid source identity")
    require(run.get("head_sha") == commit and run.get("head_branch") == BRANCH and run.get("event") == "push"
            and run.get("workflow_id") == WORKFLOW_ID and run.get("path") == WORKFLOW
            and run.get("run_attempt") == 1
            and ((run.get("status") == "completed" and run.get("conclusion") == "failure")
                 or (prospective and run.get("status") == "in_progress" and run.get("conclusion") is None)),
            "unexpected run identity/status")
    for key in ("repository", "head_repository"):
        require(run[key]["id"] == REPO_ID and run[key]["full_name"] == REPOSITORY, "wrong repo")
    require(len(jobs) == 1, "native job count")
    job = jobs[0]
    require(job["name"] == "windows-smoke" and job["run_id"] == run_id
            and job["status"] == "completed" and job["conclusion"] == "failure", "native job status")
    require(job.get("head_sha", commit) == commit and job.get("run_attempt", 1) == 1, "job identity")
    steps = {s["name"]: s for s in job["steps"]}
    require(len(steps) == len(job["steps"]), "duplicate native step")
    require(inventory["workflow"] == WORKFLOW and inventory["job"] == job["name"], "reviewed inventory scope")
    for row in inventory["steps"]:
        label = row["label"]
        name = "Run " + label[6:] if label.startswith("uses: ") else label[6:]
        expected = "skipped" if name == COHORT else "failure" if name == BLOCK else "success"
        require(name in steps and steps[name]["status"] == "completed" and
                steps[name]["conclusion"] == expected, "unexpected step outcome: " + name)
    require({s["name"] for s in job["steps"] if s["conclusion"] == "failure"} == {BLOCK},
            "unexpected failed steps")
    require(artifact["name"] == ARTIFACT and artifact["expired"] is False, "artifact name/expiry")
    link = artifact["workflow_run"]
    require(link["id"] == run_id and link["head_sha"] == commit and link["head_branch"] == BRANCH
            and link["repository_id"] == REPO_ID and link["head_repository_id"] == REPO_ID, "artifact binding")
    require(utc(artifact["created_at"]) <= now < utc(artifact["expires_at"]), "artifact retention")
    # The caller must supply raw API job timestamps, not candidate-generated ones.
    require(utc(job["started_at"]) <= utc(artifact["created_at"]) <= utc(job["completed_at"]), "artifact job time")
    require(0 < len(archive) <= MAX_ARCHIVE and artifact["size_in_bytes"] == len(archive)
            and artifact["digest"] == "sha256:" + digest(archive), "archive bytes")
    entries = source["inputs"]
    require(source["input_count"] == len(entries) and entries == sorted(entries, key=lambda x: x["path"])
            and len({x["path"] for x in entries}) == len(entries)
            and source["input_sha256"] == digest(canonical(entries)) and HEX40.fullmatch(source["tree"]),
            "source fingerprint")
    workflow = [e for e in entries if e["path"] == WORKFLOW]
    require(len(workflow) == 1 and workflow[0]["git_blob"] == approved_workflow_blob, "unreviewed workflow")
    reports = {}
    phase_bytes = {}
    with ZipFile(io.BytesIO(archive)) as z:
        infos = z.infolist()
        names = {i.filename for i in infos}
        require(len(names) == len(infos) and sum(i.file_size for i in infos) <= MAX_UNPACKED, "archive bounds")
        phase_names = {"mesh-ci03-runtime/" + p + ".json" for p in PHASES}
        if prospective:
            phase_names |= {"mesh-ci03-runtime/process-observations.json", "mesh-ci03-runtime/prospective.json"}
        require(phase_names <= names, "missing runtime phases")
        for i in infos:
            n = i.filename
            path = PurePosixPath(n)
            require(not i.is_dir() and not path.is_absolute() and "\\" not in n and
                    not any(p in ("", ".", "..") for p in n.split("/")) and
                    not any(w in n.lower() for w in ("holdout", "unscored", "reserved-cohort")) and
                    (n in phase_names or path.parts[0] in OUTPUTS), "unapproved archive member")
        require(z.testzip() is None, "archive CRC")
        for p in PHASES:
            raw = z.read("mesh-ci03-runtime/" + p + ".json")
            phase_bytes[p] = raw
            report = parse(raw)
            reports[p] = report
            require(report["phase"] == p and report["schema_version"] == 1
                    and report["repository"] == REPOSITORY and report["job"] == job["name"]
                    and report["run_id"] == str(run_id) and report["attempt"] == "1"
                    and report["commit"] == commit and report["tree"] == source["tree"]
                    and all(report[k] is False for k in AUTH), "phase identity/authority")
            verify_packages(report)
        require(reports["native"]["source"] == source, "independently computed source differs")
        final = reports["final"]
        for p in ("native", "application"):
            require(final["prior_phase_files"][p] == identity(phase_bytes[p]), "phase digest")
            require(reports[p]["native"] == final["native"] and
                    reports[p]["environment"] == final["environment"], "runtime drift")
        require(final["application_package_drift"] ==
                (reports["application"]["packages"]["sha256"] != final["packages"]["sha256"]), "drift claim")
        verify_outputs(z, final, names - phase_names)
    pins = wheel_pins(lock)
    receipts = reports["native"]["pip_install"]["entries"]
    require(len(receipts) == len(pins) and {r["name"].lower() for r in receipts} == set(pins),
            "native wheel receipts incomplete")
    for r in receipts:
        require(r["version"] == "1.28.0" and r["scheme"] == "https" and
                r["archive_sha256"] in pins[r["name"].lower()], "wrong native wheel receipt")
    npm = final["browser_and_node"]["npm_installed"]
    require(npm["files"] and npm["sha256"] == digest(canonical(npm["files"])), "npm installed manifest")
    for field in (final["browser_and_node"]["node"], final["browser_and_node"]["edge"]["executable"],
                  final["browser_and_node"]["edge"]["dll"], final["browser_and_node"]["package_lock"]):
        require(HEX64.fullmatch(field["sha256"]) and field["size"] > 0, "runtime binary identity")
    return {"observations_verified": True, "source_commit": commit, "run_id": run_id, "artifact_id": artifact["id"],
            "artifact_sha256": digest(archive), "output_members": len(final["outputs"]["files"]),
            "native_pinned_wheel_receipts_verified": True,
            "installed_record_issues": {p: reports[p]["packages"]["record_issues"] for p in PHASES},
            "application_package_drift": final["application_package_drift"],
            "external_dependency_closure_verified": False, "independent_runtime_bytes_verified": False,
            **{k: False for k in AUTH},
            "limitations": "Verified observation consistency and native pinned wheel receipts, not independently attested loaded dependency bytes."}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("archive", "run", "jobs", "artifact", "source", "inventory", "lock"):
        p.add_argument("--" + name, type=Path, required=True)
    p.add_argument("--approved-workflow-blob", required=True)
    a = p.parse_args()
    values = {name: parse(getattr(a, name).read_bytes()) for name in
              ("run", "jobs", "artifact", "source", "inventory")}
    if isinstance(values["jobs"], dict):
        values["jobs"] = values["jobs"]["jobs"]
    result = verify_runtime(a.archive.read_bytes(), **values, lock=a.lock.read_text(encoding="utf-8"),
                            approved_workflow_blob=a.approved_workflow_blob, now=datetime.now(timezone.utc))
    print(json.dumps(result, sort_keys=True, indent=2))


if __name__ == "__main__":
    main()
