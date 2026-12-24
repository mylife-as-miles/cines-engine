# FOOTHOLD  /  Knock Twice

## Editable effects and timing

This is the C++ drawing and compositing project for the 3,226-frame cut of 414109.mp4. It contains the timed drawing instructions, the exposure map and a per-frame log. The original video is required separately. The drawing layers depend on the exact framing and cut points in that file.

The drawing canvas is 1280 × 720 in source pixels. The presentation copy uses a spline resize to 1920 × 1080. The source audio is copied. The original embedded dialogue and English lettering are part of the picture.

## Rebuild the movie

Use a Linux environment with Bash, g++ with OpenMP, libcairo.so.2, Python 3 and FFmpeg with libx264 and zscale. The optional comparison uses the FFmpeg ass filter, Lato and DejaVu Sans Mono. Allow about 10 GB of free disk space. The build overwrites previous renders in this project's out directory. Save any versions you want to keep first.

1. Put the original 414109.mp4 into the upload folder.
2. From the Foothold folder run `bash render.sh --review` to make both videos and the timing log. To build just the movie and log, run `bash render.sh`.
3. Open the results in the out folder. The two raw video files in work are intermediates and can be removed after export.

## Find a drawing

The count starts at frame 0. At 24 frames per second, frame 2497 is 01:44:01 in minutes, seconds and frames. In Foothold_Frame_Log.csv, filter Flag to Check to locate the 22 ranges where texture, continuity, gestures or source clarity may still need attention. The review reel column uses elapsed minutes and decimal seconds at one-third speed. Blank review times fall outside the 18 comparison excerpts.

Each line of work/order.txt chooses one base drawing from the original video. Consecutive uses of a frame correspond to its exposure. The sheet allocates 1,083 singles, 614 doubles and 305 triples. Some source cels already repeat, and new effects can keep moving during a held pose. The underlying exposure therefore describes editorial timing, not the number of unique images. Keep the mapping for an effect in sync with the source pose it follows.

The line pass pixel count measures luma changes on the native canvas before the new effects. Overlay pixels count the area touched by the drawn layer, including translucent edges. A frame may have both. The seven monochrome drawings are at 328, 360, 1156, 1669, 2488, 2917 and 3081. The reel is silent and each of its sampled frames stays up for three display frames.

## Change the animation

| File | What to edit |
| --- | --- |
| edit.cpp | Layer order, frame selection, telemetry and rendering |
| finish.hpp | Edge-guided line treatment, restrained paint cleanup, lens bends and impact recoil |
| early.hpp | First hits, mud, emergence, liquid arcs and pier spall |
| character.hpp and twist.hpp | Clone outlines, wire, rotation keys, heel smears and catching palm |
| rubble.hpp | Chipped block geometry, rotation, perspective, pier, floor and street debris |
| atmosphere.hpp | Dust, flame, water and spray |
| tram.hpp | Six replacement drawings on the tram and other strikes |
| ink.hpp | New grass, approach to the tram, oil, roof debris |
| thefall.hpp and contact.hpp | Glass, tower ascent, launch and monochrome floor key |
| apex.hpp and descent.hpp | New sky turn, four hooked limbs, moving background repair and roof approach |
| review.py and logbook.py | Review selection and QC descriptions |

After a full render, a fast range test is possible. To redraw the pier burst and export a local preview, use these commands from the project folder.

```bash
bash build
./edit 2497 2534
ffmpeg -y -v error -f rawvideo -s 1280x720 -pixel_format yuv420p -framerate 24 -i work/out.yuv -vf 'trim=start_frame=2497:end_frame=2535,setpts=PTS-STARTPTS' -an -c:v libx264 -crf 14 out/Pier.mp4
```

The range render updates work/out.yuv in place. Use a full render to refresh all metrics and deliverables.

To recalculate the exposure map, first back up work/order.txt. This optional step requires NumPy and pandas. Run the following commands after decoding the source.

```bash
g++ -std=c++17 -O3 -march=native -fopenmp anal.cpp -o anal
./anal > stats.csv
python3 timing.py
```

## Limits

The source is a flattened, compressed movie. The cleanup uses a calculated contour treatment on every frame, with new artwork in selected areas, motion-matched background patches and retimed source poses. The original animation, voice tracks and background art are not available as independent layers. Fine details hidden by the original motion blur remain interpretations. In particular, check the turns under the bridge and the moving background behind Lucy's last descent.
