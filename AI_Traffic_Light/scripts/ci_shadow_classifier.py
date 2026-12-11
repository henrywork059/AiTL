"""CI01 advisory classifier; never selects, skips or authorizes actual CI."""
from __future__ import annotations
import argparse
from dataclasses import dataclass
import json
import os
from pathlib import Path
import re
import subprocess

from run_offline_tests import discover_tests
from select_changed_tests import select, P, FRONTEND

ROOT = Path(__file__).resolve().parents[2]
VERSION = FRONTEND + "src/constants/projectVersion.ts"
DOCS = frozenset(P + x for x in (
    "VERSION", "CHANGELOG.md", "docs/START_HERE.md", "docs/LOCAL_TESTING.md",
    "docs/TEST_READY_CHECKLIST.md", "docs/ROADMAP.md", "docs/CI_IMPROVEMENT_PLAN.md",
    "docs/DOCUMENTATION_MAP.md", "docs/CI01_SAFETY_INVENTORY.md"))
PATCH_DOC = re.compile(r"AI_Traffic_Light/docs/PATCH_[0-9]+_[0-9]+_[0-9]+\.md")
VERSION_TEXT = re.compile(
    rb'export const PROJECT_VERSION = "([0-9]+_[0-9]+_[0-9]+)";\r?\n'
    rb'export const PROJECT_VERSION_LABEL = "\1 (Candidate|Stable)";\r?\n?')
SHA = re.compile(r"[0-9a-f]{40}")
SAFETY = {
    "conflict_ownership": ("test_v0514_network_conflicts.py", "test_network_policy_arbiter.py",
                           "test_v0511_crosswalk_signals.py", "test_sumo_shadow_runtime.py"),
    "clearance_pedestrians": ("test_v0550_signal_stale_fallback.py", "test_pedestrian_aware_network_simulation.py"),
    "fresh_emergency_observations": ("test_v0551_emergency_interlocks.py", "test_v0559_observation_identity.py",
                                     "test_v0548_observation_invalidation.py"),
    "disconnect_rollback": ("test_v0522_network_disconnect.py", "test_native_evaluation_api.py"),
    "fake_only_authority": ("test_fake_junction_demo.py", "test_v0556_bench_output.py",
                            "test_v0557_bench_lighting.py", "test_v0558_bench_speaker.py"),
    "persistence_provenance": ("test_atomic_json_store.py", "test_decision_evidence_network_simulation.py",
                              "test_v0575_workflow_guards.py"),
}
MANDATORY = frozenset(t for ts in SAFETY.values() for t in ts)
# Narrow advisory focus only for reviewed page ownership; shared dependencies
# and other executable paths remain full until dependency closure is proven.
PAGES = {
    FRONTEND + "src/pages/SimulationLabPage.tsx": ("simulation", "experiment", "native"),
    FRONTEND + "src/pages/JunctionNetworkPage.tsx": ("junction", "network", "intersection"),
}
BROAD = {"structure", "backend_offline", "frontend_build_security",
         "browser", "native_core_compatibility", "seeded_network"}
HISTORY = (
    ("28D functional", "7195b306dc3d8a2bc4107b448ce8a5584eb1538b",
     "ffba4c56aa70ad0b747fcb1335206dc7cb9eed03", "full"),
    ("28D candidate", "ffba4c56aa70ad0b747fcb1335206dc7cb9eed03",
     "6046a8e7d15b9a17cf78f98181e1cc42fd9efd49", "release_metadata"),
    ("28D promotion", "a590b4c94a1b0fdea932abef1f97a662da8565a6",
     "d1d0c3366edda18ab8bbdb3d52c1d4b94dbc2d4c", "release_metadata"),
    ("CI plan", "d1d0c3366edda18ab8bbdb3d52c1d4b94dbc2d4c",
     "a6667e8547a6769d234bf26a847f34fabcf0fb8a", "documentation"),
)


@dataclass(frozen=True)
class Change:
    path: str
    status: str = "M"
    old_mode: str = "100644"
    new_mode: str = "100644"
    literal_version: bool = False


def regular(c: Change) -> bool:
    return ((c.status == "M" and c.old_mode == c.new_mode == "100644")
            or (c.status == "A" and c.old_mode == "000000" and c.new_mode == "100644"))


