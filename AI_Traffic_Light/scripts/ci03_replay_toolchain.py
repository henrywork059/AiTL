"""Read-only publisher comparison for one reviewed Windows runtime observation.

No installation, execution of downloaded code, new simulation, or research.
Publisher bytes are compared to recorded hashes, not historical loaded modules.
"""
from __future__ import annotations

import argparse
import hashlib
import io
import json
import re
from datetime import datetime, timezone
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.parse import urlsplit
from urllib.request import Request, HTTPRedirectHandler, build_opener
from zipfile import ZipFile

from ci03_replay_native_runtime import (api, canonical, compare_record, digest,
                                        file_identity, require, RUN, ARTIFACT, ARCHIVE,
                                        COMMIT, SOURCE_DIGEST)

REPLAY_RUN = 46222885181
REPLAY_ARTIFACT = 15294208418
REPLAY_SHA = "deaa8c5e63139126626ed4384e422bcb7fc133d80ba9d5e68c0c9a7023db4559"
REPLAY_HEAD = "ed0a502bb3d9a0cf49f6d25a68a32f645e0c23f6"
REPO_ID = 1293205103
BRANCH = "feature/interactive-3d-simulation"
PY_RELEASE = "3.10.11-11114431484"
PY_ASSET = 195976320
PY_ZIP = "python-3.10.11-win32-x64.zip"
PY_URL = "https://github.com/actions/python-versions/releases/download/" + PY_RELEASE + "/" + PY_ZIP
PY_INSTALLER = "https://www.python.org/ftp/python/3.10.11/python-3.10.11-amd64.exe"
PY_EMBED = "https://www.python.org/ftp/python/3.10.11/python-3.10.11-embed-amd64.zip"
NODE_ROOT = "https://nodejs.org/dist/v22.23.5/"
EDGE_VERSION = "158.0.4370.33"
EDGE_API = "https://edgeupdates.microsoft.com/api/products?view=enterprise"
IMAGE_API = "https://api.github.com/repos/actions/runner-images/releases/tags/win25-vs2026%2F20261123.321"
PHASES = ("native", "application", "final")
DENY = ("reuse_allowed", "release_authority", "migration_authorized",
        "research_authorized", "holdout_access")
PACKAGE_PINS = {
    "pip": ("26.3", "7ba3e2ec0ee913370adc98c047d6d797ff8c9dad1c7103f5c5798facf5ebc8d3"),
    "setuptools": ("65.5.0", "87c5fc59fb5b870fe9477bb0633ac6f4eae9fbf9552e05054674303ebb9db18e"),
}
MAX_BYTES = 128 * 1024 * 1024


def trusted_url(url, hosts):
    p = urlsplit(url)
    return (p.scheme == "https" and p.hostname in hosts and not p.username
            and not p.password and p.port in (None, 443))


def fetch(url, hosts, limit=MAX_BYTES):
    """Allowlist redirect destinations before making each request; no credentials."""
    require(trusted_url(url, hosts), "unapproved publisher URL")

    class RestrictedRedirect(HTTPRedirectHandler):
        def redirect_request(self, req, fp, code, msg, headers, newurl):
            require(trusted_url(newurl, hosts), "unapproved publisher redirect")
            return super().redirect_request(req, fp, code, msg, headers, newurl)

    opener = build_opener(RestrictedRedirect())
    with opener.open(Request(url, headers={"User-Agent": "mesh-ci03-toolchain-replay",
                                          "Accept": "*/*"}), timeout=60) as response:
        require(trusted_url(response.geturl(), hosts), "unapproved publisher destination")
        data = response.read(limit + 1)
    require(0 < len(data) <= limit, "publisher response exceeds bound")
    return data


