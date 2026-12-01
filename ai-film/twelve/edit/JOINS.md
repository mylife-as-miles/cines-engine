# TWELVE: the joins between the six takes

The film is meant to play as one shot (`design/BIBLE.md`), so every join is a cut hidden in a flash or in a dark shape crossing the lens, and each one is also a match cut. The picture is always cut straight: a temporal match cut needs a jump in time and this film has none; a match dissolve or a morph would show the seam, and the author has asked before for match cuts to be straight cuts with the shared thing in the same place in the frame, not dissolves. The four-frame overlap the prompts allow stays only as a fallback, inside the black, where it can't be seen.

Positions are shares of the frame width (x) and height (y), from the top left. They were measured on the drafts (992 x 432, 24 frames a second, 721 frames each). Frame numbers count from 0. The dark edges were measured with `tools/join_edges.py` (for each column, the mean brightness over rows 10% to 90%, dark below 24 of 255). The figures were read by eye on frames with a grid laid over them, to about ±0.02.

## The five joins: which match, and why

**1 > 2, the white flash: match cut with background change.** Take 1 ends behind the Detective as he pushes through the frosted doors: his head at the centre (x 0.50 to 0.52), its top at the top edge, his shoulders from 0.25 to 0.74. From frame 713 the picture blows out to white. Take 2 comes out of white and his back is already there in the same place: head at x 0.49, its top at the top edge, shoulders from 0.25 to 0.78. But now it is outside, in snow, facing the microphones and the press. The man stays put and the world around him changes, which is the definition of this kind of cut. It is also a match on action (he pushes through the doors, then walks out), and the white is the flashbulbs' white. Nothing needs to be built for it: the two drafts already line up.

**2 > 3, the coat: match on action through a foreground wipe, with a graphic match.** In take 2 a dark coat comes in from the right. The edge of the darkness moves left at 0.05 to 0.09 of the frame width per frame, and the frame is fully dark from frame 706. In take 3 a coat leaves to the left, uncovering the picture from the right edge at 0.07 per frame from frame 9. It goes the same way at the same speed, so it reads as one coat passing the lens. The rewritten S3 adds the graphic match: the same rope post at the left third and gloved hands just right of centre, then Daniel's bare hand landing where the gloves held the rope. Keep that idea for any retake. The present draft of take 3 does not match it. It opens on candles, a grey mitten and the rope across the lower third, with the post at the right edge (x 0.96 at frame 30). So for now the only shape carried across the cut is the rope across the lower third, and the coat's movement does the work.

**3 > 4, the tree trunk: match on action.** At the end of take 3 Daniel walks away from us on the left (head at x 0.40, about three paces ahead), houses on the left and the street on the right. A trunk comes in from the right, its edge moving left, and the frame is black on the last frame. S4 opens on the trunk sliding off to the left (the same direction), with Daniel three paces ahead on the left third, walking at the same pace in the same street. His walk carries straight through the black, and so does the phone call: Anna's last line, then "All twelve days?". It is the same street, so this is not a change of background: it is the purest kind of hidden cut.

