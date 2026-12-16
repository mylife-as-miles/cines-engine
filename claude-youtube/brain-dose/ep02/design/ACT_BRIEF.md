# Episode 02: the brief for the five act directors

You build one act of the film: `src/ep02_act<N>.html`, the finished animation for your rows, timed to the narration.
The author is waiting, so speed matters: a complete first pass of every shot in about two hours, one round of
looking and fixing, done in about three. Do not polish beyond that.

## Read first (in this order, quickly)
1. `design/TEAM.md` (the rules), `design/STORY.md` (what the film is and every word allowed on screen),
   `design/LOOK.md` (what each colour means).
2. `design/SHOTS.md`: the continuity rules at the top, then YOUR rows. Then your rows in
   `script/Brain_Dose_Ep02_Draft_02.txt` (the right-hand column is the picture direction; follow it).
3. `design/KIT_API.md` (a first cut: where it is short or unclear, the header comment of each kit file is the API:
   `kit/nora.js`, `kit/family.js`, `kit/sets.js`, `kit/machine.js`, `kit/research.js`, `kit/ep02_kit.js`).
   `design/REQUESTS.md` holds the director's answers and every "to Act pages" note: read those lines.
4. `src/ep02_common.js` (its header: EP.W, EP.say, EP.hold, EP.cutAfter, EP.row, EP.LINE, EP.take, EP.SONG,
   EP.camAt, the cue sheet) and `src/ep02_act_template.html` (copy it to start; the comment at its top is the contract).
5. One finished act page from Episode 01 as an example of the craft: `../ep01/src/ep01_act2.html` (read only).
6. `kit/sheets/all/scenes.js` shows the real cast composed in the real sets (the cross-kit scenes): copy its calls.

## You own
`src/ep02_act<N>.html` only, and `design/cues_act<N>.json` (written by `node src/sync.js cues act<N>`).
Everything else is read-only. If a kit piece is wrong or missing, draw what you need inside your page and append one
line to `design/REQUESTS.md` (`- [ ] to <owner> from Act <N>: what, why`). Never run git add, commit or push.

## Rules that are easy to break
- There is no Sam in this film. Never draw the shared rig's default figure or any shared cast id: only `nora28`,
  `nora12`, `nora10`, `ellie`, `ellie6`, `baby`, `boy`, the class (`classKid`, `classSitter`) and the crowds.
- No `EP.standin` left in the finished page (the render refuses a part that draws one).
- Time comes only from words and holds (EP.W / EP.say / EP.hold / EP.cutAfter). Never type a second.
  The narration is final; a v3 with tiny edit fixes is landing (word times move by at most 2 ms, the year in N19
  is spoken "two thousand nine": cue the year on "two" or "thousand", never on "and").
- Drawings on 2s (`fl12(t)`), 1s only inside a declared window. Deterministic: no Math.random, no clock.
- Colour law (LOOK.md): `rec` red = recording only (record light, red dots, Nora's one button at 12). Ochre and
  ticket gold = the Relief Machine and its tickets only. Five places, five fields (night, moss, plum, cream, forest).
- On-screen words: only the strings in STORY.md. Caption band x 480-1440, y 960-1026 stays clear. Title safe 96/54.
- The director's decisions (final): the six notes' dot is `line`, not red (`dotColour: 'line'`); `TAKE 1` uses the
  Lato figure; Study D keeps MEAN ACCURACY; the ticket hand-over in the bedroom is a closer shot with the machine's
  arm aimed at about {1205, 500} in the master, above the phone; the held ticket is too small to read, so a shot
  that must read RELIEF draws `ticket` large on `machine().ticket`; on the bed Nora presses with a finger in the
  wide, the thumb only in the `noraHand` close-up; Ellie's phone shows its back, and her screen is read on Machine's
  `phone` drawn large with screen 'message'; row 26 keeps three floors (classroom 900, family kitchen 950,
  bedroom 930), the bars' tops and x never move; the bedroom master never changes (stand at x 1150);
  machineSpace `front()` on every frame of a shot or none; draw row 26's bars after any `front()`.
- Family's children take the mark's `s` as it is (do not multiply by SCALE); Nora's three ages are all drawn at
  the same figure scale (the kit makes the child smaller).

## Looking at your work (every command that opens Chromium goes through the team lock)
    L=/tmp/claude-0/-home-user/8a62f68b-8b0e-5610-a72d-0c00b1ecdab5/scratchpad/chromium_turn.sh
    $L node src/render_ep.js board act<N>              # one frame per shot -> out/board/act<N>/ + a sheet
    $L node src/render_ep.js stills act<N> F F F        # exact frames -> out/stills/act<N>/
    $L node src/render_ep.js render act<N> --from F --to F   # a short preview span, at most 10 s, only if motion is in doubt
Open the board and stills and judge them with your eyes, also at 480 px wide. Do NOT render the whole act; the
director renders it. Five act directors share one browser lock: shoot in batches, not frame by frame.
Run from `claude-youtube/brain-dose/ep02/`. Disk is short: delete stills you no longer need.

## Done means
- Every shot of your rows is drawn with the real kits, on its words, with its camera, and reads at 480 px wide.
- `window.BOARD` has one frame per shot; `node src/sync.js cues act<N>` writes your cue sheet (every cut, every
  sound-worthy event: taps, the laugh, the machine's click and hum, the ticket, the baby).
- The page draws every frame in [f0, f1) without an error (try the first, last and a few in between).
- Your final message: the shot list with times, what you could not do, any request you appended, and the board path.
