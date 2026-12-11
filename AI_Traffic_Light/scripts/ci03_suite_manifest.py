"""Conservative per-suite evidence manifests for the exact retained native run.

An index of verified observations, not a test replacement or reuse gate.
All source inputs and the whole shared output archive are deliberately bound
to each suite: individual output ownership has not been independently proven.
"""
from __future__ import annotations
import argparse
import base64
import json
from pathlib import Path
import re

from ci03_replay_toolchain import observed_toolchain, DENY, REPLAY_RUN, REPLAY_ARTIFACT, REPLAY_SHA
from ci03_replay_native_runtime import api, canonical, digest, require, RUN, ARTIFACT, ARCHIVE, COMMIT, SOURCE_DIGEST, TREE, WORKFLOW

INVENTORY_BLOB = "32e29287bcffc16e38ec08adc73eae8414c33d1a"
SUITES = ("core", "compatibility", "research")
EXPECTED_JOB = 141216213517
ADMIN = ("runtime_final", "artifact")
COHORT = "unscored"
BLOCK = "reserved_authorization"


def blob(oid):
    data = json.loads(api("git/blobs/"+oid))
    require(data["sha"] == oid and data["encoding"] == "base64", "source blob metadata")
    raw = base64.b64decode(data["content"])
    import hashlib
    require(hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest() == oid,
            "source blob bytes")
    return raw


def step_blocks(text):
    parts = re.split(r"(?m)(?=^      - (?:name|uses): )", text)[1:]
    return [(p.splitlines()[0][8:], p.rstrip()) for p in parts]


