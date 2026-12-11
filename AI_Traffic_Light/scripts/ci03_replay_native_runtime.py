"""One-time, read-only replay of the reviewed non-reserved CI03 runtime archive.

Fetch only the fixed native artifact, exact source metadata and approved external
package archives. Never install, import or execute any downloaded dependency.
"""
from __future__ import annotations

import argparse
import base64
import copy
from datetime import datetime, timezone
import hashlib
import io
import json
from pathlib import Path, PurePosixPath
import re
import subprocess
import sys
import tarfile
from tempfile import TemporaryDirectory
from urllib.parse import urlsplit
from urllib.request import Request, urlopen
from zipfile import ZipFile

REPO = "henrywork059/AiTL"
COMMIT = "c4062f3c5e1ea95faf7b0c0174478f0009ca638d"
TREE = "27a9e9cc17052f18adec236fca12441e4ce9dc63"
RUN = 46221246844
ARTIFACT = 15294211680
ARCHIVE = "f9ff19b667dd5cee94d1f9c82cac2dc07c388936da214a92dbaa0f195b9d8f7c"
WORKFLOW = "4294c65a539ae449de715e19381b7c80ae12cf14"
TREE_METADATA = "150f34c352d8ab2c5c3bbe700cb254cb7d2dee2e912a5dc4bdfd1622c142548f"
SOURCE_DIGEST = "0defba63e7d1047a4985924e70320764ecc5e1267d5bc02a64733899899a9f01"
RECEIPTS = {"native": "bcf65b339866170c51688a6619456bdd453b0dad15926786323117535438b5c5",
            "application": "aae323bd37dce07963c67515ea24cb0516d55ad0b272ae4f61b2c143a19370e4"}
APPROVED = {"ci03_evidence.py": "7d00c409473268c4f02f8053444a7504c5175d65",
            "ci03_provenance.py": "0cc81bb4092992bc703dca9bd5f660c3fc36ec3c",
            "ci03_native_runtime.py": "82aa1cf329a57d9e5440da9ad336148d770dc4d3",
            "ci03_native_runtime_verify.py": "5ae9a47ad8435ffa7a67708e7eb6da68e8ab02ad"}
MAX_DOWNLOAD = 256 * 1024 * 1024


def require(ok, message):
    if not ok:
        raise ValueError(message)


def git(root, *args):
    return subprocess.check_output(["git", "-C", str(root), *args]).decode("ascii").strip()


def api(path):
    return subprocess.check_output(["gh", "api", "--method", "GET", "-H",
                                    "X-GitHub-Api-Version: 2022-11-28", "repos/"+REPO+"/"+path])


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=True, allow_nan=False).encode("ascii")


def digest(data):
    return hashlib.sha256(data).hexdigest()


def external(url, host, limit):
    # No GitHub token or user credentials are attached to external requests.
    parts = urlsplit(url)
    require(parts.scheme == "https" and parts.hostname == host and not parts.username and not parts.password,
            "external origin outside approved scope")
    with urlopen(Request(url, headers={"User-Agent": "mesh-ci03-read-only-replay"}), timeout=60) as response:
        require(urlsplit(response.geturl()).hostname == host and urlsplit(response.geturl()).scheme == "https",
                "unexpected external redirect")
        data = response.read(limit + 1)
    require(0 < len(data) <= limit, "external download outside size bound")
    return data


def file_identity(data):
    return {"size": len(data), "sha256": digest(data)}


def compare_record(package, archive):
    """Compare original wheel members to the observed installed paths; never extract."""
    installed = {x["path"]: x for x in package["files"]}
    require(len(installed) == len(package["files"]), "duplicate package file")
    matched = set()
    differences = []
    skipped = []
    with ZipFile(io.BytesIO(archive)) as z:
        infos = z.infolist()
        require(len({i.filename for i in infos}) == len(infos)
                and sum(i.file_size for i in infos) <= 1024 * 1024 * 1024, "wheel bounds")
        for info in infos:
            if info.is_dir():
                continue
            name = info.filename
            require(not PurePosixPath(name).is_absolute() and "\\" not in name
                    and not any(x in ("", ".", "..") for x in name.split("/")), "wheel member path")
            parts = name.split("/")
            if name.endswith(".dist-info/RECORD"):
                skipped.append({"member": name, "reason": "installed RECORD rewritten by pip"})
                continue
            if parts[0].endswith(".data"):
                require(len(parts) >= 3, "wheel data path")
                kind, rest = parts[1], "/".join(parts[2:])
                if kind in ("purelib", "platlib"):
                    target = "Lib/site-packages/" + rest
                elif kind == "data":
                    target = rest
                elif kind == "scripts":
                    target = "Scripts/" + rest
                else:
                    skipped.append({"member": name, "reason": "unmapped wheel data category"})
                    continue
            else:
                target = "Lib/site-packages/" + name
            expected = file_identity(z.read(info))
            row = installed.get(target)
            if row and all(row[k] == expected[k] for k in expected):
                matched.add(target)
            else:
                differences.append({"member": name, "target": target, "expected": expected,
                                    "observed": None if row is None else {k: row[k] for k in expected}})
    # Installer-generated entry point launchers, INSTALLER, REQUESTED and rewritten
    # RECORD are not wheel members; preserve them as unmatched, never imply parity.
    return {"matched": len(matched), "differences": differences, "skipped": skipped,
            "observed_unmatched": sorted(set(installed) - matched)}


