# Cinetic: the engine of Motion Graphics

**When the author says "cinetic", "cinectic", "motion graphics", "kinetic type" or "animated text", this page is how it is made.** Cinetic Studio 3.1.0 (Leon Lin, MIT) draws, times and checks. cines-engine decides what is said, whose voice says it, what may be claimed and how it is delivered. The two are already joined: Cinetic is vendored in `vendor/cinetic-studio/`, and `scripts/cinetic/` is the bridge. Read `motion-graphics.md` beside this page for claims, legibility and delivery, and `sound.md` for voice and score.

It is not only for `motion-graphics/`. A title in a Claude Film, a hook in a YouTube video, an end card on an AI Film or a trailer's credits use the same tools, usually as an alpha layer (§6).

Contents: 1 Start · 2 The method · 3 The three moves of 3.1 · 4 Which tool for which job · 5 Sound · 6 Over footage · 7 Checking · 8 Who wins · 9 Traps · 10 What to read upstream · 11 Vertical films

## 1. Start

```sh
C=.claude/skills/cines-engine/scripts/cinetic/cinetic
$C setup                                                     # once per container, seconds; ends with a self-test
python3 .claude/skills/cines-engine/scripts/new_production.py motion-graphics <slug> "<Title>"    # add --vertical for 1080x1920
$C new claude-youtube/<slug>/hook --vertical                 # or: the same starter inside any other studio's production
$C run motion-graphics/<slug>/film/film.py sheet             # 16 moments on one picture, in about a second
$C run motion-graphics/<slug>/film/film.py proof 90 210      # these frames as a silent movie
$C run motion-graphics/<slug>/film/film.py movie             # rendered, mixed, -14 LUFS, in out/
```

