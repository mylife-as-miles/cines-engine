"""Stage: the date on the wall of the call room in its late light (V2 01.03, 07.01): call_room_words.py's letters, places
and way of laying them, on call_room_late.py's room.

    wide_word1   NOVEMBER 1, / 2026
    wide_word2   NOVEMBER / FIRST

The letters are lit as poorly as the room: about a third darker than before, a warm grey, and nothing glows. They are laid
on the finished wide (out/stages/call_room/color_wide.png), so render call_room_late's wide first:

    python3 tools/room_queue.py add 1 call_room_late_words wide_word1,wide_word2 out/stages/call_room/color.png --res 1920x1080 --spp 24 --noise-threshold 0.03
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import call_room_late as late  # noqa: E402
import call_room_words as words  # noqa: E402

EXPOSURE = words.EXPOSURE
CAMERAS = words.CAMERAS
words.CREAM = (0.60, 0.56, 0.50)
words.LAMP_COLOUR, words.LAMP_W = (1.0, 0.84, 0.66), 1500.0
words.HAZE = ((60, 0.006),)                                    # no glow on them
words.SHADE = 0.55
frame_metadata = words.frame_metadata


def build(cast=True):
    words.build(cast=cast)
    late.relight(cast)
