# The first ships over the city, 0:20.9 to 0:27.8 (free edit)

**Now a fleet of seven (cut v9 on).** On "Can you make it multiple", `FLEET` in `build_g4_ship.py` adds six smaller R07 ships behind the lead: M1 (696,46) 176 px, M2 (288,207) 172 px side view, S1 (501,33) and S2 (1416,37) 112 px, T1 (446,199) 70 px and T2 (848,19) 76 px side view (centres in take pixels). All are locked to the moon's track, drawn far-first, hazed from 0.33 (the lead) to about 0.61 (the farthest), and kept behind the smoke by capping the sky estimate at clean sky + 14. The side view is `out/refs/crop/ship_r07_side.png`. The single-ship description below still holds for the lead.

The author, on v7: "In 00:21 to 00:26 can you add that our first ship ... on the sky around there". Shown the old ship references, they chose the iron airship of R07 ("Yes that"), not the stepped ship of R15 ("No not this ship").

`build_g4_ship.py` puts that ship into take G4's frames 144 to 309 (film 0:20.92 to 0:27.83: the raised hand, the guns firing, and the arcs and the burst on the crown). It runs through the whole of those shots so it never appears or disappears mid-shot. All other frames are copied through unchanged.

| Step | What it does |
| --- | --- |
| `sprite` | Keys the hero 3/4 view off R07's grey sheet (`out/refs/R07.png`): a quadratic fit to the background, colour difference and local variance, only pinholes filled so the chain loops stay open. Greyscale, so the violet disc under the keel is gone. Written to `out/refs/crop/ship_r07_hero.png` (not committed). |
| `mock 170,205,280` | Test stills. |
| `render` | The whole take, to `out/takes/G/G4_t1_ship.mp4` (G4's audio copied). |

The ship is one ship, 296 px wide (20% of the frame), in the open sky at upper left, between the man's head and the moon. It is mirrored so the bow points at the city, locked to the moon's tracked centre (smoothed in the drift and locked shots, raw through the guns' shake) with a 0.02 px/frame drift. It is darkened to blue-grey iron, lit by cold moonlight on its top and right edges, warmed underneath by the burning city (flickering with it), with seven small lit hatches. It is hazed 33% toward the local sky and softened to the plate (sigma 0.75 to 0.85); the plate's own grain runs through it. Anything brighter than the local sky model (smoke, trails, arcs, sparks, the burst) or much darker (silhouettes) covers it, and thin smoke covers it in part.

Checked: frames outside 144 to 309 differ from G4 only by re-encoding noise (mean absolute difference 1.1 to 1.7); inside, only the ship's box is written, so the hand and the moon are untouched. The trail at take frame 216 and the smoke at 280 pass in front of the hull.
