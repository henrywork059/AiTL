"""Virtual-only fixed-time safety cycle; durations in simulation seconds."""
PHASES = (("vehicle_green", 15), ("vehicle_amber", 3),
          ("all_red_before_walk", 2), ("walk", 8),
          ("pedestrian_clearance", 10), ("all_red_before_drive", 2))
CYCLE = sum(duration for _, duration in PHASES)

def phase_at(elapsed: float) -> str:
    remaining = elapsed % CYCLE
    for phase, duration in PHASES:
        if remaining < duration:
            return phase
        remaining -= duration
    raise AssertionError("invalid cycle")

def permissions(phase: str) -> tuple[bool, bool]:
    return phase == "vehicle_green", phase == "walk"
