"""CI04B exact historical release relationship replay and adversarial mutations."""
from copy import deepcopy
import json
from pathlib import Path

from ci04_release import (AUTH, REPOSITORY, VERSION, FRONTEND, git_hash, verified_tree,
                          verify, load, verify_run, STANDARD_STEPS, WORKFLOWS, STANDARD)

ROOT=Path(__file__).parent


def main():
    h=load(ROOT/"ci04_release_history.json")
    r=load(ROOT/"ci04_release_runs.json")
    o=load(ROOT/"ci04_release_observations.json")
    e=h["expected"]
    candidate_tree=h["commits"][e["candidate"]]["tree"]
    promotion_tree=h["commits"][e["promotion"]]["tree"]
    good=verify(h,r,o,historical=True)
    assert good["relationship_checks_pass"],good
    assert all(good["stages"][k]["status"]=="PASS" for k in ("candidate","pr","merge","promotion"))
    assert good["stages"]["owner_record"]["status"]=="BLOCKED"
    assert len(good["stages"]["promotion"]["changed_paths"])==8
    assert all(good[k]==v for k,v in AUTH.items()) and good["release_status"]=="BLOCKED"
    assert good["stages"]["pr"]["tested_sha"]!=good["stages"]["pr"]["source_sha"]
    assert not verify(h,r,o)["relationship_checks_pass"]  # historical workflow cannot pass current mode
    claim={"repository":REPOSITORY,"candidate":e["candidate"],"tree":candidate_tree,
           "version":e["version"],"previous_baseline":e["baseline"],"base":e["base"],
           "pr_number":e["pr_number"],"accept_candidate":True,"authorize_merge":True,"authorize_promotion":True}
    matched=verify(h,r,o,claim,historical=True)
    assert matched["stages"]["owner_record"]["status"]=="MATCHED_UNAUTHENTICATED"
    assert matched["owner_acceptance"] is False and matched["release_status"]=="BLOCKED"
    for k,v in (("candidate","0"*40),("tree","0"*40),("version","9_9_9"),("base","0"*40),
                ("previous_baseline","0_6_4"),("authorize_merge",False),("authorize_promotion",1)):
        assert verify(h,r,o,{**claim,k:v},historical=True)["stages"]["owner_record"]["status"]=="BLOCKED"
    mutations=[]
    def reject(label,hh=h,rr=r,oo=o):
        result=verify(hh,rr,oo,historical=True)
        assert not result["relationship_checks_pass"],label
        assert result["release_status"]=="BLOCKED" and all(result[k]==v for k,v in AUTH.items())
        mutations.append(label)
    x=deepcopy(h);x["pr"]["base"]["sha"]="a"*40;reject("changed PR base",x)
    x=deepcopy(h);x["pr"]["head"]["sha"]="a"*40;reject("changed PR head",x)
    x=deepcopy(h);x["pr"]["head"]["repo"]["id"]=1;reject("fork identity mismatch",x)
    x=deepcopy(h);x["commits"][e["tested"]]["parents"].reverse();reject("wrong tested parents",x)
    x=deepcopy(h);x["commits"][e["merge"]]["tree"]=promotion_tree;reject("nonidentical merge tree",x)
    x=deepcopy(h);x["commits"][e["promotion"]]["parents"]=[e["candidate"]];reject("wrong promotion parent",x)
    x=deepcopy(h);x["trees"][promotion_tree].pop();reject("truncated promotion tree",x)
    x=deepcopy(h);x["trees"][promotion_tree].append(x["trees"][promotion_tree][0]);reject("duplicate tree path",x)
    x=deepcopy(h);x["expected"]["baseline"]="0_6_4";reject("unauthorized baseline",x)
    x=deepcopy(r);x.pop("46172039127");reject("missing promotion execution",rr=x)
    for key,value in (("conclusion","cancelled"),("run_attempt",2),("head_sha","a"*40),("workflow_id",123)):
        x=deepcopy(r);x["46171206625"]["run"][key]=value;reject("PR run "+key,rr=x)
    x=deepcopy(r);x["46171206625"]["jobs"]["jobs"][0]["steps"][
        next(i for i,s in enumerate(x["46171206625"]["jobs"]["jobs"][0]["steps"]) if s["name"]=="Offline regressions")
        ]["conclusion"]="skipped";reject("skipped PR mandatory regression",rr=x)
    x=deepcopy(o);x["checkouts"]["141059809920"][1]=x["checkouts"]["141059809920"][1].split()[0]+" "+e["candidate"]
    reject("PR head confused with tested checkout",oo=x)
    x=deepcopy(o);x["blobs"][e["promotion"]][VERSION]["text"]=x["blobs"][e["promotion"]][VERSION]["text"].replace("passed_baseline: 0_6_4","passed_baseline: 0_6_3")
    reject("altered promotion VERSION bytes",oo=x)
    x=deepcopy(o);x["blobs"][e["promotion"]][FRONTEND]["text"]+="\nexport const other=1;\n"
    reject("altered frontend bytes",oo=x)
    x=deepcopy(o);x["pr_refs"]["141059809920"]=x["pr_refs"]["141059809920"].replace("pull/12/merge","pull/13/merge")
    reject("PR run associated with wrong PR number",oo=x)
    # Synthetic current split-job PR execution. Existing seeded skip is allowed
    # only for pull_request, and exact checkout identities remain mandatory.
    detail=deepcopy(r["46171206625"])
    detail["run"]["id"]=987654
    detail["run"]["pull_requests"]=[{"number":e["pr_number"],"head":{"sha":e["candidate"],"repo":{"id":1293205103}},
                                    "base":{"sha":e["base"],"repo":{"id":1293205103}}}]
    original=detail["jobs"]["jobs"][0]
    synthetic_jobs=[]
    synthetic_checkouts={}
    for i,(name,labels) in enumerate(STANDARD_STEPS.items()):
        job={**original,"id":987660+i,"run_id":987654,"name":name,
             "conclusion":"skipped" if name=="seeded-network" else "success",
             "steps":[] if name=="seeded-network" else [
                 {"name":label,"number":n+1,"status":"completed","conclusion":"success"}
                 for n,label in enumerate(["Run actions/checkout@v4",*labels])]}
        synthetic_jobs.append(job)
        if name!="seeded-network":
            synthetic_checkouts[str(job["id"])]=o["checkouts"]["141059809920"]
    detail["jobs"]={"total_count":4,"jobs":synthetic_jobs}
    assert verify_run(detail,"pull_request",h["pr"]["head"]["ref"],e["candidate"],e["tested"],
                      WORKFLOWS[STANDARD],synthetic_checkouts,False,
                      pr_number=e["pr_number"],pr_base=e["base"])["standard_execution_metadata_pass"]
    bad=deepcopy(detail)
    next(j for j in bad["jobs"]["jobs"] if j["name"]=="seeded-network")["conclusion"]="success"
    try:
        verify_run(bad,"pull_request",h["pr"]["head"]["ref"],e["candidate"],e["tested"],
                   WORKFLOWS[STANDARD],synthetic_checkouts,False,pr_number=e["pr_number"],pr_base=e["base"])
    except ValueError:
        mutations.append("current PR unexpected seeded execution")
    else:
        raise AssertionError("wrong PR event policy passed")
    # Valid Git tree with an extra executable-path change: recompute a tiny tree
    # to exercise exact Git identity, then verify it cannot substitute the actual tree.
    row=["unsafe.py","100644","blob","f"*40]
    root=git_hash("tree",b"100644 unsafe.py\0"+bytes.fromhex(row[3]))
    assert verified_tree([row],root)["unsafe.py"]==tuple(row[1:])
    x=deepcopy(h);x["trees"][root]=[row];x["commits"][e["promotion"]]["tree"]=root
    del x["trees"][promotion_tree];reject("different valid promotion tree",x)
    print("CI04B_REPLAY_REPORT "+json.dumps(good,sort_keys=True))
    print("CI04B_REPLAY_MUTATIONS "+json.dumps({"rejected":mutations,"owner_claim_mismatches":7,
          "matching_claim_authenticated":False,"release_authority":False},sort_keys=True))
    print("[PASS] CI04B historical metadata relationships; owner authentication and live transport unverified")


if __name__=="__main__":
    main()
