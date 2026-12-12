"""Compatibility imports for the backend-owned experimental tracking adapters.

Offline tools retain their historical imports; PC Studio imports the same
classes from app.services.experimental_tracker. No tracker is enabled here.
"""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "apps/pc-studio/backend"))
from app.services.experimental_tracker import (
    ClassSeparatedByteTrackEngine,
    Detection,
    ExperimentalByteTrack,
    ObservationIdentity,
    TrackObservation,
    Tracker,
    UltralyticsByteTrackEngine,
)

__all__ = [
    "ClassSeparatedByteTrackEngine", "Detection", "ExperimentalByteTrack",
    "ObservationIdentity", "TrackObservation", "Tracker", "UltralyticsByteTrackEngine",
]
