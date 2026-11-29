"""CI04C: unified offline shadow report. Never a qualification or release gate.

Run the existing CI04A collector against supplied API-response snapshots and
CI04B against supplied release records. No network, GitHub writes, artifact
downloads, test selection, owner authentication or evidence reuse.
"""
from __future__ import annotations

import argparse
import base64
from copy import deepcopy
import json
from pathlib import Path

from ci03_provenance import REPOSITORY, BRANCH, require, utc
from ci04_collect import (AUTH, WORKFLOWS, STANDARD, PREFIX, INVENTORY_BLOB,
                          ARTIFACTS, SPECIAL, FROZEN, collect, positive)
from ci04_release import verify, load, sha, WORKFLOW_ID

ROLES = {"candidate": BRANCH, "merge": "main", "promotion": "main"}
RUN_KEYS = ("id", "head_sha", "head_branch", "event", "workflow_id", "path",
            "status", "conclusion", "run_attempt")
JOB_KEYS = ("id", "name", "run_id", "run_attempt", "head_sha", "status",
            "conclusion", "started_at", "completed_at")
STEP_KEYS = ("number", "name", "status", "conclusion")
LIMITS = [
    "Offline inputs only; even a matched snapshot is not current GitHub HEAD or live execution qualification.",
    "Live transport, actual workflow registry and independently authenticated owner acceptance remain UNVERIFIED.",
    "Historical/synthetic results cannot replace required current execution; artifact bytes and specialized applicability remain unverified.",
    "No release, migration, research, physical control, reduced testing or evidence-reuse authority.",
]


def projection(record, keys):
    return {k: record[k] for k in keys}


def run_projection(run):
    return {**projection(run, RUN_KEYS),
            **{k:projection(run[k], ("id","full_name")) for k in ("repository","head_repository")}}


def job_projection(job):
    return {**projection(job, JOB_KEYS),
            "steps": sorted((projection(s, STEP_KEYS) for s in job["steps"]),key=lambda s:s["number"])}


def retained_snapshot(data, inventory):
    """Adapter for the existing CI04A retained replay; registry is synthetic only."""
    require(data["schema_version"] == 1 and "synthetic" in data["registry_source"],
            "not the bounded retained replay format")
    head = sha(data["observed_head"])
    branch = data["branch"]
    standard = [d for d in data["details"].values() if d["run"]["head_sha"] == head
                and d["run"]["path"] == PREFIX+STANDARD]
    require(len(standard) == 1, "retained standard observation missing or ambiguous")
    detail = standard[0]
    rid = detail["run"]["id"]
    known = {d["run"]["path"][len(PREFIX):]:d["run"]["workflow_id"] for d in data["details"].values()}
    registry = [{"id":known.get(name,1000+i),"path":PREFIX+name,"state":"active"}
                for i,name in enumerate(WORKFLOWS)]
    return {"head":head,"branch":branch,"evaluation_time":data["evaluation_time"],
            "classification":"retained actual metadata; synthetic registry",
            "responses":{
                "branches/"+branch:{"commit":{"sha":head}},
                "git/commits/"+head:data["commit"],
                "git/trees/"+data["tree"]["sha"]+"?recursive=1":data["tree"],
                "git/blobs/"+INVENTORY_BLOB:{"sha":INVENTORY_BLOB,"encoding":"base64",
                    "content":base64.b64encode(inventory).decode("ascii")},
                "actions/workflows?per_page=100":{"total_count":len(registry),"workflows":registry},
                "actions/runs?head_sha="+head+"&per_page=100":data["run_list"],
                f"actions/runs/{rid}":detail["run"],
                f"actions/runs/{rid}/attempts/1/jobs?per_page=100":detail["jobs"],
                f"actions/runs/{rid}/artifacts?per_page=100":detail["artifacts"]}}


def safe_authority(component):
    return (isinstance(component,dict) and component.get("release_status")=="BLOCKED"
            and all(component.get(k) is v for k,v in AUTH.items()))


