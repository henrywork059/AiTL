"""Bounded prospective CI03 process observations and contract, never reuse authority."""
from __future__ import annotations
import argparse
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import time

from ci03_evidence import ROOT, canonical, digest, fingerprint, git
from ci03_native_runtime import OUTPUTS, file_identity
from ci03_native_runtime_verify import AUTH, parse

WORKFLOW = ".github/workflows/sumo-evaluation-trial.yml"
INVENTORY = "AI_Traffic_Light/docs/CI03_NATIVE_INVENTORY.json"
NAMES = {"python", "python3", "sumo", "netconvert", "node", "msedge"}
# Only observed process/module files under these reviewed runtime locations are hashed.
MAX_SAMPLES = 360
MAX_MODULES = 768
MAX_BYTES = 4*1024*1024*1024
INTERVAL = 2
MAX_SETTINGS = 20000
SETTINGS = {"seed", "seeds", "duration", "duration_s", "step_length", "step_seconds",
            "ticks", "density", "policy", "mode", "scenario", "repeats", "sample_count",
            "vehicle_count", "pedestrian_count", "settings", "parameters"}
OUTPUT_OWNERS = dict(zip(OUTPUTS, (
    "smoke","topology","shadow","controlled","lanes","corridor","resource","projection",
    "density","publisher","metric","finite","http_native","http_compare","render_http","render_http",
    "matrix","midblock","palette","audit","render_midblock","render_midblock")))
LIMITS = ["Sampled process/module observations, not a complete process-load trace.",
          "Only named job descendants and approved runtime roots are observed; short-lived, inaccessible and orphaned processes may be missed.",
          "Hashes identify files read after first enumeration, not loaded memory, later same-path changes or signed publisher bytes.",
          "OS, GPU, driver, installer-generated and full external dependency closure remain unverified.",
          "Shared evidence and source-bound defaults do not establish independent suite reuse."]


def utc_now():
    return datetime.now(timezone.utc).isoformat()


def job_identity():
    return {"repository": os.environ["GITHUB_REPOSITORY"], "run_id": os.environ["GITHUB_RUN_ID"],
            "attempt": os.environ["GITHUB_RUN_ATTEMPT"], "job": os.environ["GITHUB_JOB"],
            "commit": os.environ["GITHUB_SHA"]}


def step_blocks(workflow):
    native = workflow.split("  windows-smoke:\n", 1)[1].split("\n  prospective-verify:\n", 1)[0]
    parts = re.split(r"(?m)(?=^      - (?:name|uses): )", native)[1:]
    return [(p.splitlines()[0][8:], p.rstrip()) for p in parts]


def settings_rows(value, path="$"):
    """Extract bounded explicit scalar settings from JSON outputs, never infer defaults."""
    if isinstance(value, dict):
        for k, v in sorted(value.items()):
            if k in SETTINGS and (v is None or type(v) in (bool, int, float, str)
                                 or isinstance(v, list) and all(type(x) in (int,float,bool,str) for x in v)
                                 and len(v) <= 100):
                yield {"path": path+"/"+k, "value": v}
            elif isinstance(v, (dict, list)):
                yield from settings_rows(v, path+"/"+k)
    elif isinstance(value, list):
        for i, v in enumerate(value):
            if isinstance(v, (dict,list)):
                yield from settings_rows(v, path+"/"+str(i))


def output_settings(rows, reader):
    result = []
    for r in rows:
        name = r["path"]
        if not name.endswith(".json") or r["size"] > 2*1024*1024:
            continue
        value = parse(reader(name))
        values = list(settings_rows(value))
        if values:
            result.append({"output": name, "fields": values})
        if sum(len(x["fields"]) for x in result) > MAX_SETTINGS:
            raise ValueError("settings observation bound exceeded")
    return result