def retained(run_id, artifact_id, sha, head, conclusion, path, name):
    run = json.loads(api(f"actions/runs/{run_id}"))
    require(run["id"] == run_id and run["head_sha"] == head and run["head_branch"] == BRANCH
            and run["status"] == "completed" and run["conclusion"] == conclusion
            and run["run_attempt"] == 1 and run["event"] == "push" and run["path"] == path,
            "retained run identity")
    for k in ("repository", "head_repository"):
        require(run[k]["id"] == REPO_ID and run[k]["full_name"] == "henrywork059/AiTL", "wrong repo")
    listing = json.loads(api(f"actions/runs/{run_id}/artifacts?per_page=100"))
    require(listing["total_count"] == len(listing["artifacts"]), "incomplete artifact listing")
    rows = [a for a in listing["artifacts"] if a["id"] == artifact_id]
    require(len(rows) == 1, "missing retained artifact")
    a = rows[0]
    link = a["workflow_run"]
    require(a["name"] == name and a["expired"] is False and a["digest"] == "sha256:"+sha
            and link["id"] == run_id and link["head_sha"] == head and link["head_branch"] == BRANCH
            and link["repository_id"] == link["head_repository_id"] == REPO_ID, "retained artifact binding")
    raw = api(f"actions/artifacts/{artifact_id}/zip")
    require(len(raw) == a["size_in_bytes"] and digest(raw) == sha, "retained archive digest")
    return raw


def checked_zip(raw):
    z = ZipFile(io.BytesIO(raw))
    infos = z.infolist()
    require(len(infos) == len({i.filename for i in infos})
            and sum(i.file_size for i in infos) <= 1024*1024*1024, "archive bounds")
    for i in infos:
        name = i.filename.rstrip("/") if i.is_dir() else i.filename
        require("\\" not in name and not any(p in ("", ".", "..") for p in name.split("/"))
                and not any(w in name.lower() for w in ("holdout", "unscored", "reserved-cohort")),
                "unapproved archive member")
    require(z.testzip() is None, "archive CRC")
    return z


def observed_toolchain():
    replay = retained(REPLAY_RUN, REPLAY_ARTIFACT, REPLAY_SHA, REPLAY_HEAD, "success",
                      ".github/workflows/ci03-native-runtime-replay.yml", "mesh-ci03-native-runtime-replay")
    with checked_zip(replay) as z:
        require(z.namelist() == ["mesh-ci03-runtime-replay.json"], "replay member set")
        verified = json.loads(z.read(z.namelist()[0]))
    require(verified["observations_verified"] is True
            and verified["external_archive_comparison_completed"] is True
            and verified["source_commit"] == COMMIT and verified["source_input_sha256"] == SOURCE_DIGEST
            and verified["artifact_id"] == ARTIFACT and verified["artifact_sha256"] == ARCHIVE
            and all(verified[k] is False for k in DENY), "unqualified retained replay")
    native = retained(RUN, ARTIFACT, ARCHIVE, COMMIT, "failure",
                      ".github/workflows/sumo-evaluation-trial.yml", "sumo-1.28.0-synthetic-evidence")
    with checked_zip(native) as z:
        reports = {p: json.loads(z.read("mesh-ci03-runtime/"+p+".json")) for p in PHASES}
    for p, report in reports.items():
        require(report["commit"] == COMMIT and report["run_id"] == str(RUN) and report["phase"] == p
                and all(report[k] is False for k in DENY), "phase identity")
        require(report["environment"] == reports["native"]["environment"], "environment drift")
        packages = {x["name"].lower(): x for x in report["packages"]["distributions"]}
        for name, (version, sha) in PACKAGE_PINS.items():
            package = packages[name]
            require(package["version"] == version and digest(canonical(package["files"])) == sha
                    and package["files_sha256"] == sha, "unapproved preinstalled package observation")
    final = reports["final"]["browser_and_node"]
    require(reports["native"]["environment"]["python"] == "3.10.11"
            and final["node"]["version"] == "v22.23.5" and final["edge"]["version"] == EDGE_VERSION
            and final["npm_version"] == "10.9.9", "unapproved observed toolchain")
    return reports


