"""Offline prospective contract/adversarial fixtures; no research or hardware."""
import copy
from ci03_prospective import settings_rows, output_settings, make_contract, LIMITS, OUTPUT_OWNERS
from ci03_prospective_verify import verify_contract, check_process
from ci03_native_runtime_verify import AUTH
from ci03_evidence import ROOT, git, digest, canonical
import json


def rejected(fn):
    try:
        fn()
    except (ValueError, KeyError, TypeError):
        return
    raise AssertionError("altered evidence accepted")


def main():
    assert list(settings_rows({"seed":42,"nested":{"duration_s":40},"unused":3})) == [
        {"path":"$/nested/duration_s","value":40},{"path":"$/seed","value":42}]
    workflow=(ROOT/".github/workflows/sumo-evaluation-trial.yml").read_text(encoding="utf-8")
    inventory=json.loads((ROOT/"AI_Traffic_Light/docs/CI03_NATIVE_INVENTORY.json").read_text(encoding="utf-8"))
    source={"commit":"a"*40,"tree":"b"*40,"input_count":1,"input_sha256":"c"*64}
    final={"outputs":{"sha256":"d"*64},"environment":{"os":"fixture"},"native":{},
           "packages":{"sha256":"e"*64},"browser_and_node":{}}
    process={"fixture":True}
    settings=[{"output":"mesh-sumo-smoke.json","fields":[{"path":"$/seed","value":42}]}]
    expected=make_contract(source,workflow,inventory,final,process,settings)
    verify_contract(expected,expected)
    assert "advisory" in expected["suites"]["core"]["shared_evidence_prerequisites"]
    assert "matrix" in expected["suites"]["compatibility"]["execution_steps"]
    for field, value in (("source",{}),("commands",[]),("settings_sha256","wrong"),("runtime",{}),
                         ("suites",{}),("current_advisory_required",False),("output_producers",{}),
                         ("shared_output_manifest_sha256","wrong"),("process_observations_sha256","wrong"),
                         ("qualification_pass",True),("external_dependency_closure_verified",True),
                         *((k,True) for k in AUTH)):
        rejected(lambda: verify_contract({**expected,field:value},expected))
    job={"run_id":1,"started_at":"2026-01-01T00:00:00Z","completed_at":"2026-01-01T00:01:00Z"}
    report={"schema_version":1,"identity":{"repository":"henrywork059/AiTL","run_id":"1",
            "attempt":"1","job":"windows-smoke","commit":"a"*40},
            "coverage_complete":False,"authority":False,"limitations":LIMITS,"stop_requested":True,
            "started":"2026-01-01T00:00:01Z","ended":"2026-01-01T00:00:10Z",
            "modules":{"python/python.exe":{"size":1,"sha256":"b"*64}},"hashed_bytes":1,
            "samples":[{"time":"2026-01-01T00:00:02Z","processes":[{"pid":1,"name":"python",
                        "module_refs":["python/python.exe"],"unobserved_modules":0,"enumeration_error":None}]}]}
    assert check_process(report,job,"a"*40)==["python"]
    for k,v in (("authority",True),("coverage_complete",True),("stop_requested",False),("samples",[]),
                ("hashed_bytes",0),("ended","2026-01-02T00:00:00Z")):
        rejected(lambda:check_process({**report,k:v},job,"a"*40))
    bad=copy.deepcopy(report)
    bad["samples"][0]["processes"][0]["module_refs"]=["missing.dll"]
    rejected(lambda:check_process(bad,job,"a"*40))
    print("[PASS] CI03 prospective exact contract, settings, shared gates and observer adversarial checks")


if __name__=="__main__":
    main()
