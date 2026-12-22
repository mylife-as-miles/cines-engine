"""v2-08-01, "The FBI passed information to police in Oregon": one orange light crosses the dark country between the two states
and comes to rest at a small town. It is the message that travels here, not a road and not a car: the light flies over the
mountains in a straight line, and the camera goes after it. Night, town lamps, no words."""
import numpy as np
from gl import Camera, SIGNAL, Track, cl, io, mixf, ss
from terrain import Land, place

HUNT = place("huntington")
FROM = np.array([180., -350.])                                      # far behind the camera's lower edge: it flies in from under the frame, so no place at that end is marked


def make(shot, g, dur):
    L = Land(g)
    at = Track((0, (6., -132., 0)), (1.3, (-108., -8., 0)), (2.55, (HUNT[0] + 5, HUNT[1] - 8, 1.)), (dur, (HUNT[0] + 1, HUNT[1] - 1, 1.4)))
    logd = Track((0, np.log(430.)), (1.3, np.log(330.)), (2.55, np.log(205.)), (dur, np.log(168.)))
    head = Track((0, -44.), (1.3, -40.), (2.55, -25.), (dur, -19.)); pitch = Track((0, 25.), (1.3, 26.), (2.55, 33.), (dur, 36.)); roll = Track((0, 4.), (1.3, -2.5), (2.55, 0.), (dur, 0.))
    LAND = 2.42                                                     # it stops as "Oregon" is said

    def light(t):
        u = io(cl((t + .45) / (LAND + .45)), 1.35); return FROM + (HUNT - FROM) * u, u      # already on its way at the first frame

    def draw(fbo, t, j):
        d = float(np.exp(logd(t))); cam = Camera(at(t), d, head(t), pitch(t), 38, roll(t)); rel = mixf(3.4, 7., cl((d - 170) / 300)); p, u = light(t)
        rest = ss(LAND - .1, LAND + .25, t); swell = 1 + .55 * np.exp(-((t - LAND - .16) / .16) ** 2)              # one breath as it arrives, then it only glows
        L.draw(fbo, cam, t, j, rel, A=(.09 + .13 * ss(2.2, 2.75, t), 1, 0, .03 * ss(2.2, 3., t)), colA=(.34, .62, 1.0),
               pin=(p, (2.3 + .5 * rest) * swell, max(.5, d * mixf(.0170, .0215, rest))), pin_col=tuple(SIGNAL), haze=mixf(.0022, .0012, cl((d - 80) / 500) ** .6),
               exposure=.66, space=ss(320, 900, d), night=.96, lamps=.85)
    return lambda t, sub: dict(hdr=g.frame(draw, t, sub, .38), finish=dict(glow=.09))
