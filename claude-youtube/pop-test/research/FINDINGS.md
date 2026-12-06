# Brain Dose outlier database: findings

Step 1 of `design/BRAIN_DOSE_OS.md`. Fetched 2026-12-06 from public channel pages, with no sign-in.

**What was analysed:**
- 20 channels: the plan's 13, plus 7 in Brain Dose's lane. The reason for each addition is in `channels.json`.
- 2,762 long-form uploads, up to the last 150 per channel.
- 2,595 videos are ranked. The other 167 are "young" and unranked: a channel's newest 10, or anything under 60 days old.

**Method:**
- A video's **multiplier** is its views divided by its **local baseline**: the median views of its 20 nearest non-young neighbours in upload order.
- 286 ranked videos are at least 3× (outliers), 45 at least 10× (strong) and 3 at least 25× (exceptional).
- 42 have deep notes, in `notes.json` and in the `notes_*` columns.

**Base rate for the lane:** across the 1,769 ranked videos from psychology, philosophy and essay channels, 14% reach 3×. The rates below compare titles that match a pattern with those that don't (from `tools/patterns.py`).

## Patterns that recur in psychology-adjacent outliers

1. **Name the phenomenon.**
   - Of titles that name an effect, theory, law or experiment, 36% are outliers, against 13% for the rest. Without Sprouts it's still 33% against 12%.
   - Examples: *The Pygmalion Effect* 27.72×; *The Attachment Theory: How Childhood Affects Life* 16.05×; *Social Learning Theory: Bandura's Bobo Beatdown Experiments* 5.71×.
   - It works when the name is already half-known or tells a story. The plan's "Default Mode Network" warning still applies.
2. **The contradiction: effort that backfires.**
   - 32% against 13%, all of it from Pursuit of Wonder and Einzelgänger.
   - Examples: *The Harder You Try, The Worse It Gets* (Pursuit of Wonder 11.74×; the same words on Einzelgänger 4.95×); *Once You Stop Caring, Results Come* 7.00×; *The Terrible Paradox of Self-Awareness* 14.54×.
   - This is the launch lane exactly.
3. **Reverse a belief, in either direction.**
   - Examples: *The Problem with Nice People* 10.00×; *How Stoicism Became The World's Greatest Scam* 16.06×; *Who We Really Are... When Everything Goes Wrong* 5.83× (people cooperate in disasters).
4. **The "anymore" loss.** A change people have felt but never named.
   - 29% against 13%.
   - Examples: *Why Movies Just Don't Feel "Real" Anymore* 20.50×; *You Don't Know What You Feel Anymore* 12.04×; *You Are Losing the Ability to Think…* 6.00×.
5. **Behaviour as a clue.**
   - Examples: *Weird Habits That Actually Reveal High Intelligence* 22.22×; *When Someone Has Suffered Too Much, They Start Doing This* 9.95×; *How to Spot the Loveliest People in the World* 5.03×.
6. **What a condition does to your brain.**
   - 24% against 13%.
   - Examples: *What happens to your brain without any social contact?* 21.48×; *This Is What Happens to Your Brain When You Are Emotionally Abused* 4.37×; Vsauce's *Isolation* 3.52×. Isolation outlies on two channels.
7. **An inner state made physical.** This is Brain Dose's own grammar.
   - Examples: *How the body keeps the score on trauma* 16.39× (thumbnail: "How Bodies Store Trauma"); *How Repressed Emotions Make Us Sick* 7.22× (thumbnail: "THE BODY REMEMBERS").
   - Both lean on contested claims.
8. **A ladder you place yourself on.**
   - Titles with stages, levels, styles or types: 24% against 13%.
   - Examples: *Every Level of Consciousness* 13.81× (thumbnail: "MOST PEOPLE STUCK HERE"); *5 Parenting Styles and Their Effects on Life* 17.26×; *4 Stages of Lust, Most People Stop At 2* 5.16×.
9. **The strange real experiment as the story.**
   - 37% against 13%, but only 19 titles.
   - Examples: *The Power of Suggestion* 17.14×; *The Universe 25 Experiment [All Mice Died]* 11.11×; *The Acali Raft Experiment Might Restore Your Faith in Humanity* 3.50×.
10. **A thinker as the key to a modern problem.**
    - 28% against 13%.
    - Examples: *Carl Jung and The Most Important Rule of Life* 10.11×; *When Life Hurts, Care Less About It | Marcus Aurelius* 7.29×; *How the Way You Respond to Anxiety Changes Your Life – Kierkegaard* 6.76×.
    - Brain Dose's equivalent is a named study or researcher.
11. **The man who solved it.** A small sample: 10 titles, 30% outliers.
    - Examples: *The Man Who Solved Life* 12.08×; *Marcus Aurelius: The Man Who Solved the Universe* 6.11×; *The Man Who Solved Addiction | Carl Jung* 3.40×.
12. **The thumbnail adds a line; it doesn't repeat the title.**
    - *'I Love You But I Don't Think We Should Be Together'* 9.50× has "LOVE ISN'T ENOUGH".
    - *Cipolla's 5 Laws of Human Stupidity Explained* 14.88× has "SPOT STUPID PEOPLE".
    - *How to Spot the Loveliest People in the World* 5.03× has "THEY ALL DO THIS".
13. **One wordless image: an absence, a scale, an odd one out.**
    - Faces cut into voids: Pessoa 14.54×, Dostoevsky 11.74×. This is the absence device.
    - "LARGEST STAR → OUR SUN" 3.04×.
    - "EASY / EASY / ALMOST IMPOSSIBLE" 6.71×.

**Not signals in this sample:**

