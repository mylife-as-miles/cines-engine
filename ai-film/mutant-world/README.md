# Mutant World

*Mutant World*, by Osita Miles: a 2D hand-drawn anime project made on Kling 4.5 Preview. Its first test is the scene FOOTHOLD · KNOCK TWICE, part 1 of 3, "The body moves first", 1 min 30 s in two 45 s takes. On a ruined field at sunset, Gaku, a mutant heavyweight, beats Lucy to death beside a shelter hatch and walks away. Something in her spine stands her back up.

## State (19 December 2026)

- **Take A (0:00–0:45) is made.** The author made and sent it. My check of it is in `prompts/FH1_take_A.md`: every cut landed at its time, and both lines are spoken.
- **Take B (0:45–1:30) was made by the author as a 480p draft (B1); my check is in its prompt file.** It is in AUTEUR ANIME, the 2D anime template, and is drawn from what take A actually drew: `prompts/FH2_take_B.md`.
- The author has said the project to work on after this is *Bloodmoon*.

## How it is built

- Kling 4.5 Preview, 45 s a take, with no start frame. Take A was text to video; take B adds six reference images cut from take A.
- The take's own voices and effects, no music. Score and lettering would be added in the edit.
- Prompts follow the author's AUTEUR template in 2D terms. From take B they use AUTEUR ANIME (`.claude/skills/cines-engine/assets/ai-film/auteur-anime.md`).
- Decisions are in `design/DECISIONS.md`.

## Layout

| Path | What it is |
| --- | --- |
| `prompts/FH1_take_A.json` | Take A's prompt, exactly as delivered |
| `prompts/FH1_take_A.md` | Take A's log and my check of it |
| `prompts/FH2_take_B.md` | Take B: my choices, settings, the prompt to send, and its log |
| `design/DECISIONS.md` | The author's decisions, in their words |
| `design/SHOTS.md` | The takes and their state |

The takes themselves are the author's files and are not committed.

## Credits

A film by Osita Miles. Picture and sound generated with Kling 4.5 Preview.