def classify(changes: list[Change], available: list[str], problem: str = "") -> dict:
    paths = sorted({c.path for c in changes})
    present = set(available)
    missing = sorted(MANDATORY - present)
    executable = [c for c in changes if c.path not in DOCS and not PATCH_DOC.fullmatch(c.path)]
    mode, reasons = "full", []
    if problem:
        reasons.append(problem)
    if missing:
        reasons.append("mandatory tests missing from discovery")
    if not changes:
        reasons.append("no verified changes")
    if any(not regular(c) for c in changes) or len(paths) != len(changes):
        reasons.append("deletion, rename, mode change or ambiguous entry")
    if not reasons:
        if not executable:
            mode = "documentation"
        elif len(executable) == 1 and executable[0].path == VERSION and executable[0].literal_version:
            mode = "release_metadata"
        elif all(c.path in PAGES and c.status == "M" for c in executable):
            mode = "focused"
        else:
            reasons.append("unreviewed/shared/CI/test/dependency or mixed executable inputs")
    legacy = select(paths, available)
    suites = set(BROAD)
    if mode == "focused":
        selected = set(legacy["tests"]) | MANDATORY
        for c in executable:
            selected.update(t for t in available if any(word in t for word in PAGES[c.path]))
    elif mode == "full":
        selected = present
    elif mode == "release_metadata":
        selected = MANDATORY
        suites = {"structure", "backend_offline", "frontend_build_security", "version_smoke"}
    else:
        selected = set()
        suites = {"structure"}
    return {"mode": mode, "paths": paths, "reasons": reasons,
            "mandatory_inventory": sorted(MANDATORY), "missing_mandatory": missing,
            "proposed_tests": sorted(selected & present), "proposed_suites": sorted(suites),
            "existing_selector": legacy, "research": "not authorized; mandatory migration gates remain",
            "shadow_only": True, "release_authority": False}


def git(repo: Path, *args: str) -> bytes:
    return subprocess.check_output(["git", "-C", str(repo), *args], stderr=subprocess.PIPE)


def exact(repo: Path, sha: str) -> None:
    if not SHA.fullmatch(sha) or git(repo, "rev-parse", "--verify", sha + "^{commit}").decode().strip() != sha:
        raise ValueError("invalid full commit SHA")


def ancestor(repo: Path, base: str, head: str) -> None:
    exact(repo, base)
    exact(repo, head)
    git(repo, "merge-base", "--is-ancestor", base, head)


def literal(repo: Path, base: str, head: str) -> bool:
    try:
        a, b = (git(repo, "show", sha + ":" + VERSION) for sha in (base, head))
        return a != b and bool(VERSION_TEXT.fullmatch(a) and VERSION_TEXT.fullmatch(b))
    except subprocess.CalledProcessError:
        return False


def diff(repo: Path, base: str, head: str) -> list[Change]:
    exact(repo, base)
    exact(repo, head)
    raw = git(repo, "diff", "--raw", "-z", "--no-renames", "--no-abbrev", base, head, "--")
    if not raw:
        return []
    fields = raw.split(b"\0")
    if fields.pop() != b"" or len(fields) % 2:
        raise ValueError("invalid raw diff")
    result = []
    for header, name in zip(fields[::2], fields[1::2]):
        old, new, _a, _b, status = header.decode("ascii").split()
        if not old.startswith(":"):
            raise ValueError("invalid raw mode")
        path = name.decode("utf-8", errors="strict")
        result.append(Change(path, status, old[1:], new,
                             path == VERSION and status == "M" and literal(repo, base, head)))
    return result


