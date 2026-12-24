# Resume reel 11: maps

*Helper report, 2026-11-28 08:10 UTC*

All four map fixes are in, and every check below passes. I edited only `gfx/route.html` and added one new file, `design/gfx/relief_pacific.jpg`. Nothing is committed.

**What I kept from snapshot 2a2ac1b**
- **AUSTRALIA (fault 2):** the earlier agent's new split framing (centre 12.1 N, 120 E at zoom 1.69, which mainland's pull-back also lands on) and the label moved to open water at 12.6 S, 122.3 E.
- **Lakes (fault 7):** `design/gfx/lakes_pacific.json` (30 lakes plus the Caspian). I rebuilt it from the Natural Earth 1:50m URL with its script and it came out byte-identical.
- **Mainland (fault 6):** the opaque lit fill with a 2 px cream outline at 60 %, and the stronger dimming of the other land. Hong Kong, Macau and Taiwan fall outside the fill; Hainan is inside it.

**What I changed**
1. **Relief (fault 4).** The snapshot's relief was only a coast shading and a fine grain, which barely showed on the dark land.
   - I added a real hillshade with its colour tints removed, laid over the land in soft-light at 0.8. Mountains get grey light and shade and plains stay plain, so it adds no invented ground.
   - Source: Natural Earth I shaded relief by Tom Patterson, as shipped in the `basemap-data` 2.0.0 PyPI package. It is public domain at source; the package lists it under MIT. Natural Earth's own download hosts are blocked by the proxy.
   - The file is 3168×1488 at 12 px per degree, 336 KB. The snapshot's grain stays, slightly lighter (0.08).
2. **Land tone.**
   - The snapshot had darkened the land everywhere, including the Pacific-crossing map (leg1). I put the original land colour back there.
   - The dimming now happens as the mainland lights. I raised it to 0.40 and dimmed the coast shading with it.
   - I retuned the fill (LIT 0.32) so the mainland lands at 0.38.

**Before → after** (HSL lightness medians; label boxes in px of 1080)

| | Before (9c0b7d9) | Snapshot | Now |
|---|---|---|---|
| Mainland fill, mainland mode | 0.249 | 0.369 | 0.376 (p10 0.34, p90 0.40) |
| Mainland fill, split mode | 0.222 | 0.369 | 0.376 |
| Other land, mainland/split | 0.161 | 0.124 | 0.116 |
| Fill vs other land | 1.55:1 | 3.0:1 | 3.2:1 |
| Land on the Pacific crossing (leg1) | 0.161 | 0.135 | 0.176 |
| Australia (lit) | 0.21–0.23 | 0.227 | 0.227 |

- **AUSTRALIA label:**
  - Before, the box was y 965–999 at the end of mainland and 978–1012 in split.
  - Now it settles at y 883–917 at the end of mainland and 894–928 in split.
  - Checked over every frame, its lowest ink reaches 929 in mainland (0–9.83 s) and 937 in split (0–5 s and 0–7.75 s), during the words' rise. That is ≤ 940.
  - It sits about 120 px from the arrowhead and more than 10 px from any other land.
- **QINGDAO label:** its top was 141 before and is now at least 116 over 0–5 s. If split runs to the film's 7.75 s, it reaches exactly 110 at 7.375 s.
- **Lakes:** there were none before. Now the Chicago dot (1840, 421) sits 0.4 px from Lake Michigan's shore, at the south-west corner of the lake (x 1837–1863, y 381–423).
- **The cut between mainland and split:**
  - The map alone is pixel-identical between mainland at 7.5 s and split at 0 s.
  - Split's edges within 1 px of mainland's: 99.79 % on stills and 99.77 % from the rendered clip's last frame.
  - The other direction is 91 % (90.3 % before). The gap is the Australia line and label, which split redraws.
- **Other checks:** no reddish pixels in any frame (max R−B 12, the cream ink). Render time is 0.83 s per frame for mainland. Every check was also made at 480×270.

**Still weak**
- AUSTRALIA clears the safe line by only 3 px during its rise. QINGDAO is exactly at its limit if split runs to its full 7.75 s.
- At the cut, mainland ends with the Australia line and label drawn, and split's first frame has neither, then redraws them. This was already so before. It shows if the two are cut back to back.
- At the mainland's deepest push the relief is enlarged about 1.7×, so it is soft at full size and fine on a phone. A finer image would be a larger file.
- Along the coast the 2 px outline lies on top of the coastline stroke, so the coast reads a little brighter than the land borders.
- The Qingdao dashed line now crosses a lighter fill. It still reads, with less contrast than before.
- The build scripts are only in the scratchpad and should move to `tools/` when this is committed: `$WORK/r11/maps/tools/prep_relief.py` and `.../tools/prep_lakes.py`. The relief source is at `$WORK/r11/dl_bm/shadedrelief.jpg`.
- I checked stills and single frames from the rendered mainland clip, not playback. The clip is deleted.

**Stills**
- Final full-size frames (leg1 at 0.5 and 6.45 s, mainland at 1.0, 3.3, 5.5 and 7.5 s, split at 0, 2.5 and 4.958 s), each with a `phone_*.png` copy, are in `$WORK/r11/maps/final/`.
- `$WORK/r11/maps/final/phone_sheet.png`
- `$WORK/r11/maps/final/crop_china_relief_1x.png`
- `$WORK/r11/maps/final/crop_great_lakes_x4.png`
- `$WORK/r11/maps/final/crop_split_australia_1x.png`
- `$WORK/r11/maps/final/crop_split_australia_before_1x.png`
- Before/after at phone size: `$WORK/r11/maps/phone_before_after_r11.png`
- Before and snapshot stills for comparison: `$WORK/r11/maps/bef/` and `.../maps/snap/`

**Memory:** I followed the stored notes on checking edits enlarged before reporting, and on never adding labels or credits on screen. One possible new note, learned this session: this environment's proxy blocks naciscdn.org and naturalearthdata.com, while raw.githubusercontent.com and PyPI work, and the `basemap-data` package carries a 10800×5400 shaded relief.
