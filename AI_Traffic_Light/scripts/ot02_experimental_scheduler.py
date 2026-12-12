"""Compatibility import for existing offline scheduler checks."""
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'apps/pc-studio/backend'))
from app.services.experimental_tracking_scheduler import ExperimentalScheduler