def event_report(repo: Path, event: str, payload: dict, expected: str, available: list[str]) -> dict:
    try:
        exact(repo, expected)
        checkout = git(repo, "rev-parse", "HEAD").decode().strip()
        if checkout != expected:
            raise ValueError("checkout identity")
        if git(repo, "rev-parse", "--is-shallow-repository").strip() != b"false":
            raise ValueError("shallow history")
        if git(repo, "status", "--porcelain", "-z", "--untracked-files=all"):
            raise ValueError("dirty/untracked checkout")
        if event == "push":
            base, head = payload["before"], payload["after"]
            if checkout != head:
                raise ValueError("push identity")
            ancestor(repo, base, head)
            changes = diff(repo, base, head)
        elif event == "pull_request":
            pr = payload["pull_request"]
            base, head = pr["base"]["sha"], pr["head"]["sha"]
            ancestor(repo, base, head)  # divergent base conservatively full
            parents = git(repo, "show", "-s", "--format=%P", checkout).decode().split()
            if parents != [base, head] or git(repo, "rev-parse", head + "^{tree}") != git(repo, "rev-parse", checkout + "^{tree}"):
                raise ValueError("PR merge identity")
            changes = diff(repo, base, checkout)
            if changes != diff(repo, base, head):
                raise ValueError("PR diff mismatch")
        else:
            raise ValueError("unsupported event")
        return {"identity": {"base": base, "head": head, "checkout": checkout, "verified": True},
                **classify(changes, available)}
    except (OSError, ValueError, KeyError, TypeError, AttributeError, subprocess.CalledProcessError) as err:
        # Only controlled diagnostic strings; never print event payload or Git stderr.
        known = ['checkout identity','shallow history','dirty/untracked checkout','push identity','PR merge identity','PR diff mismatch','unsupported event','invalid full commit SHA','invalid raw diff','invalid raw mode']
        reason = str(err) if isinstance(err, ValueError) and str(err) in known else type(err).__name__
        return {"identity": {"checkout_expected": expected, "verified": False},
                **classify([], available, "unverified event/diff: " + reason)}


def replay(repo: Path, available: list[str]) -> list[dict]:
    results = []
    for name, base, head, expected in HISTORY:
        ancestor(repo, base, head)
        report = classify(diff(repo, base, head), available)
        results.append({"case": name, "base": base, "head": head, "expected": expected,
                        "actual": report["mode"], "paths": report["paths"],
                        "mandatory_missing": report["missing_mandatory"]})
    return results


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--event", default=os.environ.get("GITHUB_EVENT_NAME", ""))
    parser.add_argument("--event-path", default=os.environ.get("GITHUB_EVENT_PATH", ""))
    parser.add_argument("--checkout", default=os.environ.get("GITHUB_SHA", ""))
    parser.add_argument("--standard-result", default="unknown")
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    available = discover_tests(Path(__file__).resolve().parent)
    try:
        payload = json.loads(Path(args.event_path).read_text(encoding="utf-8"))
        report = event_report(ROOT, args.event, payload, args.checkout, available)
    except (OSError, ValueError, TypeError) as err:
        report = classify([], available, "unreadable event: " + type(err).__name__)
    historical = replay(ROOT, available)
    report["live_event_verified"] = report.get("identity", {}).get("verified", False)
    report["observed_standard_job"] = args.standard_result
    report["standard_offline_discovered_count"] = len(available)
    report["proposed_subset_of_discovery"] = set(report["proposed_tests"]) <= set(available)
    report["mandatory_in_proposed"] = MANDATORY <= set(report["proposed_tests"])
    report["specialized_execution"] = "not inferred from standard job; existing triggers unchanged"
    report["historical_replay"] = historical
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps(report, sort_keys=True))
    count = sum(r["actual"] == r["expected"] and not r["mandatory_missing"] for r in historical)
    if os.environ.get("GITHUB_STEP_SUMMARY"):
        with Path(os.environ["GITHUB_STEP_SUMMARY"]).open("a", encoding="utf-8") as f:
            f.write("## CI01 advisory only\n\nExisting standard job: " +
                    ("success" if args.standard_result == "success" else "not successful") +
                    "\n\nProposed mode: " + report["mode"] + "\n\nHistorical replay: " +
                    str(count) + "/" + str(len(historical)) +
                    "\n\nNo CI job selected or skipped by this report.\n")
    return 0 if (args.standard_result == "success" and report["live_event_verified"]
                 and not report["missing_mandatory"]
                 and report["proposed_subset_of_discovery"]
                 and (report["mode"] == "documentation" or report["mandatory_in_proposed"])
                 and count == len(historical)) else 1


if __name__ == "__main__":
    raise SystemExit(main())
