"""Synthetic checks of native output and wheel receipt verifier; no actual research."""
import io
from zipfile import ZipFile
from ci03_evidence import canonical, digest, ROOT
from ci03_native_runtime import OUTPUTS
from ci03_native_runtime_verify import identity, verify_outputs, wheel_pins, verify_packages, parse


def rejected(fn):
    try:
        fn()
    except ValueError:
        return
    raise AssertionError("Malformed evidence admitted")


def main():
    path = ROOT / "AI_Traffic_Light/apps/pc-studio/backend/requirements-sumo-shadow-win-x64.txt"
    text = path.read_text(encoding="utf-8")
    assert len(wheel_pins(text)) == 5
    rejected(lambda: wheel_pins(text + "unknown==1.28.0 --hash=sha256:" + "0"*64))
    rejected(lambda: parse(b'{"a":1,"a":2}'))
    stream = io.BytesIO()
    rows = []
    with ZipFile(stream, "w") as z:
        for name in sorted(OUTPUTS):
            data = name.encode()
            z.writestr(name, data)
            rows.append({"path": name, **identity(data)})
    final = {"outputs": {"files": rows, "sha256": digest(canonical(rows))}}
    with ZipFile(stream) as z:
        verify_outputs(z, final, set(z.namelist()))
        rejected(lambda: verify_outputs(z, final, set(z.namelist()) - {OUTPUTS[0]}))
        changed = [dict(r) for r in rows]
        changed[0]["sha256"] = "0"*64
        rejected(lambda: verify_outputs(z, {"outputs": {"files": changed,
                 "sha256": digest(canonical(changed))}}, set(z.namelist())))
    packages = [{"name": "fixture", "version": "1", "files": [], "issues": ["fixture"],
                 "files_sha256": digest(canonical([]))}]
    report = {"packages": {"distributions": packages, "sha256": digest(canonical(packages)), "record_issues": 1}}
    assert verify_packages(report) == 1
    report["packages"]["record_issues"] = 0
    rejected(lambda: verify_packages(report))
    print("[PASS] CI03 native runtime output bytes, native lock, duplicate-key and record-issue verification")


if __name__ == "__main__":
    main()
