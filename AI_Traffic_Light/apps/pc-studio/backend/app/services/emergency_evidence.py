"""Fresh, distinct source-frame evidence for software-only emergency requests."""
from __future__ import annotations

from typing import Any


def confirmed_emergency(evidence: dict[str, Any] | None, now_ms: int, max_age_ms: int) -> bool:
    """Require two distinct frame IDs on one source, at least one second apart."""
    if not evidence:
        return False
    by_source: dict[str, dict[int, int]] = {}
    for (source, number, timestamp, model), _ in evidence["positive"].items():
        if model != evidence["model_id"] or not 0 <= now_ms - timestamp <= max_age_ms:
            continue
        frames = by_source.setdefault(source, {})
        frames[number] = min(timestamp, frames.get(number, timestamp))
    return any(len(frames) >= 2 and max(frames.values()) - min(frames.values()) >= 1000
               for frames in by_source.values())

def emergency_verification_summary(evidence: dict[str, Any] | None, now_ms: int, max_age_ms: int) -> dict[str, Any]:
    """Read-only view of the same confirmation rule, without frame images or identities."""
    by_source: dict[str, dict[int, int]] = {}
    if evidence:
        for source, number, timestamp, model in evidence["positive"]:
            if model == evidence["model_id"] and 0 <= now_ms - timestamp <= max_age_ms:
                frames = by_source.setdefault(source, {})
                frames[number] = min(timestamp, frames.get(number, timestamp))
    sources = []
    for source, frames in sorted(by_source.items()):
        oldest, newest = min(frames.values()), max(frames.values())
        sources.append({"source_id": source, "distinct_positive_frames": len(frames),
                        "span_ms": newest - oldest, "valid_for_ms": max(0, oldest + max_age_ms - now_ms)})
    return {"state": "confirmed" if confirmed_emergency(evidence, now_ms, max_age_ms) else
            "candidate" if sources else "not_confirmed",
            "model_id": evidence["model_id"] if evidence else None, "sources": sources,
            "minimum_distinct_frames": 2, "minimum_span_ms": 1000, "max_age_ms": max_age_ms}
