"""Deterministic CI04A metadata fixtures; no network, hardware or research."""
import base64
import hashlib
import json
from copy import deepcopy
from datetime import datetime,timezone
from pathlib import Path
from ci04_collect import (STANDARD, NATIVE, METHOD, FROZEN, WORKFLOWS, PREFIX, BRANCH, REPOSITORY,
                          REPO_ID, STANDARD_STEPS, ARTIFACTS, AUTH, classify_run, complete_page,
                          collect, markdown, INVENTORY, INVENTORY_BLOB, COHORT, RESERVED, native_steps)
from ci03_evidence import ROOT, git

SHA="a"*40
NOW=datetime(2026,11,29,12,tzinfo=timezone.utc)
START="2026-11-29T11:00:00Z"
END="2026-11-29T11:10:00Z"
EXPIRES="2026-12-13T11:00:00Z"
RID=123
WID=456


def fixture():
    run={"id":RID,"workflow_id":WID,"path":PREFIX+STANDARD,"head_sha":SHA,"head_branch":BRANCH,
         "event":"push","run_attempt":1,"status":"completed","conclusion":"success",
         "repository":{"id":REPO_ID,"full_name":REPOSITORY},"head_repository":{"id":REPO_ID,"full_name":REPOSITORY}}
    jobs=[{"name":name,"id":i+1,"run_id":RID,"head_sha":SHA,"run_attempt":1,"status":"completed",
           "conclusion":"success","started_at":START,"completed_at":END,
           "steps":[{"name":s,"number":n+1,"status":"completed","conclusion":"success"} for n,s in enumerate(steps)]}
          for i,(name,steps) in enumerate(STANDARD_STEPS.items())]
    artifacts=[{"id":i+100,"name":name,"size_in_bytes":100,"digest":"sha256:"+"b"*64,"expired":False,
                "created_at":"2026-11-29T11:05:00Z","expires_at":EXPIRES,
                "workflow_run":{"id":RID,"head_sha":SHA,"head_branch":BRANCH,"repository_id":REPO_ID,"head_repository_id":REPO_ID}}
               for i,name in enumerate(ARTIFACTS[STANDARD])]
    return run,jobs,artifacts


def observe(run,jobs,artifacts,name=STANDARD):
    return classify_run(name,run,WID,SHA,BRANCH,jobs,artifacts,None,NOW)