def make_contract(source, workflow, inventory, final, process, settings):
    rows = inventory["steps"]
    blocks = step_blocks(workflow)
    if [x[0] for x in blocks] != [r["label"] for r in rows]:
        raise ValueError("inventory/workflow mismatch")
    seen = set()
    for r in rows:
        if r["id"] in seen or not set(r["dependencies"]) <= seen or r["retain_existing"] is not True:
            raise ValueError("invalid dependency graph")
        seen.add(r["id"])
    if not set(OUTPUT_OWNERS.values()) <= seen or set(OUTPUT_OWNERS) != set(OUTPUTS):
        raise ValueError("output ownership map")
    commands = [{"id": r["id"], "label": r["label"], "scope": r["scope"],
                 "dependencies": r["dependencies"], "command_yaml": block[1]}
                for r, block in zip(rows, blocks)]
    suites = {}
    for suite in ("core","compatibility","research"):
        closure = {r["id"] for r in rows if suite in r["scope"]}
        # Shared evidence dependencies, not fabricated execution edges.
        evidence = {"advisory", "closure", "runtime_native", "runtime_application", "runtime_final",
                    "prospective_preflight", "observer_start", "observer_stop", "prospective_contract", "artifact"}
        while True:
            more = closure | {d for r in rows if r["id"] in closure for d in r["dependencies"]}
            if more == closure:
                break
            closure = more
        suites[suite] = {"execution_steps": [r["id"] for r in rows if r["id"] in closure],
                         "shared_evidence_prerequisites": sorted(evidence),
                         "qualification_pass": False, "reuse_allowed": False}
    return {"schema_version": 1, "source": {k:source[k] for k in ("commit","tree","input_count","input_sha256")},
            "workflow_sha256": digest(workflow.encode("utf-8")),
            "inventory_sha256": digest(canonical(inventory)), "commands": commands,
            "commands_sha256": digest(canonical(commands)), "suites": suites,
            "shared_output_manifest_sha256": final["outputs"]["sha256"],
            "output_producers": OUTPUT_OWNERS,
            "output_attribution": "declared producer roots; all suites bind the full shared archive",
            "explicit_output_settings": settings, "settings_sha256": digest(canonical(settings)),
            "settings_scope": "explicit scalar fields in bounded JSON outputs; implicit defaults bound by source, not separately observed",
            "runtime": {"environment": final["environment"], "native": final["native"],
                        "packages_sha256": final["packages"]["sha256"],
                        "browser_and_node": final["browser_and_node"]},
            "process_observations_sha256": digest(canonical(process)),
            "current_advisory_required": True, "mandatory_detector_gates_required": True,
            "external_dependency_closure_verified": False, "historical_loaded_modules_verified": False,
            "qualification_pass": False, **{k: False for k in AUTH}, "limitations": LIMITS}


PS = r"""
$ErrorActionPreference='Stop'
$rows=@(Get-CimInstance Win32_Process | Select-Object ProcessId,ParentProcessId,Name)
$root=[int]$env:MESH_CI03_OBSERVER_ANCHOR
$known=@{}
$known[$root]=$true
do {
 $n=$known.Count
 foreach($p in $rows) { if($known.ContainsKey([int]$p.ParentProcessId)) {$known[[int]$p.ProcessId]=$true} }
} while($known.Count -gt $n)
$out=@()
foreach($p in $rows) {
 if(!$known.ContainsKey([int]$p.ProcessId)) {continue}
 $name=[IO.Path]::GetFileNameWithoutExtension($p.Name).ToLowerInvariant()
 if($name -notin @('python','python3','sumo','netconvert','node','msedge')) {continue}
 try {
  $proc=Get-Process -Id $p.ProcessId -ErrorAction Stop
  $modules=@($proc.Modules | ForEach-Object {$_.FileName})
  $out+=@{pid=[int]$p.ProcessId;name=$name;modules=$modules;error=$null}
 } catch {$out+=@{pid=[int]$p.ProcessId;name=$name;modules=@();error='module enumeration unavailable'}}
}
ConvertTo-Json -InputObject @($out) -Depth 5 -Compress
"""


def roots():
    return [("python", Path(sys.prefix)), ("windows", Path(os.environ["SystemRoot"])/"System32"),
            ("edge", Path(os.environ["ProgramFiles(x86)"])/"Microsoft/Edge/Application"),
            ("toolcache", Path(os.environ["RUNNER_TOOL_CACHE"]))]


def module_path(path, allowed):
    try:
        p = Path(path).resolve(strict=True)
        for label, root in allowed:
            if p.is_relative_to(root.resolve()) and p.is_file() and not p.is_symlink() and p.suffix.lower() in (".exe",".dll",".pyd"):
                rel = p.relative_to(root.resolve()).as_posix()
                if not any(w in rel.lower() for w in ("holdout","unscored","reserved-cohort")):
                    return label+"/"+rel, p
    except (OSError, ValueError):
        pass
    return None