def cross_check(a, b, snapshot, history, runs, role, head):
    """Only bind matching successful offline observations; never grant qualification."""
    reasons = []
    def reject(condition, code):
        if not condition:
            reasons.append(code)
    reject(safe_authority(a) and safe_authority(b), "AUTHORITY_INCONSISTENT")
    reject(a.get("schema_version")==1 and b.get("schema_version")==1, "COMPONENT_SCHEMA")
    reject(a.get("repository")==REPOSITORY and history.get("repository")==REPOSITORY,
           "REPOSITORY_MISMATCH")
    reject(a.get("commit")==head and a.get("branch")==ROLES[role], "REQUEST_IDENTITY_MISMATCH")
    reject(a.get("current_head") is True and a.get("branch_head_start")==head
           and a.get("branch_head_end")==head, "STALE_SNAPSHOT")
    reject(a.get("standard_execution_pass") is True, "AGGREGATE_NOT_PASS")
    reject(a.get("workflow_definition_drift")==[] and a.get("unexpected_run_ids")==[],
           "WORKFLOW_INCONSISTENT")
    reject(b.get("relationship_checks_pass") is True, "RELEASE_CHAIN_NOT_PASS")
    stages = b.get("stages",{})
    reject(all(stages.get(k,{}).get("status")=="PASS" for k in
               ("input_identity","candidate","pr","merge","promotion")), "RELEASE_STAGE_INCOMPLETE")
    owner = stages.get("owner_record",{})
    reject(owner.get("authenticated") is False and owner.get("status") in ("BLOCKED","MATCHED_UNAUTHENTICATED"),
           "OWNER_BOUNDARY_INCONSISTENT")
    rows = a.get("workflows",{})
    reject(set(rows)==set(WORKFLOWS), "WORKFLOW_ROWS_INCOMPLETE")
    reject(all(rows.get(k,{}).get("status")=="BLOCKED" and rows.get(k,{}).get("execution_pass") is False
               and rows.get(k,{}).get("observed_run_ids")==[] for k in FROZEN), "FROZEN_RESEARCH_BOUNDARY")
    # Conditional absence is explicitly unresolved; no synthetic or historical
    # result can establish that a required specialized execution was unnecessary.
    reject(all((rows.get(k,{}).get("status")=="NOT_RUN" and rows[k].get("observed_run_ids")==[]
                and rows[k].get("execution_pass") is False) or
               (rows.get(k,{}).get("status")=="PASS" and rows[k].get("execution_pass") is True)
               for k in SPECIAL), "SPECIALIZED_EXECUTION_UNRESOLVED_FAILURE")
    if reasons:
        return reasons
    e = history["expected"]
    stage = stages[role]
    row = rows[STANDARD]
    reject(e[role]==head and stage["source_sha"]==head and stage["tested_sha"]==head,
           "CROSS_COMMIT_MISMATCH")
    reject(a.get("tree")==history["commits"][e[role]]["tree"], "CROSS_TREE_MISMATCH")
    reject(row.get("status")=="PASS" and row.get("execution_pass") is True
           and row.get("actual_conclusion")=="success" and row.get("run_attempt")==1
           and row.get("workflow_blob")==WORKFLOWS[STANDARD]
           and stage.get("standard_execution_metadata_pass") is True, "STANDARD_EXECUTION_INCONSISTENT")
    rid = stage.get("run_id")
    reject(positive(rid) and row.get("run_id")==rid and row.get("observed_run_ids")==[rid],
           "CROSS_RUN_MISMATCH")
    if reasons:
        return reasons
    observed = snapshot["responses"]
    tree_id=history["commits"][e[role]]["tree"]
    entries=observed["git/trees/"+tree_id+"?recursive=1"]["tree"]
    a_leaves=sorted([x["path"],x["mode"],x["type"],x["sha"]] for x in entries if x["type"]!="tree")
    reject(a_leaves==sorted(history["trees"][tree_id]), "CROSS_TREE_RECORD_MISMATCH")
    detail = runs[str(rid)]
    listed=[x for x in observed["actions/runs?head_sha="+head+"&per_page=100"]["workflow_runs"] if x["id"]==rid]
    reject(len(listed)==1 and run_projection(listed[0])==run_projection(detail["run"]), "CROSS_RUN_LIST_MISMATCH")
    reject(detail["run"]["workflow_id"]==WORKFLOW_ID
           and run_projection(observed[f"actions/runs/{rid}"])==run_projection(detail["run"]),
           "CROSS_RUN_RECORD_MISMATCH")
    # Match the independently replayed first-attempt job and step records, not
    # just job names or green aggregate statuses.
    aj = observed[f"actions/runs/{rid}/attempts/1/jobs?per_page=100"]
    bj = detail["jobs"]
    reject(aj["total_count"]==bj["total_count"]
           and sorted((job_projection(j) for j in aj["jobs"]),key=lambda j:j["id"])
           ==sorted((job_projection(j) for j in bj["jobs"]),key=lambda j:j["id"]),
           "CROSS_JOB_RECORD_MISMATCH")
    reject(sorted(j["id"] for j in row["jobs"])==stage["checkout_observation_jobs"],
           "CROSS_CHECKOUT_JOB_MISMATCH")
    artifacts = row["artifacts"]
    reject(len(artifacts)==len(ARTIFACTS[STANDARD])
           and {x["name"] for x in artifacts}==set(ARTIFACTS[STANDARD])
           and all(x["bytes_verified"] is False for x in artifacts), "ARTIFACT_BOUNDARY_INCONSISTENT")
    return reasons


