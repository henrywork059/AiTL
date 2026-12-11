"""CI04A: read-only push qualification observations, never a release/reuse gate.

Requires an independently reviewed copy of this tool and read-only GitHub access.
No dispatch, rerun, artifact download, test selection, or write to GitHub.
"""
from __future__ import annotations
import argparse
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import re
import subprocess

from ci03_provenance import REPOSITORY, REPO_ID, BRANCH, HEX40, HEX64, require, utc, unique_json
from ci03_evidence import canonical, digest

REVIEWED_HEAD = "bdcc85df5344e38d0b8c87223d8eaf76cf5883cb"
WORKFLOWS = {
    "ci03-bounded-qualification.yml": "9d6749d85ba4a561a15a9e3a78b6aef9e9dbd8e3",
    "ci03-edge-replay.yml": "c9e8c3e3b3f8e878d4070325136da06e885169e0",
    "ci03-native-runtime-replay.yml": "73c56cc8180836b7ec30d1a51a4b79ee600ab255",
    "ci03-toolchain-replay.yml": "fb3055045da100249d96ee209b0639f2e26aff00",
    "frontend-dependency-trial.yml": "29b7a0cafbdd3d3006f80843c847e24497cf79b7",
    "native-detector-batch-resource.yml": "359c9153d822516a1d740bd94da2f37a8de947cd",
    "native-detector-development.yml": "1d99a1a5efef524595cfd14bad76f78a63da041a",
    "native-detector-expanded-temporal.yml": "15b98885d78ee6b2b398a8fb286cb11cfa9ace63",
    "native-detector-method.yml": "6d066fdf01440ea1997ee1d9ff98c29bf9c7aca8",
    "native-detector-openvino.yml": "ddf004b129fc477634ce43af3143c73343483f80",
    "native-detector-profile.yml": "468c4e5db8ac115660fd393b142564f2da109ff8",
    "native-detector-resolution.yml": "248c64c17fbc793e4e7e5f3603f7270725574c56",
    "native-detector-reuse.yml": "15750995051587fd24fb3f3cf1b6a950241715d4",
    "native-detector-temporal-review.yml": "91a534b0e21080abe94234faffd774ebf7749b71",
    "native-detector-temporal.yml": "c6752349ff361832277581f7c3721e4631dae0e6",
    "native-detector-tick-truth.yml": "4adc1b2418ecdedc1f187831d337e068ed88d9f8",
    "native-detector-tiles.yml": "5e3c5c790ae9489df468e03f6b561da583eab57d",
    "native-reference-detector.yml": "553a796b207a70d24316f50884a7b91c5d90e419",
    "pc-studio-ci.yml": "fa17dd82ecf581743f0e75518c07dda3e588a737",
    "sumo-evaluation-trial.yml": "a5c1a7f10a81f3a983ff2ee41c21efae2c2c9f72",
    "three-renderer-trial.yml": "8bb40d87d0298dcf427bc9e04113847d7775feca"
}
PREFIX = ".github/workflows/"
STANDARD = "pc-studio-ci.yml"
NATIVE = "sumo-evaluation-trial.yml"
RENDERER = "three-renderer-trial.yml"
METHOD = "native-detector-method.yml"
OPENVINO = "native-detector-openvino.yml"
SPECIAL = {NATIVE, RENDERER, METHOD, OPENVINO}
DIAGNOSTICS = {name for name in WORKFLOWS if name.startswith("ci03-")} | {"frontend-dependency-trial.yml"}
FROZEN = set(WORKFLOWS) - {STANDARD} - SPECIAL - DIAGNOSTICS
INVENTORY = "AI_Traffic_Light/docs/CI03_NATIVE_INVENTORY.json"
INVENTORY_BLOB = "0037bc449568ff0743205c552a572452104734df"
COHORT = "Freeze fresh unscored detector cohort (no model access)"
RESERVED = "Reserved cohort authorization — explicit BLOCK (not qualification)"
AUTH = {"advisory_only": True, "reuse_allowed": False, "release_authority": False,
        "qualification_pass": False, "owner_acceptance": False, "migration_authorized": False,
        "research_authorized": False, "holdout_access": False, "reduced_testing": False}
