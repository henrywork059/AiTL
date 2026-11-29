"""CI04B offline/read-only release-chain advisory verifier.

Input records must be independently retrieved by the caller. Neither these records
nor this verifier authenticate a human owner or authorize any release action.
No network calls, repository mutation, checkout, artifact downloads or test reuse.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import re
from tempfile import TemporaryDirectory

from check_structure import parse_version_file, REQUIRED_VERSION_FIELDS, VERSION_PATTERN
from ci03_provenance import REPOSITORY, REPO_ID, BRANCH, HEX40, require, utc, unique_json
from ci04_collect import AUTH, WORKFLOWS, PREFIX, STANDARD, STANDARD_STEPS, complete_page, positive
from ci_shadow_classifier import VERSION_TEXT

P = "AI_Traffic_Light/"
VERSION = P + "VERSION"
FRONTEND = P + "apps/pc-studio/frontend/src/constants/projectVersion.ts"
WORKFLOW = PREFIX + STANDARD
WORKFLOW_ID = 412332624
LEGACY_BLOB = "6a85f0b05ab4db8cccd4bba62aa6517c553a7a01"
LEGACY_RUNS = {46170543624, 46171206625, 46171976026, 46172039127}
LEGACY_CANDIDATE = "6046a8e7d15b9a17cf78f98181e1cc42fd9efd49"
SEEDED = ["Execute paired seeded network evidence batch", "Independently verify seeded network evidence",
          "Run actions/upload-artifact@v4"]
LEGACY_STEPS = STANDARD_STEPS["backend-frontend"] + SEEDED
METADATA_DOCS = ("CHANGELOG.md", "docs/START_HERE.md", "docs/LOCAL_TESTING.md",
                 "docs/TEST_READY_CHECKLIST.md", "docs/ROADMAP.md")
LIMITATIONS = [
    "Offline input records; no live GitHub transport, registry or independent owner authentication.",
    "Exact standard execution and source relationships only; specialized applicability and required artifact bytes remain unverified.",
    "Checkout log excerpts are caller-supplied observations; not independent trusted attestation.",
    "Historical replay is not qualification of a current candidate; no evidence reuse or release authority.",
    "Only same-version candidate-to-stable metadata promotion and ordinary two-parent merge; other release strategies require separate review.",
]


def sha(value):
    require(isinstance(value, str) and HEX40.fullmatch(value), "invalid full Git SHA")
    return value


def git_hash(kind, raw):
    return hashlib.sha1(kind.encode("ascii") + b" " + str(len(raw)).encode("ascii") + b"\0" + raw).hexdigest()


def verified_tree(rows, expected):
    """Rebuild Git directory objects from complete leaf records; detect omitted or altered paths."""
    require(isinstance(rows, list) and 0 < len(rows) <= 5000, "tree bounds")
    root = {}
    leaves = {}
    for row in rows:
        require(isinstance(row, list) and len(row) == 4, "invalid tree row")
        path, mode, kind, oid = row
        require(isinstance(path, str) and len(path) <= 1024 and not any(ord(c) < 32 for c in path)
                and "\\" not in path and all(s not in ("", ".", "..") for s in path.split("/")),
                "unsafe tree path")
        require(kind == "blob" and mode in ("100644", "100755", "120000"), "unsupported tree entry")
        sha(oid)
        require(path not in leaves, "duplicate tree path")
        leaves[path] = (mode, kind, oid)
        parts = path.split("/")
        node = root
        for part in parts[:-1]:
            child = node.setdefault(part, {})
            require(isinstance(child, dict), "tree path collision")
            node = child
        require(parts[-1] not in node, "tree path collision")
        node[parts[-1]] = (mode, oid)

    def directory(node):
        items = []
        for name, child in node.items():
            encoded = name.encode("utf-8")
            if isinstance(child, dict):
                mode, oid, suffix = "40000", directory(child), b"/"
            else:
                mode, oid = child
                suffix = b"\0"
            items.append((encoded + suffix, mode.encode("ascii") + b" " + encoded + b"\0" + bytes.fromhex(oid)))
        return git_hash("tree", b"".join(raw for _, raw in sorted(items)))
    require(directory(root) == sha(expected), "complete tree identity mismatch")
    return leaves


def commit_record(records, expected):
    sha(expected)
    c = records[expected]
    require(c["sha"] == expected, "commit identity mismatch")
    sha(c["tree"])
    require(isinstance(c["parents"], list) and len(set(c["parents"])) == len(c["parents"]), "invalid parents")
    for p in c["parents"]:
        sha(p)
    return c


def bound_text(blobs, commit, tree, path):
    b = blobs[commit][path]
    require(isinstance(b["text"], str), "missing text bytes")
    raw = b["text"].encode("utf-8")
    require(len(raw) <= 65536 and tree[path] == ("100644", "blob", b["sha"])
            and git_hash("blob", raw) == b["sha"], "release blob mismatch")
    return raw


def fields(raw):
    # Reuse canonical parser, additionally reject duplicate/unknown keys before parsing.
    keys = [line.strip().partition(":")[0].strip() for line in raw.decode("utf-8").splitlines()
            if line.strip() and not line.strip().startswith("#")]
    require(len(keys) == len(REQUIRED_VERSION_FIELDS) and set(keys) == set(REQUIRED_VERSION_FIELDS),
            "duplicate, missing or unknown VERSION field")
    with TemporaryDirectory() as temp:
        path = Path(temp) / "VERSION"
        path.write_bytes(raw)
        result = parse_version_file(path)
    require(all(result.get(k) for k in REQUIRED_VERSION_FIELDS), "empty VERSION field")
    for k in ("version", "previous_version", "passed_baseline"):
        require(VERSION_PATTERN.fullmatch(result[k]), "invalid version")
    return result


def checkout_sha(excerpt, job):
    require(isinstance(excerpt, list) and len(excerpt) == 2 and all(isinstance(x, str) for x in excerpt),
            "checkout observation missing")
    command = re.fullmatch(r'(\S+) \[command\]".*[/\\]git(?:\.exe)?" log -1 --format=%H', excerpt[0])
    output = re.fullmatch(r"(\S+) ([0-9a-f]{40})", excerpt[1])
    require(command is not None and output is not None, "invalid checkout observation")
    require(utc(job["started_at"]) <= utc(command[1]) <= utc(output[1]) <= utc(job["completed_at"]),
            "checkout observation outside job")
    return output[2]


def verify_run(detail, event, branch, source_sha, tested_sha, workflow_blob, checkouts, historical,
               pr_number=None, pr_base=None, pr_refs=None):
    run = detail["run"]
    require(positive(run["id"]) and run["head_sha"] == source_sha and run["head_branch"] == branch
            and run["event"] == event and run["path"] == WORKFLOW and run["workflow_id"] == WORKFLOW_ID
            and type(run["run_attempt"]) is int and run["run_attempt"] == 1
            and run["status"] == "completed" and run["conclusion"] == "success", "standard run identity or result")
    for k in ("repository", "head_repository"):
        require(run[k]["id"] == REPO_ID and run[k]["full_name"] == REPOSITORY, "wrong run repository")
    legacy = workflow_blob == LEGACY_BLOB
    require((legacy and historical and run["id"] in LEGACY_RUNS) or
            (not legacy and workflow_blob == WORKFLOWS[STANDARD]), "unreviewed workflow definition")
    jobs = complete_page(detail["jobs"], "jobs")
    required = {"checks": LEGACY_STEPS} if legacy else STANDARD_STEPS
    require(len(jobs) == len(required) and {j["name"] for j in jobs} == set(required)
            and len({j["id"] for j in jobs}) == len(jobs), "missing or duplicate standard jobs")
    observed = []
    for j in jobs:
        name = j["name"]
        require(positive(j["id"]) and j["run_id"] == run["id"] and j["run_attempt"] == 1
                and j["head_sha"] in ({source_sha, tested_sha} if event == "pull_request" else {source_sha})
                and j["status"] == "completed", "wrong job identity")
        if not legacy and event == "pull_request" and name == "seeded-network":
            require(j["conclusion"] == "skipped" and all(s["conclusion"] == "skipped" for s in j["steps"]),
                    "PR seeded arm differs from existing event policy")
            continue
        require(j["conclusion"] == "success", "standard job failed")
        require(utc(run["created_at"]) <= utc(j["started_at"]) <= utc(j["completed_at"]) <= utc(run["updated_at"]),
                "job outside run time")
        require(checkout_sha(checkouts[str(j["id"])], j) == tested_sha, "tested checkout mismatch")
        steps = j["steps"]
        require(len({s["number"] for s in steps}) == len(steps), "duplicate step number")
        needed = list(required[name]) + ["Run actions/checkout@v4"]
        for label in needed:
            matches = [s for s in steps if s["name"] == label]
            expected = "skipped" if legacy and event == "pull_request" and label in SEEDED else "success"
            require(matches and all(s["status"] == "completed" and s["conclusion"] == expected for s in matches),
                    "required step missing or not successful: " + label)
        for s in steps:
            expected = "skipped" if legacy and event == "pull_request" and s["name"] in SEEDED else "success"
            require(s["status"] == "completed" and s["conclusion"] == expected, "unexpected standard step result")
        observed.append(j["id"])
    if event == "pull_request":
        # The API may omit pull_requests (as it did for PR #12). In that case
        # require the actual checkout fetch ref in a recorded job log.
        linked = run.get("pull_requests", [])
        require(isinstance(linked,list), "PR association metadata malformed")
        if linked:
            require(len(linked)==1 and linked[0]["number"]==pr_number
                    and linked[0]["head"]["sha"]==source_sha
                    and linked[0]["base"]["sha"]==pr_base
                    and linked[0]["head"]["repo"]["id"]==linked[0]["base"]["repo"]["id"]==REPO_ID,
                    "PR run association mismatch")
        else:
            for j in jobs:
                if j["id"] not in observed:
                    continue
                line = (pr_refs or {})[str(j["id"])]
                prefix, separator, command = line.partition(" [command]")
                require(separator and utc(j["started_at"]) <= utc(prefix) <= utc(j["completed_at"])
                        and command.endswith("+"+tested_sha+":refs/remotes/pull/"+str(pr_number)+"/merge")
                        and " fetch " in command, "PR checkout ref observation mismatch")
    return {"run_id": run["id"], "source_sha": source_sha, "tested_sha": tested_sha,
            "checkout_observation_jobs": sorted(observed), "standard_execution_metadata_pass": True}


def owner_claim(claim, expected, tree):
    """Exact claim binding only; even a perfect claim is not owner authentication."""
    if claim is None:
        return {"status": "BLOCKED", "reason": "no separately supplied owner record", "authenticated": False}
    try:
        binding = {"repository": REPOSITORY, "candidate": expected["candidate"], "tree": tree,
                   "version": expected["version"], "previous_baseline": expected["baseline"],
                   "base": expected["base"], "pr_number": expected["pr_number"],
                   "accept_candidate": True, "authorize_merge": True, "authorize_promotion": True}
        require(isinstance(claim, dict) and set(claim) == set(binding), "owner record schema mismatch")
        require(all(type(claim[k]) is type(v) and claim[k] == v for k, v in binding.items()), "owner record binding mismatch")
        return {"status": "MATCHED_UNAUTHENTICATED", "reason": "record matches exact scope; identity and authority not authenticated",
                "authenticated": False}
    except (ValueError, KeyError, TypeError):
        return {"status": "BLOCKED", "reason": "owner record absent, malformed or mismatched", "authenticated": False}


def verify(history, runs, observations, claim=None, *, historical=False):
    report = {"schema_version": 1, "classification": "offline historical replay" if historical else "offline advisory input",
              "stages": {}, "release_status": "BLOCKED", "relationship_checks_pass": False,
              **AUTH, "limitations": LIMITATIONS}
    stages = report["stages"]
    active = "input_identity"
    try:
        e = history["expected"]
        require(history["schema_version"] == 1 and history["repository"] == REPOSITORY, "repository/schema mismatch")
        candidate, base, tested, merged, promoted = (sha(e[k]) for k in ("candidate", "base", "tested", "merge", "promotion"))
        require(len({candidate, base, tested, merged, promoted}) == 5, "distinct release commits required")
        require(positive(e["pr_number"]) and VERSION_PATTERN.fullmatch(e["version"])
                and VERSION_PATTERN.fullmatch(e["baseline"]), "invalid expected release state")
        v, b = [tuple(int(x) for x in e[k].split("_")) for k in ("version", "baseline")]
        require(v == (b[0], b[1], b[2]+1), "non-patch version transition outside bounded scope")
        require(not historical or candidate == LEGACY_CANDIDATE, "unreviewed historical release")
        commits = {s:commit_record(history["commits"], s) for s in (candidate, tested, merged, promoted)}
        trees = {}
        for c in commits.values():
            if c["tree"] not in trees:
                trees[c["tree"]] = verified_tree(history["trees"][c["tree"]], c["tree"])
        require(set(history["trees"]) == set(trees), "unexpected tree inputs")
        ct = commits[candidate]["tree"]
        pt = commits[promoted]["tree"]
        before, after = trees[ct], trees[pt]
        report["candidate"] = candidate
        report["promotion"] = promoted
        stages[active] = {"status":"PASS", "tree_count":len(trees), "candidate_leaf_count":len(before),
                          "promotion_leaf_count":len(after)}
        active = "candidate"
        cv = fields(bound_text(observations["blobs"], candidate, before, VERSION))
        cf = bound_text(observations["blobs"], candidate, before, FRONTEND)
        require(cv["version"] == e["version"] and cv["previous_version"] == cv["passed_baseline"] == e["baseline"]
                and cv["status"].startswith("Candidate"), "candidate baseline/version/status mismatch")
        require(VERSION_TEXT.fullmatch(cf) and cf.decode("utf-8").splitlines() ==
                [f'export const PROJECT_VERSION = "{e["version"]}";',
                 f'export const PROJECT_VERSION_LABEL = "{e["version"]} Candidate";'], "candidate frontend label mismatch")
        bundle = {VERSION, FRONTEND, *(P+x for x in METADATA_DOCS), P+"docs/PATCH_"+e["version"]+".md"}
        require(all(p in before and before[p][0] == "100644" for p in bundle), "incomplete candidate release bundle")
        require(len(runs) == 4 and len({d["run"]["id"] for d in runs.values()}) == 4
                and all(str(d["run"]["id"]) == key for key,d in runs.items()), "missing or duplicate stage runs")
        all_jobs = [j["id"] for d in runs.values() for j in d["jobs"]["jobs"]]
        require(len(all_jobs) == len(set(all_jobs)), "duplicate job across stage runs")
        def stage_run(event, branch, source, checkout):
            matching = [d for d in runs.values() if d["run"]["event"] == event and d["run"]["head_sha"] == source
                        and d["run"]["head_branch"] == branch]
            require(len(matching) == 1, "missing or duplicate exact stage run")
            wf = trees[commits[checkout]["tree"]][WORKFLOW]
            require(wf[0:2] == ("100644","blob"), "invalid workflow entry")
            return verify_run(matching[0], event, branch, source, checkout, wf[2], observations["checkouts"], historical,
                              pr_number=e["pr_number"], pr_base=base, pr_refs=observations.get("pr_refs"))
        stages[active] = {"status":"PASS", "version":cv["version"], "passed_baseline":cv["passed_baseline"],
                          **stage_run("push", BRANCH, candidate, candidate)}
        stages["owner_record"] = owner_claim(claim, e, ct)
        active = "pr"
        pr = history["pr"]
        require(positive(pr["id"]) and pr["number"] == e["pr_number"] and pr["state"] == "closed"
                and pr["merged"] is True and pr["merge_commit_sha"] == merged, "PR identity/state mismatch")
        for key, ref, expected in (("head", BRANCH, candidate), ("base", "main", base)):
            side = pr[key]
            require(side["sha"] == expected and side["ref"] == ref and side["repo"]["id"] == REPO_ID
                    and side["repo"]["full_name"] == REPOSITORY, "PR head/base/repository mismatch")
        require(commits[tested]["parents"] == [base,candidate] and commits[tested]["tree"] == ct,
                "PR tested merge parents or tree mismatch")
        pr_observation = stage_run("pull_request", BRANCH, candidate, tested)
        for key in ("candidate","pr"):
            rid = stages["candidate"]["run_id"] if key=="candidate" else pr_observation["run_id"]
            require(utc(runs[str(rid)]["run"]["updated_at"]) <= utc(pr["merged_at"]), "premerge CI not complete before merge")
        stages[active] = {"status":"PASS", "pr_number":pr["number"], "base":base, "head":candidate,
                          "tested_tree":ct, **pr_observation}
        active = "merge"
        require(commits[merged]["parents"] == [base,candidate] and commits[merged]["tree"] == ct,
                "merge parents or accepted candidate tree mismatch")
        stages[active] = {"status":"PASS", "tree_identical":True, "merge":merged,
                          **stage_run("push","main",merged,merged)}
        active = "promotion"
        require(commits[promoted]["parents"] == [merged], "promotion not direct child of merged commit")
        changed = sorted(k for k in before.keys() | after.keys() if before.get(k) != after.get(k))
        require({VERSION,FRONTEND} <= set(changed) <= bundle, "promotion outside metadata allowlist")
        require(all(k in before and k in after and before[k][:2] == after[k][:2] == ("100644","blob")
                    for k in changed), "promotion add/delete/type/mode change")
        pv = fields(bound_text(observations["blobs"], promoted, after, VERSION))
        pf = bound_text(observations["blobs"], promoted, after, FRONTEND)
        require(pv["version"] == cv["version"] == pv["passed_baseline"] and
                pv["previous_version"] == cv["previous_version"] and pv["status"] == "Stable - owner accepted",
                "promotion version/baseline/status mismatch")
        require(VERSION_TEXT.fullmatch(pf) and pf == cf.replace(b' Candidate";',b' Stable";'), "nonliteral frontend promotion")
        require(all(k in after for k in bundle), "incomplete promoted release bundle")
        stages[active] = {"status":"PASS", "changed_paths":changed, "version":pv["version"],
                          "passed_baseline":pv["passed_baseline"], **stage_run("push","main",promoted,promoted)}
        report["relationship_checks_pass"] = True
    except (ValueError, KeyError, TypeError, AttributeError, OSError, OverflowError, RecursionError) as exc:
        stages[active] = {"status":"BLOCKED", "reason":str(exc) if isinstance(exc,ValueError) else type(exc).__name__}
    # A successful relationship audit is never a current candidate or owner PASS.
    report["owner_acceptance"] = False
    report["release_authority"] = False
    return report


def load(path):
    require(path.stat().st_size <= 2*1024*1024, "input file size limit")
    return json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=unique_json,
                      parse_constant=lambda _: (_ for _ in ()).throw(ValueError("nonfinite JSON")))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--history",type=Path,required=True)
    p.add_argument("--runs",type=Path,required=True)
    p.add_argument("--observations",type=Path,required=True)
    p.add_argument("--owner-record",type=Path)
    p.add_argument("--historical-replay",action="store_true")
    a=p.parse_args()
    try:
        result=verify(load(a.history),load(a.runs),load(a.observations),
                      load(a.owner_record) if a.owner_record else None,historical=a.historical_replay)
    except (OSError,ValueError,KeyError,TypeError) as exc:
        result={"release_status":"BLOCKED","relationship_checks_pass":False,"reason":type(exc).__name__,
                **AUTH,"limitations":LIMITATIONS}
    print(json.dumps(result,indent=2,sort_keys=True))
    # Exit 0 is solely a successful historical regression, never release eligibility.
    return 0 if a.historical_replay and result["relationship_checks_pass"] else 2


if __name__ == "__main__":
    raise SystemExit(main())
