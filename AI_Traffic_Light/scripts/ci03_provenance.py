"""CI03 independent advisory observation verification; not a release or reuse gate.

Run from an independently reviewed verifier checkout. Metadata must be obtained
directly from GitHub by the caller, not from the artifact or candidate. The
function cannot establish the trustworthiness of caller-supplied metadata.
"""
from __future__ import annotations
from datetime import datetime, timezone
import hashlib
import io
import json
import re
from zipfile import ZipFile

from ci03_evidence import canonical, digest

REPOSITORY = "henrywork059/AiTL"
REPO_ID = 1293205103
WORKFLOW = ".github/workflows/pc-studio-ci.yml"
WORKFLOW_ID = 412332624
BRANCH = "feature/interactive-3d-simulation"
MAX_ARCHIVE = 4 * 1024 * 1024
MAX_REPORT = 8 * 1024 * 1024
HEX40 = re.compile(r"[0-9a-f]{40}")
HEX64 = re.compile(r"[0-9a-f]{64}")


def require(condition, message):
    if not condition:
        raise ValueError(message)


def unique_json(pairs):
    obj = {}
    for key, value in pairs:
        require(key not in obj, "duplicate JSON key")
        obj[key] = value
    return obj


def utc(value):
    date = datetime.fromisoformat(value.replace("Z", "+00:00"))
    require(date.tzinfo is not None, "naive timestamp")
    return date.astimezone(timezone.utc)