LIMITS = [
    "Exact feature-branch/main push observations only; PR tested checkout and release verification are CI04B.",
    "Reviewed workflow blobs and API metadata are not a separately governed trusted approval policy.",
    "No inference of specialized applicability from missing runs, changed paths, or CI01 shadow suggestions.",
    "Artifact metadata is bound, not archive bytes; independent evidence inspection remains required.",
    "First attempts only for artifact binding; ambiguous multiple runs or later attempts remain blocked.",
    "No evidence reuse, release action, research access, or test selection.",
]
STANDARD_STEPS = {
    "backend-frontend": ["Compile","Structure","Install backend","Offline regressions","npm ci",
                         "Frontend data access regressions","Typecheck","Build","Blocking dependency audit (no automatic fixes)"],
    "seeded-network": ["Compile","Structure","Install backend","Execute paired seeded network evidence batch",
                       "Independently verify seeded network evidence","Run actions/upload-artifact@v4"],
    "checks": ["Require all existing qualification arms"],
    "ci01-shadow": ["CI01 classifier regression","CI01 shadow classification and historical replay",
                    "CI03 advisory source input observation"],
}
METHOD_STEPS = {"method": ["Install isolated CPU inference environment","Verify method and legacy batch regressions",
                          "Verify pinned development artifact provenance before retrieval","Retrieve pinned development inputs only",
                          "Execute schema-2 development-only regression","Run actions/upload-artifact@v4"]}
RENDERER_STEPS = {"windows-renderer": ["Resolve exact trial dependencies","Retain generated manifests",
    "Install exact resolved lock","Blocking security audit","Pure geometry regressions","Vehicle motion regressions",
    "Pedestrian motion regressions","Typecheck trial and production source","Build standalone renderer trial",
    "Headless WebGL smoke and screenshot","Existing frontend regression and build","Run actions/upload-artifact@v4"]}
ARTIFACTS = {
    STANDARD: {"mesh-seeded-network-evidence":"seeded-network","mesh-ci01-shadow":"ci01-shadow","mesh-ci03-inputs":"ci01-shadow"},
    NATIVE: {"sumo-1.28.0-synthetic-evidence":"windows-smoke","mesh-ci03-prospective-verification":"prospective-verify"},
    RENDERER: {"three-renderer-trial":"windows-renderer"},
    METHOD: {"mesh-28c-method-development":"method"},
    OPENVINO: {"mesh-28c-openvino-bound-explicit-fp32-development":"method"},
}


def api(path):
    # All paths are generated from validated SHAs, numeric IDs or reviewed filenames.
    # Explicit GET, fixed origin/repository. No token/response bodies in error messages.
    require(not path.startswith("/") and ".." not in path and "\\" not in path, "invalid API path")
    raw = subprocess.run(["gh","api","--hostname","github.com","--method","GET",
                          "-H","X-GitHub-Api-Version: 2022-11-28","repos/"+REPOSITORY+"/"+path],
                         env={**os.environ,"GH_PROMPT_DISABLED":"1"},capture_output=True,timeout=40,check=True).stdout
    require(len(raw) <= 16*1024*1024, "API response bound")
    return json.loads(raw,object_pairs_hook=unique_json,
                      parse_constant=lambda _: (_ for _ in ()).throw(ValueError("nonfinite JSON")))


def complete_page(page, key):
    rows=page[key]
    require(type(rows) is list and type(page["total_count"]) is int and page["total_count"]==len(rows)<=100,
            "incomplete or oversized API listing")
    return rows


def positive(value):
    return type(value) is int and value > 0


def native_steps(inventory):
    require(inventory["workflow"]==PREFIX+NATIVE and inventory["job"]=="windows-smoke"
            and len(inventory["steps"])==44, "native inventory identity")
    return {"windows-smoke":[("Run "+r["label"][6:]) if r["label"].startswith("uses: ") else r["label"][6:]
                             for r in inventory["steps"]],
            "prospective-verify":["Test prospective verifier on independent runner",
                                 "Independently recompute exact prospective native observations","Run actions/upload-artifact@v4"]}


def run_identity(run, name, workflow_id, sha, branch):
    require(positive(run["id"]) and run["workflow_id"]==workflow_id
            and run["path"]==PREFIX+name and run["head_sha"]==sha and run["head_branch"]==branch
            and run["event"]=="push", "run identity mismatch")
    for key in ("repository","head_repository"):
        require(run[key]["id"]==REPO_ID and run[key]["full_name"]==REPOSITORY,"repository mismatch")
    require(run["run_attempt"]==1,"attempt not independently bound")


