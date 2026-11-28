"""CI02 actual npm cold/recovered install trial; isolated temporary directories only."""
from __future__ import annotations

import base64
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
from tempfile import TemporaryDirectory
from time import perf_counter

from ci02_npm_cache import FRONTEND, prepare_cache

NPM = "npm.cmd" if os.name == "nt" else "npm"


def run_npm(project: Path, *args: str) -> float:
    start = perf_counter()
    subprocess.run([NPM, *args], cwd=project, check=True)
    return round(perf_counter() - start, 3)


def installed_identity(project: Path) -> dict:
    committed = json.loads((project / "package-lock.json").read_text(encoding="utf-8"))
    installed = json.loads((project / "node_modules/.package-lock.json").read_text(encoding="utf-8"))
    identity = {}
    for path, record in sorted(installed["packages"].items()):
        expected = committed["packages"][path]
        actual = {key: record.get(key) for key in ("version", "integrity", "resolved")}
        if actual != {key: expected.get(key) for key in actual}:
            raise ValueError("Installed lock differs: " + path)
        manifest = json.loads((project / path / "package.json").read_text(encoding="utf-8"))
        if manifest["version"] != actual["version"]:
            raise ValueError("Installed version differs: " + path)
        identity[path] = actual
    if not identity:
        raise ValueError("Empty installed dependency identity")
    return identity


def main() -> None:
    live = installed_identity(FRONTEND)
    lock = (FRONTEND / "package-lock.json").read_bytes()
    with TemporaryDirectory(prefix="mesh-ci02-recovery-") as temp:
        root = Path(temp)
        project = root / "project"
        project.mkdir()
        for name in ("package.json", "package-lock.json"):
            shutil.copy2(FRONTEND / name, project / name)
        cache = root / "cold"
        cold = run_npm(project, "ci", "--cache", str(cache))
        cold_identity = installed_identity(project)
        if cold_identity != live:
            raise ValueError("Clean dependency identity differs from standard installation")
        # Select an actual locked registry archive present in this isolated cache.
        react = cold_identity["node_modules/react"]["integrity"]
        hex_digest = base64.b64decode(react.split("-", 1)[1], validate=True).hex()
        content = cache / "_cacache/content-v2/sha512" / hex_digest[:2] / hex_digest[2:4] / hex_digest[4:]
        original = content.read_bytes()
        if hashlib.sha512(original).hexdigest() != hex_digest:
            raise ValueError("Expected actual React archive in isolated cache")
        # Deliberately corrupt only the temporary trial cache, never the shared cache.
        content.write_bytes(b"CI02 intentional corrupted archive")
        outcome = prepare_cache(cache, "success", "true", project)
        if content.exists() and hashlib.sha512(content.read_bytes()).hexdigest() != hex_digest:
            raise ValueError("Corrupt cache entry survived verification")
        recovered = run_npm(project, "ci", "--cache", str(cache))
        recovered_identity = installed_identity(project)
        if recovered_identity != cold_identity or (project / "package-lock.json").read_bytes() != lock:
            raise ValueError("Recovered install differs from clean identity or lock")
        print("CI02 actual cache recovery:", json.dumps({
            "cold_install_seconds": cold, "recovered_install_seconds": recovered,
            "cache_verification_outcome": outcome, "corrupt_entry_rejected": True,
            "installed_packages": len(live),
            "installed_identity_sha256": hashlib.sha256(
                json.dumps(live, sort_keys=True, separators=(",", ":")).encode()).hexdigest(),
            "lock_sha256": hashlib.sha256(lock).hexdigest(),
            "standard_cold_recovered_identity_equal": True,
        }, sort_keys=True))


if __name__ == "__main__":
    main()
