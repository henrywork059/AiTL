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
    for name, consumer, generator, verifier in (
        ("temporal", "evaluate", "Generate complete separate native sequences",
         "Test metric and bound model invariants"),
        ("tick-truth", "verify", "Generate expanded native tick traces and fixed sampled images",
         "Verify tick truth on capture-validation runtime"),
    ):
        workflow = (workflows / f"native-detector-{name}.yml").read_text(encoding="utf-8")
        generate_job, consumer_job = workflow.split(f"  {consumer}:\n")
        assert generate_job.count(BLOCK) == consumer_job.count(BLOCK) == 1
        before(generate_job, "Verify temporal metrics and fault invariants", BLOCK)
        before(generate_job, BLOCK, generator)
        assert "    needs: generate\n    if: ${{ always() && !cancelled() }}\n" in consumer_job
        before(consumer_job, verifier, BLOCK)
        before(consumer_job, BLOCK, "actions/download-artifact@v4")
        before(consumer_job, BLOCK, "gh api ")
        assert "gh api " not in consumer_job.split(BLOCK)[0]
        assert "actions/download-artifact@v4" not in consumer_job.split(BLOCK)[0]
        optional.extend((generate_job, consumer_job))
    expanded = (workflows / "native-detector-expanded-temporal.yml").read_text(encoding="utf-8")
    assert expanded.count(BLOCK) == 1
    before(expanded, "MESH_OPENVINO_REAL_TEST=1 python", BLOCK)
    before(expanded, BLOCK, "gh api ")
    before(expanded, BLOCK, "Execute temporal detector development diagnostics")
    review = (workflows / "native-detector-temporal-review.yml").read_text(encoding="utf-8")
    assert review.count(BLOCK) == 1
    before(review, "Test supplementary reference and availability metrics", BLOCK)
    before(review, BLOCK, "gh api ")
    before(review, BLOCK, "Reconstruct frozen metrics and supplementary diagnostics")
    reference = (workflows / "native-reference-detector.yml").read_text(encoding="utf-8")
    assert reference.count(BLOCK) == 1
    before(reference, BLOCK, "gh api ")
    before(reference, BLOCK, "curl --fail")
    before(reference, BLOCK, "Execute actual pretrained reference inference")
    optional.extend((expanded, review, reference))
    native = (workflows / "sumo-evaluation-trial.yml").read_text(encoding="utf-8")
    cohort = native.split("      - name: Freeze fresh unscored detector cohort (no model access)\n")[1].split("      - ", 1)[0]
    assert cohort.startswith("        if: \"false && !cancelled()")
    assert "native_unscored_holdout_trial.py" in cohort
    final_gate = "      - name: Reserved cohort authorization — explicit BLOCK (not qualification)\n"
    assert native.count(final_gate) == 1
    assert "        if: success()\n        run: python -c \"raise SystemExit('CI03_RESERVED_COHORT_FROZEN" in native
    before(native, "Independently reconcile retained S04 metric, resource and coordinate evidence", final_gate)
    before(native, "Render actual midblock capture in Edge WebGL", final_gate)
    before(native, final_gate, "uses: actions/upload-artifact@v4")
    assert "continue-on-error:" not in native
    for filename, backend in (("native-detector-method.yml", "pytorch"), ("native-detector-openvino.yml", "openvino")):
        workflow = (workflows / filename).read_text(encoding="utf-8")
        preflight = f"ci03_development_inputs.py --backend {backend}"
        before(workflow, "Verify method and legacy batch regressions", preflight)
        before(workflow, preflight, "gh api ")
        before(workflow, "gh api ", "Execute schema-2 development-only regression")
        assert "continue-on-error:" not in workflow
        assert "        if:" not in workflow.replace("        if: always()\n", "")
        from ci03_development_inputs import selected_pins
        selected = selected_pins(backend)
        assert re.findall(r"actions/artifacts/(\d+)/zip", workflow) == [str(pin[1]) for pin in selected]
        for pin in selected:
            assert workflow.count(pin[3]) == 1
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
    print("[PASS] CI03 optional research freeze placement, unchanged self-test order and actual nonzero gate")


if __name__ == "__main__":
    check()