def observe(directory, anchor):
    allowed = roots()
    result = {"schema_version": 1, "identity": job_identity(), "started": utc_now(), "ended": None,
              "sample_interval_s": INTERVAL, "samples": [], "modules": {}, "issues": [],
              "coverage_complete": False, "authority": False, "limitations": LIMITS}
    total = 0
    env = {**os.environ, "MESH_CI03_OBSERVER_ANCHOR": str(anchor)}
    directory.mkdir(exist_ok=True)
    def save():
        target = directory/"process-observations.json"
        temporary = directory/"process-observations.tmp"
        temporary.write_bytes(canonical(result)+b"\n")
        temporary.replace(target)
    save()
    (directory/"ready").touch()
    for i in range(MAX_SAMPLES):
        if (directory/"stop").exists():
            break
        sample = {"time": utc_now(), "processes": []}
        try:
            p = subprocess.run(["powershell","-NoProfile","-NonInteractive","-Command",PS],
                               env=env, capture_output=True, timeout=20, check=True)
            if len(p.stdout) > 4*1024*1024:
                raise ValueError("snapshot bound")
            for row in json.loads(p.stdout):
                if row["pid"] == os.getpid() or row["name"] not in NAMES:
                    continue
                refs = []
                unknown = 0
                for raw in row["modules"]:
                    admitted = module_path(raw, allowed)
                    if admitted is None:
                        unknown += 1
                        continue
                    name, path = admitted
                    if name not in result["modules"]:
                        size = path.stat().st_size
                        if len(result["modules"]) >= MAX_MODULES or total+size > MAX_BYTES:
                            unknown += 1
                            continue
                        try:
                            ident = file_identity(path)
                        except OSError:
                            unknown += 1
                            continue
                        total += ident["size"]
                        result["modules"][name] = ident
                    refs.append(name)
                sample["processes"].append({"pid": row["pid"], "name": row["name"],
                                             "module_refs": sorted(set(refs)), "unobserved_modules": unknown,
                                             "enumeration_error": row["error"]})
        except (OSError, ValueError, subprocess.SubprocessError) as exc:
            result["issues"].append({"sample": i, "error_type": type(exc).__name__})
        result["samples"].append(sample)
        save()
        for _ in range(INTERVAL*10):
            if (directory/"stop").exists():
                break
            time.sleep(.1)
    result["ended"] = utc_now()
    result["stop_requested"] = (directory/"stop").exists()
    result["hashed_bytes"] = total
    save()
    (directory/"done").touch()


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("action", choices=("start","observe","stop","contract"))
    p.add_argument("--anchor", type=int)
    a = p.parse_args()
    if sys.platform != "win32" or os.environ.get("GITHUB_ACTIONS") != "true":
        raise SystemExit("Windows CI only")
    temp = Path(os.environ["RUNNER_TEMP"]).resolve(strict=True)
    directory = temp/"mesh-ci03-prospective-control"
    runtime = temp/"mesh-ci03-runtime"
    if a.action == "start":
        directory.mkdir()
        # Current step shell's parent is Runner.Worker (or a job shell launcher).
        # Resolve the actual ancestor using CIM, never inspect process command lines.
        query = ("$p=Get-CimInstance Win32_Process -Filter 'ProcessId="+str(os.getpid())+"';"
                 "while($p -and $p.Name -ne 'Runner.Worker.exe') {"
                 "$p=Get-CimInstance Win32_Process -Filter ('ProcessId='+$p.ParentProcessId)};"
                 "if(!$p){exit 1};$p.ProcessId")
        anchor = int(subprocess.check_output(["powershell","-NoProfile","-Command",query], timeout=20).strip())
        with (directory/"observer.log").open("wb") as log:
            subprocess.Popen([sys.executable, "-B", __file__, "observe", "--anchor", str(anchor)],
                             stdin=subprocess.DEVNULL, stdout=log, stderr=log,
                             creationflags=subprocess.DETACHED_PROCESS | subprocess.CREATE_NEW_PROCESS_GROUP)
        for _ in range(100):
            if (directory/"ready").exists():
                return
            time.sleep(.1)
        raise RuntimeError("observer did not start")
    if a.action == "observe":
        observe(directory, a.anchor)
    elif a.action == "stop":
        (directory/"stop").touch()
        for _ in range(600):
            if (directory/"done").exists():
                break
            time.sleep(.1)
        else:
            raise RuntimeError("observer did not finish")
        (runtime/"process-observations.json").write_bytes((directory/"process-observations.json").read_bytes())
    elif a.action == "contract":
        source = fingerprint(ROOT, os.environ["GITHUB_SHA"])
        workflow = git(ROOT, "show", source["commit"]+":"+WORKFLOW).decode("utf-8")
        inventory = parse(git(ROOT, "show", source["commit"]+":"+INVENTORY))
        final = parse((runtime/"final.json").read_bytes())
        process = parse((runtime/"process-observations.json").read_bytes())
        settings = output_settings(final["outputs"]["files"], lambda name: (temp/name).read_bytes())
        contract = make_contract(source, workflow, inventory, final, process, settings)
        (runtime/"prospective.json").write_bytes(canonical(contract)+b"\n")


if __name__ == "__main__":
    main()
