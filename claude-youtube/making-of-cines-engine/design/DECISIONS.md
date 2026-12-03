# How We Make Films with Claude: cines-engine: decisions

Settled with the author. Started 2026-12-03.

| Decision | Choice |
| --- | --- |
| Brief (3 December 2026) | The author: "create an explanation video for how we made Weight of Heaven and DWord... our working process... explain cines engine... how to build your own cines engine... how to use cines engine, everything we did to get to the final result of D word, even how to make scores, how it uses earshot and stable audio... the techniques, the prompts, references, plugin... cinematography in Weight of Heaven, how we wrote our stories, music, choices... our StillsLab refs... the skills... check all commits", "so good at explaining and easy to understand", "with Kokoro as voice", "great animation similar to the videos we have made in Claude YouTube". |
| Voice | **Gemini TTS, voice Leda** (3 December 2026, the author: "Use gemini for the voice use Leda voice"), replacing the Kokoro `am_michael` first plan. One request per chapter so the reading flows (`tools/narrate_gemini.py`); the direction rides as speech metadata, never read aloud. Chapters 1-3 sent as a sample before the rest. Pronunciations (the author's picks): cines = SIN-eez (sent as "Sin-eez engine"), Osita = oh-SEE-tah, MAGI-2 = MAH-jee two (sent as "Mah-jee two"). |
| Look | The Claude YouTube series' flat-cartoon kits and engine, copied from `claude-youtube/i-told-one-person` on main (`kit/`, `film/`, `tools/`, `src/`, `audio/sfx/`), with real frames, prompts and sheets from the films shown on screens in the picture. |
| Order of work | Research (four agents, `research/`), then the script, chapter plan and style frames go to the author before any long render. |
| Length | The full script, about 18 minutes (the author: "Keep all"). |
| Strong language in clips | Kept: the D-Word clips play with their own sound ("Keep, it's the film"). |
| On-screen text | Naming text stays (film titles under screens, names under reference sheets, the prompt's section names), as in the series; no source credits or citation tags anywhere (the author's standing rule). |
| Two more chapters (3 December 2026) | The author, during the build: "Also add and explain how to make blender YouTube like the prize that became the prison, and game trailer like crownfall". Two chapters are added after the D-Word chapters and before "How Claude listens": a documentary built in Blender (The Prize That Became a Prison) and a game trailer in code (Crownfall). Chapter 2 gains one line naming them. They are scripted from the repository's own record (`research/05`, `research/06`) and voiced in the same Leda voice. |

