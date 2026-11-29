"""Offline tests of exact checksum, publisher origin, and recorded byte comparison."""
from ci03_replay_toolchain import checksum_for, trusted_url, observed_match
from ci03_replay_native_runtime import file_identity


def rejected(fn):
    try:
        fn()
    except ValueError:
        return
    raise AssertionError("Malformed evidence admitted")


def main():
    sha = "a"*64
    assert checksum_for(sha+"  win-x64/node.exe\n", "win-x64/node.exe") == sha
    rejected(lambda: checksum_for(sha+"  win-x86/node.exe\n", "win-x64/node.exe"))
    rejected(lambda: checksum_for((sha+"  win-x64/node.exe\n")*2, "win-x64/node.exe"))
    assert trusted_url("https://nodejs.org/dist/a", {"nodejs.org"})
    for url in ("http://nodejs.org/a", "https://nodejs.org.evil.invalid/a",
                "https://user@nodejs.org/a", "https://nodejs.org:444/a"):
        assert not trusted_url(url, {"nodejs.org"})
    assert observed_match(file_identity(b"observed"), b"observed")["matches_observed"]
    assert not observed_match(file_identity(b"observed"), b"changed!")["matches_observed"]
    print("[PASS] CI03 exact publisher checksums, URL scope and observed byte identity")


if __name__ == "__main__":
    main()