def job_results(jobs, run, required, native=False):
    require(len(jobs)==len(required) and {j["name"] for j in jobs}==set(required)
            and len({j["id"] for j in jobs})==len(jobs),"missing or duplicate required jobs")
    by_name={}
    for j in jobs:
        name=j["name"]
        require(positive(j["id"]) and j["run_id"]==run["id"] and j["status"]=="completed"
                and j.get("head_sha",run["head_sha"])==run["head_sha"]
                and j.get("run_attempt",1)==1,"job identity mismatch")
        blocked=native and name=="windows-smoke"
        expected_job="failure" if blocked else "success"
        require(j["conclusion"]==expected_job,"unexpected job conclusion")
        steps=j["steps"]
        require(len({s["number"] for s in steps})==len(steps),"duplicate step number")
        # Repeated action names can occur (e.g. upload); every occurrence must succeed.
        for label in required[name]:
            matches=[s for s in steps if s["name"]==label]
            expected="skipped" if blocked and label==COHORT else "failure" if blocked and label==RESERVED else "success"
            require(matches and all(s["status"]=="completed" and s["conclusion"]==expected for s in matches),
                    "missing or unsuccessful required step: "+label)
        for s in steps:
            expected="skipped" if blocked and s["name"]==COHORT else "failure" if blocked and s["name"]==RESERVED else "success"
            # GitHub's post-action cleanup can skip following the explicit authorization failure.
            if blocked and s["name"].startswith("Post Run actions/") and s["conclusion"]=="skipped":
                continue
            require(s["status"]=="completed" and s["conclusion"]==expected,"unexpected step conclusion")
        by_name[name]=j
    return by_name


def bind_artifacts(artifacts, run, jobs, expected, now):
    require(len({a["id"] for a in artifacts})==len(artifacts),"duplicate artifact IDs")
    rows=[]
    for name,job_name in sorted(expected.items()):
        matches=[a for a in artifacts if a["name"]==name]
        require(len(matches)==1,"missing or duplicate required artifact")
        a=matches[0]
        link=a["workflow_run"]
        require(positive(a["id"]) and positive(a["size_in_bytes"]) and a["expired"] is False
                and re.fullmatch(r"sha256:[0-9a-f]{64}",a.get("digest") or "")
                and link["id"]==run["id"] and link["head_sha"]==run["head_sha"]
                and link["head_branch"]==run["head_branch"] and link["repository_id"]==REPO_ID
                and link["head_repository_id"]==REPO_ID,"artifact metadata mismatch")
        created=utc(a["created_at"])
        require(utc(jobs[job_name]["started_at"])<=created<=utc(jobs[job_name]["completed_at"])
                and created<=now<utc(a["expires_at"]),"artifact timing or expiry")
        rows.append({"name":name,"id":a["id"],"digest":a["digest"],"size_in_bytes":a["size_in_bytes"],
                     "expires_at":a["expires_at"],"bytes_verified":False})
    return rows


def scope(name):
    if name==STANDARD:
        return "mandatory_push"
    if name in SPECIAL:
        return "conditional_mandatory_applicability_unresolved"
    if name in FROZEN:
        return "research_frozen"
    return "diagnostic_only"


