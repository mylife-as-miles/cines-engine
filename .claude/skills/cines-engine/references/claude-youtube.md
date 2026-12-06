# Claude YouTube: long-form, Shorts, thumbnails

Videos made the Claude Film way (in code, with our own voices, score and mix), shaped for YouTube: the first seconds earn the click's promise, the edit is tighter than a festival cut, text survives a phone screen, and the thumbnail is designed with the video, not after it. Cuts of an existing film stay with the film (`claude-film/autopilot/cuts/`); this studio is for videos made for YouTube first, and the platform rules here apply to both.

Contents: 1 Formats · 2 A YouTube cut of a film · 3 Long-form made for YouTube · 4 Shorts · 5 Captions · 6 Thumbnails · 7 Packaging · 8 Delivery specs · 9 Ideas, packaging and growth (Paddy Galloway's system)

## 1. Formats

| Format | Frame | Length | Notes |
| --- | --- | --- | --- |
| Long-form | 1920×1080 (or 3840×2160), 24/25/30 fps | 8–15 min sweet spot for story; whatever the story needs | Chapters, end screen in the last 5–20 s, captions. |
| Short | 1080×1920, 9:16 | up to 3 min; 20–60 s plays best | Hook in the first second, captions in the middle band, a loop-friendly ending. |
| Clip for X / social | 1920×1080 or 1080×1350 | 45–140 s | Burned-in captions (autoplay is muted), a title in the first frame. |

## 2. A YouTube cut of an existing film (the *Autopilot* method)

The director's cut stays untouched; the YouTube cut is a second edit list beside it.

1. **No title card**: start on the first image that hooks (Autopilot's cut opens on the 6:14 alarm).
2. **Trim wordless shot tails**, not scenes: Autopilot lost about 61 s from the routine, the drive, the office and the heat; breakfast, the mirror and the ending were protected. Never cut during a subtitle or a voiced take, and never cut what plants the twist.
3. Write the spans in `cuts/youtube.json`, each with its reason, so the cut can be re-made after any change to the film.
4. **Cut the picture frame-exactly from the director's cut's render**, then **rebuild the soundtrack on the new clock** (beds run shorter, score cues end on their own fades) instead of chopping the mix (`claude-film/autopilot/tools/youtube_cut.py`, `build_mix.py --cut youtube`). A cut keeps the director's room-tone loop offsets so ambience does not jump.
5. No cold open or added line unless the author asks: the audience should still make the film's discovery at the film's moment.

## 3. Long-form made for YouTube

- Structure: a hook within 15 s (the question or the image the video answers), then the promise kept early, then escalation (the intro formula in §9.6: confirm the click in 10 s, open the next loop, no seam into the body, under 45 s); chapter breaks where a viewer would want to skip to (at least three chapters of 10 s or more, first at 0:00; build them from the word times so they stay right after a re-cut).
- A shape that works for "how I made X" films (MengTo's making-of films): a 10 s cold open with no voice (four or five real cuts of the result with its own sound), hard numbers and one honest twist by 0:20, a "what you get" list with chapter times, then the steps (25–45 s each, the most surprising step longest), **a "where it falls short" chapter**, the cost, what you would keep, and an end card held about 2.4 s past the last word. About 2.7 spoken words a second.
- A step that shows work: say the step → show the real prompt or code typed while it is said, held at least 1.5 s → show the real result at real size → mark the one thing that matters (a ring, a lit phrase, a wipe, a count) → one line that lands it.
- Making-of footage of a 3D scene: a "dollhouse" orbit split into layout, props arriving, materials, lights coming on (anyscene's breakdown spec), with the bottom band kept free for captions.
- Screen demos of software: capture real browser states and add the cursor, clicks and a calm zoom-follow in a deterministic renderer (MengTo's `codex/browser-video-recording` is a worked example), rather than recording the screen live.
- Retention: change something every 5–10 s (shot, angle, graphic, sound); cut breaths and wordless tails; front-load the best material.
- Narration and on-screen text say different things: text names, numbers and labels; the voice tells. Titles add; captions repeat.
- End: the end screen needs a clean, quiet background for its last 5–20 s; keep important picture and captions out of that area.

## 4. Shorts and vertical versions

- **Re-lay out, never crop**: same timeline and soundtrack, one composition per aspect. In code, re-render each scene with a vertical layout or camera; for footage, the Reframe model or `crop` with a keyed `x`. Never letterbox a 16:9 into a Short.
- Safe zones at 1080×1920: keep text and key action clear of the top 270 px, right 120, bottom 420 (672 for long captions or paid posts) and left 64 — the platform's title, buttons and caption cover them. Centre the visual mass around y ≈ 885 and do not leave the bottom 40 % empty.
- The hook is felt by 1 s: the first frame is already a composed picture with the topic in large type (it is also the cover, so keep it inside a 3:4 crop for grid views); the first line of voice states the stakes. Change the framing every 2–4 s.
- End on a frame that works as a poster and loops back into the opening; no outro, no fade to black.
- Type: statements 110–140 px at 1080 wide; captions in a heavy sans at about 150 px, at most three words a line, the spoken word in the accent colour, a dark outline, on a seam or under the picture and never over a face; interface text at least 32 px. Burn captions into every feed version (most play muted).
- Structures for 15–60 s: promo (hook, twist, proof, demo, benefit, offer, call to action), showcase, before/after, explainer.

## 5. Captions

- Burn captions into the picture when the film's look includes them (Autopilot: Libre Franklin, bottom centre, soft dark halo, no box) and upload an `.srt` as well for search and accessibility.
- Name the speaker first, as film subtitles do — "Emily: …", "Radio: …", the narrator by name ("Daniel: …") — so a viewer always knows who is speaking. The author asked for this; it is the default here.
- Style by speaker type: scene dialogue bold white (a child's lines in her own colour), narration lighter, a radio or phone voice smaller and italic.
- Timing: a caption holds for its take or its words, never less than about 1.2 s; at most two rows.

## 6. Thumbnails

- Draw thumbnails in HTML from the film's own frames (`claude-film/autopilot/src/THUMB_youtube2.html` draws three variants), 1280×720 JPG under 2 MB, readable at 160 px wide.
- One idea: a face or a single object with emotion, and 2–4 words. Keep text out of the bottom-right corner (the timestamp covers it) and usually out of the bottom; the author preferred the line at the top ("NOBODY ANSWERED." over the mirror).
- Make three variants for YouTube's Test & Compare and let the platform pick; keep all of them in `thumbs/` with a note of which won. Make them three different ideas (three hooks: for example fear, irony, atmosphere), not one layout three ways (§9.4).
- Pass the one-second glance (§9.2) at phone size: if the picture takes longer than about half a second to decode (a soft photo, a prop that reads as a product shot, a happy face that reads as a giveaway), it fails, however good it is full size.
- The thumbnail and the title work as a pair: the title should not repeat the thumbnail's words.

## 7. Packaging

- Title under 60 characters, the hook first, by the title rules in §9.5. The YouTube title (in Studio, under the thumbnail) is not the film's title card: a poetic film title ("The Prize That Became a Prison") stays inside the video; the YouTube title uses concrete words ("One Word at the Airport. Now She's Serving Life"). Description: two lines that work above the fold, then chapters, credits (voices, music, sound licences), and the AI disclosure where relevant.
- YouTube's altered or synthetic content setting: switch it on for realistic generated footage or voices of real people (not needed for clearly animated work, but say how it was made in the description).
- Post copy for X and others: write it with the clip, one strong line plus the link; keep the user's name and project details out of anything sent to outside services unless they asked.

## 8. Delivery specs

H.264 High, yuv420p, CRF 16–18 (or a high bitrate: 12–16 Mb/s at 1080p24), AAC 320 k 48 kHz, `+faststart`; −14 LUFS integrated, −1 dBTP. Check: frame count and duration against the edit list, a contact sheet across the whole cut, every caption on a phone-sized preview, and the first 3 seconds with the sound off. Files over the chat's 400 MiB limit need a lower bitrate for sending (keep the master separately).

## 9. Ideas, packaging and growth (Paddy Galloway's system)

Learned from Paddy Galloway's two-hour masterclass on Open Residency ("2-Hour YouTube Masterclass From The World's
Highest-Paid Strategist"; the author's summary and the talk itself, 6 December 2026). Galloway grew Red Bull's channel
from about 400K to 9M+ average views and the Philadelphia Eagles to 3-5x other NFL teams, and works with MrBeast. Use it
for every YouTube video here, before the script is locked and again before upload. The author chooses; this is the
checklist the choice is argued against.

### 9.1 Ceilings come before production

- Long-form YouTube is "click and watch": the viewer must choose to click, so packaging (idea, title, thumbnail) is half
  the game. The algorithm rewards clicks, watch time and satisfaction, compounded by channel momentum. His team sometimes
  makes 50 thumbnails across five designers for one video.
- Three circles limit every video: the niche's **total addressable market**, the **idea ceiling** (how far this
  concept can reach inside it) and **execution**. Most creators think they have a production problem when they have an
  idea-ceiling problem: "how to install pond lining" caps near 10K views; "I built a wildlife pond in my backyard"
  reached 25-30M. An astrophotography channel stuck at 1-2K views reached 2-3M with a comparison format (the Milky Way
  on an iPhone against pro gear; 10 minutes against 100 hours).
- **The floor**: how many loyal viewers would click a bad video titled "Video 1" with a plain selfie.
- Subscribers are a scoreboard, not a driver: an average channel gets about 20 % of its subscriber count in views;
  healthy channels beat their subscriber count.
- Start narrow and expand outward; you cannot start broad and shrink. Topic overlap is smaller than it looks (Call of
  Duty and Battlefield share about 20 % of regular viewers).

### 9.2 The CCN filter and the four hallmarks of a big idea

Every strong video serves three tiers at once:

| Tier | Who | The trap |
| --- | --- | --- |
| **Core** | the channel's superfans | serving only them (the comment section's "faster horse"): small, niche topics |
| **Casual** | viewers who watch one in three or four uploads; genre fans | |
| **New** | anyone inside the wider market, with no context | chasing unrelated viral spikes, which breaks the channel's throughline |

(Jesser in one month: a studio tour, Core only, about 400K; a challenge, Core and Casual, under 1M; "Going to 5 NBA
games in 50 hours", all three, 14M.)

The four hallmarks of a 1M-100M idea:
1. **CCN fit**: it serves all three tiers.
2. **The one-second glance**: on a phone or a TV a viewer scans each video for about a second. If the idea needs 30
   seconds to pitch and has no crisp one-line logline, it is a thought, not a video. Test the thumbnail at 160 px: it
   must decode in about half a second.
3. **Universal appeal, zero alienation**: layered like a family animated film, good for the expert and for your mother.
   Never "as you saw in my last video"; never an unintroduced recurring person; weave context in for New viewers so Core
   viewers are not bored.
4. **A curiosity gap, "click to unpause"**: a tension-filled question the viewer must have answered, as if pressing play
   on something already happening.

### 9.3 Finding ideas

- Three sources: **internal** (repeat and twist your own outliers fast), **external** (outliers at 3-4x or more of a
  channel's average, in your niche and next to it: a fishing channel's "wooden fishing rods" becomes golf with wooden
  clubs), **innovation** (about 20 % of uploads; usually two existing formats blended). A new channel goes external, then
  internal, then innovation.
- "Frankensteining" (Noah Kagan, 5-10K average to 5M): one creator's premise, another's title shape, a third video's
  thumbnail layout.
- **80/20**: 80 % of uploads on topics with about 80 % audience overlap with each other; one in four or five is a swing.
- **100-10-1**: dump about 100 ideas; cut to about 10 with four or five hard filters (feasible, easy to package into a
  title and thumbnail, which alone removes about two thirds, and a stated view target); if 30 survive the filters are
  soft, if 1-2, too strict. Then one slide per finalist (a rough thumbnail, working titles, a logline) and pick the one you
  would bet your career on.
- Tools: outlier search on vidIQ, 1of10 or Viewstats (vidIQ is connected here; its calls can cost credits: ask the
  author first).

### 9.4 The packaging workflow

Packaging returns are nonlinear: a 20 % better package can mean 40-100x the views (one client's thumbnail swap took an
old video from 1,000 to 40,000 views a day). Spend 10-20 % of the project's hours on it.

1. **Titles first, at least ten.** They decide what the thumbnail shows.
2. **A thumbnail brief before the shoot or the render**: five visual concepts (sketches or mock-ups).
3. **Make the pictures for the thumbnail on purpose** (his teams shoot 300-400 stills; here: dedicated thumbnail renders
   and composites, not frames pulled from the cut).
4. **At least three truly different concepts**, each testing a different hook, not one layout in three colours.
5. **Before publishing, write down the expectation** (views at 1 hour, 1 day, 1 week). Launch with the best title and
   three thumbnails in YouTube's own Test & Compare.
6. **Judge against the expectation, not the channel average.** Never disturb an overperformer. If a video badly misses,
   end the test and make one big change rather than many small ones.

Brand equity is packaging too: viewers who enjoyed the last video click the next. Evolve a thumbnail style gradually.
In a thumbnail with a person, a candid expression in the middle of something beats a posed smile (a smile next to
"YOU WON." read as a giveaway on The Prize That Became a Prison). Red Bull's "World's Fastest Camera Drone vs F1 Car"
(30-40M): a superlative, an instant benchmark, a famous name in the title, a start-line layout with "click to unpause"
tension, and the famous face left out to keep it clean.

### 9.5 Title rules

1. **Fewest words**: roughly under 50-60 characters (TV allows a little more).
2. **Universal language**: no jargon or regional words that shrink the market.
3. **Complement, never repeat, the thumbnail**: title and thumbnail text are two halves of one sentence. Never let the
   thumbnail answer the title's question ("One Word at the Airport" with "YES." on the thumbnail gives it away).
4. **Glanceable**: short plain words, Title Case (not all capitals), no clunky dividers.
5. **Human interest over search**: search brings only 5-10 % of views on most channels; intrigue and contradiction win
   even if the title runs a little longer.

Build a title up: "The Best Value Porsche GT3 on the Market" → add a person ("I Found...") → a superlative ("...the
Cheapest 911 GT3...") → a contradiction ("...But Nobody Will Buy It"). Concrete nouns beat metaphors on the home page:
keep a poetic film title for the title card inside the video (§7).

### 9.6 Retention and the intro

- Only two numbers matter: **views** (they combine clicks, watch time and satisfaction) and **the shape of the retention
  curve**. CTR and average view duration alone mislead (a lemonade stand in a field converts 20 %; one in Times Square
  converts little and sells far more; padding a video raises duration without making it better).
- As a video spreads, the whole curve drops (newer viewers are less loyal) but its shape stays the same: fix the dips,
  which are the same for every tier. Avoid phrases that cue leaving ("at the end of the day").
- **The intro, under 45 seconds**: (1) deliver the promise of the title and thumbnail within 10 seconds (a misleading open
  loses 60-70 % of viewers in 10 seconds); (2) open curiosity loops and drip-feed context instead of front-loading
  exposition (MrBeast: "This is an FBI agent, he has 24 hours to catch me, go"); (3) flow into the body with a bridging
  sentence, never "anyway, let's get into it": the viewer should not notice the intro ended. A silent title card plus a
  chapter card after the open is the kind of seam this rule forbids (12 silent seconds at 0:36 in The Prize That Became
  a Prison's v3.7).
- **Stakes**: structure without stakes fails; tossing paper into a bin is boring until there is a doubter and a payout.
  In a documentary, the stake is what it cost the person and what the viewer would lose by looking away.
- **The evergreen effect**: YouTube shows an 8-year-old video beside a 2-hour-old one on clicks alone; a good package
  keeps working for years.
- **TV**: traffic from televisions rose from 15-20 % to 50-60 % in five years, and TV viewers prefer longer videos.
  Check every frame and title on a big screen as well as a phone.

### 9.7 How the channel grows (the pendulum)

Start: baseline watchability (clean sound and picture). Growth: swing hard to ideas and packaging (study and remix the
top 20 outliers in the niche). Scale: swing back to production (polish, extra angles) once packaging works. Commit 18-24
months or not at all. AI is strongest in pre-production (mining outliers, brainstorming angles, thumbnail concepts); the
last 20 % of the script and the execution stays human.

### 9.8 Applying it to the channel's documentaries (worked example, 6 December 2026)

The CCN check on The Prize That Became a Prison found: Core held (real testimony, the open question "she keeps asking me
the same question"); Casual was at risk because the cold open no longer said why "yes" mattered (the meth line had been
cut) and because of the 12 silent seconds at 0:36; New viewers met a low-stakes first line ("The bags are overweight")
before the promise. The fixes: restore the method in the open, close the silent gap, a concrete YouTube title ("One Word
at the Airport. Now She's Serving Life"), and three thumbnails testing three hooks (airport fear: "IS THIS YOURS?" over
an inspection table; career-to-cell irony: her uniform torn into a barred cell, no text; the prize's irony: "YOU WON."
with her behind bars). Facts in packaging must stay true: "former", not "veteran"; never imply someone died ("She Never
Came Home" for a living prisoner); a convicted person's innocence stays attributed ("her family says she had no idea").