def evaluate(snapshot, history, runs, observations, claim=None, *, head, role, historical=False):
    report = {"schema_version":1,"classification":"offline advisory composition",
              "requested_head":None,"role":None,"cross_component_status":"BLOCKED",
              "cross_component_match":False,"release_status":"BLOCKED",
              "live_transport":"UNVERIFIED","owner_authentication":"UNVERIFIED",
              "current_qualification":"BLOCKED",**AUTH,"limitations":LIMITS,
              "components":{},"blockers":[]}
    try:
        report["requested_head"]=sha(head)
        require(role in ROLES,"unsupported push stage")
        report["role"]=role
        require(snapshot["head"]==head and snapshot["branch"]==ROLES[role],"snapshot request mismatch")
        at=utc(snapshot["evaluation_time"])
        responses=snapshot["responses"]
        require(isinstance(responses,dict) and len(responses)<=150,"snapshot response bounds")
    except (ValueError,KeyError,TypeError,AttributeError,OverflowError):
        report["blockers"].append("INVALID_REQUEST_OR_SNAPSHOT")
        return report
    def fetch(path):
        # No fallback to live API even for missing input.
        return deepcopy(responses[path])
    a=b=None
    try:
        a=collect(head,ROLES[role],fetch=fetch,now=at)
        report["components"]["CI04A"]={"classification":"offline snapshot (current only at capture)",
                                     "report":a}
    except (ValueError,KeyError,TypeError,AttributeError,OSError,OverflowError,RecursionError) as exc:
        report["components"]["CI04A"]={"status":"BLOCKED","error":type(exc).__name__}
        report["blockers"].append("AGGREGATE_INPUT_UNAVAILABLE")
    try:
        b=verify(history,runs,observations,claim,historical=historical)
        report["components"]["CI04B"]={"classification":"offline historical replay" if historical else
                                     "offline caller-supplied records","report":b}
    except (ValueError,KeyError,TypeError,AttributeError,OSError,OverflowError,RecursionError) as exc:
        report["components"]["CI04B"]={"status":"BLOCKED","error":type(exc).__name__}
        report["blockers"].append("RELEASE_INPUT_UNAVAILABLE")
    if a is not None and b is not None:
        try:
            report["blockers"].extend(cross_check(a,b,snapshot,history,runs,role,head))
        except (ValueError,KeyError,TypeError,AttributeError,OverflowError,RecursionError):
            report["blockers"].append("INCOMPLETE_CROSS_COMPONENT_RECORD")
    if not report["blockers"] and a is not None and b is not None:
        report["cross_component_status"]="MATCHED_OFFLINE"
        report["cross_component_match"]=True
    # Preserve both local observations, but only ever publish a blocked release.
    report["qualification_blockers"]=["LIVE_TRANSPORT_UNVERIFIED","OWNER_AUTHENTICATION_UNVERIFIED",
        "SPECIALIZED_APPLICABILITY_UNVERIFIED","ARTIFACT_BYTES_UNVERIFIED","ADVISORY_ONLY","EVIDENCE_REUSE_PROHIBITED"]
    return report


