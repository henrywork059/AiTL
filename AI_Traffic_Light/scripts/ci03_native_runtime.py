"""CI03 native runtime/output observations. No research execution or evidence reuse."""
from __future__ import annotations

import argparse
import base64
import hashlib
from importlib import metadata
import json
import os
from pathlib import Path
import platform
import shutil
import subprocess
import sys
from urllib.parse import urlsplit

from ci03_evidence import ROOT, canonical, digest, fingerprint, git

OUTPUTS = (
    "mesh-sumo-smoke.json",
    "mesh-sumo-topology",
    "mesh-sumo-shadow.json",
    "mesh-sumo-controlled-shadow.json",
    "mesh-sumo-lanes.json",
    "mesh-sumo-corridor.json",
    "mesh-sumo-migration.json",
    "mesh-sumo-projection",
    "mesh-sumo-density-capture.json",
    "mesh-sumo-publisher.json",
    "mesh-sumo-gate-metrics",
    "mesh-sumo-finite-fixture",
    "mesh-sumo-native-evaluation",
    "mesh-sumo-http-compatibility",
    "mesh-native-actual.png",
    "mesh-native-actual-detail.png",
    "mesh-sumo-policy-matrix",
    "mesh-sumo-midblock",
    "mesh-native-detector-batch.json",
    "mesh-s04-independent-audit.json",
    "mesh-midblock-actual.png",
    "mesh-midblock-actual-detail.png",
)
LIMITATIONS = [
    "Runner observations are candidate-produced, not independently trusted attestations.",
    "Installed RECORD files and wheel reports do not prove every OS DLL or preinstalled/toolchain byte.",
    "Browser executable/DLL and npm files are observed; GPU driver and OS dependency closure are unverified.",
    "No native evidence reuse, release, migration, physical output, or research authority.",
]


def file_identity(path):
    h = hashlib.sha256()
    count = 0
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            count += len(chunk)
            h.update(chunk)
    return {"size": count, "sha256": h.hexdigest()}


def safe_file(root, path):
    """Reject escaping paths and symlinks before reading."""
    resolved = path.resolve(strict=True)
    if not resolved.is_relative_to(root.resolve()) or path.is_symlink() or not resolved.is_file():
        raise ValueError("Unapproved dependency or output path")
    return resolved


def package_identity(dist, prefix):
    rows = []
    issues = []
    records = dist.files
    if records is None:
        issues.append("missing installed RECORD")
    for entry in sorted(records or (), key=str):
        name = str(entry).replace("\\", "/")
        if name.endswith(".pyc") or "__pycache__" in name.split("/"):
            continue
        try:
            path = safe_file(prefix, Path(dist.locate_file(entry)))
        except (OSError, ValueError):
            issues.append("missing or out-of-prefix RECORD member: " + name)
            continue
        row = {"path": path.relative_to(prefix.resolve()).as_posix(), **file_identity(path)}
        claimed = entry.hash
        if claimed is not None:
            row["record_hash"] = {"algorithm": claimed.mode, "value": claimed.value}
            if claimed.mode != "sha256" or base64.urlsafe_b64encode(
                    bytes.fromhex(row["sha256"])).decode("ascii").rstrip("=") != claimed.value:
                issues.append("installed RECORD hash mismatch: " + name)
        if entry.size is not None and entry.size != row["size"]:
            issues.append("installed RECORD size mismatch: " + name)
        rows.append(row)
    return {"name": dist.metadata["Name"], "version": dist.version, "files": rows,
            "files_sha256": digest(canonical(rows)), "issues": issues}


def packages():
    rows = [package_identity(d, Path(sys.prefix)) for d in metadata.distributions()]
    rows.sort(key=lambda p: (p["name"].lower(), p["version"]))
    return {"distributions": rows, "sha256": digest(canonical(rows)),
            "record_issues": sum(len(p["issues"]) for p in rows)}


def install_report(path):
    report = json.loads(path.read_text(encoding="utf-8"))
    if report.get("version") != "1":
        raise ValueError("Unexpected pip install report schema")
    rows = []
    for item in report["install"]:
        info = item["download_info"]
        source = urlsplit(info["url"])
        # Never store full URLs, auth information, environment or query parameters.
        hashes = info.get("archive_info", {}).get("hashes", {})
        rows.append({"name": item["metadata"]["name"], "version": item["metadata"]["version"],
                     "scheme": source.scheme, "host": source.hostname,
                     "archive_sha256": hashes.get("sha256"), "requested": item.get("requested")})
    return {"pip_version": report["pip_version"], "entries": rows,
            "missing_archive_hashes": sum(not row["archive_sha256"] for row in rows)}


def read_tree(root, directory):
    """Hash a reviewed directory only, not arbitrary runner storage."""
    rows = []
    if directory.is_symlink():
        raise ValueError("Symlink directory not admitted")
    if directory.is_file():
        path = safe_file(root, directory)
        return [{"path": path.relative_to(root.resolve()).as_posix(), **file_identity(path)}]
    if not directory.is_dir() or not directory.resolve().is_relative_to(root.resolve()):
        raise ValueError("Missing or escaping directory")
    for folder, dirs, files in os.walk(directory, followlinks=False):
        dirs.sort()
        for name in dirs:
            if any(word in name.lower() for word in ("holdout", "reserved-cohort", "unscored")):
                raise ValueError("Reserved-like directory not admitted")
            if (Path(folder) / name).is_symlink():
                raise ValueError("Symlink directory not admitted")
        for name in sorted(files):
            path = Path(folder) / name
            if any(word in part.lower() for part in path.relative_to(root).parts
                   for word in ("holdout", "reserved-cohort", "unscored")):
                raise ValueError("Reserved-like payload not admitted")
            path = safe_file(root, path)
            rows.append({"path": path.relative_to(root.resolve()).as_posix(), **file_identity(path)})
    return sorted(rows, key=lambda row: row["path"])


