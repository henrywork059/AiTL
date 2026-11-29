"""Guard placement: retain self-tests, block new optional training before data access.

Workflow-level freeze is an explicit failing authorization check, not a PASS
for training or a substitute for any mandatory migration qualification.
"""
from pathlib import Path
import re
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[2]
BLOCK = (
    "      - name: Research freeze — explicit BLOCK (not qualification)\n"
    "        run: python -c \"raise SystemExit('CI03_RESEARCH_FROZEN - new optional detector research is not authorized')\"\n"
)


def before(text, left, right):
    assert text.index(left) < text.index(right), (left, right)


def check():
    workflows = ROOT / ".github/workflows"
    development = (workflows / "native-detector-development.yml").read_text(encoding="utf-8")
    generate, train = development.split("  train:\n")
    assert generate.count(BLOCK) == 1 and train.count(BLOCK) == 1
    before(generate, "native_detector_development_trial.py self-test", BLOCK)
    before(generate, BLOCK, "native_detector_development_trial.py generate")
    assert "needs: generate" in train
    before(train, BLOCK, "actions/download-artifact@v4")
    before(train, BLOCK, "Retrieve exact publisher checkpoint")
    before(train, BLOCK, "native_detector_development_trial.py train")
    tile = (workflows / "native-detector-tiles.yml").read_text(encoding="utf-8")
    assert tile.count(BLOCK) == 1
    before(tile, "native_detector_tile_trial.py self-test", BLOCK)
    before(tile, BLOCK, "Retrieve only the pinned development cohort")
    before(tile, BLOCK, "Retrieve pinned initialization checkpoint")
    before(tile, BLOCK, "native_detector_tile_trial.py train")
    optional = []
    for name in ("batch-resource", "profile", "resolution", "reuse"):
        workflow = (workflows / f"native-detector-{name}.yml").read_text(encoding="utf-8")
        assert workflow.count(BLOCK) == 1
        script = name.replace("-", "_")
        before(workflow, f"native_detector_{script}_trial.py self-test", BLOCK)
        before(workflow, BLOCK, "Retrieve pinned development inputs only")
        before(workflow, BLOCK, "gh api ")
        before(workflow, BLOCK, "      - name: Execute ")
        prefix = workflow.split(BLOCK, 1)[0]
        assert "gh api " not in prefix and "actions/download-artifact" not in prefix
        optional.append(workflow)
    # A later always()/continue-on-error execution must not bypass the gate.
    for workflow in (generate, train, tile, *optional):
        steps = re.split(r"(?m)^      - ", workflow)[1:]
        gated = False
        for step in steps:
            if step.startswith("name: Research freeze"):
                gated = True
            if gated and not step.startswith("uses: actions/upload-artifact@v4"):
                assert not re.search(r"(?m)^        (if|continue-on-error):", step), step
        assert not re.search(r"(?m)^    continue-on-error:", workflow)
    command = "raise SystemExit('CI03_RESEARCH_FROZEN - new optional detector research is not authorized')"
    result = subprocess.run([sys.executable, "-c", command], capture_output=True, text=True)
    assert result.returncode != 0 and "CI03_RESEARCH_FROZEN" in result.stderr
    print("[PASS] CI03 optional training and profiling freeze placement, unchanged self-test order and actual nonzero gate")


if __name__ == "__main__":
    check()