def classify_run(name, run, workflow_id, sha, branch, jobs, artifacts, inventory, now):
    result={"status":"BLOCKED","reason":"","run_id":run.get("id"),"run_attempt":run.get("run_attempt"),
            "execution_pass":False,"artifacts":[]}
    try:
        run_identity(run,name,workflow_id,sha,branch)
        result["actual_conclusion"]=run["conclusion"]
        if name in FROZEN:
            result["reason"]="research frozen; observed status never authorizes execution"
            return result
        if run["status"]!="completed":
            result["status"]="RUNNING" if run["status"] in ("queued","in_progress","waiting","requested","pending") else "BLOCKED"
            result["reason"]="run not completed"
            return result
        if name in DIAGNOSTICS:
            result["status"]="OBSERVED"
            result["reason"]="diagnostic outcome only, not mandatory qualification"
            return result
        if run["conclusion"] not in ("success","failure") or (run["conclusion"]=="failure" and name!=NATIVE):
            result["status"]="FAIL"
            result["reason"]="required execution did not succeed"
            return result
        if name==NATIVE and run["conclusion"]!="failure":
            raise ValueError("reserved authorization BLOCK missing")
        if name==NATIVE:
            # An unexpected test failure is distinct from the known authorization gate.
            failed=[(j.get("name"),s.get("name")) for j in jobs for s in j.get("steps",[])
                    if s.get("conclusion")=="failure"]
            if any(pair!=("windows-smoke",RESERVED) for pair in failed):
                result.update(status="FAIL",reason="unexpected native step failure")
                return result
        required=(STANDARD_STEPS if name==STANDARD else native_steps(inventory) if name==NATIVE
                  else RENDERER_STEPS if name==RENDERER else METHOD_STEPS)
        bound=job_results(jobs,run,required,native=name==NATIVE)
        result["artifacts"]=bind_artifacts(artifacts,run,bound,ARTIFACTS[name],now)
        result["jobs"]=[{"name":n,"id":j["id"],"conclusion":j["conclusion"]} for n,j in sorted(bound.items())]
        if name==NATIVE:
            result.update(status="BLOCKED",reason="reserved authorization BLOCK; non-reserved steps and verifier succeeded",
                          authorized_non_reserved_execution_pass=True)
        else:
            result.update(status="PASS",reason="execution and artifact metadata verified; archive bytes not verified",
                          execution_pass=True)
    except (ValueError,KeyError,TypeError) as exc:
        result.update(status="BLOCKED",reason=str(exc) if isinstance(exc,ValueError) else "incomplete metadata")
    return result


def collect(sha,branch,fetch=api,now=None):
    require(HEX40.fullmatch(sha) and branch in (BRANCH,"main"),"explicit full SHA and supported branch required")
    now=now or datetime.now(timezone.utc)
    initial=fetch("branches/"+branch)["commit"]["sha"]
    commit=fetch("git/commits/"+sha)
    require(commit["sha"]==sha and HEX40.fullmatch(commit["tree"]["sha"]),"commit identity")
    tree=fetch("git/trees/"+commit["tree"]["sha"]+"?recursive=1")
    require(tree["sha"]==commit["tree"]["sha"] and tree["truncated"] is False,"incomplete source tree")
    rows=tree["tree"]
    require(len({e["path"] for e in rows})==len(rows),"duplicate tree path")
    paths={e["path"]:e for e in rows}
    actual={p[len(PREFIX):]:e["sha"] for p,e in paths.items() if p.startswith(PREFIX) and e["type"]=="blob"}
    drift=sorted(k for k in set(WORKFLOWS)|set(actual) if WORKFLOWS.get(k)!=actual.get(k))
    inventory=None
    if paths.get(INVENTORY,{}).get("sha")==INVENTORY_BLOB:
        import base64,hashlib
        blob=fetch("git/blobs/"+INVENTORY_BLOB)
        require(blob["sha"]==INVENTORY_BLOB and blob["encoding"]=="base64","inventory blob metadata")
        raw=base64.b64decode(blob["content"])
        require(hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()==INVENTORY_BLOB,"inventory bytes")
        inventory=json.loads(raw,object_pairs_hook=unique_json)
    else:
        drift.append(INVENTORY)
    definitions=complete_page(fetch("actions/workflows?per_page=100"),"workflows")
    ids={}
    for w in definitions:
        require(positive(w["id"]) and w["path"].startswith(PREFIX),"workflow registry identity")
        name=w["path"][len(PREFIX):]
        require(name not in ids and w["id"] not in [v["id"] for v in ids.values()],"duplicate workflow registry")
        ids[name]=w
    runs=complete_page(fetch("actions/runs?head_sha="+sha+"&per_page=100"),"workflow_runs")
    require(len({r["id"] for r in runs})==len(runs) and all(r["head_sha"]==sha for r in runs),
            "duplicate or mismatched run listing")
    results={}
    for name in sorted(set(WORKFLOWS)|set(actual)):
        row={"scope":scope(name) if name in WORKFLOWS else "unreviewed","workflow_blob":actual.get(name),
             "status":"BLOCKED","reason":"","execution_pass":False,"artifacts":[]}
        candidates=[r for r in runs if r.get("path")==PREFIX+name and r.get("event")=="push"
                    and r.get("head_branch")==branch]
        row["observed_run_ids"]=[r["id"] for r in candidates]
        if name in drift or name not in ids or ids[name]["state"]!="active":
            row["reason"]="unreviewed, absent or inactive workflow definition"
        elif len(candidates)>1:
            row["reason"]="ambiguous multiple runs; no automatic selection"
        elif not candidates:
            row.update(status="BLOCKED" if name in FROZEN else "MISSING" if name==STANDARD else "NOT_RUN",
                       reason="research frozen" if name in FROZEN else "no exact push execution found; not a waiver")
        else:
            run_id=candidates[0]["id"]
            require(positive(run_id),"invalid run ID")
            run=fetch(f"actions/runs/{run_id}")
            require(run["id"]==run_id,"run endpoint mismatch")
            jobs=[]; artifacts=[]
            if name not in FROZEN|DIAGNOSTICS and run["status"]=="completed" and run["run_attempt"]==1:
                jobs=complete_page(fetch(f"actions/runs/{run_id}/attempts/1/jobs?per_page=100"),"jobs")
                artifacts=complete_page(fetch(f"actions/runs/{run_id}/artifacts?per_page=100"),"artifacts")
            row.update(classify_run(name,run,ids[name]["id"],sha,branch,jobs,artifacts,inventory,now))
        results[name]=row
    final=fetch("branches/"+branch)["commit"]["sha"]
    current=initial==final==sha
    unexpected=[r["id"] for r in runs if r.get("event")=="push" and r.get("head_branch")==branch
                and r.get("path") not in {PREFIX+n for n in actual}]
    if not current:
        # Preserve observed historical results but explicitly distinguish current-head eligibility.
        for row in results.values():
            if row["status"]=="PASS":
                row["historical_execution_status"]="PASS"
                row["status"]="STALE"
                row["execution_pass"]=False
                row["reason"]="observed execution is not current branch HEAD"
    return {"schema_version":1,"repository":REPOSITORY,"branch":branch,"commit":sha,"tree":tree["sha"],
            "reviewed_workflow_head":REVIEWED_HEAD,"observed_at":now.isoformat(),"branch_head_start":initial,
            "branch_head_end":final,"current_head":current,"workflow_definition_drift":drift,
            "unexpected_run_ids":unexpected,"workflows":results,
            "standard_execution_pass":current and not drift and not unexpected and results[STANDARD]["execution_pass"],
            "release_status":"BLOCKED","reason":"advisory only; specialized applicability, archive inspection and owner/release verification are separate",
            **AUTH,"limitations":LIMITS}


