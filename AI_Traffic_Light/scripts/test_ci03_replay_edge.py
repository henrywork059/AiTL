"""Synthetic offline archive-admission checks. No executable payloads."""
import struct
import zlib
from ci03_replay_edge import safe_name, listing, member_role, select_msi, MSI_SHA, MSI_SIZE, HOST, EDGE_VERSION, embedded_7z_ranges, SEVEN_MAGIC


def rejected(fn):
    try:
        fn()
    except ValueError:
        return
    raise AssertionError("Unexpected admission")


def main():
    for name in ("../msedge.exe", "/msedge.exe", "x/../msedge.exe", "@payload", "-switch",
                 "x\\msedge.exe", "C:/msedge.exe", "x/*", "x/[a]", "x//a"):
        assert not safe_name(name), name
    assert safe_name("Edge-bin/158.0.4370.33/msedge.dll")
    rows = listing("Path = Binary.MicrosoftEdgeInstaller\nSize = 294000000\n\n"
                   "Path = Edge-bin/msedge.exe\nSize = 5316936\n\n"
                   "Path = README\nSize = 10\n")
    assert [member_role(r) for r in rows] == ["nested", "target", None]
    artifact = {"ArtifactName":"msi", "HashAlgorithm":"SHA256", "Hash":MSI_SHA,
                "SizeInBytes":MSI_SIZE, "Location":"https://"+HOST+"/fixture.msi"}
    def catalog(a):
        return [{"Product":"Stable","Releases":[{"ProductVersion":EDGE_VERSION,"Platform":"Windows",
                                                "Architecture":"x64","Artifacts":[a]}]}]
    assert select_msi(catalog(artifact)) == artifact["Location"]
    for key, value in (("Hash", "0"*64), ("SizeInBytes", 1), ("Location", "https://example.invalid/a")):
        rejected(lambda: select_msi(catalog({**artifact, key:value})))
    rejected(lambda: select_msi(catalog(artifact)*2))
    header = b"synthetic next header"
    body = b"synthetic packed data"
    fields = struct.pack("<QQI", len(body), len(header), zlib.crc32(header))
    archive = SEVEN_MAGIC + b"\x00\x04" + struct.pack("<I", zlib.crc32(fields)) + fields + body + header
    padded = b"MZfixture" + archive + b"trailer"
    assert embedded_7z_ranges(padded) == [(9, 9+len(archive))]
    assert embedded_7z_ranges(padded[:-8]) == []
    bad = bytearray(archive)
    bad[-1] ^= 1
    assert embedded_7z_ranges(bytes(bad)) == []
    bad = bytearray(archive)
    bad[12] ^= 1
    assert embedded_7z_ranges(bytes(bad)) == []
    print("[PASS] CI03 Edge publisher pin, bounded member selection and path admission")


if __name__ == "__main__":
    main()
