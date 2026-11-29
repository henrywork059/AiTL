"""CI04C end-to-end offline composition: actual disjoint replay and synthetic matches."""
import base64
from copy import deepcopy
from datetime import datetime, timedelta, timezone
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

from ci03_evidence import ROOT, git
from ci04_collect import (AUTH, BRANCH, REPOSITORY, REPO_ID, WORKFLOWS, PREFIX, STANDARD,
                          STANDARD_STEPS, INVENTORY, INVENTORY_BLOB, ARTIFACTS, SPECIAL, FROZEN)
from ci04_release import git_hash, load, verified_tree
from ci04_shadow import evaluate, retained_snapshot, markdown, cross_check

HERE=Path(__file__).parent


def tree_oid(rows):
    """Synthetic fixture generation only; production verifier independently rebuilds."""
    root={}
    for path,mode,kind,oid in rows:
        parts=path.split("/")
        node=root
        for p in parts[:-1]:
            node=node.setdefault(p,{})
        node[parts[-1]]=(mode,oid)
    def encode(node):
        entries=[]
        for name,value in node.items():
            directory=isinstance(value,dict)
            mode,oid=("40000",encode(value)) if directory else value
            n=name.encode("utf-8")
            entries.append((n+(b"/" if directory else b"\0"),
                            mode.encode("ascii")+b" "+n+b"\0"+bytes.fromhex(oid)))
        return git_hash("tree",b"".join(value for key,value in sorted(entries)))
    return encode(root)