def published_wheel(package):
    name = package["name"].lower()
    version, sha = PACKAGE_PINS[name]
    require(package["version"] == version and digest(canonical(package["files"])) == sha,
            "unapproved wheel comparison")
    meta = json.loads(fetch(f"https://pypi.org/pypi/{name}/{version}/json", {"pypi.org"}, 8*1024*1024))
    require(meta["info"]["name"].lower() == name and meta["info"]["version"] == version, "PyPI identity")
    filename = f"{name}-{version}-py3-none-any.whl"
    rows = [r for r in meta["urls"] if r["filename"] == filename and r["packagetype"] == "bdist_wheel"]
    require(len(rows) == 1, "exact publisher wheel unavailable")
    row = rows[0]
    data = fetch(row["url"], {"files.pythonhosted.org"}, 16*1024*1024)
    require(len(data) == row["size"] and digest(data) == row["digests"]["sha256"], "publisher wheel digest")
    comparison = compare_record(package, data)
    return {"publisher": "PyPI release metadata", "name": name, "version": version,
            "archive_sha256": digest(data), "filename": filename, **comparison,
            "historical_install_receipt_available": False}


def checksum_for(text, filename):
    matches = [m.group(1) for line in text.splitlines()
               if (m := re.fullmatch(r"([a-f0-9]{64})[ \t]+\*?(.+)", line))
               and m.group(2) == filename]
    require(len(matches) == 1, "exact publisher checksum missing or ambiguous")
    return matches[0]


def observed_match(observed, raw):
    publisher = file_identity(raw)
    return {"observed": {k: observed[k] for k in ("size", "sha256")},
            "published": publisher,
            "matches_observed": all(observed[k] == publisher[k] for k in ("size", "sha256"))}


def node_comparison(observed):
    checksums = fetch(NODE_ROOT+"SHASUMS256.txt", {"nodejs.org"}, 1024*1024)
    expected = checksum_for(checksums.decode("ascii"), "win-x64/node.exe")
    raw = fetch(NODE_ROOT+"win-x64/node.exe", {"nodejs.org"})
    require(digest(raw) == expected, "Node publisher executable digest mismatch")
    return {"publisher_url": NODE_ROOT+"win-x64/node.exe", "checksum_sha256": expected,
            "checksum_manifest_sha256": digest(checksums),
            "checksum_signature_verified": False, **observed_match(observed, raw)}


def python_comparison(observed):
    result = {}
    meta = json.loads(fetch("https://api.github.com/repos/actions/python-versions/releases/tags/"+PY_RELEASE,
                            {"api.github.com"}, 8*1024*1024))
    rows = [a for a in meta["assets"] if a["id"] == PY_ASSET and a["name"] == PY_ZIP]
    require(meta["tag_name"] == PY_RELEASE and len(rows) == 1
            and rows[0]["browser_download_url"] == PY_URL, "Python setup asset identity")
    asset = rows[0]
    raw = fetch(PY_URL, {"github.com", "release-assets.githubusercontent.com", "objects.githubusercontent.com"})
    require(len(raw) == asset["size"], "Python setup asset size")
    if asset.get("digest") is not None:
        require(asset["digest"] == "sha256:"+digest(raw), "Python setup asset digest")
    result["actions_setup_asset"] = {"release": PY_RELEASE, "asset_id": PY_ASSET,
                                     "size": len(raw), "sha256": digest(raw),
                                     "published_digest": asset.get("digest")}
    with checked_zip(raw) as z:
        installers = [i.filename for i in z.infolist()
                      if not i.is_dir() and i.filename.split("/")[-1].lower() == "python-3.10.11-amd64.exe"]
        binaries = [i.filename for i in z.infolist()
                    if not i.is_dir() and i.filename.split("/")[-1].lower() == "python.exe"]
        result["setup_asset_members"] = [i.filename for i in z.infolist()]
        if len(binaries) == 1:
            result["setup_asset_python_exe"] = observed_match(observed, z.read(binaries[0]))
        if len(installers) == 1:
            original = fetch(PY_INSTALLER, {"www.python.org"}, 64*1024*1024)
            result["installer_comparison"] = {"publisher_url": PY_INSTALLER,
                                              "setup_member": installers[0],
                                              **observed_match(file_identity(z.read(installers[0])), original)}
    embed = fetch(PY_EMBED, {"www.python.org"}, 64*1024*1024)
    with checked_zip(embed) as z:
        require(z.namelist().count("python.exe") == 1, "CPython embedded executable missing")
        result["official_embedded_python"] = {"publisher_url": PY_EMBED,
                                              "archive_sha256": digest(embed),
                                              "publisher_signature_verified": False,
                                              **observed_match(observed, z.read("python.exe"))}
    return result


