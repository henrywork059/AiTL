"""Deterministic demonstration fleet; dimensions are illustrative metres."""
COMMERCIAL = {
    0: ("LP-DB01-R1", 12.0, 2.55, 4.4),
    1: ("LP-V01-R1", 7.0, 2.1, 2.7),
    2: ("LP-LG01-R1", 6.1, 2.12, 3.0),
}


def commercial_vehicle(entity_id: int):
    return COMMERCIAL.get(entity_id % 12)
