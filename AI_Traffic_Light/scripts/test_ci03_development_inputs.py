"""Synthetic metadata checks; no network, actual captures or model access."""
import copy
from ci03_development_inputs import PINS, BRANCH, REPO_ID, selected_pins, verify


def fixture(pin):
    run_id, artifact_id, name, digest, head, filename = pin
    run = dict(id=run_id, head_sha=head, head_branch=BRANCH, event="push",
               run_attempt=1, status="completed", conclusion="success",
               path=".github/workflows/" + filename,
               repository={"id": REPO_ID}, head_repository={"id": REPO_ID})
    artifact = dict(id=artifact_id, name=name, digest="sha256:" + digest,
                    expired=False, size_in_bytes=1,
                    workflow_run=dict(id=run_id, head_sha=head, head_branch=BRANCH,
                                      repository_id=REPO_ID, head_repository_id=REPO_ID))
    return run, {"artifacts": [artifact]}


def main():
    assert len(selected_pins("pytorch")) == 3 and len(selected_pins("openvino")) == 4
    for pin in PINS:
        run, listing = fixture(pin)
        verify(pin, run, listing)
        for key, value in (("id", 0), ("head_sha", "wrong"), ("head_branch", "main"),
                           ("event", "pull_request"), ("run_attempt", 2),
                           ("status", "in_progress"), ("conclusion", "failure"),
                           ("path", "wrong"), ("repository", {"id": 0}),
                           ("head_repository", {"id": 0})):
            bad = {**run, key: value}
            try:
                verify(pin, bad, listing)
            except ValueError:
                pass
            else:
                raise AssertionError(key)
        for key, value in (("id", 0), ("name", "reserved"), ("digest", "wrong"),
                           ("expired", True), ("size_in_bytes", 0), ("workflow_run", {})):
            bad = copy.deepcopy(listing)
            bad["artifacts"][0][key] = value
            try:
                verify(pin, run, bad)
            except ValueError:
                pass
            else:
                raise AssertionError(key)
        for bad in ({"artifacts": []}, {"artifacts": listing["artifacts"] * 2}):
            try:
                verify(pin, run, bad)
            except ValueError:
                pass
            else:
                raise AssertionError("Missing or duplicate metadata admitted")
    try:
        selected_pins("holdout")
    except ValueError:
        pass
    else:
        raise AssertionError("Unapproved backend admitted")
    print("[PASS] CI03 exact development-only metadata admission and adversarial checks")


if __name__ == "__main__":
    main()
