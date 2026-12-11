"""CI02 cache admission tests; stdlib only, no package installation."""
import base64
import json
from pathlib import Path
from ci02_npm_cache import FRONTEND, eligible_key

def main():
    package = b'{"name":"fixture"}'
    item = {"resolved": "https://registry.npmjs.org/a/-/a-1.0.0.tgz",
            "integrity": "sha512-" + base64.b64encode(b"a"*64).decode()}
    def lock(entry=item, version=3):
        return json.dumps({"lockfileVersion": version, "packages": {"": {}, "node_modules/a": entry}}).encode()
    def key(p=package, l=None, runtime=("Windows", "X64", "v22.1.0", "10.9.2")):
        return eligible_key(p, lock() if l is None else l, *runtime)
    baseline = key()
    assert baseline and baseline == key()
    assert key(package+b" ") != baseline and key(l=lock()+b" ") != baseline
    for i, other in enumerate(("Linux", "ARM64", "v22.2.0", "11.0.0")):
        runtime = ["Windows", "X64", "v22.1.0", "10.9.2"]
        runtime[i] = other
        assert key(runtime=runtime) and key(runtime=runtime) != baseline
    for bad in ({**item, "integrity": ""}, {**item, "integrity": "sha512-YQ=="},
                {**item, "resolved": "https://registry.npmjs.org.evil.invalid/a.tgz"},
                {**item, "resolved": "https://token@registry.npmjs.org/a.tgz"},
                {**item, "resolved": "file:../a.tgz"}, {**item, "link": True},
                {**item, "resolved": "https://registry.npmjs.org/a.tgz?secret=x"}):
        assert key(l=lock(bad)) is None
    assert key(l=lock(version=2)) is None
    assert key(l=b"{") is None
    assert key(runtime=("Windows", "X64", "bad\nkey", "10.9.2")) is None
    # Current manifests should be cache eligible; future intentionally
    # nonregistry dependencies may disable caching without breaking builds.
    actual = eligible_key((FRONTEND/"package.json").read_bytes(),
                          (FRONTEND/"package-lock.json").read_bytes(),
                          "Windows", "X64", "v22.1.0", "10.9.2")
    print("[PASS] exact runtime/manifest key and integrity admission; current lock: " +
          ("eligible" if actual else "disabled"))


if __name__ == "__main__":
    main()