def markdown(report):
    lines=["# M.E.S.H. CI04A — advisory push observations",
           "Commit: "+report.get("commit","unknown"),"Release status: BLOCKED (no authority)",
           "", "| Workflow | Scope | Execution | Run |", "| --- | --- | --- | --- |"]
    for name,row in sorted(report.get("workflows",{}).items()):
        run=row.get("run_id")
        link=f"[{run}](https://github.com/{REPOSITORY}/actions/runs/{run})" if positive(run) else "—"
        lines.append(f"| {name} | {row['scope']} | {row['status']} | {link} |")
    lines.extend(["","PASS denotes execution and artifact metadata only, not release or byte-level artifact qualification.",
                  "Missing specialized results are not waivers. Evidence reuse prohibited."])
    return "\n".join(lines)


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--head",required=True)
    p.add_argument("--branch",choices=(BRANCH,"main"),default=BRANCH)
    p.add_argument("--format",choices=("json","markdown"),default="json")
    a=p.parse_args()
    try:
        report=collect(a.head,a.branch)
    except (ValueError,KeyError,TypeError,OSError,subprocess.SubprocessError) as exc:
        report={"schema_version":1,"commit":a.head if HEX40.fullmatch(a.head) else "invalid",
                "release_status":"BLOCKED","standard_execution_pass":False,
                "reason":"metadata collection failed: "+type(exc).__name__,**AUTH,"limitations":LIMITS}
        print(json.dumps(report,sort_keys=True,indent=2))
        return 2
    print(markdown(report) if a.format=="markdown" else json.dumps(report,sort_keys=True,indent=2))
    return 0 if report["standard_execution_pass"] else 2


if __name__=="__main__":
    raise SystemExit(main())
