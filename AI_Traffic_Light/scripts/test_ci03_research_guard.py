"""CI03 research pre-push guard with real temporary Git fixtures."""
from pathlib import Path
from tempfile import TemporaryDirectory
from ci03_evidence import ROOT, git
from ci03_research_guard import NATIVE, DETECTOR, literal_triggers, triggered

def main():
    paths = [p for p in (ROOT/".github/workflows").glob("*.yml")
             if DETECTOR.fullmatch(p.relative_to(ROOT).as_posix()) or p.relative_to(ROOT).as_posix() == NATIVE]
    assert len(paths) == 14
    for path in paths:
        assert literal_triggers(path.read_text(encoding="utf-8"))
    for bad in ("on:\n  push:\n    paths:\n      - 'a/**'\n",
                "on:\n  push:\n    paths:\n      - 'a.py'\n      - b.py\n",
                "on:\n  workflow_dispatch:\n"):
        try:
            literal_triggers(bad)
        except ValueError:
            pass
        else:
            raise AssertionError("unsafe trigger accepted")
    with TemporaryDirectory(prefix="mesh-ci03-guard-") as d:
        repo = Path(d)
        git(repo, "init")
        git(repo, "config", "user.name", "Fixture")
        git(repo, "config", "user.email", "fixture@example.invalid")
        for path in paths:
            target = repo/path.relative_to(ROOT)
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(path.read_bytes())
        def commit(name):
            git(repo, "add", ".")
            git(repo, "commit", "-m", name)
            return git(repo, "rev-parse", "HEAD").decode().strip()
        a = commit("base")
        (repo/"unrelated.md").write_text("safe", encoding="utf-8")
        b = commit("unrelated")
        assert triggered(repo,a,b)["push_clear_of_known_research_triggers"]
        rel = ".github/scripts/native_detector_development_trial.py"
        (repo/rel).parent.mkdir(parents=True, exist_ok=True)
        (repo/rel).write_text("# fixture", encoding="utf-8")
        c = commit("research path")
        result = triggered(repo,b,c)
        assert not result["push_clear_of_known_research_triggers"]
        assert rel in result["research_sensitive_matches"][".github/workflows/native-detector-development.yml"]
        assert result["research_authorized"] is False
        path = repo/NATIVE
        path.write_text(path.read_text(encoding="utf-8")+"\n# fixture", encoding="utf-8")
        e = commit("native workflow change")
        assert NATIVE in triggered(repo,c,e)["research_sensitive_matches"]
    print("[PASS] CI03 actual literal workflow filters and blocked trigger-path fixtures")


if __name__ == "__main__":
    main()
