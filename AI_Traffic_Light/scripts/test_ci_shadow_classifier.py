"""CI01 advisory regression; temporary actual Git histories, no network."""
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
from ci_shadow_classifier import Change, FRONTEND, MANDATORY, VERSION, classify, diff, event_report, git
from run_offline_tests import discover_tests

DOC = "AI_Traffic_Light/docs/ROADMAP.md"
PAGE = FRONTEND + "src/pages/SimulationLabPage.tsx"
TEST = "AI_Traffic_Light/scripts/test_native_evaluation_api.py"


def write(repo, path, content):
    target = repo / path
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(content, encoding="utf-8")


def commit(repo, title):
    git(repo, "add", "-A")
    git(repo, "commit", "-m", title)
    return git(repo, "rev-parse", "HEAD").decode().strip()


def version(n, status):
    return f'export const PROJECT_VERSION = "{n}";\nexport const PROJECT_VERSION_LABEL = "{n} {status}";\n'


def main():
    available = discover_tests(Path(__file__).resolve().parent)
    assert MANDATORY <= set(available), sorted(MANDATORY - set(available))
    assert classify([Change(DOC)], available)["mode"] == "documentation"
    assert classify([Change(VERSION, literal_version=True), Change(DOC)], available)["mode"] == "release_metadata"
    assert classify([Change(VERSION)], available)["mode"] == "full"
    focus = classify([Change(PAGE)], available)
    assert focus["mode"] == "focused" and MANDATORY <= set(focus["proposed_tests"])
    assert {"browser", "native_core_compatibility"} <= set(focus["proposed_suites"])
    for path in (
        "AI_Traffic_Light/docs/AGENTS.md", "AI_Traffic_Light/docs/hidden.py",
        "AI_Traffic_Light/docs/CI_IMPROVEMENT_PLAN.md/evil.py", ".github/workflows/pc-studio-ci.yml",
        "AI_Traffic_Light/apps/pc-studio/backend/app/services/signal_rules.py",
        "AI_Traffic_Light/apps/pc-studio/backend/app/services/native_evaluation.py",
        "AI_Traffic_Light/apps/pc-studio/backend/app/services/camera_frames.py",
        "AI_Traffic_Light/apps/pc-studio/backend/app/services/inference.py",
        "AI_Traffic_Light/apps/pc-studio/backend/app/core/api_response.py",
        FRONTEND + "package-lock.json", FRONTEND + "src/api.ts",
        "AI_Traffic_Light/apps/pc-studio/backend/requirements.txt", TEST,
        "AI_Traffic_Light/apps/device-camera/src/main.cpp", "unknown",
    ):
        result = classify([Change(DOC), Change(path)], available)
        assert result["mode"] == "full" and set(result["proposed_tests"]) == set(available), path
    for changes in ([], [Change(DOC, "D", new_mode="000000")],
                    [Change(DOC, new_mode="120000")], [Change(DOC, new_mode="100755")],
                    [Change(PAGE), Change(TEST)], [Change(DOC), Change(DOC)]):
        assert classify(changes, available)["mode"] == "full"
    missing = classify([Change(DOC)], sorted(set(available) - {next(iter(MANDATORY))}))
    assert missing["mode"] == "full" and missing["missing_mandatory"]
    with TemporaryDirectory() as directory:
        repo = Path(directory) / "source"
        repo.mkdir()
        git(repo, "init", "-b", "base")
        git(repo, "config", "user.name", "CI01 fixture")
        git(repo, "config", "user.email", "ci01@example.invalid")
        git(repo, "config", "commit.gpgsign", "false")
        git(repo, "config", "core.autocrlf", "false")
        write(repo, DOC, "initial\n")
        write(repo, VERSION, version("0_6_3", "Stable"))
        base = commit(repo, "base")
        git(repo, "checkout", "-b", "candidate")
        write(repo, DOC, "candidate\n")
        write(repo, VERSION, version("0_6_4", "Candidate"))
        head = commit(repo, "candidate")
        assert classify(diff(repo, base, head), available)["mode"] == "release_metadata"
        payload = {"before": base, "after": head}
        verified = event_report(repo, "push", payload, head, available)
        assert verified["mode"] == "release_metadata" and verified["identity"]["verified"]
        assert event_report(repo, "push", {"before": "0"*40, "after": head}, head, available)["mode"] == "full"
        assert event_report(repo, "push", payload, base, available)["mode"] == "full"
        write(repo, "untracked", "unexpected")
        dirty = event_report(repo, "push", payload, head, available)
        assert dirty["mode"] == "full" and not dirty["identity"]["verified"]
        assert "unverified event/diff: dirty/untracked checkout" in dirty["reasons"]
        (repo / "untracked").unlink()
        git(repo, "checkout", "base")
        git(repo, "merge", "--no-ff", "candidate", "-m", "PR merge")
        merged = git(repo, "rev-parse", "HEAD").decode().strip()
        pr = {"pull_request": {"base": {"sha": base}, "head": {"sha": head}}}
        assert event_report(repo, "pull_request", pr, merged, available)["mode"] == "release_metadata"
        assert event_report(repo, "pull_request", pr, head, available)["mode"] == "full"
        write(repo, VERSION, version("0_6_4", "Stable") + "console.log('not metadata');\n")
        changed = commit(repo, "executable addition")
        assert classify(diff(repo, merged, changed), available)["mode"] == "full"
        git(repo, "mv", DOC, "renamed.md")
        renamed = commit(repo, "rename")
        assert classify(diff(repo, changed, renamed), available)["mode"] == "full"
        git(repo, "checkout", "-b", "divergent", base)
        write(repo, DOC, "divergent\n")
        divergent = commit(repo, "divergent")
        assert event_report(repo, "push", {"before": head, "after": divergent}, divergent, available)["mode"] == "full"
        shallow = Path(directory) / "shallow"
        subprocess.check_output(["git", "clone", "--depth", "1", repo.as_uri(), str(shallow)])
        assert event_report(shallow, "push", {"before": base, "after": divergent}, divergent, available)["mode"] == "full"
    print("[PASS] CI01 conservative selection, actual Git push/PR, mandatory inventory, unsafe diff and shallow/dirty fallback")


if __name__ == "__main__":
    main()
