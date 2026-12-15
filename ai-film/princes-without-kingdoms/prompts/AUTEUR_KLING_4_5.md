# AUTEUR KLING 4.5: the video prompt for Kling 4.5 Preview

The author, 15 December 2026, with three clips other people made on Kling 4.5 Preview and the prompts that made them: "These are people's generations of Kling 4.5 preview... And prompt... We will have to create Autuer Kling 4.5 for kling 4.5 preview like this".

This is the author's AUTEUR VIDEO PROMPT, every section in its order, written as one JSON document the way those three prompts are. It is a first draft for the author to correct. Nothing has been generated with it.

## What the three samples show

Measured from the files: each is 45 seconds, 720p, with stereo sound, and carries Kling's "4.5 Preview" mark. Seen on a contact sheet of each (a frame every three seconds); not watched at speed and not listened to here.

| Sample | Shape | What holds |
| --- | --- | --- |
| A tea-table comedy, two women | **Several shots in one generation:** a two-shot, matched singles and tighter singles, cut on a timeline of twelve windows | Both faces, the dresses, the room and the teapot stay the same across every cut. The cup business is where the prompt puts it. |
| A break-up at a window, in Korean | **One continuous take** from a first frame to a last frame | Tears stay on both cheeks once they fall. Her fists on his lapels and his hands over hers stay. She leaves; it ends on him alone. (The English subtitles were added by whoever posted it.) |
| A hallway at night, in Japanese | **One continuous take** with the camera moving by time window | It starts as a wide two-shot and ends as a close-up of him alone, as the camera timeline asks. |

What their prompts have in common, and this template keeps:

- **One JSON document.** The model is given the film's paperwork, not a paragraph.
- **Time in seconds for everything:** each line of dialogue has a start and an end, each action a moment, each camera move a window.
- **Faces written as anatomy,** because Kling 4.5 takes no reference pictures: face shape, brows, eyes, nose, lips, marks, skin.
- **"Only the named speaker articulates."** The listener is directed too: eyes, jaw, breath.
- **Hands written as mechanics:** which hand, which fingers, what touches what, when it lets go.
- **What must persist is said once as a lock:** tears, rings, a grip, a wet collar.
- **Each window ends in a stated condition,** which is the author's STATE OUT.
- **Sound is placed:** how close the voices are, what the room gives back, what is absent.
- **A short list of what must not happen.**

## What is not known yet

- **Whether Higgsfield's Kling 4.5 Preview takes a document this long.** The samples were most likely made in Kling's own app. On Higgsfield the model offers 3 to 45 seconds, 21:9, a first frame and a last frame, 480p drafts and 1080p finals made from a draft, and a prompt mode of `director` or `precision`; what the two modes do with a JSON document is untried.
- **Whether it holds 21:9 close-ups as well as it holds 16:9 two-shots.**
- **How exactly it keeps time.** The samples look on time at three-second steps; frame accuracy was not measured.
- So the first use is one short 480p draft, on the author's go, before any long take.

## Rules

- Production-specific and continuity-heavy. Every line names this film's people, rooms, objects, light and sound.
- **No reference syntax.** Kling 4.5 takes only a first frame and a last frame, so there is no `@Image N`. The clip takes its whole look from the First Frame: the cast, the wardrobe, the room and the light. Say "exactly as in the First Frame", then write the identifiers that must not drift.
- `format` carries the mode, the exact duration, the exact shot count and the frame on one line.
- Two shapes. **Cuts:** `timeline` has one entry per shot, and `cam` begins with the cut ("Cut to ..."). **One take:** `format` says "one continuous take", `timeline` has one entry per beat, and `cam` describes the move inside that window. Never both in one prompt.
- All times are seconds from the start of the generation, to two decimals. A film frame number divided by 24 gives the second.
- Wardrobe overrides are explicit: what is worn, and that it replaces what the First Frame shows.
- Voice DNA is immutable: once written for a character, it is copied unchanged into every prompt where they speak.
- No film, director or actor is named. What is borrowed is written as grammar.
- Lettering is set in the edit. The prompt asks for no text, captions or subtitles.
- The model's sound stays on and is treated as a guide track.
- **No music from the model.** The author's tip, 15 December 2026: "If you want your videos to feature immersive sound effects without background music, add the following section to your prompts: AUDIO / No background music. / Immersive environmental sound design only." So `audio_design` opens with those two sentences, word for word, and `audio_locks` repeats the first. The score is made for the film and laid in the edit. Untried by us: the first short draft will show whether Kling keeps to it.
- Save one file per generation as `prompts/<SEQ>.md`, with the choices that are mine, the First Frame and Last Frame, the settings, the exact JSON, and every take with its job id, cost and verdict.
- Before sending: the JSON must parse, the windows must tile the duration with no gap or overlap, and every `dialogue` time must sit inside its window.

## The template

Fill every `[...]`. Delete a key only where its note says it may be left out. The keys are the sections of the AUTEUR VIDEO PROMPT in their order; `listener` and `last_frame` are added from the samples.