def output_manifest(root, names=OUTPUTS):
    if not names or not set(names) <= set(OUTPUTS) or len(set(names)) != len(names):
        raise ValueError("Unapproved output scope")
    rows = []
    for name in names:
        rows.extend(read_tree(root, root / name))
    rows.sort(key=lambda row: row["path"])
    if not rows or len({r["path"] for r in rows}) != len(rows):
        raise ValueError("Empty or ambiguous output manifest")
    return {"files": rows, "sha256": digest(canonical(rows))}


def command(*args, cwd=None):
    return subprocess.check_output(args, cwd=cwd, text=True, timeout=60).strip()


def native_binaries():
    directory = Path(os.environ["SUMO_HOME"]) / "bin"
    rows = {}
    for name in ("sumo", "netconvert"):
        exe = safe_file(directory, directory / (name + ".exe"))
        banner = command(str(exe), "--version").splitlines()[0]
        if "1.28.0" not in banner:
            raise ValueError("Unexpected native executable version")
        rows[name] = {"version_banner": banner, **file_identity(exe)}
    return rows


def browser_and_node():
    frontend = ROOT / "AI_Traffic_Light/apps/pc-studio/frontend"
    node = Path(shutil.which("node") or "").resolve(strict=True)
    edge_root = Path(os.environ["ProgramFiles(x86)"]) / "Microsoft/Edge/Application"
    edge = safe_file(edge_root, edge_root / "msedge.exe")
    escaped = str(edge).replace("'", "''")
    version = command("powershell", "-NoProfile", "-Command",
                      "(Get-Item -LiteralPath '" + escaped + "').VersionInfo.FileVersion")
    if not version or any(c not in "0123456789." for c in version):
        raise ValueError("Unexpected Edge file version")
    dll = safe_file(edge_root, edge_root / version / "msedge.dll")
    rows = read_tree(frontend, frontend / "node_modules")
    return {"node": {"version": command(str(node), "--version"), **file_identity(node)},
            "npm_version": command("cmd.exe", "/d", "/c", "npm --version", cwd=frontend),
            "package_lock": file_identity(frontend / "package-lock.json"),
            "npm_installed": {"files": rows, "sha256": digest(canonical(rows))},
            "edge": {"version": version, "executable": file_identity(edge), "dll": file_identity(dll)}}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--phase", choices=("native", "application", "final"), required=True)
    phase = parser.parse_args().phase
    if os.environ.get("GITHUB_ACTIONS") != "true" or sys.platform != "win32":
        raise SystemExit("Native runtime observation is restricted to Windows GitHub Actions")
    temp = Path(os.environ["RUNNER_TEMP"]).resolve(strict=True)
    out = temp / "mesh-ci03-runtime"
    out.mkdir(exist_ok=True)
    commit = os.environ["GITHUB_SHA"]
    if git(ROOT, "rev-parse", "HEAD").decode().strip() != commit:
        raise ValueError("Exact checkout required")
    report = {"schema_version": 1, "phase": phase, "repository": os.environ["GITHUB_REPOSITORY"],
              "run_id": os.environ["GITHUB_RUN_ID"], "attempt": os.environ["GITHUB_RUN_ATTEMPT"],
              "job": os.environ["GITHUB_JOB"], "commit": commit,
              "tree": git(ROOT, "rev-parse", "HEAD^{tree}").decode().strip(),
              "environment": {"os": platform.platform(), "arch": platform.machine(),
                              "runner_image_os": os.environ.get("ImageOS"),
                              "runner_image_version": os.environ.get("ImageVersion"),
                              "python": platform.python_version(),
                              "python_executable": file_identity(Path(sys.executable))},
              "native": native_binaries(), "packages": packages(),
              "reuse_allowed": False, "release_authority": False, "migration_authorized": False,
              "research_authorized": False, "holdout_access": False, "limitations": LIMITATIONS}
    if phase == "native":
        report["source"] = fingerprint(ROOT, commit)
        report["pip_install"] = install_report(temp / "mesh-ci03-native-pip.json")
    elif phase == "application":
        report["pip_install"] = install_report(temp / "mesh-ci03-backend-pip.json")
    else:
        for earlier in ("native", "application"):
            prior = json.loads((out / (earlier + ".json")).read_text(encoding="utf-8"))
            for key in ("repository", "run_id", "attempt", "job", "commit", "tree"):
                if prior[key] != report[key]:
                    raise ValueError("Phase identity mismatch")
        report["application_package_drift"] = prior["packages"]["sha256"] != report["packages"]["sha256"]
        report["browser_and_node"] = browser_and_node()
        report["outputs"] = output_manifest(temp)
        report["prior_phase_files"] = {p: file_identity(out / (p + ".json"))
                                       for p in ("native", "application")}
    path = out / (phase + ".json")
    path.write_bytes(canonical(report) + b"\n")
    print("CI03 runtime observation", phase, "sha256", file_identity(path)["sha256"],
          "installed RECORD issues", report["packages"]["record_issues"])


if __name__ == "__main__":
    main()