def markdown(report):
    lines=["# M.E.S.H. CI04C — offline advisory report","",
           "Requested commit: "+str(report["requested_head"]),
           "Cross-component relationship: "+report["cross_component_status"],
           "Release: BLOCKED · Live transport: UNVERIFIED · Owner authentication: UNVERIFIED",""]
    for name,component in sorted(report["components"].items()):
        lines.append("## "+name)
        if "report" not in component:
            lines.append("BLOCKED — component input unavailable")
            continue
        r=component["report"]
        lines.append(component["classification"])
        if name=="CI04A":
            lines.append("Observed commit: "+r["commit"])
            lines.append("| Workflow | Offline observation | Run |")
            lines.append("| --- | --- | --- |")
            for k,v in sorted(r["workflows"].items()):
                rid=v.get("run_id")
                link=f"[{rid}](https://github.com/{REPOSITORY}/actions/runs/{rid})" if positive(rid) else "—"
                lines.append(f"| {k} | {v['status']} | {link} |")
        else:
            lines.append("| Release stage | Offline observation | Run |")
            lines.append("| --- | --- | --- |")
            for k,v in sorted(r["stages"].items()):
                rid=v.get("run_id")
                link=f"[{rid}](https://github.com/{REPOSITORY}/actions/runs/{rid})" if positive(rid) else "—"
                lines.append(f"| {k} | {v['status']} | {link} |")
        lines.append("")
    lines.extend(["Relationship blockers: "+(", ".join(report["blockers"]) or "none within offline matching scope"),
                  "Qualification remains BLOCKED; no release authority, evidence reuse or test reduction."])
    return "\n".join(lines)


def main():
    p=argparse.ArgumentParser(description=__doc__)
    group=p.add_mutually_exclusive_group(required=True)
    group.add_argument("--snapshot",type=Path)
    group.add_argument("--retained-aggregate",type=Path)
    p.add_argument("--inventory",type=Path)
    p.add_argument("--history",type=Path,required=True)
    p.add_argument("--runs",type=Path,required=True)
    p.add_argument("--observations",type=Path,required=True)
    p.add_argument("--owner-record",type=Path)
    p.add_argument("--head",required=True)
    p.add_argument("--role",choices=tuple(ROLES),required=True)
    p.add_argument("--historical-replay",action="store_true")
    p.add_argument("--format",choices=("json","markdown"),default="json")
    a=p.parse_args()
    try:
        if a.snapshot:
            snapshot=load(a.snapshot)
        else:
            require(a.inventory is not None and a.inventory.stat().st_size<=65536,"inventory required")
            snapshot=retained_snapshot(load(a.retained_aggregate),a.inventory.read_bytes())
        result=evaluate(snapshot,load(a.history),load(a.runs),load(a.observations),
                        load(a.owner_record) if a.owner_record else None,
                        head=a.head,role=a.role,historical=a.historical_replay)
    except (OSError,ValueError,KeyError,TypeError,AttributeError,RecursionError) as exc:
        result={"schema_version":1,"classification":"offline input rejected","requested_head":None,
                "cross_component_status":"BLOCKED","cross_component_match":False,"release_status":"BLOCKED",
                "current_qualification":"BLOCKED","live_transport":"UNVERIFIED","owner_authentication":"UNVERIFIED",
                "components":{},"blockers":["INPUT_UNAVAILABLE"],**AUTH,"limitations":LIMITS}
    print(markdown(result) if a.format=="markdown" else json.dumps(result,indent=2,sort_keys=True))
    # Never expose an exit-success status that could be mistaken for a release gate.
    return 2


if __name__=="__main__":
    raise SystemExit(main())
