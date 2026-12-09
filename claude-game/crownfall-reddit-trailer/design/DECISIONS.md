# Crownfall Aethelgard on Reddit: trailer: decisions

Settled with the author. Started 2026-12-09.

| Decision | Choice |
| --- | --- |
| What | A trailer and demo of the Reddit game: *Crownfall Aethelgard* on Devvit Web (`Crownfall-Aethelgard/devvit`, app `crownfall-aethel`). It shows Today's Gambit, Play a Friend (Duel 1v1) and Royal Command (2v2). |
| Old film reused | **Chronicle + title**: a cold open with painted shots from the old opening "The Seven That Remained" (`claude-game/crownfall-intro`), re-rendered clean at 1080p from source **without subtitles**: the crown shatters, the dragon, the living chessboard. The trailer ends on the old CROWNFALL / AETHELGARD title. (author, 9 Dec) |
| Format | **16:9, 1920×1080, about 60–75 s.** For a Devpost or hackathon page, YouTube and a Reddit post. (author, 9 Dec) |
| Frame rate | 24 fps, the old film's rate. It also means fewer frames to capture in software WebGL. |
| Voice | **Cards only, no voice-over**: short bold cards between the shots, with music and the game's own sounds. Nothing paid. (author, 9 Dec) |
| Gameplay picture | **The real Reddit build**, captured frame by frame in headless Chromium (SwiftShader) at 1920×1080. It uses the real Eclipse arena look from the private release `gameport-look-360-2026-11-10` (author allowed attaching `mylife-as-miles/Crownfall` read-only, 9 Dec). The look files, the build and the captured frames are never committed or sent to outside services. |
| Multiplayer shots | Reddit's server is replaced locally by the game's own `/api/friend` routes (`devvit/src/server/friend/*`) over its in-memory test store (`devvit/tests/friend-redis.ts`). Each player is a separate browser context. The game code is unchanged. |
| Reddit's interface | Not imitated. No Reddit chrome and no Snoo. The game's own splash card is shown as itself, and Reddit is named only in words ("Play on Reddit"). |
| Music | Crownfall soundtrack by Osita Miles, any track except "La Fêlure Demeure" (track 3, whose plan is unconfirmed; `references/claude-game.md` §5). The track is chosen by its shape against the cut. |
| Loudness | −14 LUFS, −1.5 dBTP (web and social target). |
| Branch | The session works on `ccr-ef489030-vemg4z` in cines-engine (the session's required branch), not a branch named after the slug. |
| Team | Parallel agents (author, 9 Dec): Claude Game for gameplay capture and the old film's shots, Motion Graphics for cards, supers and the end card, and Sound for the music edit and game effects. The lead assembles, reviews and delivers. |
