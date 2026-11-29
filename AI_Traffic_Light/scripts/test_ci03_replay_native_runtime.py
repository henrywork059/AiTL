"""Focused offline tests of lock-bound npm archive comparison. Synthetic bytes only."""
import io
import json
import tarfile

from ci03_replay_native_runtime import compare_npm_archive, file_identity


def tarball(entries):
    output = io.BytesIO()
    with tarfile.open(fileobj=output, mode="w:gz") as tar:
        for name, data in entries:
            member = tarfile.TarInfo(name)
            if data is None:
                member.type = tarfile.DIRTYPE
                tar.addfile(member)
            elif data == "symlink":
                member.type = tarfile.SYMTYPE
                member.linkname = "outside"
                tar.addfile(member)
            else:
                member.size = len(data)
                tar.addfile(member, io.BytesIO(data))
    return output.getvalue()


def rejected(fn):
    try:
        fn()
    except ValueError:
        return
    raise AssertionError("Unsafe npm archive admitted")


def main():
    name = "node_modules/@types/example"
    package = {"version": "1.0.0", "integrity": "synthetic-only"}
    manifest = json.dumps({"name": "@types/example", "version": "1.0.0"}).encode()
    observed = {name + "/package.json": file_identity(manifest),
                name + "/index.d.ts": file_identity(b"fixture")}
    for root in ("package", "example"):
        entries = [(root, None), (root + "/package.json", manifest), (root + "/index.d.ts", b"fixture")]
        result = compare_npm_archive(tarball(entries), name, package, observed)
        assert result["matched"] == 2 and result["archive_root"] == root and not result["differences"]
    base = [("package/package.json", manifest), ("package/index.d.ts", b"fixture")]
    for member in ("other/index.d.ts", "../index.d.ts", "/package/index.d.ts",
                   "package/../index.d.ts", "package//index.d.ts", "package/./index.d.ts",
                   "package\\index.d.ts", "example/index.d.ts", "package/index.d.ts"):
        rejected(lambda: compare_npm_archive(tarball(base + [(member, b"bad")]), name, package, observed))
    rejected(lambda: compare_npm_archive(tarball(base + [("package/link", "symlink")]), name, package, observed))
    for wrong in ({"name": "wrong", "version": "1.0.0"}, {"name": "@types/example", "version": "2.0.0"}):
        rejected(lambda: compare_npm_archive(tarball([("package/package.json", json.dumps(wrong).encode())]),
                                             name, package, observed))
    rejected(lambda: compare_npm_archive(tarball([("package/index.d.ts", b"fixture")]), name, package, observed))
    changed = compare_npm_archive(tarball([("package/package.json", manifest),
                                           ("package/index.d.ts", b"changed")]), name, package, observed)
    assert changed["matched"] == 1 and len(changed["differences"]) == 1
    plain = "node_modules/plain"
    plain_manifest = json.dumps({"name": "plain", "version": "1.0.0"}).encode()
    rejected(lambda: compare_npm_archive(tarball([("plain/package.json", plain_manifest)]), plain, package, {}))
    print("[PASS] CI03 npm standard and scoped type roots, package identity, unsafe paths and retained differences")


if __name__ == "__main__":
    main()
