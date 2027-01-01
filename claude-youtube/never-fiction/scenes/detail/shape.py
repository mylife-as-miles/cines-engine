"""Shape: what the outlines of a place show. Rounded and broken edges, courses and slabs that are not quite true, sag, hems,
threads, twigs, screws and cables. One file a place (shape_<place>.py), all with the tools of shape_tools.py.

The place is built already; objects are found by name, keep their name, and stay where they are.
"""
import importlib


def _of(module, name="dress"):
    def dress(cam=None):
        getattr(importlib.import_module(f"detail.{module}"), name)(cam)
    return dress


PLACES = {
    "drive_night": _of("shape_street"),
    "shared_hall": _of("shape_hall"),
    "pavement": _of("shape_pavement"),
    "her_kitchen": _of("shape_kitchen"),
    **{n: _of("shape_rooms", n) for n in ("friend_room", "suitcase_hall", "teaching_lab", "lockers", "plain_room", "student_room", "hospital_bay", "evidence_table")},
}