```json
{
  "title": "[FILM · SEQUENCE / PART / SCENE TITLE]",

  "format": "[One continuous take | N shots with cuts]. [exact duration] seconds, 21:9, 24 fps. Photoreal live action[, spoken in LANGUAGE | , no dialogue]. Begins on the First Frame[ and ends on the Last Frame]. Opens mid-action. No title card.",

  "scene_intent": "[Two or three sentences: who wants what, what changes, what the audience must understand or feel by the last frame. Concrete.]",

  "global_locks": {
    "identities": {
      "[KEY]": {
        "name": "[NAME, age, where in frame, which way they look]",
        "face": "[Exactly as in the First Frame. Then the identifiers: face shape, brows, eyes, nose, lips, marks and scars, skin and its texture.]",
        "hair_and_dress": "[Exactly as in the First Frame. Then hair, each garment with its colour and wear, jewellery, what is on which hand.]",
        "wardrobe_override": "[none | For this sequence NAME wears ..., replacing what the First Frame shows. Nothing else changes.]"
      }
    },
    "location": "[ROOM exactly as in the First Frame: what stands where, the side of the room the camera stays on, the hour, the weather. The one light: its source, side, colour and height.]",
    "props_and_state": "[Each object, whose it is, its condition now, and what has changed since the sequence before.]"
  },

  "movie_color": {
    "palette": "[The room's palette as named colours. Felt, never neon, never teal-and-orange.]",
    "light": "[One light plan. Its source, the side it comes from, what it reaches and where it dies. What the light is not.]",
    "camera_package": "[Large-format digital cinema camera printed to film, spherical primes, the lens in mm, the height, how focus falls off, fine grain, unretouched skin.]",
    "grammar": "[What is borrowed, in plain words, each with its purpose. No film or director named.]"
  },

  "voice_dna": {
    "[KEY]": "[Accent and region, the age in the voice, pitch, pace, breath, texture, how feeling leaks. Copied unchanged from the bible. Leave this section out only if nobody makes a vocal sound.]"
  },

  "audio_design": "No background music. Immersive environmental sound design only. [Then the sound of the room: tone, what is heard from outside and from which side, each source that makes sound, how close the voices are, what the room gives back, what is silent on purpose, the shape across the sequence.]",

  "first_frame": "[The First Frame in words: framing, where the subject sits, pose, eyeline, hands, light. The clip continues from it without a jump.]",

  "last_frame": "[Only when a Last Frame is attached: the same, for the frame it must arrive at.]",

  "timeline": [
    {
      "seconds": [0.0, 0.0],
      "shot": "[SHOT NUMBER in the film, or BEAT NUMBER in a continuous take]",
      "cam": "[Cuts: 'Cut to' the shot size, lens in mm, height and angle. One take: the move inside this window, its speed and where it ends. 'Locked' when it does not move.]",
      "block": "[Where each person and object is, distances, eyelines, entrances and exits.]",
      "act": "[The physical action with its moments in seconds, and the thought behind it. Hands as mechanics: which hand, which fingers, what touches what.]",
      "dialogue": [
        { "at": 0.0, "until": 0.0, "who": "[KEY]", "line": "[exact words]", "delivery": "[within the Voice DNA: breath, stress, where it falls]" }
      ],
      "listener": "[What whoever is not speaking does with eyes, jaw and breath. Leave out when one person is alone.]",
      "sfx": "[Each sound with its source, its moment in seconds and its distance.]",
      "state_out": "[Exactly how everything is at the end of this window: positions, hands, prop conditions, expression, light. The next window starts here.]"
    }
  ],

  "performance_arc": {
    "[KEY]": "[Where they start, the turn, where they end, as behaviour a camera can see.]"
  },

  "structural_logic": "[Only where it applies: the motif or echo this sequence carries, stated plainly and played invisibly.]",

  "physics_locks": [
    "[Weight, cloth, hair, liquid, glass, breath in cold air, contact and shadow, hands holding objects with a real grip. No morphing, nothing passing through anything.]"
  ],

  "audio_locks": [
    "Lip-sync to the exact words only. Each line is spoken once.",
    "Only the named speaker articulates. Breaths, sniffs and laughs are sounds, not syllables.",
    "No background music.",
    "No added lines, no narrator, no sound without a source.",
    "[Room acoustics as in audio_design. Voices as in voice_dna.]"
  ],

  "continuity_locks": {
    "positive": [
      "[What stays identical from the First Frame to the end: faces, wardrobe, prop conditions, where things stand, the light's side and colour, the hour, screen direction, eyelines, anything that must persist once it happens.]"
    ],
    "negative": [
      "No look into the lens.",
      "No text, captions, subtitles, logos or watermarks.",
      "[No cuts | No cuts except those in the timeline.] No fades or dissolves.",
      "No identity drift, wardrobe change or extra people.",
      "No extra hands or fingers, no duplicated objects.",
      "No jump in the light. No glossy commercial look. No skin smoothing.",
      "[What this sequence in particular must not do.]"
    ]
  },

  "generation_priority_order": [
    "[1. e.g. Identity and wardrobe as in the First Frame]",
    "[2. The room and its one light]",
    "[3. Performance truth and its timing]",
    "[4. Hands and props]",
    "[5. Camera]",
    "[6. Sound and lip-sync]"
  ],

  "final_state": "[The feeling the take leaves, in one or two sentences: what the audience carries into the next cut.]"
}
```

## What it may change in this film's plan (proposed, not decided)

- **Fewer, longer generations.** The plan so far was a first frame and a clip for each of the 25 shots. If Kling 4.5 holds one room for up to 45 seconds, and can cut inside a generation, a room's shots could be made as a few long takes and found in the edit, which is how the film's frame-exact beats were going to be found anyway. Fewer first frames would be needed.
- **The last fifteen seconds as one take.** Shot 25 is one portrait for 15 seconds. The bible continues 25B from 25A's moving clip; Kling 4.5 takes no video, but it does take 15 seconds in one generation.
- Both wait for the short test.