def verify_observation(archive: bytes, *, run: dict, jobs: list[dict],
                       artifact: dict, source: dict, expected_run: int,
                       expected_attempt: int, expected_commit: str,
                       approved_workflow_blob: str, now: datetime) -> dict:
    """Verify an observation only, using independent API records and source.

    First attempts only: GitHub artifact metadata is run-bound, not independently
    attempt-bound. Later attempts cannot be accepted by this limited verifier.
    source must be recomputed from independently retrieved exact Git objects.
    """
    require(expected_attempt == 1 and run.get("run_attempt") == 1, "attempt not independently bound")
    require(HEX40.fullmatch(expected_commit) and HEX40.fullmatch(approved_workflow_blob), "invalid SHA")
    require(run.get("id") == expected_run and run.get("head_sha") == expected_commit
            and run.get("head_branch") == BRANCH and run.get("event") == "push"
            and run.get("path") == WORKFLOW and run.get("workflow_id") == WORKFLOW_ID,
            "wrong run identity")
    for key in ("repository", "head_repository"):
        repo = run.get(key, {})
        require(repo.get("id") == REPO_ID and repo.get("full_name") == REPOSITORY, "wrong repository")
    require(run.get("status") == "completed" and run.get("conclusion") == "success", "run not successful")
    required_jobs = {"backend-frontend", "seeded-network", "checks", "ci01-shadow"}
    require(len(jobs) == len(required_jobs) and {j.get("name") for j in jobs} == required_jobs,
            "missing, extra or duplicate jobs")
    require(len({j.get("id") for j in jobs}) == len(jobs), "duplicate job ID")
    for job in jobs:
        require(type(job.get("id")) is int and job["id"] > 0
                and job.get("run_id") == expected_run and job.get("status") == "completed"
                and job.get("conclusion") == "success", "job not qualified")
        if "run_attempt" in job:
            require(job["run_attempt"] == 1, "wrong job attempt")
        if "head_sha" in job:
            require(job["head_sha"] == expected_commit, "wrong job SHA")
    shadow = next(j for j in jobs if j["name"] == "ci01-shadow")
    for name in ("CI03 advisory source input observation", "Run actions/upload-artifact@v4"):
        matches = [s for s in shadow.get("steps", []) if s.get("name") == name]
        require(bool(matches) and all(s.get("status") == "completed" and s.get("conclusion") == "success"
                                     for s in matches), "observer step not successful")
    require(artifact.get("name") == "mesh-ci03-inputs" and artifact.get("expired") is False,
            "wrong or expired artifact")
    require(type(artifact.get("id")) is int and artifact["id"] > 0, "artifact ID invalid")
    identity = artifact.get("workflow_run", {})
    require(identity.get("id") == expected_run and identity.get("repository_id") == REPO_ID
            and identity.get("head_repository_id") == REPO_ID and identity.get("head_sha") == expected_commit
            and identity.get("head_branch") == BRANCH, "artifact run identity mismatch")
    require(now.tzinfo is not None and utc(artifact["created_at"]) <= now < utc(artifact["expires_at"]),
            "artifact not current")
    require(utc(shadow["started_at"]) <= utc(artifact["created_at"]) <= utc(shadow["completed_at"]),
            "artifact outside observer job")
    require(0 < len(archive) <= MAX_ARCHIVE and artifact.get("size_in_bytes") == len(archive),
            "archive size mismatch")
    require(artifact.get("digest") == "sha256:" + digest(archive), "artifact digest mismatch")
    with ZipFile(io.BytesIO(archive)) as z:
        infos = z.infolist()
        require(len(infos) == 1 and infos[0].filename == "mesh-ci03-inputs.json"
                and not infos[0].is_dir() and 0 < infos[0].file_size <= MAX_REPORT, "unexpected artifact members")
        require(z.testzip() is None, "archive CRC mismatch")
        report = json.loads(z.read(infos[0]), object_pairs_hook=unique_json)
    require(report.get("schema_version") == 1 and report.get("repository") == REPOSITORY
            and report.get("observer_run_id") == str(expected_run)
            and report.get("observer_attempt") == str(expected_attempt), "report identity mismatch")
    require(source.get("commit") == expected_commit and HEX40.fullmatch(source.get("tree", "")),
            "independent source identity mismatch")
    entries = source.get("inputs", [])
    require(bool(entries) and source.get("input_count") == len(entries)
            and len({e["path"] for e in entries}) == len(entries)
            and entries == sorted(entries, key=lambda e: e["path"])
            and all(HEX40.fullmatch(e["git_blob"]) and HEX64.fullmatch(e["sha256"])
                    and e["mode"] in ("100644", "100755") for e in entries)
            and source.get("input_sha256") == digest(canonical(entries)), "source manifest not canonical")
    workflow = [e for e in entries if e["path"] == WORKFLOW]
    require(len(workflow) == 1 and workflow[0]["git_blob"] == approved_workflow_blob, "unreviewed workflow")
    require(report.get("source") == source, "source fingerprint mismatch")
    for key in ("trusted_provenance_verified", "release_authority", "reuse_allowed", "migration_authorized"):
        require(report.get(key) is False, "forged authority")
    require(report.get("evidence_class") == "advisory_input_observation", "wrong evidence class")
    research = report.get("research", {})
    require(research.get("authorized") is False and research.get("holdout_access") is False
            and research.get("execution") == "blocked", "research authorization forged")
    suites = report.get("suites", {})
    require(set(suites) == {"core", "compatibility", "research"}, "suite set mismatch")
    for suite in suites.values():
        require(suite.get("state") == "not_run_by_observer"
                and suite.get("source_input_sha256") == source["input_sha256"]
                and suite.get("reuse_allowed") is False and suite.get("outputs") == []
                and suite.get("external_inputs") == "unverified"
                and suite.get("runtime_identity") == "unverified", "unsubstantiated suite evidence")
    return {"observation_verified": True, "source_commit": expected_commit, "run_id": expected_run,
            "attempt": expected_attempt, "job_id": shadow["id"], "artifact_id": artifact["id"],
            "artifact_sha256": digest(archive), "reuse_allowed": False, "release_authority": False,
            "migration_authorized": False, "research_authorized": False,
            "limitations": "Only advisory observation verified; no native execution or external runtime evidence."}