def replay_observed_metadata(raw):
    """Actual retained metadata, with a clearly synthetic registry for replay only."""
    data=json.loads(Path(__file__).with_name("ci04_metadata_replay.json").read_text(encoding="utf-8"))
    assert "synthetic" in data["registry_source"]
    captured=datetime.fromisoformat(data["evaluation_time"].replace("Z","+00:00"))
    sha=data["observed_head"]
    standard=data["details"]["46230791561"]
    native=data["details"]["46225864233"]
    known={v["run"]["path"][len(PREFIX):]:v["run"]["workflow_id"] for v in data["details"].values()}
    registry=[{"id":known.get(n,1000+i),"path":PREFIX+n,"state":"active"} for i,n in enumerate(WORKFLOWS)]
    assert len({r["id"] for r in registry})==len(registry)
    responses={"branches/"+BRANCH:{"commit":{"sha":sha}},
               "git/commits/"+sha:data["commit"],
               "git/trees/"+data["tree"]["sha"]+"?recursive=1":data["tree"],
               "git/blobs/"+INVENTORY_BLOB:{"sha":INVENTORY_BLOB,"encoding":"base64",
                                           "content":base64.b64encode(raw).decode("ascii")},
               "actions/workflows?per_page=100":{"total_count":len(registry),"workflows":registry},
               "actions/runs?head_sha="+sha+"&per_page=100":data["run_list"],
               "actions/runs/46230791561":standard["run"],
               "actions/runs/46230791561/attempts/1/jobs?per_page=100":standard["jobs"],
               "actions/runs/46230791561/artifacts?per_page=100":standard["artifacts"]}
    requested=[]
    def fetch(path):
        requested.append(path)
        return deepcopy(responses[path])
    report=collect(sha,BRANCH,fetch=fetch,now=captured)
    assert report["standard_execution_pass"], report
    assert not report["workflow_definition_drift"]
    assert report["workflows"][STANDARD]["status"]=="PASS"
    assert all(report["workflows"][n]["status"]=="NOT_RUN" for n in (NATIVE,METHOD))
    assert all(report["workflows"][n]["status"]=="BLOCKED" for n in FROZEN)
    assert report["release_status"]=="BLOCKED" and all(report[k]==v for k,v in AUTH.items())
    assert all(not a["bytes_verified"] for a in report["workflows"][STANDARD]["artifacts"])
    print("CI04A_REPLAY_REPORT "+json.dumps({"classification":"offline actual retained metadata replay; synthetic registry",
          "commit":sha,"tree":report["tree"],"current_at_capture_fixture":report["current_head"],
          "standard_execution_pass_at_capture_fixture":report["standard_execution_pass"],
          "release_status":report["release_status"],"authority":{k:report[k] for k in AUTH},
          "workflow_definition_drift":report["workflow_definition_drift"],"workflows":report["workflows"]},
          ensure_ascii=True,sort_keys=True))
    # Real prior native records at their own SHA, never used to qualify this candidate.
    nr=native["run"]
    observed_native=classify_run(NATIVE,nr,known[NATIVE],nr["head_sha"],BRANCH,
                    complete_page(native["jobs"],"jobs"),complete_page(native["artifacts"],"artifacts"),
                    json.loads(raw),captured)
    assert observed_native["status"]=="BLOCKED", observed_native
    assert observed_native["authorized_non_reserved_execution_pass"] and not observed_native["execution_pass"]
    print("CI04A_REPLAY_NATIVE "+json.dumps({"classification":"actual historical metadata, not current qualification",
          "commit":nr["head_sha"],"observation":observed_native},ensure_ascii=True,sort_keys=True))
    # Explicit synthetic mutations of actual records, not real failures.
    key="actions/runs?head_sha="+sha+"&per_page=100"
    observed=deepcopy(responses[key])
    run=observed["workflow_runs"][0]
    responses[key]={"total_count":2,"workflow_runs":[run,{**run,"id":999}]}
    duplicate=collect(sha,BRANCH,fetch=fetch,now=captured)
    assert duplicate["workflows"][STANDARD]["status"]=="BLOCKED" and not duplicate["standard_execution_pass"]
    responses[key]={"total_count":0,"workflow_runs":[]}
    missing=collect(sha,BRANCH,fetch=fetch,now=captured)
    assert missing["workflows"][STANDARD]["status"]=="MISSING" and not missing["standard_execution_pass"]
    responses[key]=observed
    responses["branches/"+BRANCH]={"commit":{"sha":"e"*40}}
    stale=collect(sha,BRANCH,fetch=fetch,now=captured)
    assert stale["workflows"][STANDARD]["status"]=="STALE" and not stale["standard_execution_pass"]
    responses["branches/"+BRANCH]={"commit":{"sha":sha}}
    def unavailable(path):
        if path=="actions/workflows?per_page=100":
            raise OSError("simulated unavailable registry")
        return fetch(path)
    try:
        collect(sha,BRANCH,fetch=unavailable,now=captured)
    except OSError:
        pass
    else:
        raise AssertionError("registry failure was waived")
    assert not any("/zip" in p or "holdout" in p for p in requested)
    print("CI04A_REPLAY_MUTATIONS "+json.dumps({"classification":"synthetic mutations of actual metadata",
          "duplicate":duplicate["workflows"][STANDARD]["status"],"missing":missing["workflows"][STANDARD]["status"],
          "stale":stale["workflows"][STANDARD]["status"],"registry_unavailable":"collection rejected"}))
    print("[PASS] CI04A actual retained metadata replay; synthetic registry, not live transport qualification")

