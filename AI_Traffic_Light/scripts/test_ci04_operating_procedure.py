"""CI04D: exercise the documented offline operator interface end to end.

Uses only existing retained metadata and CI04C synthetic fixtures. Never
contacts GitHub, accesses artifact archives/holdouts, or grants qualification.
"""
from copy import deepcopy
import json
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

from ci03_evidence import ROOT, git
from ci04_collect import AUTH, INVENTORY, REPOSITORY
from ci04_release import load
from ci04_shadow import evaluate, retained_snapshot, markdown
from test_ci04_shadow import HERE, synthetic_chain, boundaries


def write_json(path, value):
    path.write_text(json.dumps(value, sort_keys=True), encoding="utf-8")
    return str(path)


def invoke(args, fmt):
    proc = subprocess.run(
        [sys.executable, "-B", str(HERE/"ci04_shadow.py"), *args, "--format", fmt],
        cwd=ROOT, capture_output=True, encoding="utf-8",
        env={**os.environ, "PYTHONIOENCODING": "utf-8"}, timeout=60, check=False,
    )
    assert proc.returncode == 2 and not proc.stderr, (proc.returncode, proc.stderr)
    assert proc.stdout.strip(), "operator report missing"
    return proc.stdout


def pair(args, expected):
    """Both documented output formats must describe the same blocked decision."""
    actual = json.loads(invoke(args, "json"))
    boundaries(actual)
    assert actual == expected, (actual.get("blockers"), expected.get("blockers"))
    rendered = invoke(args, "markdown")
    assert rendered.rstrip() == markdown(actual).rstrip()
    assert "Release: BLOCKED" in rendered
    assert "Live transport: UNVERIFIED" in rendered
    assert "Owner authentication: UNVERIFIED" in rendered
    assert "no release authority, evidence reuse or test reduction" in rendered
    return actual


