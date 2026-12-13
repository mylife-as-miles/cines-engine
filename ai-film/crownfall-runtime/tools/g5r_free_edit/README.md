# G5R free edit: the station out, four ships in

This is the free edit of G5R take 1 (job f5895d68), made in code on the author's note of 13 December: "Remove that giant rim and make that ship multiple...", and their answer "Several ships arriving". It costs nothing. It changes only shot 2 of the take (frames 97 to 240, 4.04 to 10.04 s); shot 1 is untouched.

The scripts are written for this one take. Every coordinate in them was measured on it, so they will not work on another take unchanged. The media stays out of the repo: `D` is a working folder outside it (the scratchpad), and `src` is `out/takes/G/G5R_t1.mp4`.

| Step | Script | What it does |
| --- | --- | --- |
| 0 | (by hand) | `D/plate_median.png` is the median of shot 2's frames, and `D/mask.png` is the station painted white on it. |
| 1 | `synth7.py D` | Builds a clean background where the station was. It works in coordinates that follow the planet's limb, using a smooth fill plus fine planet texture reflected in from both sides and matched at the edges. The smoke plume is kept out of the copied texture. Writes `synth7.npy`, `clean7.png` and the mask `mf7.npy`. |
| 2 | `stage1i.py D src 97` | Works frame by frame. It tracks the planet's small vertical drift and warps both plates to it. It mattes the ship against the plate, filling its outline solid over the old station. It removes the second craft (the reference video's design), and composites the clean background under the ship. Writes `A_all.npy`, `FG_all.npy` and `BG_all.npy`, about 930 MB in all. |
| 3 | `fix_giant.py D src` | Frames 116 to 126, where the ship is huge and its lower hull lies over the station: it fills that part of the silhouette from frames three before and three after, shifted by how far the front edge moved. |
| 4 | `stage2c.py D src out.mp4 '<copies>'` | Draws three copies of the ship behind it. They are delayed 8, 18 and 34 frames and scaled 0.78, 0.62 and 0.5, and the original stays solid in front. The copies in use: `[{"tau":8,"s":0.78,"ox":-40,"oy":0},{"tau":18,"s":0.62,"ox":-30,"oy":0},{"tau":34,"s":0.5,"ox":0,"oy":0}]`. |
| 5 | `layer_audio.py src layered.wav` | Adds the take's own shot-2 sound three times under the original, with the same delays, at −5, −8 and −11 dB, low-passed at 6 kHz. Nothing is clipped or scaled. |
| 6 | `fix_streak.py edit_video.mp4 out.npy` | Shot 1 (frames 0 to 96): rebuilds a pale vertical curtain at x 414 to 514 over the sky and the drum's top band. Sky rows interpolate across from both sides; drum rows follow the drum's curved top edge. Grain is matched to the sky beside it, and dark spears passing in front are kept. |
| 7 | (ffmpeg) | `crop=1438:616:16:7,scale=1470:630` on all frames: a 2% zoom that removes the take's thin black lines at the top and bottom. The result is `out/takes/G/G5R_t1_edit2.mp4`. |

Then mux: `ffmpeg -i out.mp4 -i layered.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 256k out/takes/G/G5R_t1_edit.mp4`.

`common.py` holds the helpers: the ffmpeg frame reader, a smoothing filter and the matte. The scripts need numpy, scipy, Pillow and ffmpeg.
