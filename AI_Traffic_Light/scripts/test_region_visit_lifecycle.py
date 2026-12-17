"""Deterministic region-visit qualification; no field measurements."""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "apps/pc-studio/backend"))
from app.services.region_visit_lifecycle import RegionVisit


def main():
    visit = RegionVisit("r", 3, 1000, True)
    assert visit.entry("t")["visit_quality"] == "observed_entry"
    result = visit.exit("t", 1500, True)
    assert result["qualified_dwell_ms"] == 500
    assert result["visit_id"] == visit.entry("t")["visit_id"]
    initial = RegionVisit("r", 1, 0, False)
    assert initial.exit("t", 1500, True)["qualified_dwell_ms"] is None
    assert initial.exit("t", 1500, True)["visit_quality"] == "left_censored"
    assert visit.censor("t")["censor_reason"] == "missed_detection"
    assert visit.censor("t") is None
    assert visit.exit("t", 2000, True)["visit_quality"] == "tracking_gap"
    assert visit.exit("t", 2000, True)["qualified_dwell_ms"] is None
    reentry = RegionVisit("r", 10, 3000, True)
    assert reentry.exit("t", 3500, True)["qualified_dwell_ms"] == 500
    assert reentry.fields("t")["visit_id"] != visit.fields("t")["visit_id"]
    assert reentry.exit("t", 3500, False)["qualified_dwell_ms"] is None
    assert reentry.exit("t", 2999, True)["qualified_dwell_ms"] is None
    print("[PASS] observed entry/exit, left/right censoring, tracking gaps, re-entry, invalid elapsed time")


if __name__ == "__main__":
    main()
