# Claude YouTube: long-form, Shorts, thumbnails

Videos made the Claude Film way (in code, with our own voices, score and mix), shaped for YouTube: the first seconds earn the click's promise, the edit is tighter than a festival cut, text survives a phone screen, and the thumbnail is designed with the video, not after it. Cuts of an existing film stay with the film (`claude-film/autopilot/cuts/`); this studio is for videos made for YouTube first, and the platform rules here apply to both.

Contents: 1 Formats · 2 A YouTube cut of a film · 3 Long-form made for YouTube · 4 Shorts · 5 Captions · 6 Thumbnails · 7 Packaging · 8 Delivery specs · 9 Ideas, packaging and growth (Paddy Galloway's system) · 10 Documentaries from real stories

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

- Structure: the promise of the title and thumbnail confirmed within 10 s, shown rather than said (the question or the image the video answers), then escalation (the intro formula in §9.6: open the next loop, only the necessary context, no seam into the body, under 45 s); chapter breaks where a viewer would want to skip to (at least three chapters of 10 s or more, first at 0:00; build them from the word times so they stay right after a re-cut).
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

- Plan the thumbnail before the render (§9.4) and make dedicated stills for it: renders, composites and real photographs drawn in HTML (`claude-film/autopilot/src/THUMB_youtube2.html` draws three variants), not frames pulled from the finished cut. 1280×720 JPG under 2 MB, readable at 160 px wide.
- One idea: a face or a single object with emotion, and 2–4 words. Keep text out of the bottom-right corner (the timestamp covers it) and usually out of the bottom; the author preferred the line at the top ("NOBODY ANSWERED." over the mirror).
- Make three variants for YouTube's Test & Compare and let the platform pick; keep all of them in `thumbs/` with a note of which won. Make them three different ideas (three hooks: for example fear, irony, atmosphere), not one layout three ways (§9.4).
- Pass the one-second glance (§9.2) at phone size. House rule: if the picture takes longer than about half a second to decode (a soft photo, a prop that reads as a product shot, a happy face that reads as a giveaway), it fails, however good it is full size.
- The thumbnail and the title work as a pair: the title should not repeat the thumbnail's words.

## 7. Packaging

- Title under 60 characters, the hook first, by the title rules in §9.5. The YouTube title (in Studio, under the thumbnail) is not the film's title card: a poetic film title ("The Prize That Became a Prison") stays inside the video; the YouTube title uses concrete words ("One Word at the Airport. Now She's Serving Life"). Description: two lines that work above the fold, then chapters, credits (voices, music, sound licences), and the AI disclosure where relevant.
- YouTube's altered or synthetic content setting: switch it on for realistic generated footage or voices of real people (not needed for clearly animated work, but say how it was made in the description).
- Post copy for X and others: write it with the clip, one strong line plus the link; keep the user's name and project details out of anything sent to outside services unless they asked.

## 8. Delivery specs

H.264 High, yuv420p, CRF 16–18 (or a high bitrate: 12–16 Mb/s at 1080p24), AAC 320 k 48 kHz, `+faststart`; −14 LUFS integrated, −1 dBTP. Check: frame count and duration against the edit list, a contact sheet across the whole cut, every caption on a phone-sized preview, and the first 3 seconds with the sound off. Files over the chat's 400 MiB limit need a lower bitrate for sending (keep the master separately).

## 9. Ideas, packaging and growth (Paddy Galloway's system)

Learned from Paddy Galloway's masterclass on Open Residency (about 2 h 45 min; the author's summary, then checked line by
line against a transcript of the whole talk, 6 December 2026: `[h:mm:ss]` below are the talk's times). Galloway took Red
Bull's channel from 400-500K to 8-9M views a video [2:13:57] and has worked with MrBeast [2:29:40]. Use it for every
YouTube video here, before the script is locked and again before upload. The author chooses; this is the checklist the
choice is argued against. Lines marked *(house rule)* are this studio's, not his.

### 9.1 Ceilings come before production

- Long-form YouTube is "click and watch": the viewer must choose to click, so packaging (idea, title, thumbnail) is half
  the game. YouTube "values three things: people clicking, people watching, and people being satisfied" [0:03:29]. His
  team sometimes makes 50 thumbnails across five designers for one video.
- Three circles limit every video: the niche's **total addressable market**, the **idea ceiling** (how far this
  concept can reach inside it) and **execution**. Most creators think they have a production problem when they have an
  idea-ceiling problem: "how to install pond lining" caps near 10K views; "I built a wildlife pond in my backyard"
  reached 25-30M. An astrophotography channel stuck at 1-2K views reached 2-3M with a comparison format (the Milky Way
  on an iPhone against pro gear; 10 minutes against 100 hours).
