"""Analytics-only region visits. Never changes tracker assignment or signal authority."""
from dataclasses import dataclass


@dataclass
class RegionVisit:
    region_id: str
    entry_frame: int
    first_observed_ms: int
    entry_observed: bool
    censored: bool = False

    def fields(self, track_id: str) -> dict:
        return {"visit_id": f"{track_id}:visit:{self.region_id}:{self.entry_frame}",
                "visit_entry_observed": self.entry_observed,
                "visit_first_observed_ms": self.first_observed_ms}

    def entry(self, track_id: str) -> dict:
        return {**self.fields(track_id), "visit_quality": "observed_entry" if self.entry_observed else "left_censored"}

    def censor(self, track_id: str) -> dict | None:
        if self.censored:
            return None
        self.censored = True
        return {**self.fields(track_id), "visit_quality": "right_censored", "censor_reason": "missed_detection"}

    def exit(self, track_id: str, timestamp_ms: int, continuous: bool) -> dict:
        quality = ("tracking_gap" if self.censored or not continuous else
                   "left_censored" if not self.entry_observed else "observed_entry_exit")
        duration = timestamp_ms - self.first_observed_ms
        if duration < 0:
            quality = "tracking_gap"
        return {**self.fields(track_id), "visit_quality": quality,
                "qualified_dwell_ms": duration if quality == "observed_entry_exit" else None}
