"""Offline runtime-identity and output-scope checks using synthetic bytes only."""
import base64
import hashlib
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
from ci03_native_runtime import package_identity, output_manifest, OUTPUTS, file_identity


class Entry:
    def __init__(self, name, data):
        self.name = name
        self.size = len(data)
        self.hash = SimpleNamespace(mode="sha256",
                                    value=base64.urlsafe_b64encode(hashlib.sha256(data).digest()).decode().rstrip("="))

    def __str__(self):
        return self.name


class Distribution:
    metadata = {"Name": "fixture"}
    version = "1"

    def __init__(self, root, entries):
        self.root, self.files = root, entries

    def locate_file(self, entry):
        return self.root / str(entry)


def main():
    with TemporaryDirectory() as tmp:
        root = Path(tmp).resolve()
        original = b"fixture"
        path = root / "input.dll"
        path.write_bytes(original)
        dist = Distribution(root, [Entry("input.dll", original)])
        first = package_identity(dist, root)
        assert not first["issues"] and first["files"][0]["sha256"] == hashlib.sha256(original).hexdigest()
        path.write_bytes(b"changed")
        second = package_identity(dist, root)
        assert second["issues"] and second["files_sha256"] != first["files_sha256"]
        missing = Distribution(root, [Entry("missing.dll", original), Entry("../outside.dll", original)])
        assert len(package_identity(missing, root)["issues"]) == 2
        sample = root / OUTPUTS[0]
        sample.write_bytes(original)
        reserved = root / "mesh-native-unscored-holdout"
        reserved.mkdir()
        (reserved / "never-read.zip").write_bytes(b"synthetic fixture")
        observed = output_manifest(root, (OUTPUTS[0],))
        assert observed["files"] == [{"path": OUTPUTS[0], **file_identity(sample)}]
        for names in (("mesh-native-unscored-holdout",), (OUTPUTS[0], OUTPUTS[0]), ("../outside",)):
            try:
                output_manifest(root, names)
            except ValueError:
                pass
            else:
                raise AssertionError("Unapproved scope admitted")
        sample.write_bytes(b"changed")
        assert output_manifest(root, (OUTPUTS[0],))["sha256"] != observed["sha256"]
    print("[PASS] CI03 runtime identity, installed record mismatch and non-reserved output scope")


if __name__ == "__main__":
    main()
