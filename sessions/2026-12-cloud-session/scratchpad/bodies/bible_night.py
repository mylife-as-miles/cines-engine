import pathlib, sys
root = pathlib.Path(sys.argv[1]); p = root / "design/VISUAL_BIBLE.md"; t = p.read_text()
def rep(a, b):
    global t
    assert t.count(a) == 1, a[:70]; t = t.replace(a, b)
rep("It replaces the night look (the reel, the moon, the blue hour, the violet ward, riveted iron and greatcoats).",
    "It replaces the old look (the violet ward, riveted iron and greatcoats). The night stays: Beat 1 is at night and Beat 2 at dawn, as the author set it.")
rep("| Muted sky | `#829498` | Every sky: a muted blue-grey dawn. Haze. The cool side of every shadow. |",
    "| Muted sky | `#829498` | Every sky: a muted blue-grey night, then a muted blue-grey dawn. Moonlight. Haze. The cool side of every shadow. |")
rep("- Highlights are warm and the environment is cool: sun on faces and stone, blue-grey in the shadows and the sky.",
    "- Highlights are warm and the environment is cool. At night, firelight on faces and stone, moonlight and blue-grey in the shadows and the sky. At dawn, the low sun on faces and stone, blue-grey in the shadows.")
rep("It stays small against the dawn and never floods the frame.",
    "At night it is the warm light of the war, in many small sources against the dark; at dawn it stays small. It never floods the frame.")
i = t.index("## Light: dawn, with a low sun"); j = t.index("The author's fifteen Dogan Ural images")
t = t[:i] + """## Light: night, then dawn

The author's light, from their answer on 12 December: **Beat 1 at night, Beat 2 at dawn.** A later question of mine offered "dawn with a low sun" for both beats; I took its answer as replacing the night, and the first new-look stills were lit at dawn. The author corrected it: the film is night, then dawn.

- **Beat 1 (the war, the fall) is at night.** A thin crescent moon, half veiled by smoke, gives a cold blue-grey key from one side. The fire of the war is the warm light: the burning terraces and their glowing ports, the arcs of molten glass, flame lances, muzzle flashes in white smoke, embers. Fire draws the architecture and the formations in light against deep shadows that still hold detail: chiaroscuro. Seen from above, the shadows spread from the fires, not in parallel lines.
- **Beat 2 (the fleet) is at dawn.** After the fall the night thins, and a low sun clears the horizon behind smoke and haze. It rakes across faces, stone and cloth from one side and throws long shadows, under a muted blue-grey sky. The fleet comes out of the morning haze, its far ships paler and bluer than its near ones.
- **The ward** is a pillar of pale, colourless light falling from the keel of the first ship, like sunlight into a temple through an opening in the roof. It is soft-edged, full of dust, and not violet.
- **References follow the light.** A daylight picture pulls a night still toward day, so the night stills take no daylight reference: each is relit from its dawn still. The character stills stay at dawn, for faces and costume.

""" + t[j:]
rep("Three watermark-free crops are attached to the prompts for light, colour and composition only:",
    "Three watermark-free crops are attached to the dawn prompts for light, colour and composition only:")
i = t.index("- **Finish, every still:**"); j = t.index("\n", i)
t = t[:i] + """- **The author's style block, every prompt, word for word** (12 December, 18:40):

  > Monumental mythological realism, surrealist arthouse cinematography, large-format 65mm film aesthetic, Kodak Vision3-inspired color reproduction, painterly composition, sculptural human silhouettes, ancient brutalist architecture, monumental environmental scale, extreme human-to-environment scale contrast, carefully choreographed flowing fabrics, ritualistic visual staging, natural directional sunlight, dramatic chiaroscuro lighting, deep organic shadows, soft highlight roll-off, desaturated earthy tones, selective blood-red accents, muted blue-grey skies, authentic skin pores and imperfections, subtle photochemical film grain, physically grounded materials, architectural symmetry, intentional negative space, restrained cinematic color grading, timeless atmosphere, sophisticated high-fashion editorial direction.
  >
  > Avoid oversaturated colors, artificial HDR, plastic skin, excessive digital sharpness, generic fantasy aesthetics, artificial glow and conventional vintage overlays.

  Two changes of mine, for the author to overrule: at night, "natural directional sunlight" becomes "natural directional moonlight and firelight"; and where no red may show (the bound banners, Solforiz, the war from above), "selective blood-red accents" is left out. It replaces my finish paragraph, below; a short camera line (lens, depth of field) stays.
- **Finish, before the style block (kept for the record):**""" + t[i+len("- **Finish, every still:**"):]
p.write_text(t)

d = root / "design/DECISIONS.md"; dt = d.read_text().rstrip("\n")
dt += "\n| Night, then dawn; the author's style block (12 December) | The author: “Remember this is in night and dawn.” Their first answer on the light was “Night, then dawn”; a later question offered “Dawn with a low sun” for both beats, and I read its answer as replacing the night. Corrected: **Beat 1 at night, Beat 2 at dawn.** The Beat 1 places are relit for night from their dawn stills, with no daylight reference: the city (R05), the war from above (R12) and a night forecourt (R14, while R06 at dawn stays for the ward). The character stills stay at dawn for faces and costume. The same day the author gave a style block to use in every prompt; it goes in word for word, with two changes for the author to overrule: “natural directional moonlight and firelight” at night, and no “selective blood-red accents” where no red may show. |\n"
d.write_text(dt)
print("ok")
