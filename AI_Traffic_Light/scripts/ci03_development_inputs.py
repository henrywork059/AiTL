"""Validate only exact previously audited development artifacts; no download or research authority."""
import argparse
import json
import os
from urllib.request import Request, urlopen

REPO = "henrywork059/AiTL"
REPO_ID = 1293205103
BRANCH = "feature/interactive-3d-simulation"
# Run, artifact, name, archive SHA-256, run HEAD, workflow filename.
PINS = (
    (46102027837, 15245454146, "mesh-28c-development-captures", "86981ee46bfc982bcf064e59e7c64e7afabed2d203306160ec2a09a8f45a2a4e", "991fa7d382b19d59de871740146bc0e6770a2892", "native-detector-development.yml"),
    (46103963607, 15247571354, "mesh-28c-tiled-development", "3c9759f3b77dba00896bd92d6fe79646b1e1b42de7713e80a1ab24f614b6ac62", "a722ee1cd7a10201300a09cd6b86d7dd25580de7", "native-detector-tiles.yml"),
    (46106303166, 15247099750, "mesh-28c-reuse-development", "475dd335882173a65022a9c300d4a549601511653cb6cfa5dcbd7ebd27610082", "7d454868f03205bd0db7c04e811c7047a885ef0c", "native-detector-reuse.yml"),
    (46119691652, 15253197259, "mesh-28c-backend-development", "03b475ee1ba95b3602f6de7ec5afd262a1c98d6db4a560dfb5a418976286f1ed", "3ad2e73f708555f371ef1d2c5ce663c776af5f0d", "native-detector-profile.yml"),
)


def selected_pins(backend):
    if backend == "pytorch":
        return PINS[:3]
    if backend == "openvino":
        return PINS
    raise ValueError("Unapproved backend")


def verify(pin, run, listing):
    run_id, artifact_id, name, digest, head, filename = pin
    if (run.get("id") != run_id or run.get("head_sha") != head
            or run.get("head_branch") != BRANCH or run.get("event") != "push"
            or run.get("run_attempt") != 1 or run.get("status") != "completed"
            or run.get("conclusion") != "success"
            or run.get("path") != ".github/workflows/" + filename
            or run.get("repository", {}).get("id") != REPO_ID
            or run.get("head_repository", {}).get("id") != REPO_ID):
        raise ValueError("Pinned development run identity or status mismatch")
    matches = [a for a in listing.get("artifacts", []) if a.get("id") == artifact_id]
    if len(matches) != 1:
        raise ValueError("Pinned development artifact missing or ambiguous")
    a = matches[0]
    if (a.get("name") != name or a.get("digest") != "sha256:" + digest
            or a.get("expired") is not False or not isinstance(a.get("size_in_bytes"), int)
            or a["size_in_bytes"] <= 0):
        raise ValueError("Pinned development artifact identity, digest or expiry mismatch")
    link = a.get("workflow_run", {})
    if (link.get("id") != run_id or link.get("head_sha") != head
            or link.get("repository_id") != REPO_ID or link.get("head_repository_id") != REPO_ID
            or link.get("head_branch") != BRANCH):
        raise ValueError("Pinned development artifact source binding mismatch")


def api(path):
    token = os.environ.get("GH_TOKEN")
    if not token:
        raise RuntimeError("Read-only GitHub token required")
    url = "https://api.github.com/repos/" + REPO + "/actions/runs/" + path
    req = Request(url, headers={"Authorization": "Bearer " + token,
                                "Accept": "application/vnd.github+json",
                                "X-GitHub-Api-Version": "2022-11-28",
                                "User-Agent": "mesh-ci03-development-provenance"})
    with urlopen(req, timeout=20) as response:
        return json.load(response)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--backend", choices=("pytorch", "openvino"), required=True)
    args = p.parse_args()
    for pin in selected_pins(args.backend):
        run_id = str(pin[0])
        verify(pin, api(run_id), api(run_id + "/artifacts?per_page=100"))
    print("CI03 pinned development metadata verified; existing archive/member digest checks remain mandatory.")
    print("No reserved holdout access, research, reuse, release or migration authority granted.")


if __name__ == "__main__":
    main()
