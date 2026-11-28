"""CI02: optional public npm download-cache identity, never a test gate."""
from __future__ import annotations
import base64
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
from urllib.parse import urlsplit

FRONTEND = Path(__file__).resolve().parents[1] / "apps/pc-studio/frontend"
TOKEN = re.compile(r"[A-Za-z0-9._-]{1,64}")
VERSION = re.compile(r"v?[0-9]+\.[0-9]+\.[0-9]+(?:[-+][A-Za-z0-9.-]+)?")
INTEGRITY = re.compile(r"sha512-([A-Za-z0-9+/]+={0,2})")


def eligible_key(manifest: bytes, lock: bytes, os_name: str, arch: str,
                 node: str, npm: str) -> str | None:
    """No prefix reuse; unsafe/nonregistry/missing hashes disable the cache."""
    if not all(TOKEN.fullmatch(x) for x in (os_name, arch, node, npm)):
        return None
    if not VERSION.fullmatch(node) or not VERSION.fullmatch(npm):
        return None
    try:
        pkg, data = json.loads(manifest), json.loads(lock)
        if not isinstance(pkg, dict) or data.get("lockfileVersion") != 3:
            return None
        packages = data["packages"]
        if not isinstance(packages, dict) or "" not in packages or len(packages) < 2:
            return None
        for name, item in packages.items():
            if name == "":
                continue
            if not isinstance(item, dict) or item.get("link"):
                return None
            url = urlsplit(item.get("resolved", ""))
            if (url.scheme != "https" or url.netloc != "registry.npmjs.org"
                    or not url.path.endswith(".tgz") or url.query or url.fragment):
                return None
            match = INTEGRITY.fullmatch(item.get("integrity", ""))
            if not match or len(base64.b64decode(match.group(1), validate=True)) != 64:
                return None
    except (ValueError, TypeError, KeyError, AttributeError):
        return None
    digest = hashlib.sha256()
    for blob in (manifest, lock):
        digest.update(len(blob).to_bytes(8, "big"))
        digest.update(blob)
    return f"mesh-ci02-npm-v1-{os_name}-{arch}-{node}-{npm}-{digest.hexdigest()}"


def prepare_cache(cache: Path, restore_outcome: str, hit: str, project: Path) -> str:
    """Use only an exact successful restore; npm verifies/removes damaged content."""
    if restore_outcome == "success" and hit == "true":
        npm = "npm.cmd" if os.name == "nt" else "npm"
        try:
            result = subprocess.run([npm, "cache", "verify", "--cache", str(cache)], cwd=project)
            if result.returncode == 0:
                return "verified"
        except OSError:
            pass
        reason = "verification failed"
    else:
        reason = "restore unavailable"
    if cache.exists():
        shutil.rmtree(cache)
    print("CI02 " + reason + "; clean install")
    return "clean_fallback"


def main() -> None:
    key = None
    try:
        # npm.cmd on Windows; no shell interpolation of external input.
        npm = "npm.cmd" if os.name == "nt" else "npm"
        node_version = subprocess.check_output(["node", "--version"], text=True).strip()
        npm_version = subprocess.check_output([npm, "--version"], text=True).strip()
        key = eligible_key((FRONTEND / "package.json").read_bytes(),
                           (FRONTEND / "package-lock.json").read_bytes(),
                           os.environ.get("RUNNER_OS", ""), os.environ.get("RUNNER_ARCH", ""),
                           node_version, npm_version)
    except (OSError, subprocess.CalledProcessError, ValueError):
        pass
    print("CI02 public npm download cache: " + ("eligible" if key else "disabled"))
    if key:
        print("CI02 exact key: " + key)
    with Path(os.environ["GITHUB_OUTPUT"]).open("a", encoding="utf-8") as stream:
        stream.write("eligible=" + ("true" if key else "false") + "\n")
        stream.write("key=" + (key or "") + "\n")


if __name__ == "__main__":
    import sys
    if sys.argv[1:] == ["--prepare"]:
        result = prepare_cache(Path(os.environ["RUNNER_TEMP"]) / "mesh-ci02-npm",
                               os.environ.get("MESH_RESTORE_OUTCOME", ""),
                               os.environ.get("MESH_CACHE_HIT", ""), FRONTEND)
        print("CI02 cache preparation:", result)
    elif not sys.argv[1:]:
        main()
    else:
        raise SystemExit("Unsupported CI02 command")