def build(inventory, workflow, jobs, source, reports, artifact):
    rows = inventory["steps"]
    require(inventory["workflow"] == ".github/workflows/sumo-evaluation-trial.yml"
            and inventory["job"] == "windows-smoke", "inventory identity")
    seen = {}
    blocks = step_blocks(workflow)
    require([x[0] for x in blocks] == [r["label"] for r in rows], "workflow/inventory labels")
    require(len(jobs) == 1 and jobs[0]["id"] == EXPECTED_JOB and jobs[0]["run_id"] == RUN
            and jobs[0]["name"] == "windows-smoke" and jobs[0]["status"] == "completed"
            and jobs[0]["conclusion"] == "failure", "native job identity")
    steps = {s["name"]: s for s in jobs[0]["steps"]}
    require(len(steps) == len(jobs[0]["steps"]), "duplicate job step")
    for row, (_, command) in zip(rows, blocks):
        key = row["id"]
        require(key not in seen and set(row["dependencies"]) <= set(seen)
                and row["retain_existing"] is True and bool(row["scope"])
                and set(row["scope"]) <= {"shared", *SUITES}, "invalid inventory dependency")
        label = row["label"]
        name = "Run "+label[6:] if label.startswith("uses: ") else label[6:]
        actual = steps[name]
        expected = "skipped" if key == COHORT else "failure" if key == BLOCK else "success"
        require(actual["status"] == "completed" and actual["conclusion"] == expected, "unexpected step result: "+key)
        seen[key] = {"id": key, "scope": row["scope"], "dependencies": row["dependencies"],
                     "command_yaml": command, "conclusion": actual["conclusion"]}
    require({s["name"] for s in steps.values() if s["conclusion"] == "failure"} ==
            {seen[BLOCK]["command_yaml"].splitlines()[0][14:]}, "unexpected failure")
    require(source["commit"] == COMMIT and source["tree"] == TREE
            and source["input_count"] == 701 and source["input_sha256"] == SOURCE_DIGEST
            and digest(canonical(source["inputs"])) == SOURCE_DIGEST, "source identity")
    require(artifact["id"] == ARTIFACT and artifact["digest"] == "sha256:"+ARCHIVE
            and artifact["expired"] is False and artifact["workflow_run"]["id"] == RUN,
            "shared artifact identity")
    for phase in ("native", "application", "final"):
        require(all(reports[phase][k] is False for k in DENY), "forged authority")
    manifests = {}
    for suite in SUITES:
        roots = {key for key, row in seen.items() if suite in row["scope"]}
        closure = set(roots)
        while True:
            expanded = closure | {dep for key in closure for dep in seen[key]["dependencies"]}
            if expanded == closure:
                break
            closure = expanded
        # Administrative observers/upload are separately recorded, not promoted
        # to executable dependencies merely because they share the same job.
        bound = [row for key, row in seen.items() if key in closure]
        manifest = {
            "schema_version": 1, "suite": suite, "source_commit": COMMIT, "source_tree": TREE,
            "input_scope": "conservative all tracked source/config inputs",
            "input_count": source["input_count"], "input_sha256": SOURCE_DIGEST,
            "step_roots": sorted(roots), "dependency_steps": bound,
            "dependency_graph_sha256": digest(canonical(bound)),
            "administrative_steps": [seen[k] for k in ADMIN],
            "settings_binding": "exact source/commands and shared output bytes; no separate seed/settings attestation",
            "runtime_observation": {"environment": reports["native"]["environment"],
                                    "native": reports["native"]["native"],
                                    "phase_package_manifests": {p: reports[p]["packages"]["sha256"] for p in reports},
                                    "browser_and_node": {k:v for k,v in reports["final"]["browser_and_node"].items()
                                                         if k != "npm_installed"},
                                    "npm_installed_sha256": reports["final"]["browser_and_node"]["npm_installed"]["sha256"]},
            "provenance": {"workflow_blob": WORKFLOW, "inventory_blob": INVENTORY_BLOB,
                           "run": RUN, "job": EXPECTED_JOB, "attempt": 1, "job_conclusion": "failure",
                           "independent_replay_run": REPLAY_RUN, "independent_replay_artifact": REPLAY_ARTIFACT,
                           "independent_replay_sha256": REPLAY_SHA},
            "outputs": {"scope": "shared entire non-reserved archive; no individual attribution",
                        "artifact_id": ARTIFACT, "sha256": ARCHIVE, "expires_at": artifact["expires_at"],
                        "manifest_sha256": reports["final"]["outputs"]["sha256"],
                        "member_count": len(reports["final"]["outputs"]["files"])},
            "evidence_class": "bounded historical observations, not qualification or reuse",
            "execution_state": "authorization_blocked" if any(r["conclusion"] != "success" for r in bound)
                               else "observed_steps_succeeded_in_blocked_job",
            "dependency_closure_verified": False, "historical_loaded_modules_verified": False,
            "qualification_pass": False, **{k: False for k in DENY},
            "limitations": ["Original full job blocked on reserved cohort; no full migration qualification.",
                            "Graph is conservative workflow inventory, not verified complete runtime dependencies.",
                            "OS, loaded DLL/driver and generated files remain unverified.",
                            "No security advisory reuse or evidence equivalence across commits."]}
        manifests[suite] = manifest
    return manifests


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--output", type=Path, required=True)
    args = p.parse_args()
    reports = observed_toolchain()
    source = reports["native"]["source"]
    inventory = json.loads(blob(INVENTORY_BLOB))
    workflow = blob(WORKFLOW).decode("utf-8")
    jobs = json.loads(api(f"actions/runs/{RUN}/attempts/1/jobs?per_page=100"))
    require(jobs["total_count"] == len(jobs["jobs"]) == 1, "job list completeness")
    artifact = json.loads(api(f"actions/artifacts/{ARTIFACT}"))
    manifests = build(inventory, workflow, jobs["jobs"], source, reports, artifact)
    args.output.write_bytes(canonical({"suites": manifests, "reuse_allowed": False,
                                       "qualification_pass": False})+b"\n")
    print("CI03 conservative native suite manifests generated; no qualification or reuse authority")


if __name__ == "__main__":
    main()
