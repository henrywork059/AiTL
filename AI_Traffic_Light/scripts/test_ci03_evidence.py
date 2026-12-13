"""CI03 source identity, inventory and research freeze regressions."""
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory

from ci03_evidence import ROOT, digest, fingerprint, git, inventory_check, research_decision


def commit(repo, name):
    git(repo, "add", ".")
    git(repo, "commit", "-m", name)
    return git(repo, "rev-parse", "HEAD").decode().strip()


def main():
    inventory = inventory_check(ROOT)
    assert len(inventory["steps"]) == 44
    assert len(inventory["detector_workflows"]) == 13
    for action in ("train", "score_holdout", "generate_cohort", "profile", "reuse"):
        for claim in (None, True, {"approved": True}, "owner approved"):
            decision = research_decision(action, claim)
            assert decision["authorized"] is False and decision["holdout_access"] is False
    with TemporaryDirectory(prefix="mesh-ci03-test-") as tmp:
        repo = Path(tmp)
        git(repo, "init")
        git(repo, "config", "user.email", "fixture@example.invalid")
        git(repo, "config", "user.name", "Fixture")
        git(repo, "config", "core.autocrlf", "false")
        (repo / "a.py").write_text("x = 1\n", encoding="utf-8")
        a = commit(repo, "base")
        first = fingerprint(repo, a)
        assert first == fingerprint(repo, a)
        (repo / "a.py").write_text("x = 2\n", encoding="utf-8")
        b = commit(repo, "content")
        assert fingerprint(repo, b)["input_sha256"] != first["input_sha256"]
        git(repo, "mv", "a.py", "b.py")
        c = commit(repo, "path")
        assert fingerprint(repo, c)["input_sha256"] != fingerprint(repo, b)["input_sha256"]
        git(repo, "update-index", "--chmod=+x", "b.py")
        git(repo, "commit", "-m", "mode")
        d = git(repo, "rev-parse", "HEAD").decode().strip()
        assert fingerprint(repo, d)["input_sha256"] != fingerprint(repo, c)["input_sha256"]
        (repo / "extra.json").write_text("{}", encoding="utf-8")
        e = commit(repo, "new input")
        assert fingerprint(repo, e)["input_sha256"] != fingerprint(repo, d)["input_sha256"]
        (repo / "favicon.svg").write_text(
            '<svg xmlns="http://www.w3.org/2000/svg"><path d="M0 0h1v1z"/></svg>\n',
            encoding="utf-8",
        )
        g = commit(repo, "allow UTF-8 SVG source")
        svg_report = fingerprint(repo, g)
        assert any(item["path"] == "favicon.svg" for item in svg_report["inputs"])
        assert svg_report["input_sha256"] != fingerprint(repo, e)["input_sha256"]
        font_path = repo / "AI_Traffic_Light/apps/pc-studio/frontend/public/fonts/lato/Lato-Bold.woff2"
        font_path.parent.mkdir(parents=True, exist_ok=True)
        font_bytes = bytes((119, 79, 70, 50, 0, 1, 2, 3))
        font_path.write_bytes(font_bytes)
        i = commit(repo, "allow approved opaque Lato font asset")
        font_report = fingerprint(repo, i)
        font_entry = next(item for item in font_report["inputs"] if item["path"] == font_path.relative_to(repo).as_posix())
        assert font_entry["sha256"] == digest(font_bytes)
        assert font_entry["size"] == len(font_bytes)
        legacy_path = repo / "legacy.md"
        legacy_bytes = b"legacy \x96 text\n"
        legacy_path.write_bytes(legacy_bytes)
        j = commit(repo, "allow legacy Windows text encoding")
        legacy_report = fingerprint(repo, j)
        legacy_entry = next(item for item in legacy_report["inputs"] if item["path"] == "legacy.md")
        assert legacy_entry["sha256"] == digest(legacy_bytes)
        (repo / "binary.svg").write_bytes(b"<svg>\x00</svg>")
        h = commit(repo, "reject binary SVG")
        try:
            fingerprint(repo, h)
        except ValueError:
            pass
        else:
            raise AssertionError("binary SVG accepted")
        (repo / "reserved-holdout.zip").write_bytes(b"synthetic fixture, not real evidence")
        f = commit(repo, "blocked data")
        for invalid in (f, "HEAD", "0"*40):
            try:
                fingerprint(repo, invalid)
            except (ValueError, subprocess.CalledProcessError):
                pass
            else:
                raise AssertionError("unsafe input accepted")
    print("[PASS] CI03 inventory, exact Git content/path/mode/new-input fingerprint, frozen research and blocked data")


if __name__ == "__main__":
    main()
