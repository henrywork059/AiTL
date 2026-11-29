"""Bounded read-only inspection of one publisher-bound Edge MSI.

Never invoke msiexec, install the browser, or execute any extracted payload.
Only a preinstalled archive parser is invoked, with no filesystem extraction
of archive-selected paths. No historical loaded-module or reuse attestation.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import mmap
import struct
import zlib
from pathlib import Path, PurePosixPath
import re
import shutil
import subprocess
from tempfile import TemporaryDirectory
from urllib.error import HTTPError, URLError

from ci03_replay_toolchain import (retained, checked_zip, fetch, trusted_url, DENY,
                                   EDGE_API, EDGE_VERSION, observed_toolchain)
from ci03_replay_native_runtime import canonical, digest, require, RUN, ARTIFACT, ARCHIVE

PUBLISHER_RUN = 46223504926
PUBLISHER_ARTIFACT = 15294827547
PUBLISHER_HEAD = "d960349450d1619d892c8fe91ab22bc0185a1a4b"
PUBLISHER_SHA = "5e2d719d8eb362193c726353a4350a0e821c5bbe846a7e949151f5bd87c6a63e"
MSI_SHA = "54eeab6848e54294ca9c5ae62032304bf2f078dbd76eda8efd4c05791335c4ec"
MSI_SIZE = 294612992
HOST = "msedge.sf.dl.delivery.mp.microsoft.com"
TARGETS = {
    "msedge.exe": {"size": 5316936, "sha256": "5b07e50eaba5ca60fe6b900cc418a2081cdb8de6c621bfaf85b58865ede378ee"},
    "msedge.dll": {"size": 385672520, "sha256": "127a781969831749539319b71db1739c9946478a6d43fdfef6db3fa0f5dc8308"},
}
MAX_MEMBER = 512*1024*1024
MAX_TOTAL = 3*1024*1024*1024
MAX_DEPTH = 5
MAX_READS = 24
MAX_LIST = 8*1024*1024


def safe_name(name):
    # Never pass switches, listfile syntax, wildcard syntax, or paths outside
    # a relative archive member to the parser. Exact matching uses -spd.
    return (isinstance(name, str) and bool(name) and not name.startswith(("-", "@", "/"))
            and not any(c in name for c in "\\:*?[]\x00\r\n")
            and all(p not in ("", ".", "..") for p in name.split("/"))
            and not PurePosixPath(name).is_absolute())


def listing(text):
    rows = []
    for block in re.split(r"\r?\n\s*\r?\n", text.strip()):
        fields = dict(line.split(" = ", 1) for line in block.splitlines() if " = " in line)
        if "Path" in fields and fields.get("Size", "").isdigit():
            rows.append({"path": fields["Path"], "size": int(fields["Size"]),
                         "directory": fields.get("Folder") == "+" or fields.get("Attributes", "").startswith("D")})
    require(len(rows) <= 20000, "archive listing count")
    return rows


def archive_kind(path):
    with path.open("rb") as f:
        magic = f.read(8)
    if magic.startswith(b"MZ"):
        return "pe"
    if magic.startswith(b"MSCF"):
        return "cab"
    if magic.startswith(b"7z\xbc\xaf\x27\x1c"):
        return "7z"
    if magic.startswith(b"\xd0\xcf\x11\xe0\xa1\xb1\x1a\xe1"):
        return "compound"
    if magic.startswith(b"PK\x03\x04"):
        return "zip"
    return None


def member_role(row):
    name = row["path"]
    if row["directory"] or not safe_name(name) or not 0 < row["size"] <= MAX_MEMBER:
        return None
    leaf = name.rsplit("/", 1)[-1].lower()
    if leaf in TARGETS:
        return "target"
    # Admit only sizable, named installer/archival payload streams. Actual
    # signatures are checked before treating extracted bytes as an archive.
    if row["size"] >= 1024*1024 and (
            leaf.endswith((".exe", ".msi", ".cab", ".7z", ".zip", ".ex_", ".dl_"))
            or leaf.startswith("binary.") or "installer" in leaf
            or "payload" in leaf or "edge" in leaf or "chrome" in leaf
            or "/b7/" in name.lower()):
        return "nested"
    return None


def identity(path):
    h = hashlib.sha256()
    count = 0
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024*1024), b""):
            count += len(chunk)
            h.update(chunk)
    return {"size": count, "sha256": h.hexdigest()}


def select_msi(catalog):
    found = []
    for product in catalog:
        if product.get("Product") != "Stable":
            continue
        for release in product.get("Releases", []):
            if (release.get("ProductVersion") == EDGE_VERSION
                    and release.get("Platform", "").lower() == "windows"
                    and release.get("Architecture", "").lower() == "x64"):
                for a in release.get("Artifacts", []):
                    if a.get("ArtifactName", "").lower() == "msi":
                        found.append(a)
    require(len(found) == 1, "exact Edge MSI metadata missing or ambiguous")
    a = found[0]
    require(a["HashAlgorithm"].lower() == "sha256" and a["Hash"].lower() == MSI_SHA
            and a["SizeInBytes"] == MSI_SIZE and trusted_url(a["Location"], {HOST}),
            "publisher MSI metadata differs from reviewed pin")
    return a["Location"]


SEVEN_MAGIC = b"7z\xbc\xaf\x27\x1c"
INNER_PE_SHA = "e4165a01e8cdeb4b0bfe805558bdda29e186c692839313c75b0f95141ff1d633"


def embedded_7z_ranges(data):
    """Admit only bounded 7z streams with both header CRCs validated.

    The 32-byte signature header specifies the relative next-header offset
    and size. A magic byte match alone is not evidence of an archive.
    """
    offset = 0
    examined = 0
    ranges = []
    while True:
        start = data.find(SEVEN_MAGIC, offset)
        if start < 0:
            break
        offset = start + len(SEVEN_MAGIC)
        examined += 1
        require(examined <= 128, "embedded signature count bound")
        if start + 32 > len(data) or data[start+6] != 0:
            continue
        crc, next_offset, next_size, next_crc = struct.unpack_from("<IQQI", data, start+8)
        if zlib.crc32(data[start+12:start+32]) != crc or not 0 < next_size <= MAX_LIST:
            continue
        header = start+32+next_offset
        end = header+next_size
        if end > len(data) or end-start > MAX_MEMBER:
            continue
        if zlib.crc32(data[header:end]) != next_crc:
            continue
        ranges.append((start, end))
    require(len(ranges) <= 8, "embedded archive count bound")
    return ranges


def carve_embedded_7z(path, temp):
    # Restrict PE carving to the independently observed exact MSI stream.
    require(identity(path)["sha256"] == INNER_PE_SHA, "unreviewed PE payload")
    with path.open("rb") as f, mmap.mmap(f.fileno(), 0, access=mmap.ACCESS_READ) as data:
        for index, (start, end) in enumerate(embedded_7z_ranges(data)):
            output = temp / f"embedded-{index:02d}.7z"
            with output.open("wb") as dst:
                for pos in range(start, end, 1024*1024):
                    dst.write(data[pos:min(pos+1024*1024, end)])
            yield output, start, end-start


def inspect_payload(parser, source, temp, result, save):
    seen = set()
    reads = 0
    expanded = 0
    queue = [(source, ["publisher.msi"], 0)]
    while queue:
        path, chain, depth = queue.pop(0)
        if depth > MAX_DEPTH:
            result["limits_reached"].append({"chain": chain, "reason": "depth"})
            continue
        sha = identity(path)["sha256"]
        if sha in seen:
            continue
        seen.add(sha)
        # The initial actual inspection found a PE containing zero listed
        # members. Try only CRC-validated embedded 7z streams from that exact PE.
        if archive_kind(path) == "pe" and sha == INNER_PE_SHA:
            for output, offset, size in carve_embedded_7z(path, temp):
                if reads >= MAX_READS or expanded + size > MAX_TOTAL:
                    result["limits_reached"].append({"chain": chain, "reason": "embedded archive budget"})
                    output.unlink()
                    continue
                reads += 1
                expanded += size
                entry = {"chain": chain, "offset": offset, **identity(output)}
                result.setdefault("embedded_archives", []).append(entry)
                queue.append((output, chain+[f"embedded-7z@{offset}"], depth+1))
            save()
        # 7-Zip listing is read-only. Archive paths are never used as output
        # paths, and parser stderr is retained only as bounded diagnostics.
        p = subprocess.run([parser, "l", "-slt", "-ba", "-sccUTF-8", str(path)],
                           capture_output=True, timeout=120)
        require(len(p.stdout) <= MAX_LIST, "listing size")
        if p.returncode:
            result["unparsed_payloads"].append({"chain": chain, "kind": archive_kind(path),
                                                "returncode": p.returncode,
                                                "diagnostic": p.stderr.decode("utf-8", "replace")[:2000]})
            save()
            continue
        rows = listing(p.stdout.decode("utf-8", "strict"))
        counts = {}
        for row in rows:
            counts[row["path"]] = counts.get(row["path"], 0) + 1
        result["listings"].append({"chain": chain, "archive_sha256": sha,
                                   "kind": archive_kind(path), "member_count": len(rows),
                                   "members": rows})
        save()
        selected = [r for r in rows if member_role(r)]
        selected.sort(key=lambda r: (member_role(r) != "target", -r["size"], r["path"]))
        for row in selected:
            name, size = row["path"], row["size"]
            require(counts[name] == 1, "ambiguous selected archive member")
            if reads >= MAX_READS or expanded + size > MAX_TOTAL:
                result["limits_reached"].append({"chain": chain+[name], "reason": "read/expanded limit"})
                continue
            reads += 1
            expanded += size
            # Numeric names only; stdout bytes, never extract to archive paths.
            output = temp / f"payload-{reads:02d}.bin"
            with output.open("wb") as f:
                p = subprocess.run([parser, "x", "-so", "-spd", "-bd", "-bsp0",
                                    str(path), name], stdout=f, stderr=subprocess.PIPE, timeout=180)
            if p.returncode or output.stat().st_size != size:
                result["unparsed_payloads"].append({"chain": chain+[name], "returncode": p.returncode,
                                                    "expected_size": size, "actual_size": output.stat().st_size,
                                                    "diagnostic": p.stderr.decode("utf-8", "replace")[:2000]})
                output.unlink()
                save()
                continue
            info = identity(output)
            leaf = name.rsplit("/", 1)[-1].lower()
            if member_role(row) == "target":
                result["binary_candidates"].append({"name": leaf, "chain": chain+[name], **info,
                                                    "matches_observed": info == TARGETS[leaf]})
                output.unlink()
            elif archive_kind(output):
                queue.append((output, chain+[name], depth+1))
            else:
                result["unparsed_payloads"].append({"chain": chain+[name], **info,
                                                    "reason": "unsupported nested signature"})
                output.unlink()
            save()
        if all(any(c["name"] == name and c["matches_observed"] for c in result["binary_candidates"])
               for name in TARGETS):
            break
    result["reads"] = reads
    result["expanded_bytes"] = expanded
    result["binary_matches"] = {name: any(c["name"] == name and c["matches_observed"]
                                          for c in result["binary_candidates"]) for name in TARGETS}
    result["both_observed_binary_hashes_matched"] = all(result["binary_matches"].values())
    result["state"] = ("both_matched" if result["both_observed_binary_hashes_matched"] else
                       "binary_candidate_mismatch" if result["binary_candidates"] else "no_target_binary_exposed")
    save()


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--output", type=Path, required=True)
    args = p.parse_args()
    raw = retained(PUBLISHER_RUN, PUBLISHER_ARTIFACT, PUBLISHER_SHA, PUBLISHER_HEAD, "success",
                   ".github/workflows/ci03-toolchain-replay.yml", "mesh-ci03-toolchain-replay")
    with checked_zip(raw) as z:
        require(z.namelist() == ["mesh-ci03-toolchain-replay.json"], "publisher evidence member set")
        previous = json.loads(z.read(z.namelist()[0]))
    require(previous["source_run"] == RUN and previous["source_artifact"] == ARTIFACT
            and previous["source_archive_sha256"] == ARCHIVE and all(previous[k] is False for k in DENY),
            "wrong retained publisher evidence")
    meta = previous["comparisons"]["edge"]["evidence"]
    require(meta["observed_version"] == EDGE_VERSION and len(meta["matches"]) == 1
            and len(meta["matches"][0]["artifacts"]) == 1, "wrong Edge publisher evidence")
    pin = meta["matches"][0]["artifacts"][0]
    require(pin["hash"].lower() == MSI_SHA and pin["size"] == MSI_SIZE and pin["publisher_host"] == HOST,
            "Edge publisher evidence pin mismatch")
    observed = observed_toolchain()["final"]["browser_and_node"]["edge"]
    require(observed["version"] == EDGE_VERSION and observed["executable"] == TARGETS["msedge.exe"]
            and observed["dll"] == TARGETS["msedge.dll"], "observed binary pin mismatch")
    result = {"schema_version": 1, "state": "not_compared", "source_run": RUN,
              "source_artifact": ARTIFACT, "source_archive_sha256": ARCHIVE,
              "publisher_evidence_artifact": PUBLISHER_ARTIFACT, "publisher_evidence_sha256": PUBLISHER_SHA,
              "version": EDGE_VERSION, "observed_binaries": TARGETS, "msi_sha256_verified": False,
              "both_observed_binary_hashes_matched": False, "binary_candidates": [], "listings": [],
              "unparsed_payloads": [], "limits_reached": [], "external_dependency_closure_verified": False,
              "independent_runtime_bytes_verified": False, **{k: False for k in DENY},
              "limitations": ["No installer or extracted payload executed.", "Publisher signatures not verified.",
                              "Historical loaded-module, driver, OS and complete toolchain closure unavailable."]}
    def save():
        args.output.write_bytes(canonical(result)+b"\n")
    save()
    try:
        catalog = fetch(EDGE_API, {"edgeupdates.microsoft.com"}, 16*1024*1024)
        url = select_msi(json.loads(catalog))
        msi = fetch(url, {HOST}, MSI_SIZE)
    except (HTTPError, URLError, TimeoutError) as exc:
        result.update(state="publisher_unavailable", error_type=type(exc).__name__,
                      http_status=getattr(exc, "code", None))
        save()
        return
    require(len(msi) == MSI_SIZE and digest(msi) == MSI_SHA, "MSI publisher digest mismatch")
    result.update(msi_sha256_verified=True, msi_size=len(msi), msi_sha256=digest(msi),
                  catalog_sha256=digest(catalog))
    save()
    parser = shutil.which("7zz") or shutil.which("7z")
    if parser is None:
        result["state"] = "preinstalled_archive_parser_unavailable"
        save()
        return
    parser = str(Path(parser).resolve())
    version = subprocess.run([parser], capture_output=True, timeout=20)
    result["parser"] = {"executable": identity(Path(parser)),
                        "version_banner": version.stdout.decode("utf-8", "replace").splitlines()[:4]}
    save()
    with TemporaryDirectory(prefix="ci03-edge-") as directory:
        temp = Path(directory)
        source = temp / "publisher.msi"
        source.write_bytes(msi)
        del msi
        require(archive_kind(source) == "compound", "unexpected MSI format")
        inspect_payload(parser, source, temp, result, save)
    print("CI03 Edge read-only inspection:", result["state"], "no reuse authority")


if __name__ == "__main__":
    main()
