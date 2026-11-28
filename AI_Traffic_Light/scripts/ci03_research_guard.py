"""CI03 pre-push guard for existing research-sensitive path triggers.

Run on a reviewed checkout before pushing, with explicit base/head commit IDs.
No GitHub writes, research execution, or evidence download. Not a server-side
policy; existing mandatory workflows remain unchanged.
"""
from __future__ import annotations
import argparse
import json
from pathlib import Path
import re
from ci03_evidence import ROOT, SHA, git

NATIVE = ".github/workflows/sumo-evaluation-trial.yml"
DETECTOR = re.compile(r"\.github/workflows/(?:native-detector-[a-z-]+|native-reference-detector)\.yml")


def literal_triggers(text: str) -> set[str]:
    # Current workflows use only literal, single-quoted paths. Unknown syntax
    # must fail closed rather than attempting an incomplete glob emulation.
    blocks = re.findall(r"^    paths:\n((?:      - '[^'\n]+'\n)+)", text, re.MULTILINE)
    if len(blocks) != 1 or not re.search(r"^  push:$", text, re.MULTILINE):
        raise ValueError("unreviewed research trigger syntax")
    lines = re.findall(r"^      - '([^']+)'$", blocks[0], re.MULTILINE)
    if not lines or len(set(lines)) != len(lines) or any(
            any(c in p for c in "*?[]!{}\\") or p.startswith("/") or ".." in p.split("/") for p in lines):
        raise ValueError("nonliteral or ambiguous trigger path")
    # Reject any unparsed list entries following the literal block.
    tail = text[text.index(blocks[0]) + len(blocks[0]):]
    if tail.startswith("      "):
        raise ValueError("unparsed path filter")
    return set(lines)


def triggered(repo: Path, base: str, head: str) -> dict:
    for sha in (base, head):
        if not SHA.fullmatch(sha) or git(repo, "rev-parse", "--verify", sha+"^{commit}").decode().strip() != sha:
            raise ValueError("exact Git identities required")
    git(repo, "merge-base", "--is-ancestor", base, head)
    changed = {p.decode("utf-8") for p in git(repo, "diff", "--name-only", "--no-renames", "-z", base, head).split(b"\0") if p}
    affected = {}
    sets = []
    for sha in (base, head):
        files = [p.decode("utf-8") for p in git(repo, "ls-tree", "-r", "--name-only", "-z", sha,
                                               "--", ".github/workflows").split(b"\0") if p]
        protected = {p for p in files if DETECTOR.fullmatch(p) or p == NATIVE}
        sets.append(protected)
        for path in sorted(protected):
            matches = changed & (literal_triggers(git(repo, "show", sha+":"+path).decode("utf-8")) | {path})
            if matches:
                affected.setdefault(path, set()).update(matches)
    if sets[0] != sets[1] or len(sets[0]) != 14:
        raise ValueError("research workflow inventory changed or incomplete")
    return {"base": base, "head": head, "changed_paths": sorted(changed),
            "research_sensitive_matches": {k: sorted(v) for k,v in sorted(affected.items())},
            "push_clear_of_known_research_triggers": not affected,
            "research_authorized": False, "holdout_access": False,
            "limitations": "Literal current push filters only; no server-side enforcement or approval."}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base", required=True)
    parser.add_argument("--head", required=True)
    args = parser.parse_args()
    report = triggered(ROOT, args.base, args.head)
    print(json.dumps(report, indent=2, sort_keys=True))
    raise SystemExit(0 if report["push_clear_of_known_research_triggers"] else 1)


if __name__ == "__main__":
    main()