def main():
    r,j,a=fixture()
    good=observe(r,j,a)
    assert good["status"]=="PASS" and good["execution_pass"]
    assert all(x["bytes_verified"] is False for x in good["artifacts"])
    for key,value in (("head_sha","c"*40),("head_branch","main"),("workflow_id",999),("event","pull_request"),
                      ("run_attempt",2),("repository",{"id":0,"full_name":"wrong"}),
                      ("head_repository",{"id":0,"full_name":"wrong"})):
        assert not observe({**r,key:value},j,a)["execution_pass"]
    for status in ("queued","in_progress","cancelled"):
        assert not observe({**r,"status":status},j,a)["execution_pass"]
    for outcome in ("failure","cancelled","skipped","timed_out"):
        assert not observe({**r,"conclusion":outcome},j,a)["execution_pass"]
    assert observe(r,j[:-1],a)["status"]=="BLOCKED"
    assert observe(r,j+[j[0]],a)["status"]=="BLOCKED"
    for name in ("Offline regressions","Blocking dependency audit (no automatic fixes)"):
        altered=deepcopy(j)
        next(s for s in altered[0]["steps"] if s["name"]==name)["conclusion"]="skipped"
        assert observe(r,altered,a)["status"]=="BLOCKED"
    for key,value in (("expired",True),("digest","bad"),("size_in_bytes",0),("expires_at",START),
                      ("workflow_run",{**a[0]["workflow_run"],"id":999})):
        assert observe(r,j,[{**a[0],key:value},*a[1:]])["status"]=="BLOCKED"
    assert observe(r,j,a[1:])["status"]=="BLOCKED"
    assert observe(r,j,a+[a[0]])["status"]=="BLOCKED"
    frozen=sorted(FROZEN)[0]
    assert observe({**r,"path":PREFIX+frozen},j,a,frozen)["status"]=="BLOCKED"
    assert observe({**r,"path":PREFIX+NATIVE},j,a,NATIVE)["status"]=="BLOCKED"
    try:
        complete_page({"total_count":2,"jobs":[1]},"jobs")
    except ValueError:
        pass
    else:
        raise AssertionError("truncated listing admitted")
    # Use the exact reviewed committed inventory bytes (not checkout newline conversion).
    raw=git(ROOT,"show","HEAD:"+INVENTORY)
    assert hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()==INVENTORY_BLOB
    inventory=json.loads(raw)
    nr={**r,"path":PREFIX+NATIVE,"conclusion":"failure"}
    nj=[{"name":name,"id":i+1,"run_id":RID,"head_sha":SHA,"run_attempt":1,"status":"completed",
         "conclusion":"failure" if name=="windows-smoke" else "success","started_at":START,"completed_at":END,
         "steps":[{"name":label,"number":k+1,"status":"completed",
                   "conclusion":"skipped" if label==COHORT else "failure" if label==RESERVED else "success"}
                  for k,label in enumerate(labels)]}
        for i,(name,labels) in enumerate(native_steps(inventory).items())]
    na=[{**a[0],"id":300+i,"name":name} for i,name in enumerate(ARTIFACTS[NATIVE])]
    native=classify_run(NATIVE,nr,WID,SHA,BRANCH,nj,na,inventory,NOW)
    assert native["status"]=="BLOCKED" and native["authorized_non_reserved_execution_pass"]
    bad=deepcopy(nj)
    next(s for s in bad[0]["steps"] if s["name"]==COHORT)["conclusion"]="success"
    assert not classify_run(NATIVE,nr,WID,SHA,BRANCH,bad,na,inventory,NOW).get("authorized_non_reserved_execution_pass")
    bad=deepcopy(nj)
    next(s for s in bad[0]["steps"] if "Render actual midblock" in s["name"])["conclusion"]="failure"
    assert classify_run(NATIVE,nr,WID,SHA,BRANCH,bad,na,inventory,NOW)["status"]=="FAIL"
    # End-to-end fixture: validate reviewed inventory and stale/missing/duplicate results.
    registry=[{"id":WID if n==STANDARD else 1000+i,"path":PREFIX+n,"state":"active"}
              for i,n in enumerate(WORKFLOWS)]
    tree={"sha":"d"*40,"truncated":False,"tree":[{"path":PREFIX+n,"sha":s,"type":"blob"} for n,s in WORKFLOWS.items()]}
    responses={"branches/"+BRANCH:{"commit":{"sha":SHA}},
               "git/commits/"+SHA:{"sha":SHA,"tree":{"sha":"d"*40}},
               "git/trees/"+"d"*40+"?recursive=1":tree,
               "actions/workflows?per_page=100":{"total_count":len(registry),"workflows":registry},
               "actions/runs?head_sha="+SHA+"&per_page=100":{"total_count":1,"workflow_runs":[r]},
               f"actions/runs/{RID}":r,f"actions/runs/{RID}/attempts/1/jobs?per_page=100":{"total_count":len(j),"jobs":j},
               f"actions/runs/{RID}/artifacts?per_page=100":{"total_count":len(a),"artifacts":a}}
    requested=[]
    def fetch(path):
        requested.append(path)
        return deepcopy(responses[path])
    report=collect(SHA,BRANCH,fetch=fetch,now=NOW)
    assert report["workflows"][STANDARD]["status"]=="PASS"
    assert report["workflows"][METHOD]["status"]=="NOT_RUN"
    assert not report["standard_execution_pass"]  # unverified inventory
    tree["tree"].append({"path":INVENTORY,"sha":INVENTORY_BLOB,"type":"blob"})
    responses["git/blobs/"+INVENTORY_BLOB]={"sha":INVENTORY_BLOB,"encoding":"base64","content":base64.b64encode(raw).decode("ascii")}
    verified=collect(SHA,BRANCH,fetch=fetch,now=NOW)
    assert verified["standard_execution_pass"] and verified["release_status"]=="BLOCKED"
    assert verified["workflow_definition_drift"]==[]
    responses["branches/"+BRANCH]={"commit":{"sha":"e"*40}}
    assert collect(SHA,BRANCH,fetch=fetch,now=NOW)["workflows"][STANDARD]["status"]=="STALE"
    responses["branches/"+BRANCH]={"commit":{"sha":SHA}}
    assert report["release_status"]=="BLOCKED" and all(report[k]==v for k,v in AUTH.items())
    assert not any("/zip" in path or "holdout" in path for path in requested)
    assert "NOT_RUN" in markdown(report) and "https://github.com/" in markdown(report)
    responses["actions/runs?head_sha="+SHA+"&per_page=100"]={"total_count":2,"workflow_runs":[r,{**r,"id":999}]}
    assert collect(SHA,BRANCH,fetch=fetch,now=NOW)["workflows"][STANDARD]["status"]=="BLOCKED"
    responses["actions/runs?head_sha="+SHA+"&per_page=100"]={"total_count":0,"workflow_runs":[]}
    assert collect(SHA,BRANCH,fetch=fetch,now=NOW)["workflows"][STANDARD]["status"]=="MISSING"
    responses["branches/"+BRANCH]={"commit":{"sha":"e"*40}}
    assert not collect(SHA,BRANCH,fetch=fetch,now=NOW)["current_head"]
    replay_observed_metadata(raw)
    print("[PASS] CI04A read-only metadata collection and fail-closed adversarial fixtures")


if __name__=="__main__":
    main()