def main():
    raw = git(ROOT, "show", "HEAD:"+INVENTORY)
    historical_data = load(HERE/"ci04_metadata_replay.json")
    historical_h = load(HERE/"ci04_release_history.json")
    historical_r = load(HERE/"ci04_release_runs.json")
    historical_o = load(HERE/"ci04_release_observations.json")
    old = retained_snapshot(historical_data, raw)
    results = {}
    with TemporaryDirectory(prefix="mesh-ci04d-") as folder:
        tmp = Path(folder)
        inventory = tmp/"inventory.json"
        inventory.write_bytes(raw)
        # Reproduce the retained-aggregate runbook from the repository root.
        args = ["--retained-aggregate", str(HERE/"ci04_metadata_replay.json"),
                "--inventory", str(inventory), "--history", str(HERE/"ci04_release_history.json"),
                "--runs", str(HERE/"ci04_release_runs.json"),
                "--observations", str(HERE/"ci04_release_observations.json"),
                "--head", old["head"], "--role", "candidate", "--historical-replay"]
        expected = evaluate(old, historical_h, historical_r, historical_o,
                            head=old["head"], role="candidate", historical=True)
        actual = pair(args, expected)
        assert actual["components"]["CI04A"]["report"]["standard_execution_pass"]
        assert actual["components"]["CI04B"]["report"]["relationship_checks_pass"]
        assert set(actual["blockers"]) == {"CROSS_COMMIT_MISMATCH","CROSS_TREE_MISMATCH","CROSS_RUN_MISMATCH"}
        assert not actual["cross_component_match"]
        results["retained_disjoint"] = actual["cross_component_status"]

        # Serialize the existing synthetic positive controls, then run the actual
        # operator process, not only the in-process evaluate() function.
        h, r, o, snapshots = synthetic_chain(historical_h, historical_o, raw)
        e = h["expected"]
        shared = ["--history",write_json(tmp/"history.json",h),
                  "--runs",write_json(tmp/"runs.json",r),
                  "--observations",write_json(tmp/"observations.json",o)]
        for role, snapshot in snapshots.items():
            args = ["--snapshot",write_json(tmp/(role+".json"),snapshot),
                    *shared,"--head",e[role],"--role",role]
            expected = evaluate(snapshot,h,r,o,head=e[role],role=role)
            actual = pair(args,expected)
            assert actual["cross_component_status"] == "MATCHED_OFFLINE"
            assert actual["cross_component_match"] is True
            assert actual["components"]["CI04B"]["report"]["stages"]["owner_record"]["status"]=="BLOCKED"
            results["synthetic_"+role] = actual["cross_component_status"]

        snapshot = snapshots["candidate"]
        head = e["candidate"]
        args = ["--snapshot",str(tmp/"candidate.json"),*shared,"--head",head,"--role","candidate"]
        claim = {"repository":REPOSITORY,"candidate":head,"tree":h["commits"][head]["tree"],
                 "version":e["version"],"previous_baseline":e["baseline"],"base":e["base"],
                 "pr_number":e["pr_number"],"accept_candidate":True,"authorize_merge":True,
                 "authorize_promotion":True}
        actual = pair([*args,"--owner-record",write_json(tmp/"claim.json",claim)],
                      evaluate(snapshot,h,r,o,claim,head=head,role="candidate"))
        assert actual["cross_component_match"]
        assert actual["components"]["CI04B"]["report"]["stages"]["owner_record"]["status"]=="MATCHED_UNAUTHENTICATED"
        results["synthetic_matched_owner"] = "MATCHED_UNAUTHENTICATED"
        altered = {**claim,"authorize_merge":False}
        actual = pair([*args,"--owner-record",write_json(tmp/"bad-claim.json",altered)],
                      evaluate(snapshot,h,r,o,altered,head=head,role="candidate"))
        assert actual["components"]["CI04B"]["report"]["stages"]["owner_record"]["status"]=="BLOCKED"
        results["synthetic_mismatched_owner"] = "BLOCKED"

        missing = deepcopy(snapshot)
        missing["responses"].pop("actions/workflows?per_page=100")
        missing_args = ["--snapshot",write_json(tmp/"missing-registry.json",missing),
                        *shared,"--head",head,"--role","candidate"]
        actual = pair(missing_args,evaluate(missing,h,r,o,head=head,role="candidate"))
        assert "AGGREGATE_INPUT_UNAVAILABLE" in actual["blockers"]
        assert not actual["cross_component_match"]
        results["missing_registry"] = "BLOCKED"

        wrong = [*args]
        wrong[wrong.index("--role")+1]="merge"
        actual = pair(wrong,evaluate(snapshot,h,r,o,head=head,role="merge"))
        assert actual["blockers"]==["INVALID_REQUEST_OR_SNAPSHOT"]
        results["wrong_role"]="BLOCKED"

        # Malformed, duplicate-key and absent files must yield structured blocked
        # reports in both output formats, with no live fallback or success code.
        bad=tmp/"duplicate.json"
        bad.write_text('{"head":"one","head":"two"}',encoding="utf-8")
        malformed=tmp/"malformed.json"
        malformed.write_text("{",encoding="utf-8")
        for name,path in (("duplicate_json",bad),("malformed_json",malformed),("missing_file",tmp/"absent.json")):
            invalid=[*args]
            invalid[invalid.index("--snapshot")+1]=str(path)
            actual=json.loads(invoke(invalid,"json"))
            boundaries(actual)
            assert actual["blockers"]==["INPUT_UNAVAILABLE"]
            assert not actual["components"] and not actual["cross_component_match"]
            assert invoke(invalid,"markdown").rstrip()==markdown(actual).rstrip()
            results[name]="BLOCKED"

    print("CI04D_OPERATOR_REPLAY "+json.dumps({
        "classification":"retained disjoint historical metadata and synthetic CLI controls only",
        "cases":results,"case_count":len(results),"json_markdown_pairs":len(results),
        "operator_exit":2,"release_status":"BLOCKED","current_qualification":"BLOCKED",
        "live_transport":"UNVERIFIED","owner_authentication":"UNVERIFIED","authority":AUTH,
    },sort_keys=True))
    print("[PASS] CI04D documented offline CLI workflow; no live qualification or release authority")


if __name__=="__main__":
    main()