def edge_metadata():
    result = {"observed_version": EDGE_VERSION, "binary_bytes_verified": False,
              "exact_publisher_release_metadata_found": False}
    raw = fetch(EDGE_API, {"edgeupdates.microsoft.com"}, 16*1024*1024)
    rows = json.loads(raw)
    matches = []
    for product in rows:
        for release in product.get("Releases", []):
            if (release.get("ProductVersion") == EDGE_VERSION
                    and str(release.get("Platform", "")).lower() == "windows"
                    and str(release.get("Architecture", "")).lower() == "x64"):
                matches.append({"product": product.get("Product"), "version": EDGE_VERSION,
                                "platform": release["Platform"], "arch": release["Architecture"],
                                "artifacts": [{"name": a.get("ArtifactName"), "hash": a.get("Hash"),
                                               "hash_algorithm": a.get("HashAlgorithm"), "size": a.get("SizeInBytes"),
                                               "publisher_host": urlsplit(a.get("Location", "")).hostname}
                                              for a in release.get("Artifacts", [])]})
    result.update(metadata_sha256=digest(raw), exact_publisher_release_metadata_found=bool(matches),
                  matches=matches, limitation="Enterprise update API is a current catalog, not a complete historical archive; MSI metadata does not bind the installed EXE/DLL bytes.")
    return result


def runner_image_metadata():
    raw = fetch(IMAGE_API, {"api.github.com"}, 16*1024*1024)
    data = json.loads(raw)
    require(data["tag_name"] == "win25-vs2026/20261123.321", "unexpected runner image release")
    lines = [line for line in (data.get("body") or "").splitlines()
             if re.search(r"\b(edge|node(?:\.js)?|python|npm)\b", line, re.I)]
    return {"release_tag": data["tag_name"], "release_id": data["id"], "release_metadata_sha256": digest(raw),
            "relevant_release_notes": lines[:100], "not_binary_attestation": True}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    reports = observed_toolchain()
    packages = {p["name"].lower(): p for p in reports["native"]["packages"]["distributions"]}
    final = reports["final"]["browser_and_node"]
    result = {"schema_version": 1, "source_run": RUN, "source_artifact": ARTIFACT,
              "source_archive_sha256": ARCHIVE, "retained_replay_run": REPLAY_RUN,
              "retained_replay_artifact": REPLAY_ARTIFACT, "retained_replay_sha256": REPLAY_SHA,
              "comparisons": {}, "external_dependency_closure_verified": False,
              "independent_runtime_bytes_verified": False, **{k: False for k in DENY},
              "limitations": ["Only observed installed file hashes are compared; no historical loaded module trace.",
                              "Publisher HTTPS metadata is not independently verified publisher signatures.",
                              "Installer-generated files, full npm toolchain, unobserved stdlib/DLL/OS/driver bytes and process-load history remain unverified."]}
    def save():
        args.output.write_bytes(canonical(result)+b"\n")
    save()
    tasks = (("pip", lambda: published_wheel(packages["pip"])),
             ("setuptools", lambda: published_wheel(packages["setuptools"])),
             ("node", lambda: node_comparison(final["node"])),
             ("python", lambda: python_comparison(reports["native"]["environment"]["python_executable"])),
             ("edge", edge_metadata), ("runner_image", runner_image_metadata))
    for name, compare in tasks:
        try:
            result["comparisons"][name] = {"state": "comparison_completed", "evidence": compare()}
        except (HTTPError, URLError, TimeoutError) as exc:
            # A publisher may no longer retain an exact release. Preserve that
            # outcome, without substituting another version or granting authority.
            result["comparisons"][name] = {"state": "publisher_unavailable", "error_type": type(exc).__name__,
                                          "http_status": getattr(exc, "code", None)}
        save()
    print("CI03 toolchain publisher comparison finished; no release, research or reuse authority")


if __name__ == "__main__":
    main()
