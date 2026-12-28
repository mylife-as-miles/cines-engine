# Pencil animatics

Use this workflow to turn approved drawings into a timed film. Keep the screenplay, clean panel art and original mix together. If the request is for a 3D previs, use the same edit clock with the Blender studio and animate the scene in depth.

## Try a twelve-second edit

From the repository root, install Python 3.10+, FFmpeg and ffprobe with libx264, AAC and mov_text support. The example runs on CPU. It uses a **silent timing guide** so you can test the timing, layers and selectable captions without a voice service. It contains no recorded performances.

```bash
H=.claude/skills/cines-engine
D="$H/examples/pencil"
R=$(mktemp -d)
python3 -m pip install -r "$H/scripts/storyboard-requirements.txt"
python3 "$H/scripts/storyboard.py" "$D/shots.json" "$D/panels.json" \
  --artist "$D/artist.py" --out "$R/boards"
A="$R/boards/panels"
python3 "$D/prepare.py" "$A"
python3 "$H/scripts/animatic.py" "$D/shots.json" "$D/panels.json" \
  "$D/timing.csv" "$D/edit.json" --art "$A" --mix "$A/silent-guide.wav" \
  --cues "$D/cues.csv" --out "$R/cut"
echo "$R/cut/animatic.mp4"
```

Watch the bar travel left when the keeper turns toward the boat. Step through frames 144–167. The fingers reach the switch while the pivot stays still. On frame 168 a new drawing supplies the change of grip. The switch settles after the pull. Study [the two plates](../examples/pencil/prepare.py) and [the edit](../examples/pencil/edit.json).

## Build the clock first

1. Reuse the approved [board plan](storyboards.md). The shot list owns the dialogue, lens, camera, action and sound. If boards are missing, make them first. Keep pencil lines and paper grain stable. No ImageGen, generated in-betweens or page screenshots.
2. Use [timing.csv](../examples/pencil/timing.csv) to divide shots between drawings. Use integer frames starting at zero. Include the first frame and exclude the end. Give every drawing one interval, in board order. A second panel inside a shot spends part of the same time. In Night Watch, 02a takes 42 frames and 02b takes 54. They share the original 96 frames.
3. Preserve named camera notes in the shot table. Translate them to keys by hand. Mark contact, change of gaze, speech, impact and the first frame of each reveal. Allocate time for reactions. Do a first playback with effects and audio off. If geography or cause and effect is unclear, correct the staging.
4. For 21:9 at 24 fps use 1596 × 684. Set another even canvas in edit.json if required. The renderer crops to fill. A 2:1 board loses about 7.1% from both top and bottom at the centered scope crop. Check eyes, hands, text, boots and the skyline at both ends and halfway through every move.

## Direct the drawings

Use clean PNGs named after panel IDs. Keep arrows, panel IDs and handwritten notes on the printed sheets. The title uses the approved lettering and fits inside the frame. A scripted black hold needs no image. Black and silence are independent decisions.

The move table is keyed by panel ID. Each camera key is [local frame, center X, center Y, zoom]. Coordinates are fractions of the plate, with Y increasing downwards. Zoom 1 is the minimum crop that covers the output. Keys start at local frame 0. Set the last one at duration minus one. The renderer holds the last pose. Omit a move for a centered hold.

| Direction | How to stage it |
| --- | --- |
| Pan or tilt | Increase X to look right or Y to look down. Extend the drawing first. Carry velocity through a panel change with ease set to false. |
| Push or pull | Lock the point of attention with the center keys. Use smooth easing for a deliberate stop. Add a final repeated pose for a hold. |
| Layered parallax | Draw a continuous background behind the removed figure. Register transparent full-size foreground PNGs on it. List far to near. Depth 1 tracks the base and 1.4 travels farther. Travel adds independent X and Y displacement over the panel. |
| Hand or weapon contact | Move only the approaching shape. Inspect one frame before contact, the contact and the recovery. Supply a new drawing for a grip, recoil or changed silhouette. |
| Impact | Use [local onset, length in frames, kick as fraction of plate, white flash fraction]. Reserve crop margin for the kick. Let it decay. Time the sound to the physical hit. |
| Reverse, orbit or focus change | Draw new angles or prepaint focus states. A flat pan cannot reveal a hidden face. Match screen position, scale, gaze and direction across the cut. |

