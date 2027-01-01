# False Floor: how to make the next episode

False Floor is Osita Miles's YouTube channel of documentaries made with Claude. Two exist:
[`prize-that-became-a-prison`](../prize-that-became-a-prison/) and [`521-days-missing`](../521-days-missing/). This page
is how to start the next one. The newest film is the better starting point:
[how it was made](../521-days-missing/HOW_IT_WAS_MADE.md).

| Read | For |
| --- | --- |
| this page | the brief to paste, what to send, the channel's rules |
| [HOW_WE_MAKE_VIDEOS.md](HOW_WE_MAKE_VIDEOS.md) | the whole method: stages, helpers, craft numbers, tools, how the author likes to work |
| [MISTAKES.md](MISTAKES.md) | what went wrong on both films and the rule from each |
| `record/` in each film's folder | the working record: helpers' reports, one-off scripts, workflows |

## 1. Start a session

1. Open a Claude Code session on this repository (`mylife-as-miles/cines-engine`).
2. **This work is on the branch `ccr-1ecbd2a4-3qp65v`, not on `main`.** A new session starts from `main`, so say which
   branch to use (the brief below does), until it has been merged.
3. Attach your script and whatever real material you have, and paste the brief.

```text
New False Floor episode. First check out the branch ccr-1ecbd2a4-3qp65v and read
claude-youtube/false-floor/README.md, HOW_WE_MAKE_VIDEOS.md and MISTAKES.md beside it,
and claude-youtube/521-days-missing/HOW_IT_WAS_MADE.md.
Working title: <title>. My script is attached. Length I want: <minutes>.
Real material I am sending: <clips, photos, audio, links>.
Put it in claude-youtube/<slug>/ on its own branch made from the one above.
Before any long render, show me: the fact-check with your suggested wordings, a narrator test line,
and two or three looks as still pictures. Ask before anything that costs money.
```

## 2. What to send

| Send | Why |
| --- | --- |
| The recording script | The narrator's words are spoken exactly as written; changes need your yes |
| News clips as **files**, not only links | Some station sites cannot be reached from the session |
| Real photographs, records, audio you want used | Real material carries a documentary; nothing is invented in its place |
| Your own screen recording of any game in the story | The game is never copied or redrawn |
| A reference video, with the minute you like or dislike | It settles the look faster than words |
| Who must be protected | Names and places that may never appear |

## 3. The order, and where you decide

| Step | Claude does | You decide |
| --- | --- | --- |
| 1. Check | fact-checks each claim against sources; lists what is disputed or alleged | the wordings |
| 2. Voice | records one test line, then every line; the takes set the clock | the voice |
| 3. Material | catalogues real footage, voices, photos; asks for what it cannot fetch | what may be shown |
| 4. Looks | treatments, a shot plan, still frames | **the look**, before long renders |
| 5. Build | sets, characters, graphics, footage | characters, from test pictures |
| 6. Cut | the edit, music, effects, mix | watch it on your phone |
| 7. Review | a reviewer that sees only the frames lists the faults; they are fixed | |
| 8. Deliver | full HD, phone copy, description, chapters; thumbnails when asked | titles, thumbnails |

## 4. The channel's rules

**Money and accounts**
- Nothing paid without the full package first (what, prompts, settings, cost) and your "go". No publishing or uploading
  unless you ask.

**Picture**
- Serious, never like an advert: real places, one visible light, a slow camera, small quiet type.
- Straight cuts and match cuts. No dissolves, fades to black or black title cards.
- No on-screen labels, tags, citations or source credits. Dates and story typography are fine.
- Full color in places and people.
- Characters are made with Beyond Engine, with real hair, eyebrows, lashes and clothes, and are never shown
  undressed. Look at hands, faces and cloth enlarged before calling one done.
- Original characters, places and interfaces only. No copied games or films, no real brands or logos.

**Sound and words**
- Real voices: whole sentences in their original order, cut only between sentences, meaning unchanged, each with
  captions and a sound wave. No recreated voices, calls or radio.
- One piece of music played through, lower under speech, up in the pauses.
- A title after the hook.

**People** (the rules used for a case with a child victim; keep them unless the facts differ)
- A protected person is never named or shown: no face, no photograph, no home town, no invented messages, no staged
  abuse or reunion. A figure of our own, from behind and fully dressed, may stand for them.
- An accused is never drawn or acted. A real photograph is shown unaltered, and the film says they are presumed
  innocent until a court decides.
- A real person's face, body or actions are never changed in a photograph or video.

**The repository is public**
- No media, audio, renders, character geometry or other people's files.
- No protected name or place in any file. Keep the words in a private list and run
  `PRIVATE_WORDS=~/private_words.txt python3 claude-youtube/false-floor/tools/privacy_check.py` before every commit.
- `tools/render_line.sh` puts every heavy job of several helpers into one line on a small machine, by priority and free memory; a job that waited too long
  ends before it starts and keeps its place.
- `tools/clip_check.py clip.mp4 sheet.png` looks at a finished clip (length, brightness, movement, six frames); with two clips and the frames used of the first, it measures whether the cut between them jumps.

## 5. What carries over from the last film, and what is written new

| Copy from `521-days-missing` | Write new for each story |
| --- | --- |
| `tools/` (cut, assemble, footage, photos, camera moves, captions, delivery) and `tools/build/` | the shot plan and overrides |
| `audio/tools/` mix and effects makers, `audio/vo/tools/vo_kokoro.py` | the music (it is written in code for one film), cue sheet, effect prompts |
| `scenes/shoot.py`, `scenes/depth.py`, `../noir-kit/` | the sets, the cast and its poses |
| `tools/page_render.js`, `gfx/voice.html` | the other graphics pages and 3D graphics |
| `requirements/` | the decisions table, fact-check, catalogue |

The copied tools still have this film's file names in their defaults (`*_v2.json`, `521_…`), and a few hold shot
numbers (`tools/build/ready.py`, `audio/tools/mix.py`, `tools/photo_clips.py`, the four voice-cut scripts). Claude
should change those as the first job, on the copy.

## 6. Before uploading

- Watch the whole film once on a phone, with sound.
- News excerpts belong to the stations. No permission is on file, and YouTube may flag them by itself.
- Read the description's "Before it goes live" table, and check for new developments in the case that day.
- Use a title and thumbnail made the channel's way: pass the idea through the CCN filter (core, casual and new viewers),
  write at least ten titles, make three thumbnails that each test a different hook, read them at phone size in half a
  second, and keep the intro under 45 seconds with the title's promise paid in the first 10. The full method is section 9
  of [`claude-youtube.md`](../../.claude/skills/cines-engine/references/claude-youtube.md).

## 7. When you are happy with an episode

Say it is complete. It is then merged into `main`, and what it taught is written into the handbook, so later sessions
start with it.