- **The floor**: how many loyal viewers would click a bad video titled "Video 1" with a plain selfie.
- Subscribers are a scoreboard, not a driver: about 20 % of the subscriber count in views is normal; over-performing
  channels run well above it [0:20:03].
- Start narrow and expand outward; you cannot start broad and shrink. **Own a niche within the niche first** (Forrest
  Galante was signed at 20-30K views a video when his topic was extinct animals, and grew out from there [0:32:34]; here:
  airport drug-mule and wrongful-detention cases before true crime at large). Topic overlap is smaller than it looks
  (Call of Duty and Battlefield share about 20 % of regular viewers).

### 9.2 The CCN filter and the four hallmarks of a big idea

Before ideating, write down who the channel's Core, Casual and New viewers are [0:53:01]. Every strong video serves all
three:

| Tier | Who | The trap |
| --- | --- | --- |
| **Core** | the channel's superfans | serving only them (the comment section's "faster horse"): small, niche topics |
| **Casual** | viewers who watch about one in three or four uploads [0:22:17] | |
| **New** | anyone inside the wider market, with no context | chasing unrelated viral spikes, which breaks the channel's throughline |

A channel starting out "probably doesn't have much of a core" [0:21:56]: here, weigh the New tier most. (Jesser in one
month: a studio tour, Core only, about 400K; a challenge, Core and Casual, more; "Going to 5 NBA games in 50 hours",
all three, 14M.)

The four hallmarks of a 1M-100M idea:
1. **CCN fit**: it serves all three tiers.
2. **The one-second glance**: on a phone or a TV a viewer gives each video about a second [0:34:26]. If the idea needs
   30 seconds to pitch and has no crisp one-line logline, it is a thought, not a video. *(House rule: test the
   thumbnail at 160 px; it should decode in about half a second.)*
3. **Universal appeal, zero alienation**: layered like a family animated film, good for the expert and for your mother.
   Never "as you saw in my last video"; never an unintroduced recurring person; weave context in for New viewers so Core
   viewers are not bored.
4. **A curiosity gap, "click to unpause"**: a tension-filled question the viewer must have answered, as if pressing play
   on something already happening. Show **the moment just before the outcome** (Red Bull's drone and car side by side on
   the start line [1:11:28]), not the outcome, and not someone mid-speech smiling at the camera, which is "not clicked on
   pause" [1:12:47].

### 9.3 Finding ideas

- Three sources: **internal** (repeat and twist your own outliers fast), **external** (outliers at 3-4x or more of a
  channel's average, in your niche and next to it: a fishing channel's "wooden fishing rods" becomes golf with wooden
  clubs), **innovation** (about 20 % of uploads; usually two existing formats blended). A new channel goes external, then
  internal, then innovation.
- **How to read an outlier**: what made it is "rarely something about the editing or the intro ... usually the title, the
  thumbnail" [0:43:05]: compare it with that channel's normal uploads and name what is different. Starting from
  scratch: list "every single outlier in this niche and adjacent niches over the last two years" and write the
  channel's own spin on each [1:21:35].
- **Small channels count**: study tiny channels that over-perform [0:16:47], and treat a 5x video of our own as data
  however small the numbers ("averaging 1000 views, a video with 5000 is still an over-performer" [0:47:11]).
- "Frankensteining" (Noah Kagan, 5-10K average to 5M): one creator's premise, another's title shape, a third video's
  thumbnail layout.
- **The 80 % rule** ("not the Pareto principle" [0:53:20]): 80 % of uploads on topics with about 80 % audience overlap
  with each other; one in four or five is a swing.
- **100-10-1**: dump about 100 ideas; cut to about 10 with four or five hard filters (feasible, easy to package into a
  title and thumbnail, which alone removes about two thirds, and a stated view target); if 30 survive the filters are
  soft, if 1-2, too strict. Then one slide per finalist (a rough thumbnail, working titles, a logline, a rough skeleton
  [1:00:36]) and pick the one you would bet your career on.