def wheels(reports):
    results = []
    for phase in ("native", "application"):
        report = reports[phase]
        receipts = report["pip_install"]["entries"]
        require(digest(canonical(receipts)) == RECEIPTS[phase], "unapproved receipt set")
        packages = {p["name"].lower().replace("_", "-"): p for p in report["packages"]["distributions"]}
        for r in receipts:
            name, version, sha = r["name"], r["version"], r["archive_sha256"]
            require(re.fullmatch(r"[A-Za-z0-9_.-]+", name) and re.fullmatch(r"[A-Za-z0-9_.+-]+", version)
                    and re.fullmatch(r"[0-9a-f]{64}", sha), "invalid receipt")
            meta = json.loads(external("https://pypi.org/pypi/"+name+"/"+version+"/json", "pypi.org", 8*1024*1024))
            files = [x for x in meta["urls"] if x.get("digests", {}).get("sha256") == sha
                     and x.get("filename", "").endswith(".whl")]
            require(len(files) == 1, "exact wheel missing from publisher index: " + name)
            selected = files[0]
            require(0 < selected["size"] <= MAX_DOWNLOAD, "wheel size")
            raw = external(selected["url"], "files.pythonhosted.org", MAX_DOWNLOAD)
            require(len(raw) == selected["size"] and digest(raw) == sha, "wheel byte identity")
            package = packages[name.lower().replace("_", "-")]
            require(package["version"] == version, "receipt/installed version mismatch")
            result = compare_record(package, raw)
            results.append({"phase": phase, "name": name, "version": version, "archive_sha256": sha,
                            "filename": selected["filename"], **result})
    return results


def compare_npm_archive(raw, name, package, observed):
    """Read a single lock-bound tarball without extracting it.

    npm normally uses package/, but DefinitelyTyped archives may use the
    unscoped package leaf instead. Require one approved root and verify the
    embedded package identity before treating member comparisons as evidence.
    """
    require(name.startswith("node_modules/"), "unapproved npm install path")
    package_name = name.rsplit("node_modules/", 1)[1]
    require(re.fullmatch(r"(?:@[a-zA-Z0-9_.-]+/)?[a-zA-Z0-9_.-]+", package_name)
            and all(p not in (".", "..") for p in package_name.split("/")), "invalid npm package name")
    allowed = {"package"}
    if package_name.startswith("@types/"):
        allowed.add(package_name.split("/")[1])
    matched = set()
    differences = []
    roots = set()
    package_identity = None
    with tarfile.open(fileobj=io.BytesIO(raw), mode="r:gz") as tar:
        total = 0
        seen = set()
        for member in tar:
            path = member.name
            if member.isdir():
                path = path.rstrip("/")
            parts = path.split("/")
            require("\\" not in path and not any(x in ("", ".", "..") for x in parts)
                    and parts[0] in allowed and path not in seen,
                    f"npm archive member path: {name}: {path!r}")
            seen.add(path)
            roots.add(parts[0])
            require(len(roots) == 1, f"mixed npm archive roots: {name}")
            if member.isdir():
                continue
            require(len(parts) > 1 and member.isfile(), f"unsupported npm member type: {name}: {path!r}")
            total += member.size
            require(total <= 512 * 1024 * 1024, "npm expanded size")
            relative = "/".join(parts[1:])
            key = name + "/" + relative
            stream = tar.extractfile(member)
            data = stream.read()
            require(len(data) == member.size, "npm member truncated")
            if relative == "package.json":
                package_identity = json.loads(data)
            expected = file_identity(data)
            row = observed.get(key)
            if row and all(row[k] == expected[k] for k in expected):
                matched.add(key)
            else:
                differences.append({"path": key, "expected": expected,
                                    "observed": None if row is None else {k: row[k] for k in expected}})
    require(isinstance(package_identity, dict) and package_identity.get("name") == package_name
            and package_identity.get("version") == package["version"],
            f"npm tarball package identity mismatch: {name}")
    return {"path": name, "version": package["version"], "integrity": package["integrity"],
            "archive_root": next(iter(roots)), "matched": len(matched),
            "differences": differences, "matched_paths": sorted(matched)}


