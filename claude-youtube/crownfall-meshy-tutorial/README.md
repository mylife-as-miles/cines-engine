# How we made Crownfall's armies with Meshy (tutorial, ~2:12)

For the Open Game Jam track (X post, short gameplay video, how the pieces were made, @MeshyAI tagged).

- `tools/script.json`: the narration, nine lines, chaptered by the seven steps.
- `tools/tts.py`: Gemini TTS (`gemini-3.8-flash-tts`, voice Leda), the request of `making-of-cines-engine/tools/narrate_gemini.py`.
- `tools/build.py`: PIL cards (Cinzel gold titles, Archivo body), burned captions, the author's gameplay captures
  (`claude-game/crownfall-open-game-jam-trailer/out/uploads`, HUD cropped), the Meshy turntables in `out/turntables/`,
  `sanguis-et-terra.mp3` ducked under the voice, mixed to -16 LUFS / -1.5 dBTP.
- `out/crownfall-meshy-tutorial.mp4`, `out/x-post.txt`.

Facts come from the army READMEs in `crownfall/main game/public/models/` and `docs/CODEX_HANDOFF.md`. The wyvern and
phoenix are CC BY models by other artists and are said to be. Aethelgard is not claimed as Meshy (it came from the
Rork project). Kwind-09's cost is not in its README, so no figure is given.
