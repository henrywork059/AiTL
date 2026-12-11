"""Independently recompute prospective observations; never authorize qualification/reuse."""
from __future__ import annotations
import argparse
import copy
from datetime import datetime, timezone
from pathlib import Path
from zipfile import ZipFile
import io
import json
import os
import re

from ci03_evidence import ROOT, fingerprint, git, canonical, digest
from ci03_native_runtime_verify import verify_runtime, parse, require, AUTH, WORKFLOW, utc
from ci03_prospective import make_contract, output_settings, INVENTORY, MAX_SAMPLES, MAX_MODULES, MAX_BYTES, NAMES, LIMITS
from ci03_replay_native_runtime import api

EXTRA = {"mesh-ci03-runtime/process-observations.json", "mesh-ci03-runtime/prospective.json"}


def check_process(process, job, commit):
    require(process["schema_version"] == 1 and process["identity"] ==
            {"repository":"henrywork059/AiTL","run_id":str(job["run_id"]),"attempt":"1",
             "job":"windows-smoke","commit":commit}, "observer identity")
    require(process["coverage_complete"] is False and process["authority"] is False
            and process["limitations"] == LIMITS and process["stop_requested"] is True, "observer authority/lifecycle")
    require(utc(job["started_at"]) <= utc(process["started"]) <= utc(process["ended"]) <= utc(job["completed_at"]),
            "observer timestamps")
    modules = process["modules"]
    require(0 < len(process["samples"]) <= MAX_SAMPLES and len(modules) <= MAX_MODULES
            and sum(r["size"] for r in modules.values()) == process["hashed_bytes"] <= MAX_BYTES,
            "observer bounds")
    for key, row in modules.items():
        require(key.split("/")[0] in ("python","windows","edge","toolcache")
                and not any(p in ("",".","..") for p in key.split("/"))
                and "\\" not in key and not any(w in key.lower() for w in ("holdout","reserved-cohort","unscored"))
                and type(row["size"]) is int and row["size"] >= 0
                and re.fullmatch(r"[0-9a-f]{64}",row["sha256"]), "module identity")
    previous = utc(process["started"])
    names = set()
    for s in process["samples"]:
        when = utc(s["time"])
        require(previous <= when <= utc(process["ended"]), "sample order")
        previous = when
        for p in s["processes"]:
            require(p["name"] in NAMES and type(p["pid"]) is int and p["pid"]>0
                    and set(p["module_refs"]) <= set(modules)
                    and type(p["unobserved_modules"]) is int and p["unobserved_modules"]>=0,
                    "sample process/module reference")
            names.add(p["name"])
    return sorted(names)


