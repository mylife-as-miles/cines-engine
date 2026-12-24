# Afternoon light for arrival shot

*Helper report, 2026-12-23 00:48 UTC*

v2-08-03: nothing was rendered, the job is still parked as `.later`, and my tests are stopped.

1. **What changed:** `scenes/stages/desert_late.py` is in place, not committed, and only `late_response` is different. It now has a low sun (11.5°) from behind left, the same side as at the door, with its own pale-to-blue sky with one thin band of high cloud. Haze, car lamps, light bars and some surface colours are set for daylight. All values are in the `DAY_…` block near the top. For `late_bar` and `late_stop` I compared everything the stage hands to the renderer, old file against new: no differences, so the waiting `late_stop` job is safe.

2. **Render options:** the same as in the parked job, no extra dial: `--res 1600x900 --spp 14 --noise-threshold 0.03 --deliver 1920x1080`. To start it, rename `out/stages/.queue/06_1797966600758106_desert_late_late_response.later` to `05_1797966600758106_desert_late_late_response.wait`. The geometry is unchanged, so the depth file stays valid.

**Not checked:** the exact values now in the file have never been rendered together. The light is the bottom-left picture in `s6.jpg`, which I put together from test layers. After that I changed these, and stopped the test that would have shown them:
- dimmer tail lamps
- brighter light-bar diodes, and darker plastic on the unlit half, because the red pulse hardly showed in the sun
- slightly quieter sage and asphalt

On the first render, look at the cars at 100% to see whether both pulses show.

I did not message "look", since the shot now uses the real picture. The old file is `$S/agents/sun/desert_late.before.py`.