def synthetic_chain(old_h,old_o,raw):
    """Synthetic modern workflow chain, no real release or evidence reuse."""
    h=deepcopy(old_h)
    old=h["expected"]
    e={**old,**{k:str(i)*40 for i,k in enumerate(("base","candidate","tested","merge","promotion"),1)}}
    h["expected"]=e
    h["classification"]="synthetic CI04C positive-control release chain"
    trees={}
    commits={}
    for key in ("candidate","promotion"):
        original=old_h["commits"][old[key]]["tree"]
        rows=[row for row in old_h["trees"][original] if not row[0].startswith(PREFIX) and row[0]!=INVENTORY]
        rows.extend([[PREFIX+n,"100644","blob",oid] for n,oid in WORKFLOWS.items()])
        rows.append([INVENTORY,"100644","blob",INVENTORY_BLOB])
        oid=tree_oid(rows)
        assert verified_tree(rows,oid)
        trees[oid]=rows
        commits[e[key]]={"sha":e[key],"tree":oid,"parents":[e["base"] if key=="candidate" else e["merge"]]}
    ct=commits[e["candidate"]]["tree"]
    for key in ("tested","merge"):
        commits[e[key]]={"sha":e[key],"tree":ct,"parents":[e["base"],e["candidate"]]}
    h["commits"]=commits
    h["trees"]=trees
    h["pr"]["head"]["sha"]=e["candidate"]
    h["pr"]["base"]["sha"]=e["base"]
    h["pr"]["merge_commit_sha"]=e["merge"]
    h["pr"]["merged_at"]="2026-11-29T06:20:00Z"
    o={"classification":"synthetic checkout excerpts and version fixtures","blobs":{
        e[key]:deepcopy(old_o["blobs"][old[key]]) for key in ("candidate","promotion")},"checkouts":{}}
    r={}
    snapshots={}
    origin=datetime(2026,11,29,6,tzinfo=timezone.utc)
    iso=lambda t:t.isoformat().replace("+00:00","Z")
    for i,key in enumerate(("candidate","pr","merge","promotion")):
        pr=key=="pr"
        event="pull_request" if pr else "push"
        branch=BRANCH if key in ("candidate","pr") else "main"
        source=e["candidate"] if pr else e[key]
        checkout=e["tested"] if pr else source
        start=origin+timedelta(minutes=10*i)
        rid=90000+i
        repo={"id":REPO_ID,"full_name":REPOSITORY}
        run={"id":rid,"workflow_id":412332624,"path":PREFIX+STANDARD,"head_sha":source,
             "head_branch":branch,"event":event,"run_attempt":1,"status":"completed","conclusion":"success",
             "repository":repo,"head_repository":repo,"created_at":iso(start),
             "updated_at":iso(start+timedelta(minutes=4)),
             "pull_requests":[{"number":e["pr_number"],"head":{"sha":source,"repo":{"id":REPO_ID}},
                               "base":{"sha":e["base"],"repo":{"id":REPO_ID}}}] if pr else []}
        jobs=[]
        for j,(name,labels) in enumerate(STANDARD_STEPS.items()):
            jid=91000+i*10+j
            skipped=pr and name=="seeded-network"
            jobs.append({"id":jid,"name":name,"run_id":rid,"head_sha":source,"run_attempt":1,
                         "status":"completed","conclusion":"skipped" if skipped else "success",
                         "started_at":iso(start),"completed_at":iso(start+timedelta(minutes=3)),
                         "steps":[] if skipped else [{"name":label,"number":n+1,"status":"completed","conclusion":"success"}
                             for n,label in enumerate(["Run actions/checkout@v4",*labels])]})
            if not skipped:
                o["checkouts"][str(jid)]=[
                    iso(start+timedelta(seconds=10))+' [command]"/usr/bin/git" log -1 --format=%H',
                    iso(start+timedelta(seconds=11))+" "+checkout]
        page={"total_count":len(jobs),"jobs":jobs}
        r[str(rid)]={"run":run,"jobs":page}
        if pr:
            continue
        artifacts=[{"id":92000+i*10+n,"name":name,"size_in_bytes":100,"digest":"sha256:"+"a"*64,
                    "expired":False,"created_at":iso(start+timedelta(minutes=1)),
                    "expires_at":"2026-12-13T06:00:00Z","workflow_run":{"id":rid,"head_sha":source,
                        "head_branch":branch,"repository_id":REPO_ID,"head_repository_id":REPO_ID}}
                   for n,name in enumerate(ARTIFACTS[STANDARD])]
        # Complete synthetic tree with exact workflow blobs and inventory.
        t=commits[source]["tree"]
        entries=[{"path":path,"mode":mode,"type":kind,"sha":oid} for path,mode,kind,oid in trees[t]]
        registry=[{"id":412332624 if name==STANDARD else 1000+j,"path":PREFIX+name,"state":"active"}
                  for j,name in enumerate(WORKFLOWS)]
        snapshots[key]={"head":source,"branch":branch,"evaluation_time":"2026-11-29T07:00:00Z",
            "classification":"synthetic positive-control snapshot; not field evidence",
            "responses":{
                "branches/"+branch:{"commit":{"sha":source}},
                "git/commits/"+source:{"sha":source,"tree":{"sha":t}},
                "git/trees/"+t+"?recursive=1":{"sha":t,"truncated":False,"tree":entries},
                "git/blobs/"+INVENTORY_BLOB:{"sha":INVENTORY_BLOB,"encoding":"base64",
                   "content":base64.b64encode(raw).decode("ascii")},
                "actions/workflows?per_page=100":{"total_count":len(registry),"workflows":registry},
                "actions/runs?head_sha="+source+"&per_page=100":{"total_count":1,"workflow_runs":[run]},
                f"actions/runs/{rid}":run,
                f"actions/runs/{rid}/attempts/1/jobs?per_page=100":page,
                f"actions/runs/{rid}/artifacts?per_page=100":{"total_count":len(artifacts),"artifacts":artifacts}}}
    # Independent input objects, so a mutation cannot silently alter both sides.
    return h,deepcopy(r),o,deepcopy(snapshots)


def boundaries(report):
    assert report["release_status"]==report["current_qualification"]=="BLOCKED"
    assert report["live_transport"]==report["owner_authentication"]=="UNVERIFIED"
    assert all(report[k] is v for k,v in AUTH.items())
    assert report["classification"].startswith("offline")


