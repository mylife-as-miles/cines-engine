# How I Made One More Christmas

A narrated explainer for YouTube, about 5 minutes, animated in code in the look of *How We Make Films with Claude*
(`claude-youtube/making-of-cines-engine`), about how *One More Christmas* (`ai-film/one-more-christmas`), a 2D cel
continuation of a 3D trailer made for the CapCut Seedance 2.5 4K "Wanted: Gingerbread" challenge, was made with Claude:
the brief, the twelve reference sheets, the auteur prompts, the takes made with Seedance 2.5 4K in CapCut Video Studio,
the edit and its reviews, and the score written in code. A film by Osita Miles.

Status: research and script. See `design/DECISIONS.md`.

## Layout

| Path | What it is |
| --- | --- |
| `design/` | DECISIONS, the chapter plan and script (to come), `ENGINE_NOTES.md` (how the engine is used), the earlier explainer's team note |
| `research/` | The fact sheet every line of the script comes from |
| `kit/`, `src/`, `film/` | The series kits and engine, copied from the earlier explainer; `film/seq/` this video's sequences; `film/seq_examples/` seven of the earlier explainer's, kept as examples |
| `audio/` | Script and word times (`vo/`), effects (`sfx/`, copied), music |
| `tools/` | Narration, word times, inserts, mix, export, frames and strips (copied; paths to be moved to this production) |
| `publish/`, `thumbs/` | Captions, chapters, description; thumbnails |
| `out/` | Media, renders and mixes (ignored by git) |
