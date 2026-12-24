# Render the girl from behind

*Helper report, 2026-12-23 06:37 UTC*

Task #53, the girl's pictures, is done and I have stopped: goodnight, doorway_night, share and safe_room/window are delivered with depth, my hair jobs are ended and my scratch layers deleted, and I wrote nothing in `out/stages` after 08:18.

- **Changed files**, all in `scenes/stages/`: `girl_room.py`, `girl_room_her.py`, `basement_room.py`, `basement_room_share.py`, `safe_room.py`, `safe_room_window.py`. They compile.
- **Do not re-render these plates casually:** a new render would overwrite your hand repairs. Two small set fixes were also made after the renders and have never been rendered: the lower mattress in the girl's room and the shorter window bars in the safe room.
- **Disk:** 135 MB of hidden `.*.depth.exr` files remain in the `girl_room`, `basement_room` and `safe_room` folders of `out/stages`. I left them because `tools/dolly.py` may read them.