def main():
    raw=git(ROOT,"show","HEAD:"+INVENTORY)
    actual=retained_snapshot(load(HERE/"ci04_metadata_replay.json"),raw)
    old_h=load(HERE/"ci04_release_history.json")
    old_r=load(HERE/"ci04_release_runs.json")
    old_o=load(HERE/"ci04_release_observations.json")
    real=evaluate(actual,old_h,old_r,old_o,head=actual["head"],role="candidate",historical=True)
    boundaries(real)
    assert real["components"]["CI04A"]["report"]["standard_execution_pass"] is True,real
    assert real["components"]["CI04B"]["report"]["relationship_checks_pass"] is True,real
    assert not real["cross_component_match"] and "CROSS_COMMIT_MISMATCH" in real["blockers"],real
    print("CI04C_REPLAY_REPORT "+json.dumps({"classification":"actual retained inputs; separate historical commits, synthetic registry",
          "aggregate_commit":actual["head"],"release_candidate":old_h["expected"]["candidate"],
          "aggregate_local_pass":True,"release_relationship_local_pass":True,
          "cross_component_status":real["cross_component_status"],"blockers":real["blockers"],
          "release_status":real["release_status"],"authority":{k:real[k] for k in AUTH}},sort_keys=True))
    h,r,o,snapshots=synthetic_chain(old_h,old_o,raw)
    e=h["expected"]
    for role,snapshot in snapshots.items():
        result=evaluate(snapshot,h,r,o,head=e[role],role=role)
        boundaries(result)
        assert result["cross_component_match"] and result["cross_component_status"]=="MATCHED_OFFLINE",result
        assert result["components"]["CI04B"]["report"]["stages"]["owner_record"]["status"]=="BLOCKED"
        assert set(result["qualification_blockers"]) >= {"LIVE_TRANSPORT_UNVERIFIED","OWNER_AUTHENTICATION_UNVERIFIED",
                    "SPECIALIZED_APPLICABILITY_UNVERIFIED","ARTIFACT_BYTES_UNVERIFIED"}
        assert all(result["components"]["CI04A"]["report"]["workflows"][k]["status"]=="NOT_RUN" for k in SPECIAL)
        assert all(result["components"]["CI04A"]["report"]["workflows"][k]["status"]=="BLOCKED" for k in FROZEN)
        assert "MATCHED_OFFLINE" in markdown(result) and "Release: BLOCKED" in markdown(result)
    s=snapshots["candidate"]
    head=e["candidate"]
    key="actions/runs?head_sha="+head+"&per_page=100"
    rid=r["90000"]["run"]["id"]
    runpath=f"actions/runs/{rid}"
    jobpath=f"actions/runs/{rid}/attempts/1/jobs?per_page=100"
    artpath=f"actions/runs/{rid}/artifacts?per_page=100"
    mutations={}
    def reject(label,ss=s,hh=h,rr=r,oo=o,reason=None):
        result=evaluate(ss,hh,rr,oo,head=head,role="candidate")
        boundaries(result)
        assert not result["cross_component_match"] and result["cross_component_status"]=="BLOCKED",label
        assert result["blockers"],label
        if reason:
            assert reason in result["blockers"],(label,result["blockers"])
        mutations[label]=result["blockers"]
    x=deepcopy(s);x["responses"].pop("actions/workflows?per_page=100");reject("registry unavailable",x,reason="AGGREGATE_INPUT_UNAVAILABLE")
    x=deepcopy(s);x["responses"][key]={"total_count":0,"workflow_runs":[]};reject("missing mandatory run",x,reason="AGGREGATE_NOT_PASS")
    x=deepcopy(s);x["responses"][key]["workflow_runs"].append({**x["responses"][key]["workflow_runs"][0],"id":999999})
    x["responses"][key]["total_count"]=2;reject("duplicate mandatory run",x)
    x=deepcopy(s);x["responses"]["branches/"+BRANCH]["commit"]["sha"]="f"*40;reject("stale branch",x,reason="STALE_SNAPSHOT")
    x=deepcopy(s);x["responses"][runpath]["conclusion"]="failure";reject("aggregate failure",x)
    x=deepcopy(s);x["responses"][runpath]["conclusion"]="cancelled";reject("aggregate cancellation",x)
    x=deepcopy(s);x["responses"][runpath]["run_attempt"]=2;reject("aggregate rerun",x)
    x=deepcopy(s);x["responses"][artpath]["artifacts"][0]["expired"]=True;reject("expired artifact",x)
    x=deepcopy(s);x["evaluation_time"]="2026-12-14T07:00:00Z";reject("artifact past expiry",x)
    x=deepcopy(s);x["responses"][artpath]["artifacts"].pop();x["responses"][artpath]["total_count"]-=1;reject("missing artifact",x)
    x=deepcopy(s);x["responses"][jobpath]["jobs"][0]["steps"][1]["conclusion"]="skipped";reject("skipped required step",x)
    x=deepcopy(s);x["responses"][jobpath]["jobs"][0]["id"]+=100000;reject("cross job mismatch",x,reason="CROSS_JOB_RECORD_MISMATCH")
    # A different successful optional step record must not join merely by run ID.
    x=deepcopy(s);x["responses"][jobpath]["jobs"][0]["steps"].append({"name":"Extra observation","number":999,
          "status":"completed","conclusion":"success"});reject("cross step mismatch",x,reason="CROSS_JOB_RECORD_MISMATCH")
    x=deepcopy(s);x["responses"]["git/commits/"+head]["tree"]["sha"]="f"*40
    oldtree=h["commits"][head]["tree"]
    x["responses"]["git/trees/"+"f"*40+"?recursive=1"]={**x["responses"]["git/trees/"+oldtree+"?recursive=1"],"sha":"f"*40}
    reject("cross tree mismatch",x,reason="CROSS_TREE_MISMATCH")
    # Same claimed SHA, but incomplete or altered leaf records.
    x=deepcopy(s);entries=x["responses"]["git/trees/"+oldtree+"?recursive=1"]["tree"]
    entries.pop(next(i for i,v in enumerate(entries) if not v["path"].startswith(PREFIX) and v["path"]!=INVENTORY))
    reject("omitted cross tree record",x,reason="CROSS_TREE_RECORD_MISMATCH")
    x=deepcopy(s);entries=x["responses"]["git/trees/"+oldtree+"?recursive=1"]["tree"]
    next(v for v in entries if not v["path"].startswith(PREFIX) and v["path"]!=INVENTORY)["sha"]="f"*40
    reject("altered cross tree record",x,reason="CROSS_TREE_RECORD_MISMATCH")
    x=deepcopy(s);x["responses"][key]["workflow_runs"]=[{**x["responses"][runpath],"workflow_id":9999}]
    reject("run list disagrees with endpoint",x,reason="CROSS_RUN_LIST_MISMATCH")
    for name,reason in ((sorted(SPECIAL)[0],"SPECIALIZED_EXECUTION_UNRESOLVED_FAILURE"),
                        (sorted(FROZEN)[0],"FROZEN_RESEARCH_BOUNDARY")):
        x=deepcopy(s)
        registry=x["responses"]["actions/workflows?per_page=100"]["workflows"]
        wid=next(w["id"] for w in registry if w["path"]==PREFIX+name)
        special_run={**x["responses"][runpath],"id":999999,"path":PREFIX+name,"workflow_id":wid,"conclusion":"failure"}
        x["responses"][key]["workflow_runs"].append(special_run)
        x["responses"][key]["total_count"]+=1
        x["responses"]["actions/runs/999999"]=special_run
        x["responses"]["actions/runs/999999/attempts/1/jobs?per_page=100"]={"total_count":0,"jobs":[]}
        x["responses"]["actions/runs/999999/artifacts?per_page=100"]={"total_count":0,"artifacts":[]}
        reject("observed failed "+name,x,reason=reason)
    # Observed conditional BLOCK is not equivalent to an absent unresolved suite.
    x=deepcopy(s);name=sorted(SPECIAL)[0]
    wid=next(w["id"] for w in x["responses"]["actions/workflows?per_page=100"]["workflows"] if w["path"]==PREFIX+name)
    blocked={**x["responses"][runpath],"id":999999,"path":PREFIX+name,"workflow_id":wid,"run_attempt":2}
    x["responses"][key]["workflow_runs"].append(blocked);x["responses"][key]["total_count"]+=1
    x["responses"]["actions/runs/999999"]=blocked
    reject("observed specialized BLOCK",x,reason="SPECIALIZED_EXECUTION_UNRESOLVED_FAILURE")
    x=deepcopy(r);x.pop("90003");reject("missing promotion execution",rr=x,reason="RELEASE_CHAIN_NOT_PASS")
    x=deepcopy(h);x["pr"]["base"]["sha"]="f"*40;reject("release PR changed",hh=x)
    x=deepcopy(o);x["checkouts"].pop("91000");reject("checkout absent",oo=x)
    x=deepcopy(r);x["90000"]["run"]["id"]=999999
    x["999999"]=x.pop("90000")
    for j in x["999999"]["jobs"]["jobs"]:
        j["run_id"]=999999
    reject("different successful release run",rr=x,reason="CROSS_RUN_MISMATCH")
    good=evaluate(s,h,r,o,head=head,role="candidate")
    a=good["components"]["CI04A"]["report"]
    b=good["components"]["CI04B"]["report"]
    for label,aa,bb in (("forged aggregate authority",{**a,"release_authority":True},b),
                         ("forged release authority",a,{**b,"owner_acceptance":True}),
                         ("missing authority flag",{k:v for k,v in a.items() if k!="reuse_allowed"},b)):
        blockers=cross_check(aa,bb,s,h,r,"candidate",head)
        assert "AUTHORITY_INCONSISTENT" in blockers
        mutations[label]=blockers
    claim={"repository":REPOSITORY,"candidate":head,"tree":h["commits"][head]["tree"],
           "version":e["version"],"previous_baseline":e["baseline"],"base":e["base"],"pr_number":e["pr_number"],
           "accept_candidate":True,"authorize_merge":True,"authorize_promotion":True}
    matched=evaluate(s,h,r,o,claim,head=head,role="candidate")
    boundaries(matched)
    assert matched["cross_component_match"]
    assert matched["components"]["CI04B"]["report"]["stages"]["owner_record"]["status"]=="MATCHED_UNAUTHENTICATED"
    # CLI must remain nonqualifying, including well-formed historical input.
    cmd=[sys.executable,"-B",str(HERE/"ci04_shadow.py"),"--retained-aggregate",str(HERE/"ci04_metadata_replay.json"),
         "--inventory",str(ROOT/INVENTORY),"--history",str(HERE/"ci04_release_history.json"),
         "--runs",str(HERE/"ci04_release_runs.json"),"--observations",str(HERE/"ci04_release_observations.json"),
         "--head",actual["head"],"--role","candidate","--historical-replay"]
    with TemporaryDirectory() as temp:
        inventory_path=Path(temp)/"inventory.json"
        inventory_path.write_bytes(raw)
        cmd[cmd.index("--inventory")+1]=str(inventory_path)
        proc=subprocess.run(cmd,capture_output=True,text=True,check=False)
    assert proc.returncode==2,proc.stderr
    cli=json.loads(proc.stdout)
    boundaries(cli)
    assert cli["blockers"]==real["blockers"] and "CROSS_COMMIT_MISMATCH" in cli["blockers"]
    assert cli["components"]["CI04A"]["report"]["standard_execution_pass"]
    assert cli["components"]["CI04B"]["report"]["relationship_checks_pass"]
    print("CI04C_REPLAY_MUTATIONS "+json.dumps({"classification":"synthetic fixtures and report boundary mutations",
          "positive_matching_roles":sorted(snapshots),"rejected":mutations,"matched_claim_authenticated":False,
          "cli_exit":proc.returncode,"release_status":"BLOCKED","authority":{k:matched[k] for k in AUTH}},sort_keys=True))
    print("[PASS] CI04C offline composition and adversarial regressions; no live qualification")


if __name__=="__main__":
    main()