The scaffold gives a film that already runs: `design/plan.json` holds the frame size and every word, time, colour, clip and sound (all its keys are explained at the top of `film/film.py`), and `film/film.py` only draws. It is plumbing, not a look. `assets/cinetic/teaser.py` is a finished 17-second example (this channel's own episode turned into a teaser) that uses most of what follows; read it for how the calls fit together, and never reuse its moves for another film.

In any film script, `import cines` gives Cinetic's modules under the names its guides use (`ft` footage, `fx`, `g` graphic, `kt` kinetic, `lt` lettering, `motion`, `st` stage, `sk` Skia, `np`) plus the studio's own:

| Call | What it adds |
| --- | --- |
| `cines.Voice(words, fps, at, lead=.06, audio=take)` | `.on(groups)` gives one onset frame per group, `.end(phrase)` where it stops sounding. Takes our `words.json` or ElevenLabs' with-timestamps JSON. Always pass `audio`: timers stretch a word's end over the pause behind it, by up to a second. |
| `cines.stack(font, rows, size=…)` | One to four rows of type in any weight, centred or aligned by ink, inside `cines.safe(frame)`; if they do not fit, the error names the size that does. |
| `cines.under_voice(voice, music, seconds, …)` | Voice and ducked music as one bed for `st.finish` (12 dB under, 10 dB at most, 60/450 ms). |
| `cines.sheet(scene, frames, out)` | Chosen frames on one picture, nothing encoded. |
| `cines.render(scene, out, seconds, …)` | `st.render` on four cores. |
| `cines.clip(path, first, stop)` | `ft.clip` that those four workers can share. |
| `cines.layer(draw, out, seconds, fps=24)` | The graphics alone, as a `.mov` with alpha. |

## 2. The method: Cinetic's direction on the studio's rails

1. **Brief, brand, claims** (`motion-graphics.md` §1, §7). Settle the look, the banned things and the approved wording in `design/DECISIONS.md` and `design/COPY.md`.
2. **Choose what leads.** Type and graphics (brand film, software launch, explainer): `vendor/cinetic-studio/references/motion-design.md`. A physical product or live action: `launch.md`. The real interface: `directing.md`. Read that one, not all of them.
3. **Write what a viewer could repeat to a friend**, then find the change: "I used to have to … now I can …". Break the sentence where the picture can finish it. If the type could be pasted on after the picture is done, rework the passage.
4. **Three openings as style frames.** Draw three different first two seconds with `sheet`, and let the author choose before anything long is rendered.
5. **Voice first.** Record it (`sound.md` §6; paid takes wait for the author's go), then time it: `$C words voice.wav words.json --script script.txt` runs locally and free, corrects the spelling to the approved script and prints every word where the voice said something else. Those differences are the first QA of the take.
6. **Everything on the voice's clock.** Onsets come from `Voice.on`, never typed by hand. The type arrives `lead` early, so it reads as together. Moving the voice then moves the film.
7. **Build the hardest second first.** Look at it with `sheet` at neighbouring frames (`sheet 118 120 122 …`), then as a `proof`. Vary scale, density and who leads between passages; one hard cut buys time for one elaborate join. Never two films with the same openings, moves or palette.
8. **Score, cues, mix** (§5), then **check** (§7), two fresh judges (`SKILL.md`), and deliver subtitled and clean (`motion-graphics.md` §10).

## 3. The three moves of 3.1

`f` is always the frame of the film as a float (`t * fps`). Shape type once, outside the frame loop.

```python
import cines, rhythm
from cines import ft, fx, g, kt, lt, motion, np, sk, st

FACE = "/usr/share/fonts/opentype/inter/InterDisplay-Medium.otf"   # the brand's face
HEAVY = "/usr/share/fonts/opentype/inter/InterDisplay-Black.otf"
CREAM = 0xFFFFF4DF

voice = cines.Voice("audio/vo/words.json", fps=60, audio="audio/vo/voice.flac")
groups = ["Your mum", "has just", "discovered", "WhatsApp."]
on = voice.on(groups)      # say=[...] when the screen and the voice use other words; after=frame for a second occurrence
```

**Each word on the voice.** `Phrase.read` cuts every group on at full size and settles it; `balance=True` re-centres the line as it grows. Group words that belong to one breath. One word at a time suits a slow or emphatic line; on fast speech it flickers.

```python
line = kt.Phrase(kt.title(FACE, " ".join(groups), size=84), groups)

def spoken(c, f):
    for word in line.read(f, on, half=2, offset=(0, 14), balance=True, lead=3, move=15):
        word.draw(c, CREAM, blur=3)
```

**Video inside a word.** Any path can be the window. Use the heaviest weight that suits the brand and three to five letters, because the stems are the screen. Keep the ground opposite in value to the footage, or the letters lose their edges. Aim the footage so that the subject lands on solid letter and never in a counter (`focus` is the point in the shot, `pin` where it goes in the box). A fixed `box` keeps the picture still while the letters move. To open the word into the shot, union the letters with a growing shape: the same frame of footage carries across, so there is no cut to hide.

```python
word = lt.shape(HEAVY, "mum", tracking=-.035).place(610, 960, 500, align=.5, center_ink=True)

def window(c, f, take):                 # with cines.clip("footage/shot.mp4", 0, 120) as take: …
    hole = sk.Path(word.path)
    p = st.phase(f, 110, 134)
    if p > 0:
        hole = sk.Op(hole, sk.Path().addCircle(960, 500, 1160 * p * p * (3 - 2 * p)), sk.PathOp.kUnion_PathOp)
    ft.fill(c, take.at(f / 60), hole, box=(0, 0, 1920, 1080), focus=(.45, .30), pin=(.5, .46), zoom=1.1)
```

**Text on a path.** `TypeOnPath` moves a properly shaped line along any `motion.Polyline`; `groups` keeps each piece rigid: give it single words on a wide curve, and leave `groups` out on a tight one (a radius under about six times the type size), where every letter has to turn on its own. The curve can change every frame. Without `groups`, count the spaces before `part.start` to know which word a letter belongs to. Give the curve a reason: a phone that rings, a road, a wave, the voice itself (`rhythm.pressure` reads the level of a recording). Let the bend settle before the line has to be read whole.

```python
each = " ".join(groups).split()
each_on = voice.on(each)
ride = g.TypeOnPath(lt.shape(FACE, " ".join(each)).place(92, 960, 540, align=.5), groups=each)
theta = np.linspace(-np.pi * .98, -np.pi * .02, 361)
load = rhythm.pressure(rhythm.decode("audio/vo/voice.flac", rate=48000, stereo=True), (120, 3000), floor_db=-46, top_db=-22)

def arc(c, f):
    r = 690 + 15 * float(load.at(f / 60)) * np.sin(13 * theta) * np.sin(1.1 * f)
    curve = motion.Polyline(np.column_stack((960 + r * np.cos(theta), 935 + r * np.sin(theta))))
    for (part, path), start in zip(ride.pieces(curve), each_on):
        if f >= start:
            c.drawPath(path, sk.Paint(AntiAlias=True, Color=CREAM))
```

## 4. Which tool for which job

`$C fx_preview --html out/moves.html` steps through nine effects, `$C graphic_study --sheet out/study.png` shows a graphic passage, `assets/studies.html` and `assets/phrasing.html` in the vendored folder open in any browser. "Teaser" is the shot of `assets/cinetic/teaser.py` that uses it.

| The story needs | Use | Guide (`vendor/cinetic-studio/references/`) |
| --- | --- | --- |
| Words as they are spoken | `kt.Phrase.read` + `cines.Voice` (teaser A, C, D, E) | `type-and-vfx.md` active typography |
| The old line becoming the new one, some words staying | `g.Rewrite`, `kt.SharedText` (teaser E) | `graphic-tools.md` rewrite a line |
| One word or number changing in a line that holds | `kt.alternates`, `kt.roll` | `type-and-vfx.md` replace only the ending |
| A picture taking the place of a word | `g.Slot` | `graphic-tools.md` make an opening |
| One word gaining weight | `g.emphasize` (a variable font) | `graphic-tools.md` let pressure change one word |
| A shot inside a word, a word opening to a shot | `cines.clip`, `ft.fill` (teaser A, D) | `tools.md` play footage through type |
| Going through a letter's hole | `placed.opening()`, `.cover()` (teaser D) | `graphic-tools.md` keep the opening inside a letter |
| A line of type on a curve or a moving subject | `g.TypeOnPath`, `g.Follow` (teaser B) | `graphic-tools.md` let the line follow the subject |
| Type or a picture printed on a ribbon, unrolled, bent | `g.Ribbon`, `g.Bend`, `g.Flex` | `graphic-tools.md` artwork and lettering on one surface |
| One shape becoming another | `g.Morph`; `kt.InkFlow` when the number of holes changes (teaser C) | `graphic-tools.md` give a stroke another job |
| A new ground, with the type sharp throughout | `fx.Halftone`, `g.Wipe` (teaser E) | `effects.md` hold the edge on type; `graphic-tools.md` coordinate a crossing |
| Two views of one thing joined | `fx.coarse_cut`, `fx.Front` | `effects.md` resolution cut, advancing matte |
| Ink that leaves one form and makes the next | `fx.Transfer`, `fx.wake` | `effects.md` ink transfer, leave a trail |
| Many items around one line | `fx.bands`, passing images, collections | `effects.md`; `graphic-tools.md` move a collection |
| Easing, arcs, zooms, exposure | `st.arrive`, `st.travel`, `st.arc`, `st.zoom`, `samples=` | `tools.md` render and mix |
| Data, UI, a canvas page of ours | `$C canvas_movie`, or `scripts/canvas_render.js` | `tools.md` export a canvas by frame |

An effect without a job is cut. Two or three connected ideas make a film; nine effects make a demo reel.

## 5. Sound

```python
bed = cines.under_voice("audio/vo/voice.flac", "audio/score/score.mp3", 17.6, at=0, music_db=-5)
cues = [st.Cue("audio/sfx/pop.flac", 114, 2, 0, .09, -24, "the word lands")]   # frame, ms of the attack in the file, start, length, dB, why
```

then `st.finish(picture, out, seconds, 60, bed, cues, lufs=-14, max_peak=-1.5, log="out/cues.json")`: two-pass loudness, and the true peak measured again after AAC. In the starter's plan a cue names the word it falls on (`"on": "never"`), so it moves with the voice, and `cue()` finds the attack in the file by itself. A short film needs a short music fade (`"fade"` in the plan; 1.2 s is the default). A cue's level is relative to the mix bed, so −17 to −27 dB is the useful range; few and quiet, on contacts, with some actions left silent. Music, voices and effects come from the studio's own sources (`sound.md`); `$C sound suggest music --prefer "plucked mechanical" --shortlist 3` searches Cinetic's offline list of licensed tracks and effects; check and credit each recording's terms before use.

## 6. Over footage: the alpha layer

For supers, titles and kinetic lines on client footage, previs or a finished film, draw on nothing at the footage's own frame rate and composite with ffmpeg (`motion-graphics.md` §5 has the frame-exact graph; end it with `format=yuv420p`).

```python
def chip(c, t, frame):                     # t in seconds, on a transparent canvas
    l, a, r, b = super_line.ink
    p = st.arrive(t * 24, 8, 14)
    c.drawRoundRect(sk.Rect.MakeLTRB(l - 36, a - 24, r + 36, b + 22), 18, 18, sk.Paint(AntiAlias=True, Color=0xFF201B22, Alphaf=.86 * p))
    c.drawPath(super_line.path, sk.Paint(AntiAlias=True, Color=CREAM, Alphaf=p))

super_line = lt.caption(FACE, "Five messages every mum sends", size=56, y=.87)
cines.layer(chip, "out/super.mov", 4, fps=24)
```

Route bars, data cards, captions and notice cards already exist in `assets/gfx_template.html`; keep using them where they fit and give Cinetic the moments that move. Upscale first, graphics after (`motion-graphics.md` §9).

## 7. Checking

- `sheet` before every render; neighbouring frames through each join; then one frame at full size with the smallest text.
- `$C tempo film.mp4 --out out/pace.json` lists the quietest and busiest passages. A quiet passage is right when it is a rest the line needs, wrong when it is only waiting.
- `$C review film.mp4 --web --fps 60 --size <W>x<H> --seconds <s> --max-peak -1 --html --out out/proof` checks codec, colour tags, cadence, loudness and true peak, and builds a page to loop joins. `--plan edit.json` reads the words alone before there is a picture.
- `g.contacts` and `g.visibility` find letters that touch or are covered; `g.seam` proves that two sides of a hidden cut match.
- Then the studio's review: watched on mute first, at phone width, by two fresh judges.

## 8. Who wins when they disagree

Cinetic's guide carries its author's taste for launch films. Here the brand and the author's decisions outrank it.

| Cinetic says | In this studio |
| --- | --- |
| Sans serif only, regular or medium weight, one line, no heavy faces | The brand's typeface and the author's choice, in DECISIONS. Medium sans is a good default when nothing is set. |
| Overlays are bare type (`lt.caption`) | Over footage, supers keep the chip and captions the 0.7 box (`motion-graphics.md` §8). |
| 48–78 px overlays | Same floor: 48 px at least for anything spoken; labels and small print as in §8. |
| Hide explanatory labels | Never a source, a condition, "illustrative" or a disclaimer (§7). |
| −14.5 LUFS, −1 dBTP | −14 LUFS and −1.5 dBTP, or the client's specification. |
| 60 fps | 60 for a graphics film, also when clips play inside its windows (`take.at` repeats their frames). The footage's own rate when the graphics are a layer over it (§6). |
| The score is chosen first and changes the cut | Voice first when there is a voice; the score is shaped to it. With no voice, music first, as Cinetic does. |
| Real products from public material | Only supplied or licensed logos, screens and claims; nothing invented, and fictional examples labelled. |
| Ship when it passes review | Ship when the author signs it off. |

## 9. Traps found while joining them

- `kt.title` and `lt.caption` refuse weights outside regular-to-medium and lines that leave the safe area. That is a guard, not a limit: for a bold brand face or several rows use `cines.stack`; for a word as a window or a line on a curve use `lt.shape(font, text).place(size, x, y, align=.5, center_ink=True)`, which takes anything.
- A clip is held uncompressed: about 8 MB a frame at 1080p, so the default limit of 1,024 MiB is about 120 frames. Open what each shot needs, pass `width=` for small windows, or raise `max_mib` when the disk allows.
- A framing `box` must cover the part of the shape that is on screen. When half of a circle is below the frame, box the visible half or the subject drops out of view.
- A source clip has its own cuts and wipes. When a window outlives its shot, or opens in the middle of a transition, clamp the source time (`min(5.6, …)`, `max(8.02, …)`).
- Four exposures a frame show as separate copies when large type moves fast. Give those seconds 12 to 20: `samples=` takes a function of time.
- An episode of Beyond the Ordinary is set in Nunito: `assets/fonts/nunito/` (ExtraBold for lines, Black for a window).
- Choose the shot from the integer `frame`, and move things with `t`. Pass `cuts=[…]` to `render`, or motion blur mixes two shots.
- Render refuses to overwrite. The starter removes its own old files in `out/`.
- Two render jobs at once share four cores and a fixed disk. One at a time. At 1080p60 with four samples the teaser's 17.6 s took about 45 s in all.
- `cinetic setup` handles the container's quirks: Skia needs `libEGL`, Python's Playwright must match the installed Chromium, and `cinetic words` decodes with ffmpeg because the current audio reader fails. "Fontconfig … reset-dirs" warnings mean nothing.
- Word timing is good to about 0.05 s and can miss after a long pause. Look at the first word after each pause.

## 10. Upstream

Read the section you need, not the folder (38,000 words): `motion-design.md` (graphic storytelling), `launch.md` (products, transitions, testing a cut), `directing.md` (real interfaces), `graphic-tools.md`, `effects.md`, `type-and-vfx.md`, `tools.md` (commands), `catalog.json` (70 music selections and 57 sound sources with their terms). Never edit the vendored copy; `$C update <tag>` moves to a new release, then rerun `setup` and the teaser and correct this page.

The same repository has an older **Remotion kit** (`skills/cinetic`: about 180 React components for type, turns, effects and product UI). It stays the choice for an existing Remotion project or when a job is mostly drawn interface; clone it for that job: `git clone --depth 1 --branch v3.1.0 https://github.com/Leonxlnx/cinetic /home/user/leonxlnx/cinetic`. New films start here.

## 11. Vertical films (Shorts, Reels, TikTok)

Start with `--vertical`. The rules for a Short are in `claude-youtube.md` §4 and this studio follows them: words stay inside left 64, top 270, right 960, bottom 1500 of 1080×1920 (`cines.safe` returns that box), statements are 110 to 140 px, the first frame is already composed, and the shot is laid out again and never cropped from the wide film. Text on screen for a muted viewer is not optional here.

- **Rows, not lines.** A wide film's sentence fits a tall frame only when it is tiny. Break it into two to four rows of one breath each; every row is a `kt.Phrase` and lands on its own words (the starter's `rows`).
- **A tall window.** A short word at 1080 wide is a strip about 240 px high. Pull its stems down with `g.Flex` until it is a screen; arches and bowls keep their drawing. Then open it to the full frame.
- **Reframe the footage** with `focus`, `pin` and `zoom`: a 16:9 clip fills a tall box at about 1.8 times its size, so the subject has to be chosen, not hoped for. Export our own code-drawn films again in the tall layout when the shot matters.
- **Curves are tight.** At a radius under about 500 px let the letters turn one by one (§3).

```python
def tall_word(text, width, x, top, by, font=HEAVY):
    """A word `width` px wide with its top at `top`; path(p) grows its stems down by `by` px as p goes from 0 to 1."""
    line = lt.shape(font, text, tracking=.02)
    l, t, r, b = line.place(100, 0, 0).ink
    size = 100 * width / (r - l)
    word = line.place(size, x, top - t * size / 100, align=.5)
    flex, split = g.Flex(word.path, step=3), word.ink[1] + .56 * (word.ink[3] - word.ink[1])
    return lambda p: flex.map(lambda px, py: (px, py + by * p * np.clip((py - split + 34) / 68, 0, 1)))

mum = tall_word("mum", 896, 512, 500, 420)

def tall(c, f, take):
    ft.fill(c, take.at(f / 60), mum(st.settle(f, on[0], on[0] + 26)), box=(0, 0, 1080, 1920), focus=(.45, .27), pin=(.47, .42), zoom=1.42)
```
