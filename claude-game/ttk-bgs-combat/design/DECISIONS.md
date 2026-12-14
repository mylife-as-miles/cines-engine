# Project TTK: BGS combat — sound, score, voice and pre-round cutscene: decisions

Settled with the author. Started 2026-12-03.

| Decision | Choice |
| --- | --- |
| Scope | Sound effects, an original score, BGS's voice and the cutscenes of the BGS fight in Project TTK (`Pacmarsan/project-TTK`, the `codex/bgs-combat` work now on `master`). The author's request, 3 December 2026. |
| Sound effects | Made with Stable Audio 3.0 Small on CPU and checked with earshot, replacing the code-synthesised impacts and intro hits (the synthesis stays as a fallback). The author asked for earshot and Stable Audio by name. |
| Score | Original, composed as note lists and rendered through a sampler of free recorded instruments, as *THE D-WORD* and *TWELVE* did. The author asked for "our own sound and score like D word and Twelve". |
| Voice | Fish Audio voices replace the CMU Flite rehearsal voice for all 24 BGS lines. The author's request. Free plan, 6,874 credits at the start. |
| Cutscenes | The pre-round intro and the three cinematic ultimates are re-directed with the cines-engine handbook. |
| Process | Several agents work in parallel (Foley, Composer, Casting, Director) with independent reviewers scoring each round against a rubric until every axis reaches 8.5/10 (the author: "until it's AAA level"), or two rounds stop improving. |
| Branches | Both repositories on `ccr-b63ea410-arj1je` (the session's branch) instead of a slug branch. |
| Formats | Effects, stings and the intro cue as 48 kHz FLAC (sample-exact starts); voice as MP3; one shared Web Audio mixer (`storm/mixer.mjs`) with sfx, music, voice and ui buses and music ducking under the voice. |
