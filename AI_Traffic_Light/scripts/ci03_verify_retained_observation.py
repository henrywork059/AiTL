"""One-time CI03 replay of a reviewed, exact advisory observation.

No research API, detector, holdout, or arbitrary artifact access. Read-only
GitHub CLI calls with fixed IDs; no token printed or stored in evidence.
"""
from __future__ import annotations
import argparse
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import subprocess
import sys

REPO = "henrywork059/AiTL"
COMMIT = "59ab19c20ced82ca44da1945ecf3a97fff0463b4"
TREE = "4f4f11e21167a4b82d4a1d6d3f92893c70cfcf23"
RUN = 46178036545
ARTIFACT = 15276462812
ARCHIVE_SHA = "dbd9c0483046184740ec175c05fa8a1843e3dc654f45196a2aa4c23a42fac04e"
WORKFLOW_BLOB = "fa17dd82ecf581743f0e75518c07dda3e588a737"
VERIFIER_BLOB = "0cc81bb4092992bc703dca9bd5f660c3fc36ec3c"
FINGERPRINT_BLOB = "7d00c409473268c4f02f8053444a7504c5175d65"
METADATA_SHA = "86f3bc29bfa37733e4aeb1cf4a4ce5d231f69d52520e955818822531a6c6cc9c"


def require(condition, message):
    if not condition:
        raise ValueError(message)


def git(root, *args):
    return subprocess.check_output(["git", "-C", str(root), *args]).decode("ascii").strip()


def api(path):
    return subprocess.check_output(["gh", "api", "--method", "GET", "-H",
                                    "X-GitHub-Api-Version: 2022-11-28", "repos/"+REPO+"/"+path])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    root = args.source.resolve()
    require(git(root, "rev-parse", "HEAD") == COMMIT and git(root, "rev-parse", "HEAD^{tree}") == TREE,
            "retained checkout mismatch")
    require(not git(root, "status", "--porcelain", "--untracked-files=all"), "dirty retained checkout")
    for name, oid in (("ci03_evidence.py", FINGERPRINT_BLOB), ("ci03_provenance.py", VERIFIER_BLOB)):
        path = root / "AI_Traffic_Light/scripts" / name
        require(git(root, "rev-parse", "HEAD:AI_Traffic_Light/scripts/"+name) == oid
                and git(root, "hash-object", str(path)) == oid, "reviewed verifier bytes mismatch")
    sys.path.insert(0, str(root / "AI_Traffic_Light/scripts"))
    from ci03_evidence import fingerprint, canonical, digest
    from ci03_provenance import verify_observation
    source = fingerprint(root, COMMIT)
    metadata = [{k:v for k,v in entry.items() if k != "sha256"} for entry in source["inputs"]]
    require(digest(canonical(metadata)) == METADATA_SHA and source["input_count"] == 692,
            "independent GitHub tree metadata mismatch")
    run = json.loads(api(f"actions/runs/{RUN}"))
    jobs = json.loads(api(f"actions/runs/{RUN}/attempts/1/jobs?per_page=100"))
    require(jobs["total_count"] == len(jobs["jobs"]) == 4, "job list incomplete")
    artifacts = json.loads(api(f"actions/runs/{RUN}/artifacts?per_page=100"))
    require(artifacts["total_count"] == len(artifacts["artifacts"]), "artifact list incomplete")
    matching = [a for a in artifacts["artifacts"] if a["id"] == ARTIFACT and a["name"] == "mesh-ci03-inputs"]
    require(len(matching) == 1, "expected observation unavailable")
    artifact = matching[0]
    require(artifact.get("digest") == "sha256:"+ARCHIVE_SHA, "retained digest changed")
    archive = api(f"actions/artifacts/{ARTIFACT}/zip")
    require(hashlib.sha256(archive).hexdigest() == ARCHIVE_SHA, "archive bytes mismatch")
    result = verify_observation(archive, run=run, jobs=jobs["jobs"], artifact=artifact,
                                source=source, expected_run=RUN, expected_attempt=1,
                                expected_commit=COMMIT, approved_workflow_blob=WORKFLOW_BLOB,
                                now=datetime.now(timezone.utc))
    result.update(independently_recomputed_inputs=source["input_count"],
                  source_input_sha256=source["input_sha256"], source_tree=TREE,
                  independent_tree_metadata_sha256=METADATA_SHA,
                  reviewed_verifier_blob=VERIFIER_BLOB,
                  reviewed_fingerprint_blob=FINGERPRINT_BLOB,
                  artifact_name=artifact["name"], artifact_expiry=artifact["expires_at"])
    args.output.write_text(json.dumps(result, indent=2, sort_keys=True)+"\n", encoding="utf-8")
    print("CI03 retained observation verification:", json.dumps(result, sort_keys=True))


if __name__ == "__main__":
    main()
