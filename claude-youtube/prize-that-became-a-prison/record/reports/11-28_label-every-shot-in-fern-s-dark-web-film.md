# Label every shot in fern's Dark Web film

*Helper report, 2026-11-28 10:25 UTC*

**Labels for fern's "The Hunt for the King of the Dark Web": all 198 shots are done**

The labels are in $WORK/analysis/darkweb_labels.json, one entry per shot (i 0–197). My temporary sheets and frames are deleted, and no project files were touched.

**Video (ffprobe):** 1129.63 s (18:49.6), 62,157,525 bytes (about 59.3 MiB). It is 1280×640 (2:1) h264 at 25 fps, with AAC stereo audio.

**The thumbnail mapping in the brief is off by one.** There are only 197 thumbnails (cut_0001 to cut_0197); cut_0198 does not exist. cut_000k is the frame at the k-th cut time, so it is the start of shot index k counting from 0. Shot 0 (0–16.76 s) has no thumbnail. I checked this by comparing frames I extracted with ffmpeg against the thumbnails (mean absolute difference):
- frame at 16.76 s against cut_0001: 2.8
- frame at 104.56 s against cut_0049: 3.3
- frame at 556.56 s against cut_0119: 2.5

The neighbouring thumbnails scored 43 to 205. Because of this I labelled from my own frames: one at mid-shot (two for shots of 2–6 s, one every 6 s for longer shots), plus one frame per second for every mixed shot.

**Per category (dominant category, durations from the cut times)**

| cat | shots | seconds | % of runtime |
|---|---|---|---|
| mograph | 49 | 621.5 | 55.0 |
| cg3d | 30 | 220.2 | 19.5 |
| doc_screen | 51 | 214.1 | 19.0 |
| archive_video | 51 | 61.6 | 5.5 |
| photo | 7 | 11.3 | 1.0 |
| other | 10 | 0.9 | 0.1 |

26 long shots change category partway through. On those I added an extra key, `segments` (category, start and end for each part). Counted that way:
- cg3d is 234.2 s (20.7%)
- mograph is 571.5 s
- doc_screen is 222.7 s
- archive_video is 72.2 s
- photo is 14.2 s
- other is 14.5 s (black and the end credits)

Following your definition, I counted title and chapter cards as mograph even when they sit over a 3D scene (shots 18, 33 end, 102, 148). That is about 19 s more of 3D on screen, which would bring 3D to roughly 22%.

**cg3d detail**
- 26 of the 30 shots show a mannequin: 188.1 of 220.2 s.
- Only 2 shots are hand or close-prop inserts (12.4 s): #24 (phone) and #172 (laptop). There are short inserts inside longer shots too (#9, #110, #173).
- 5 cg3d shots have text on screen.

**Most common cg3d environments (shots / seconds).** There are only 11 in total.
1. villa driveway at night: 7 / 38.7
2. Cazes office desk at night (gold lamp, tiger statue): 4 / 51.6
3. hotel lobby: 4 / 48.0
4. villa interior CCTV: 4 / 8.2
5. DEA office at night: 2 / 25.5
6. FBI briefing room: 2 / 10.8
7. villa street at night: 2 / 7.0
8. villa front door: 2 / 6.2
9. prison cell: 1 / 18.6
10. dark void laptop desk: 1 / 5.1

The 11th is FBI operations room (1 / 0.6). The villa sets together account for 15 shots and about 60 s.

**How the 3D is used**
- **Bookends.** The cold open (0–62 s, about 45 s of 3D) is a 3D flash-forward of the arrest on July 5, 2017: villa, Lamborghini, a CCTV chase and a police badge. The climax (minutes 15–16, about 67 s of 3D) replays it: #169–171 are repeats of #4–6, then it extends into a 24 s arrest shot (#173). Outside those, 3D appears in short bursts: the DEA office, the hotel meeting, the cell. No 3D appears in minutes 2, 4, 6, 9, 10, 14 or 17.
- **3D shows what no camera recorded:** Cazes at his desk, the DEA agent at night, the agencies' briefings, the hotel meeting, the arrest and the death in the cell (behind a trigger-warning card). Real footage is only fast atmosphere: Bangkok and pop-culture montages, raid stock, median shot 0.6 s.
- **Faceless mannequins, identified by costume.** Cazes is skin or gold-toned. Agents wear dark clothes with DEA or FBI lettering, and the Thai police have a shoulder badge. The coda shows a mannequin with a crown, the "king".
- **Look.** Very dark, lit by one practical light (the desk lamp), shallow depth of field, slow push-ins. Fake device views (CCTV with a REC display, push-ins on laptop and monitor screens) connect the 3D to the screen material.
- **Sets are reused and cross-referenced.** The 3D villa also appears as an aerial view, on the agents' tablets, and as "House 1" inside the browser-window map graphics.
- **3D lives inside the long graphics sequences.** A mannequin-at-a-laptop beat in a black void sits between node graphs (#18, #77, #83, #111, #197), and the chapter cards are 3D scenes (a red-lit server room, a red hooded figure) with a title.
- **Dates and names are typed into the 3D scenes as story text:** "July 5, 2017", "Alpha02", "Robert Miller", "December 2016", "June 2017", "July 12, 2017".
- **3D is the slowest material.** cg3d shots have a median of 4.0 s and a mean of 7.3 s, up to 29 s. Mograph runs unbroken for up to 53–59 s, so counting by cuts understates it. The cut detection also missed cuts inside dark 3D: #0 alone contains three setups.

**Other notes**
- 81 shots are under 1 s. These are mostly flash, light-leak and VHS-glitch transitions (labelled other) and the montages.
- `text_on_screen` is true on 44 shots (698.7 s), 33 of them mograph. My rule: I left out the tiny bracketed citation numbers ([1], [1,13]) fern puts bottom-left on nearly every shot, the small source credits, the "Ad" tag on the sponsor read and the "Own opinion" corner tag, which runs from 1065 s to the end. I also did not count logos.
- The sponsor read (NordVPN) runs from 350.4 to 399.9 s (49.5 s, #86–101) and is labelled by picture type.
- **From your memory note "feedback_no_onscreen_labels":** you do not want citation numbers, source credits or "Own opinion" style tags in your own films. So treat those fern habits as things not to copy.

Nothing new to save to memory.