def verify_contract(actual, expected):
    require(actual == expected, "prospective contract differs from independently recomputed contract")
    require(actual["qualification_pass"] is False and actual["external_dependency_closure_verified"] is False
            and all(actual[k] is False for k in AUTH), "unsupported authority")


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--output",type=Path,required=True)
    a=p.parse_args()
    commit=os.environ["GITHUB_SHA"]
    run_id=int(os.environ["GITHUB_RUN_ID"])
    source=fingerprint(ROOT,commit)
    require(git(ROOT,"rev-parse","HEAD").decode().strip()==commit,"wrong checkout")
    # Independently retrieve source tree metadata, not the candidate artifact's source.
    tree=parse(api("git/trees/"+source["tree"]+"?recursive=1"))
    metadata=sorted([{"path":e["path"],"mode":e["mode"],"git_blob":e["sha"],"size":e["size"]}
                     for e in tree["tree"] if e["type"]=="blob"],key=lambda e:e["path"])
    require(tree["sha"]==source["tree"] and tree["truncated"] is False and
            metadata==[{k:v for k,v in e.items() if k!="sha256"} for e in source["inputs"]],"GitHub tree mismatch")
    run=parse(api(f"actions/runs/{run_id}"))
    jobs=parse(api(f"actions/runs/{run_id}/attempts/1/jobs?per_page=100"))
    require(jobs["total_count"]==len(jobs["jobs"]) and {j["name"] for j in jobs["jobs"]}==
            {"windows-smoke","prospective-verify"},"unexpected jobs")
    job=next(j for j in jobs["jobs"] if j["name"]=="windows-smoke")
    listing=parse(api(f"actions/runs/{run_id}/artifacts?per_page=100"))
    require(listing["total_count"]==len(listing["artifacts"]),"artifact list incomplete")
    arts=[x for x in listing["artifacts"] if x["name"]=="sumo-1.28.0-synthetic-evidence"]
    require(len(arts)==1,"missing native artifact")
    artifact=arts[0]
    raw=api(f"actions/artifacts/{artifact['id']}/zip")
    workflow=git(ROOT,"show",commit+":"+WORKFLOW).decode("utf-8")
    inventory=parse(git(ROOT,"show",commit+":"+INVENTORY))
    lock=git(ROOT,"show",commit+":AI_Traffic_Light/apps/pc-studio/backend/requirements-sumo-shadow-win-x64.txt").decode()
    workflow_blob=next(e["git_blob"] for e in source["inputs"] if e["path"]==WORKFLOW)
    result=verify_runtime(raw,run=run,jobs=[job],artifact=artifact,source=source,
                          approved_workflow_blob=workflow_blob,inventory=inventory,lock=lock,
                          now=datetime.now(timezone.utc),prospective=True)
    rejected=[]
    def reject(label, **changes):
        inputs=dict(run=run,jobs=[job],artifact=artifact,source=source,
                    approved_workflow_blob=workflow_blob,inventory=inventory,lock=lock,
                    now=datetime.now(timezone.utc),prospective=True)
        try:
            verify_runtime(raw,**{**inputs,**changes})
        except (ValueError,KeyError,TypeError):
            rejected.append(label)
        else:
            raise AssertionError("adversarial evidence admitted: "+label)
    for key,value in (("head_sha","0"*40),("run_attempt",2),("status","cancelled"),
                      ("repository",{"id":0,"full_name":"wrong"})):
        reject("run_"+key,run={**run,key:value})
    reject("wrong_workflow",approved_workflow_blob="0"*40)
    reject("changed_source",source={**source,"input_sha256":"0"*64})
    for key,value in (("expired",True),("digest","sha256:"+"0"*64),("name","wrong")):
        reject("artifact_"+key,artifact={**artifact,key:value})
    for label,step,outcome in (
            ("advisory_missing","Verify exact Python package advisory metadata","skipped"),
            ("reserved_executed","Freeze fresh unscored detector cohort (no model access)","success"),
            ("mandatory_browser_failure","Render actual midblock capture in Edge WebGL","failure")):
        changed=copy.deepcopy(job)
        next(s for s in changed["steps"] if s["name"]==step)["conclusion"]=outcome
        reject(label,jobs=[changed])
    with ZipFile(io.BytesIO(raw)) as z:
        final=parse(z.read("mesh-ci03-runtime/final.json"))
        process=parse(z.read("mesh-ci03-runtime/process-observations.json"))
        actual=parse(z.read("mesh-ci03-runtime/prospective.json"))
        names=check_process(process,job,commit)
        expected=make_contract(source,workflow,inventory,final,process,
                               output_settings(final["outputs"]["files"],z.read))
        verify_contract(actual,expected)
        for key,value in (("settings_sha256","0"*64),("output_producers",{}),("runtime",{}),("suites",{}),("reuse_allowed",True)):
            try:
                verify_contract({**actual,key:value},expected)
            except ValueError:
                rejected.append("contract_"+key)
            else:
                raise AssertionError("altered contract admitted: "+key)
    result.update(prospective_contract_verified=True,source_input_count=source["input_count"],
                  source_input_sha256=source["input_sha256"],observed_process_names=names,
                  process_samples=len(process["samples"]),module_count=len(process["modules"]),
                  process_issues=process["issues"],runtime_coverage_complete=False,
                  unobserved_process_names=sorted(NAMES-set(names)),adversarial_rejections=rejected,
                  explicit_settings_count=sum(len(x["fields"]) for x in actual["explicit_output_settings"]),
                  runner_metadata={k:job.get(k) for k in ("runner_id","runner_name","runner_group_id","labels")},
                  native_job_id=job["id"],workflow_blob=workflow_blob,
                  contract_sha256=digest(canonical(actual)),qualification_pass=False,
                  final_run_conclusion_pending=run["status"]!="completed",
                  detector_gate_status="separate mandatory workflows; no transfer of qualification",
                  limitations=LIMITS)
    a.output.write_bytes(canonical(result)+b"\n")
    print("CI03 prospective observations independently recomputed; no qualification/reuse authority")


if __name__=="__main__":
    main()