**4 > 5, his coat: match on action (the camera's drift carried through his coat), with a graphic match on the box.** S4 ends as the camera drifts left behind his shoulder. His coat grows from the left edge until the frame is black, and the box was last seen at the centre of the frame. S5 used to open with the coat sliding off to the left, which reverses the motion at the cut (a jolt). It now goes on drifting: the coat leaves by the right edge and uncovers the red box in his bare left hand at the centre of the frame, where S4 left it. Then it arcs round to his face. The box is the only red in the film, so the eye holds it through the black.

**5 > 6, the house wall: match on action (the camera's turn to the left carried through the wall), with a graphic echo.** S5 ends turning left away from the lit window: the dark window frame and then the brick wall cross the lens from the left edge. S6 now opens on the same wall leaving by the right edge as the same turn goes on at the same speed. It eases to a stop square to the gate, with the lamp's gold pool at the centre of the frame where the room's gold just was. It plays as one half-turn: from the home he did not reach to the place where he was taken.

## Cutting the three joins that exist now

### 1 > 2: cut on the white

| | take | frames used | cut |
|---|---|---|---|
| out | `out/takes/drafts/TAKE1_draft1_IV.mp4` | 0 to 720 (all) | after frame 720 |
| in | `out/takes/drafts/TAKE2_draft1_fixed.mp4` | from frame 0 | straight cut |

- Brightness at the join (full range): take 1 frames 711 and 712 are 105 and 106. Frame 713 jumps to 197; frames 714 to 716 are 196 to 213, with his silhouette still readable. Frames 717 to 720 are 243 to 251. Take 2 frame 0 is 249, frame 1 is 148 (he is coming back) and frame 2 is 66 (the picture).
- No added white frames: the near-white already runs 5 frames (take 1 frames 717 to 720, then take 2 frame 0), and 9 counting the blown-out frames on each side. That is long enough for a flash and short enough for the eye to keep his silhouette in its place.
- One optional grade: lift take 1 frames 717 to 720 and take 2 frame 0 to pure white, so the five read as a single flash.
- His size: take 2 is about 8% larger across the shoulders. Leave it, because the white swallows it.
- Sound: cut with the picture, with a 2-frame crossfade only to avoid a click. The score's one chord sits on the white, and take 2's flashbulbs come in under it.
- Film time: no change. Take 2 starts at 0:32.04 (2 s of black plus take 1's 721 frames).

### 2 > 3: cut inside the coat's black

| | take | frames used | cut |
|---|---|---|---|
| out | `out/takes/drafts/TAKE2_draft1_fixed.mp4` | 0 to 707 (drop 708 to 720, 13 frames) | after frame 707 |
| in | `out/takes/drafts/TAKE3_draft1_norope.mp4` | from frame 7 (drop 0 to 6, 7 frames) | straight cut |

- The edge, take 2 (the right end of what is still lit, travelling left): 0.45 at frame 693, 0.35 at 700, 0.26 at 703, 0.16 at 705, all dark from 706 to 720 (15 frames).
- The edge, take 3 (the left end of what is lit, travelling left): all dark from frame 0 to 8 (9 frames), then 0.95 at 9, 0.81 at 11, 0.67 at 13, 0.52 at 15, 0.38 at 17, 0.24 at 19 and 0.04 at 24.
- Four frames of black stay on screen: take 2 frames 706 and 707, then take 3 frames 7 and 8. Left as generated, the two takes together hold 24 frames of black. That is a second in which the coat stops, and it shows the seam. Four frames keep the coat passing at the speed it came in.
- Checked as a frame strip (take 2 frames 698 to 707, then take 3 frames 7 to 20): one coat, from right to left, with no jump.
- Sound: the crowd is on both sides. Use an 8-frame crossfade centred on the cut. Take 3's phone starts ringing at about 5 s, as written.
- Film time: take 3 starts 20 frames (0.83 s) earlier than the plan. Every later film time moves earlier by the same amount, unless the 3 > 4 join gives frames back.
- If take 3 is generated again from the rewritten S3, find where the rope post lands as the coat clears. Take 2's last clean picture (frame 690) has the silver post at x 0.27, its top at y 0.58; the gloved hands on the rope from x 0.30 to 0.45 (y 0.50 to 0.62); the photograph above them from 0.30 to 0.47; and the rope from the post to the right at about y 0.65. If the new post is within 0.05 of x 0.27, slide the whole take onto it, with a scale-up of no more than 3% so no edge shows. Then check where Daniel's hand lands (about 7 s) against the gloves' place. Cut in the black, leaving 4 black frames as above.

### 3 > 4: cut inside the trunk's black

| | take | frames used | cut |
|---|---|---|---|
| out | `out/takes/drafts/TAKE3_draft1_norope.mp4` | 0 to 720 (all) | after frame 720 |
| in | take 4 (being generated) | to be measured | straight cut |

- The edge, take 3 (the right end of what is lit, travelling left, speeding up): 0.47 at frame 710, 0.35 at 713, 0.28 at 716, 0.24 at 717, 0.17 at 718, 0.06 at 719, all dark at 720. Frame 720 is its only fully dark frame, so keep everything.
- Daniel before the trunk covers him (frames 700 to 712): head at x 0.40 (0.35 to 0.45), its top at y 0.22, body from 0.30 to 0.55. He is covered by frame 714.
- When take 4 arrives, run `python3 tools/join_edges.py <take 4> 0 36`. The trunk should leave to the left: the first lit columns appear at the right edge (lit x from 0.9 to 1.00), and that left end then travels left. Start take 4 two frames before its first lit frame. That leaves 3 black frames on screen (take 3 frame 720, then two of take 4's).
- If take 4 is never fully dark, cut take 3 frame 720 to the first take 4 frame that is at least 0.85 dark. Use the four-frame overlap only if there is no such frame, and only inside the dark.
- If take 4's trunk leaves the other way (uncovering from the left), keep the cut in the black, still with 3 black frames. The motion reverses at the cut, but the dark hides most of it.
- Daniel should come out of the black on the left third, near x 0.40 and at about the same size. Within ±0.05, leave it.
- Sound: the street's hush on both sides; use a 6-frame crossfade. Anna's line in take 3 ends at about 28.5 s (frame 684), before the trunk, and "All twelve days?" comes at about 1.0 s of take 4.

## Still to come: 4 > 5 and 5 > 6

Both are now written as the same kind of join: a dark mass whose edge crosses the frame from left to right, with the camera's move going on through it. At the end of take 4, measure the covering edge (the left end of what is lit, travelling right); at the start of take 5, measure the uncovering edge (the right end of what is lit, travelling right). Keep the black on screen to 3 or 4 frames, cut straight, and check that the box comes back at the centre of the frame, where take 4 left it. Do the same with the wall at take 5's end and take 6's start, and check that the lamp's gold pool lands at the centre, where the window's gold was.
