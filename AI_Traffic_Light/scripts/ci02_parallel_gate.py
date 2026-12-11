"""CI02 blocking aggregate for the unchanged standard qualification scope."""
import os

def qualifies(event: str, backend_frontend: str, seeded: str) -> bool:
    # PR did not execute seeded experiments before CI02. Only that exact
    # event permits a skipped seeded arm; no other missing result can pass.
    return backend_frontend == "success" and (
        (event == "push" and seeded == "success")
        or (event == "pull_request" and seeded == "skipped")
    )

def main() -> int:
    event = os.environ.get("GITHUB_EVENT_NAME", "")
    combined = os.environ.get("MESH_BACKEND_FRONTEND", "")
    seeded = os.environ.get("MESH_SEEDED", "")
    passed = qualifies(event, combined, seeded)
    print("CI02 aggregate:", "PASS" if passed else "FAIL", "event:", event,
          "backend/frontend:", combined, "seeded:", seeded)
    return 0 if passed else 1

if __name__ == "__main__":
    raise SystemExit(main())