- Tools: outlier search on vidIQ, 1of10 or Viewstats. He connects vidIQ to Claude and asks for "the top 20 most viewed
  videos the last 365 days" on a topic, then brainstorms from them, and uses Gemini for rough thumbnail concepts
  [2:17:42] (vidIQ is connected here; its calls can cost credits: ask the author first). Keep a swipe file: playlists of
  outlier videos, cool titles, thumbnails, retention and intros, reviewed a few hours a week with notes [2:33:37].

### 9.4 The packaging workflow

Packaging returns are nonlinear: a 20 % better package can mean 40-100x the views (a training-programme member's
thumbnail swap took an old video from 1,000 to 40,000 views a day [1:05:07]). Spend 10-20 % of the project's hours on it.

1. **Titles first, at least ten.** They decide what the thumbnail shows.
2. **A thumbnail brief before the shoot or the render**: five visual concepts (sketches or mock-ups). Shooting first
   and asking "what's the thumbnail?" afterwards "drives me insane" [1:15:51].
3. **Make the pictures for the thumbnail on purpose**: his teams shoot 300-400 stills, "10, 20, 30 different shots in
   different angles" per concept, with different expressions and light [1:17:16]. Here: several dedicated renders and
   composites per concept, not frames pulled from the cut.
4. **At least three truly different concepts**, each testing a different hook, not one layout in three colours.
5. **Before publishing, predict the video's rank** among the last ten uploads at 1 hour, 1 day and 1 week [1:22:53].
   Launch with the best title and three thumbnails in YouTube's own Test & Compare.
6. **Judge the rank against the expected rank**, "not just where it ranks against your last video" [1:23:51]. Expected
   first of ten but running fourth: stop the test and make one dramatic change. At or above the prediction: never
   disturb it. "Good data is always better than no data; no data is better than bad data" [1:25:10].

Brand equity is packaging too: viewers who enjoyed the last video click the next. (The host, not Galloway, adds: evolve a
thumbnail style gradually.) *(House rule, from this channel's own tests: in a thumbnail with a person, a candid
expression in the middle of something beats a posed smile; a smile next to "YOU WON." read as a giveaway on The Prize
That Became a Prison.)* Red Bull's "World's Fastest Camera Drone vs F1 Car" (30-40M): a superlative, an instant
benchmark, a famous driver behind it lending "a huge amount of credibility" [1:10:27] but kept out of the thumbnail to
keep it clean, and a start-line layout with "click to unpause" tension.

### 9.5 Title rules

1. **Fewest words**: roughly under 50-60 characters (TV allows a little more).
2. **Universal language**: no jargon or regional words that shrink the market.
3. **Complement, never repeat, the thumbnail**: "I don't like to repeat the information in the title that's in the
   thumbnail" [1:31:52]; title and thumbnail text are two halves of one thought. *(House rule: never let the thumbnail
   answer the title's question; "One Word at the Airport" with "YES." on the thumbnail gives it away.)*
4. **Glanceable**: short plain words, Title Case (not all capitals [1:33:12]), no clunky dividers and no heavy
   segmentation [1:32:49]: one sentence with a twist reads faster than two fragments.
