"""Exposure sheet for C1 v5, 625 frames at 24 fps.

Call source(n) before doing the linework, with n the local C1 frame.
Each table entry covers two output frames. Repeat the drawing under load
and recover the time on the next push. No frame leads the original and
the longest delay is six frames. Keep the colour drain, the head lift at
500, and the entire rollback from 520 on their original clock.
"""

# The first number in each row is also its output start. Missing rows
# follow the take on twos. The final drawing, 624, lasts one frame.
_EXPOSURES = (
    # Register the drawn eye, then ease into the existing pullback.
    (0, 0, 0, 0, 4, 8, 12),
    # Bend the knee, load the back foot, then drive the palms forward.
    (154, 154, 154, 158, 162),
    (168, 168, 168, 168, 172, 174, 178, 180, 184),
    # Let the first ink pose register. Shorter accents as the steps quicken.
    (256, 256, 256, 256, 260, 264, 266, 270),
    (276, 276, 280),
    (312, 312, 316),
    (344, 344, 348),
    # With the stone stalled, keep the changes in the head and shoulders.
    # Hold their extremes and remove the intervening line chatter.
    (414, 414, 414, 414, 422),
    (430, 430, 430, 436),
    (442, 442, 442, 442, 450),
    (458, 458, 458, 464),
    (466, 466, 470),
    (472, 472, 472, 478),
    (480, 480, 480, 480, 488, 488, 488, 494, 494, 498),
    (510, 510, 510, 510, 518),
)

_RETIME = {row[0] + 2 * i: drawing
           for row in _EXPOSURES for i, drawing in enumerate(row)}


def source(n):
    """Return the even source frame exposed at local C1 frame n."""
    n -= n % 2
    return _RETIME.get(n, n)
