"""CI03 provenance negative cases; fixtures are not real execution evidence."""
from copy import deepcopy
from datetime import datetime, timezone
import io
import json
from zipfile import ZipFile
from ci03_evidence import canonical, digest
from ci03_provenance import verify_observation, WORKFLOW, WORKFLOW_ID, REPOSITORY, REPO_ID, BRANCH

SHA = "a"*40
BLOB = "b"*40
NOW = datetime(2026, 1, 2, tzinfo=timezone.utc)


def fixture():
    entries = [{"path": WORKFLOW, "mode": "100644", "git_blob": BLOB, "size": 3,
                "sha256": digest(b"abc")}]
    source = {"commit": SHA, "tree": "c"*40, "input_count": 1,
              "scope": "all-tracked-source-config-text-and-approved-static-fonts", "inputs": entries,
              "input_sha256": digest(canonical(entries))}
    suite = {"state": "not_run_by_observer", "source_input_sha256": source["input_sha256"],
             "reuse_allowed": False, "outputs": [], "external_inputs": "unverified", "runtime_identity": "unverified"}
    report = {"schema_version": 1, "repository": REPOSITORY, "observer_run_id": "42",
              "observer_attempt": "1", "source": deepcopy(source),
              "evidence_class": "advisory_input_observation", "trusted_provenance_verified": False,
              "release_authority": False, "reuse_allowed": False, "migration_authorized": False,
              "research": {"authorized": False, "holdout_access": False, "execution": "blocked"},
              "suites": {k: deepcopy(suite) for k in ("core", "compatibility", "research")}}
    repo = {"id": REPO_ID, "full_name": REPOSITORY}
    run = {"id": 42, "run_attempt": 1, "status": "completed", "conclusion": "success",
           "head_sha": SHA, "head_branch": BRANCH, "event": "push", "path": WORKFLOW,
           "workflow_id": WORKFLOW_ID, "repository": repo, "head_repository": deepcopy(repo)}
    jobs = [{"id": i+1, "run_id": 42, "name": name, "status": "completed", "conclusion": "success",
             "started_at": "2026-01-01T00:00:00Z", "completed_at": "2026-01-01T00:02:00Z",
             "steps": [{"name": s, "status": "completed", "conclusion": "success"}
                       for s in ("CI03 advisory source input observation", "Run actions/upload-artifact@v4")]}
            for i, name in enumerate(("backend-frontend", "seeded-network", "checks", "ci01-shadow"))]
    artifact = {"id": 9, "name": "mesh-ci03-inputs", "expired": False,
                "created_at": "2026-01-01T00:01:00Z", "expires_at": "2026-01-10T00:00:00Z",
                "workflow_run": {"id": 42, "repository_id": REPO_ID, "head_repository_id": REPO_ID,
                                 "head_sha": SHA, "head_branch": BRANCH}}
    args = dict(run=run, jobs=jobs, artifact=artifact, source=source,
                expected_run=42, expected_attempt=1, expected_commit=SHA, approved_workflow_blob=BLOB, now=NOW)
    return args, report


def archive(report, extra=False):
    buf = io.BytesIO()
    with ZipFile(buf, "w") as z:
        z.writestr("mesh-ci03-inputs.json", json.dumps(report))
        if extra:
            z.writestr("../reserved-holdout.zip", "synthetic negative fixture")
    return buf.getvalue()


def bind(args, raw):
    args["artifact"].update(digest="sha256:" + digest(raw), size_in_bytes=len(raw))


def rejected(mutate, extra=False, corrupt=False):
    args, report = fixture()
    mutate(args, report)
    raw = archive(report, extra)
    bind(args, raw)
    if corrupt:
        raw = raw[:-1] + bytes([raw[-1] ^ 1])
    try:
        verify_observation(raw, **args)
    except (ValueError, KeyError, TypeError):
        return
    raise AssertionError("forged observation accepted")


def main():
    args, report = fixture()
    raw = archive(report)
    bind(args, raw)
    result = verify_observation(raw, **args)
    assert result["observation_verified"] and not result["reuse_allowed"]
    cases = [
        lambda a,r: a["run"].update(id=99),
        lambda a,r: a["run"].update(run_attempt=2),
        lambda a,r: a["run"].update(conclusion="cancelled"),
        lambda a,r: a["run"].update(head_sha="d"*40),
        lambda a,r: a["run"]["head_repository"].update(id=9),
        lambda a,r: a["run"].update(path="evil.yml"),
        lambda a,r: a["jobs"].pop(),
        lambda a,r: a["jobs"][0].update(conclusion="failure"),
        lambda a,r: a["jobs"][-1]["steps"][0].update(conclusion="skipped"),
        lambda a,r: a["artifact"].update(expired=True),
        lambda a,r: a["artifact"].update(expires_at="2026-01-01T00:00:00Z"),
        lambda a,r: a["artifact"]["workflow_run"].update(id=44),
        lambda a,r: a["artifact"].update(created_at="2026-01-01T00:03:00Z"),
        lambda a,r: a.update(approved_workflow_blob="d"*40),
        lambda a,r: r.update(observer_attempt="2"),
        lambda a,r: r.update(reuse_allowed=True),
        lambda a,r: r.update(release_authority=True),
        lambda a,r: r["research"].update(holdout_access=True),
        lambda a,r: r["suites"]["core"].update(runtime_identity="qualified"),
        lambda a,r: r["suites"]["research"].update(state="success"),
        lambda a,r: r["source"]["inputs"][0].update(sha256="e"*64),
        lambda a,r: a["source"].update(input_count=2),
    ]
    for case in cases:
        rejected(case)
    rejected(lambda a,r: None, extra=True)
    rejected(lambda a,r: None, corrupt=True)
    print(f"[PASS] CI03 provenance: valid advisory fixture and {len(cases)+2} rejected cases; no reuse authority")


if __name__ == "__main__":
    main()