5. **Human interest over search**: search brings only 5-10 % of views on most channels (some get 50 %+, "but that's
   rare" [1:34:42]: check our traffic sources). Intrigue and contradiction win, but keep the searchable words inside the
   human-interest title (both of his iPhone 16 titles kept "iPhone 16" [1:35:19]); here, the case's searchable name.

Build a title up: "The Best Value Porsche GT3 on the Market" → add a story ("I Found...", "creates a bit of a story"
[1:36:29]) → a superlative ("...the Cheapest 911 GT3...") → a contradiction ("...But Nobody Will Buy It"). *(House rule:
concrete nouns beat metaphors on the home page; keep a poetic film title for the title card inside the video, §7.)*

### 9.6 Retention and the intro

- Only two numbers matter: **views** (they combine clicks, watch time and satisfaction) and **the shape of the retention
  curve**. CTR and average view duration alone mislead (a lemonade stand in a field converts 20 %; one in Times Square
  converts little and sells far more; padding a video raises duration without making it better).
- As a video spreads, the whole curve drops (newer viewers are less loyal) but "the actual behavior stays pretty
  consistent between audiences" [1:43:08]: fix the dips, which are faults for every tier. Avoid phrases that cue leaving
  ("at the end of the day").
- **The intro, under 45 seconds**: (1) confirm the promise of the title and thumbnail within 10 seconds: he has seen opens
  lose 60-70 % of viewers in the first 10 s, "nearly always" because they were "not getting what they came for"
  [1:46:32]; show it rather than say it, "the visual is a lot stronger" [1:47:02]; (2) open curiosity loops and give only
  the necessary context [1:48:43], never a list ("in this video we're going to cover this, this, this" [1:47:49]);
  MrBeast: "This is an FBI agent, he has 24 hours to catch me, go"; (3) flow into the body with a bridging sentence,
  never "anyway, let's get into it": the viewer should not notice the intro ended. A sizzle-reel opening is "for a lot of
  people a terrible idea" [1:51:25]. *(House rule: a silent title card plus a chapter card after the open is the kind of
  seam this forbids; 12 silent seconds at 0:36 in The Prize That Became a Prison's v3.7.)*
- **Stakes**: structure without stakes fails; tossing paper into a bin is boring until there is a doubter and a payout.
  The kinds: an enemy or doubter, a time limit, a reward, a punishment, fear of missing out [2:00:03]. For information
  videos the stake is "the cost of not paying attention" [2:01:34]; a stake bolted on from outside is "just bizarre".
  In a documentary: what it cost the person, and what the viewer would miss by looking away.
- **The evergreen effect**: YouTube shows an 8-year-old video beside a 2-hour-old one; "the videos that hold people for a
  long time and leave them really satisfied are usually the videos that become the most evergreen" [1:53:13].
- **TV**: among his clients, traffic from televisions rose from 15-20 % to 50-60 % in five years [1:54:47], and TV
  viewers prefer longer videos. *(House rule: check every frame and title on a big screen as well as a phone.)*

### 9.7 How the channel grows (the pendulum)

Start: baseline watchability (clean sound and picture). Growth: swing hard to ideas and packaging (study and remix the
top 20 outliers in the niche). Scale: swing back to production (polish, extra angles) once packaging works. Commit for
about two years or not at all (his "24 months" is said of brands [2:08:41]). AI is strongest in pre-production (mining
outliers, brainstorming angles, thumbnail concepts); the last 20 % of the script and the execution stays human.

### 9.8 Applying it to the channel's documentaries (worked example, 6 December 2026)

The CCN check on The Prize That Became a Prison found: the cold open no longer said why "yes" mattered (the meth line had
been cut); 12 silent seconds sat at 0:36; the first line ("The bags are overweight") came before the promise. These are
retention faults for every tier, and with a small channel's thin core the New viewer decides. The fixes: restore the
method in the open (v3.8), close the silent gap, a concrete YouTube title ("One Word at the Airport. Now She's Serving
Life"), and three thumbnails testing three hooks (airport fear: "IS THIS YOURS?" over an inspection table; career-to-cell
irony: her uniform torn into a barred cell, no text; the prize's irony: "YOU WON." with her behind bars). Facts in
packaging must stay true: "former", not "veteran"; never imply someone died ("She Never Came Home" for a living
prisoner); a convicted person's innocence stays attributed ("her family says she had no idea").

**What the talk says against that package** (found when the transcript was checked; the author decides): the title
already gives the outcome ("Now She's Serving Life"), so the two cell thumbnails repeat it and show the after, not the
moment before [1:31:52, 1:12:47]; only "IS THIS YOURS?" at the inspection table is click-to-unpause. The full stop splits
the title in two, where his model is one sentence with a twist. Worth testing: a one-sentence title that keeps the
outcome open, with the inspection-table thumbnail leading the Test & Compare.

## 10. Documentaries from real stories (two productions)

The full method is in `claude-youtube/false-floor/HOW_WE_MAKE_VIDEOS.md`, the lessons in `MISTAKES.md` beside it.
The short form:

- **Order:** brief and decisions table, fact-check, narrator takes (they set the clock), catalogue of real material,
  judged treatments and one shot plan, look boards, build with builder and critic helpers, cut from the timed
  narration, sound, a reviewer who sees only frames, delivery, packaging.
- **The author approves** wordings, voice, look and characters before anything long or paid is made.
- **Picture:** shots of about 4 to 5 s; something moves in every shot; real places with one visible light; no on-screen
  labels or source credits; straight and match cuts, no black.
- **Sound:** about -14 LUFS; never stretch a voice to speed it; real voices whole, captioned, with a sound wave; one
  piece of music, entering softly.
- **Protected people** are never named or shown, in the film or in any committed file. Run a privacy check that covers
  places, coordinates, links and file names before every commit of a public repository.
- **Real people** are never altered in photographs or video; an accused is never drawn or acted.