The base defaults to the panel PNG. Override it with a clean plate through base. Layers need an alpha channel and the same dimensions. Keep the full intended action inside the crop. Check that the near layer never uncovers a duplicate of the actor. A missing drawing, a bad key or an exposed base edge stops rendering. A plain hold is useful for a threat, an intake of breath or a listener waiting for an answer.

## Put sound on the same clock

Follow [Sound](sound.md). Use an approved master when available. Otherwise cast each speaker once, keep the same synthetic voice and pronunciation guide between shots, and record short takes with breath before and after. Listen to names and overlapping lines against the script. Retake a rushed word. Never rewrite the line to fit. Keep artificial performance and pronunciation limitations in the delivery note.

Use [cues.csv](../examples/pencil/cues.csv) with one row per approved line. Shot, speaker, punctuation and wording must agree with the source. In and Out are absolute seconds inside the shot. Quote commas in CSV. Cue starts must progress. Where recorded lines overlap, let the voices overlap and hand the caption to the next speaker on their first syllable. Subtitles are selectable. Some players turn them on by default. Omit --cues for a film without dialogue.

Keep dialogue, human reactions, action and ambience, and original score on separate stems. Build perspective with distant, middle and close sounds. An orchestral entrance can change how the audience reads an arrival. Let a mechanical pulse cross the eyelid cut and change its texture in the next space. Leave the score room to drop away. Use licensed or original audio only.

The optional mixer accepts existing 48 kHz mono or stereo PCM16 WAVs. Place a take by absolute frame or absolute sample, never both. Prepare fades, panning, reverb and ducking on the stems. Position a line using its actual onset after accounting for any lead-in. Example mix.json for a shot starting at frame 48 with its first word at 4.15 seconds.

```json
{
  "clips": [
    {"file":"surf.wav","frame":0,"db":-12},
    {"file":"horn.wav","frame":48,"db":-8},
    {"file":"keeper.wav","sample":199200}
  ],
  "silence":[]
}
```

Run `python3 "$H/scripts/animatic_mix.py" "$D/shots.json" mix.json mix.wav` and pass that WAV to --mix. Paths resolve under the mix file's directory. The mixer rejects overruns and overload. Supply the same silence intervals in mix.json and edit.json. Fade tails outside those ranges, mute every bus including returns, then verify the encoded AAC. If audio leaks across the boundary, add a short silent guard on either side and repeat. Preserve the approved intervals and total duration.

## Three-minute production check

The original pencil master tested at 24 fps, 1596 × 684, 56 shots, 72 panel positions, 32 spoken lines and exactly 4,320 frames. These numbers belong to this film. The tool reads other films' clocks from their shot lists.

| Frames, end excluded | What to inspect |
| --- | --- |
| 0–144 | Descend through snow. Change from the wrecks to the survivors on frame 78. |
| 1200–1320 | Keep the faces readable at the canopy. Change to the handle on frame 1305. |
| 3192–3288 | Four seconds of black and absolute silence. No wind, reverb, music or speech. |
| 3792–3840 | Start the closed-lid drawing on 3816. Match the lid across 3840 before pulling back. |
| 4152–4272 | Check the widening view. Reserve the foreground reveal for the final beat. |
| 4272–4320 | Hold the original title for two seconds in silence. End exactly at 03:00. |

Use the production's Cines exchange tables and the original film to check delivery independently of rendering. Reuse H and R from the example above. Set Z to the folder containing the four tables and MOVIE to the MP4 path.

```bash
printf '%s\n' '{"size":[1596,684],"silence":[[3192,3288],[4272,4320]]}' > "$R/check.json"
python3 "$H/scripts/animatic.py" "$Z/shots.json" "$Z/panels.json" \
  "$Z/panels.csv" "$R/check.json" --cues "$Z/cues.csv" --audit "$MOVIE"
```

The checker validates the input intervals, every presentation timestamp, decoded frame count, full-frame black holds, audio clock, decoded PCM silence and timed subtitle text. It cannot recognize a drawing, judge acting or verify spoken pronunciation. Compare the actual picture against the boards and listen to the entire soundtrack. Check transitions one frame either side. Review the mix on headphones and a phone.

Deliver the MP4, selectable dialogue and timing report from a fresh output directory. Keep layered art, shot and cue tables, mix and render command for revisions. Report actual runtime, dimensions, frame rate, size and any approximation. Keep production assets and rendered files out of git. Run scripts/test_storyboard.py and scripts/test_animatic.py after changes.