| Title feature | Outlier rate |
|---|---|
| Second person ("you") | 14% (same as other titles) |
| "Why" | 14% |
| Numbers and listicles | 15% |
| "How to" | 11% |
| An ALL-CAPS word | 9% |
| A named authority (MIT, Harvard, "scientist") | 13%, with a median of 0.69× |

## What the packaging channels teach

**MrBeast is a system, not a string of hits.**
- Only 1 of 130 ranked videos reaches 3×. The middle 80% sit between 0.61× and 1.52×.
- Every title is a premise you can picture in one second, with a number or a contrast: *Last To Leave Circle Wins $500,000* 2.15×; *$1 vs $500,000 Plane Ticket!* 1.77×.
- The one outlier makes a shared fiction physical: *$456,000 Squid Game In Real Life!* 3.83×.
- The flops are off-format: *YouTube Rewind 2020* 0.32×; *Why I Haven't Been Uploading* 0.27×.
- **What transfers:** a one-second premise, a contrast pair, a promise kept every time, and an abstract idea made literal (a brain with too many tabs shown as tabs).

**Mark Rober wins with one transformed everyday object and a trick exposed.**
- *Skin a Watermelon Party Trick* 7.80× has no text on its thumbnail.
- *Carnival Scam Science (and how to WIN)* 4.36×.
- *World's Largest Jello Pool – Can you swim in Jello?* 4.59× asks a question a child can answer in their head.
- His flops are niche builds and personal posts (*I Gave the MIT Commencement Speech* 0.17×).
- **What transfers:**
  - one impossible-looking picture of something ordinary, such as a colour-drained person in a coloured room;
  - "the trick your mind plays on you, and how to beat it", which is how biases can be packaged.

## Five patterns to avoid

1. **Fate and secrecy bait.**
   - Examples: *This Video Found You For A Reason* 3.81×; *We Usually Don't Show This… (Deleting in 24 Hours)* 3.42×; *If You See This Video… It's a Sign You're Not Okay* 10.09×.
   - They're untrue, and they imply diagnosis.
2. **Flattery and contempt.**
   - Examples: *7 Reasons Why Intelligent People Hate Socializing* 20.40×; *Why Stupid People are Destroying Society* 3.97×.
   - The viewer becomes the hero and the science an accessory. Psych2Go's two near-copies of its 22× "high intelligence" hit did 0.94× and 0.88×.
3. **A single study or contested idea sold as settled.**
   - Examples: *…an MIT Study Shows How* 6.00×; *The Quantum Theory of Dreams and Consciousness* 14.65×; *Universe 25* 11.11×; *the body keeps the score* 16.39×.
   - Each borrows credibility that Brain Dose's sourcing rule would have to pay back.
4. **Armchair diagnosis and predator panic.**
   - Examples: *Predators who Walk Among Us* 4.30×; *8 Things Evil People Do When They Know That You Know* 8.21×; *It Is NOT Laziness, It Is Something DARKER* 3.79×.
5. **Insults, shouting and a withheld "this".**
   - Examples: *…World's Greatest Scam*; *10 Hygiene MISTAKES That Make You STINK* 10.67×; *…They Start Doing This*.
   - Capitals underperform overall. Leave the gap on *why*, not on *what*.

## Limits

- **Rounded views.** Flat mode rounds views to 2–3 significant figures, so a multiplier can be off by about 5%.
- **Dates are approximate.**
  - Flat mode has no dates. yt-dlp's `approximate_date` parses "3 years ago" into a date, which is exact to the year at best: older uploads all show as 6 December of their year.
  - Exact dates and descriptions weren't available, because watch pages answered with a sign-in bot check, and we don't sign in. The deep notes rest on the title, the current thumbnail and the duration.
- **The age bias is reduced, not removed.**
  - Neighbours are of similar age, but old evergreen titles (named effects, Sprouts) keep collecting search views for years.
  - The 167 young videos aren't ranked, and 19 of them already show flags.
- **The public sample can't show why a video travelled.**
  - It can't show CTR, impressions, retention or traffic source. A multiplier says a video travelled, not why.
  - Psych2Go posted *When Someone Has Suffered Too Much, They Start Doing This* twice in a month. One did 9.95× (thumbnail: "are you REALLY OK?"), the other 1.25× ("YOU'RE MYSTERIOUS").
  - Titles and thumbnails are A/B tested and change: one Psych2Go video showed two titles minutes apart. What we recorded is the current version.
- **Sample gaps.**
  - Horses has only 64 long-form uploads, exurb1a 86 and What I've Learned 122.
  - About three in four Big Think uploads are members-only, so its 150 are the public ones across three years.
  - Brainy Dose's median is 13.5K views on 2.38M subscribers, so its multipliers run high.
  - Vsauce's *Mind Field* was a YouTube Original.
- **The patterns are screens, not rules.** They come from title regexes over small, confounded groups. Treat them as hypotheses for the 100-idea stage.
- **Name collision.** **Brainy Dose** (@BrainyDose, 2.38M subscribers) is in the same lane, one letter from Brain Dose. That needs a naming decision before launch.

## Refresh

Run these from `research/`:

    python3 tools/verify_channels.py
    python3 tools/fetch_channels.py --force
    python3 tools/analyze.py --top 10
    python3 tools/patterns.py
    python3 tools/select_deep.py
    python3 tools/fetch_details.py --thumbs-only
    python3 tools/contact_sheet.py

- `fetch_channels.py --force` takes one channel at a time, with pauses. Leave out `--force` to resume an interrupted run.
- `select_deep.py` proposes deep-note candidates. A person makes the final cut in `notes.json`.

Raw dumps go to `raw/` and thumbnails to `thumbs/`. Both are gitignored.