def npm_archives(lock, final, checkpoint=None):
    observed = {r["path"]: r for r in final["browser_and_node"]["npm_installed"]["files"]}
    require(len(observed) == len(final["browser_and_node"]["npm_installed"]["files"]), "duplicate npm path")
    results = []

    def snapshot():
        covered = {p for r in results for p in r["matched_paths"]}
        return {"packages": [{k: v for k, v in r.items() if k != "matched_paths"} for r in results],
                "observed_unmatched": sorted(set(observed) - covered),
                "matched_unique_files": len(covered)}

    expected_packages = {name for name in lock["packages"] if name and name + "/package.json" in observed}
    require(expected_packages, "no installed lock-bound npm packages")
    for name in sorted(expected_packages):
        package = lock["packages"][name]
        url, integrity = package.get("resolved", ""), package.get("integrity", "")
        require(name.startswith("node_modules/") and re.fullmatch(r"sha512-[A-Za-z0-9+/=]+", integrity),
                "unapproved npm lock entry")
        raw = external(url, "registry.npmjs.org", MAX_DOWNLOAD)
        require(base64.b64encode(hashlib.sha512(raw).digest()).decode("ascii") == integrity[7:],
                "npm tarball integrity mismatch: " + name)
        results.append(compare_npm_archive(raw, name, package, observed))
        if checkpoint is not None:
            checkpoint(snapshot())
    require({r["path"] for r in results} == expected_packages, "npm package comparison incomplete")
    return snapshot()


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--source", type=Path, required=True)
    p.add_argument("--output", type=Path, required=True)
    a = p.parse_args()
    root = a.source.resolve()
    require(git(root, "rev-parse", "HEAD") == COMMIT and git(root, "rev-parse", "HEAD^{tree}") == TREE,
            "exact retained source required")
    require(not git(root, "status", "--porcelain", "--untracked-files=all"), "dirty retained source")
    scripts = root / "AI_Traffic_Light/scripts"
    for name, oid in APPROVED.items():
        path = "AI_Traffic_Light/scripts/" + name
        require(git(root, "rev-parse", "HEAD:"+path) == oid and git(root, "hash-object", str(scripts/name)) == oid,
                "reviewed verifier bytes mismatch")
    sys.path.insert(0, str(scripts))
    from ci03_evidence import fingerprint
    from ci03_native_runtime_verify import verify_runtime
    source = fingerprint(root, COMMIT)
    tree = json.loads(api("git/trees/"+TREE+"?recursive=1"))
    metadata = sorted([{"path": e["path"], "mode": e["mode"], "git_blob": e["sha"], "size": e["size"]}
                       for e in tree["tree"] if e["type"] == "blob"], key=lambda x: x["path"])
    require(tree["sha"] == TREE and tree["truncated"] is False and len(metadata) == 701
            and digest(canonical(metadata)) == TREE_METADATA
            and metadata == [{k: v for k, v in r.items() if k != "sha256"} for r in source["inputs"]]
            and source["input_sha256"] == SOURCE_DIGEST, "independent source fingerprint mismatch")
    run = json.loads(api(f"actions/runs/{RUN}"))
    jobs = json.loads(api(f"actions/runs/{RUN}/attempts/1/jobs?per_page=100"))
    listing = json.loads(api(f"actions/runs/{RUN}/artifacts?per_page=100"))
    require(run["id"] == RUN and jobs["total_count"] == len(jobs["jobs"]) == 1
            and listing["total_count"] == len(listing["artifacts"]), "metadata identity/completeness")
    artifacts = [x for x in listing["artifacts"] if x["id"] == ARTIFACT]
    require(len(artifacts) == 1 and artifacts[0]["digest"] == "sha256:"+ARCHIVE, "pinned artifact")
    artifact = artifacts[0]
    archive = api(f"actions/artifacts/{ARTIFACT}/zip")
    require(digest(archive) == ARCHIVE, "pinned archive bytes")
    inventory = json.loads((root/"AI_Traffic_Light/docs/CI03_NATIVE_INVENTORY.json").read_text(encoding="utf-8"))
    lock = (root/"AI_Traffic_Light/apps/pc-studio/backend/requirements-sumo-shadow-win-x64.txt").read_text(encoding="utf-8")
    kwargs = dict(run=run, jobs=jobs["jobs"], artifact=artifact, source=source,
                  approved_workflow_blob=WORKFLOW, inventory=inventory, lock=lock, now=datetime.now(timezone.utc))
    result = verify_runtime(archive, **kwargs)
    rejected = []

    def reject(label, raw=archive, **changes):
        try:
            verify_runtime(raw, **{**kwargs, **changes})
        except (ValueError, KeyError, TypeError):
            rejected.append(label)
        else:
            raise AssertionError("Adversarial case admitted: " + label)

    for key, value in (("run_attempt", 2), ("head_sha", "0"*40), ("conclusion", "success"), ("workflow_id", 0)):
        reject("run_"+key, run={**run, key: value})
    for key, value in (("digest", "sha256:"+"0"*64), ("expired", True), ("name", "wrong")):
        reject("artifact_"+key, artifact={**artifact, key: value})
    changed = copy.deepcopy(jobs["jobs"])
    next(x for x in changed[0]["steps"] if x["name"].startswith("Freeze fresh unscored"))["conclusion"] = "success"
    reject("cohort_not_skipped", jobs=changed)
    changed = copy.deepcopy(jobs["jobs"])
    next(x for x in changed[0]["steps"] if x["name"].startswith("Render actual midblock"))["conclusion"] = "failure"
    reject("unexpected_mandatory_failure", jobs=changed)
    reject("wrong_workflow_blob", approved_workflow_blob="0"*40)
    reject("source_fingerprint", source={**source, "input_sha256": "0"*64})
    with ZipFile(io.BytesIO(archive)) as z:
        reports = {p: json.loads(z.read("mesh-ci03-runtime/"+p+".json"))
                   for p in ("native", "application", "final")}
        require(not any("holdout" in n.lower() or "unscored" in n.lower() for n in z.namelist()), "unexpected scope")
        # Repack only already admitted non-reserved members. Simulated metadata
        # matching the repack must still not permit changed output bytes or authority.
        for label, target in (("changed_output", "mesh-sumo-smoke.json"),
                              ("forged_authority", "mesh-ci03-runtime/final.json")):
            out = io.BytesIO()
            with ZipFile(out, "w") as fake:
                for info in z.infolist():
                    data = z.read(info)
                    if info.filename == target:
                        if label == "changed_output":
                            data += b"\n"
                        else:
                            value = json.loads(data)
                            value["reuse_allowed"] = True
                            data = canonical(value)
                    fake.writestr(info.filename, data)
            raw = out.getvalue()
            reject(label, raw, artifact={**artifact, "size_in_bytes": len(raw), "digest": "sha256:"+digest(raw)})
    final = reports["final"]
    lock_bytes = (root/"AI_Traffic_Light/apps/pc-studio/frontend/package-lock.json").read_bytes()
    require(final["browser_and_node"]["package_lock"] == file_identity(lock_bytes), "source lock/runtime lock mismatch")
    result.update(independently_recomputed_inputs=701, source_input_sha256=SOURCE_DIGEST,
                  independent_tree_metadata_sha256=TREE_METADATA, reviewed_verifier_blobs=APPROVED,
                  adversarial_rejections=rejected, external_archive_comparison_completed=False,
                  external_dependency_closure_verified=False, independent_runtime_bytes_verified=False,
                  remaining_unknowns=["Preinstalled Python/pip/setuptools provenance", "OS and loaded DLL/driver identity",
                                      "Runner browser and Node binaries not independently retrieved",
                                      "Generated installer files and any package differences not attested"])
    a.output.write_bytes(canonical(result)+b"\n")
    # Retain the independent source/output verification even if external archives
    # are unavailable. A partial result cannot qualify the external comparison.
    wheel_results = wheels(reports)
    result["external_wheels"] = wheel_results
    native = reports["native"]
    engine = next(p for p in native["packages"]["distributions"] if p["name"] == "eclipse-sumo")
    engine_files = {r["path"]: r for r in engine["files"]}
    engine_comparison = next(r for r in wheel_results if r["phase"] == "native" and r["name"] == "eclipse-sumo")
    unmatched = set(engine_comparison["observed_unmatched"])
    for tool in ("sumo", "netconvert"):
        path = "Lib/site-packages/sumo/bin/" + tool + ".exe"
        require(path not in unmatched and all(engine_files[path][k] == native["native"][tool][k]
                                              for k in ("size", "sha256")), "native wheel executable mismatch")
    result["native_executable_wheel_members_verified"] = True
    a.output.write_bytes(canonical(result)+b"\n")
    def retain_npm_partial(snapshot):
        result["npm_archives"] = snapshot
        a.output.write_bytes(canonical(result)+b"\n")

    npm = npm_archives(json.loads(lock_bytes), final, checkpoint=retain_npm_partial)
    result["npm_archives"] = npm
    result["external_archive_comparison_completed"] = True
    a.output.write_bytes(canonical(result)+b"\n")
    print("CI03 runtime replay complete", len(rejected), "adversarial rejections",
          len(wheel_results), "wheel archives", len(npm["packages"]), "npm archives",
          "no reuse authority")


if __name__ == "__main__":
    main()
