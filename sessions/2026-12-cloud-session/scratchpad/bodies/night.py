import pathlib, sys
root = pathlib.Path(sys.argv[1])
refs = root / "prompts/refs"

STYLE = ("Monumental mythological realism, surrealist arthouse cinematography, large-format 65mm film aesthetic, Kodak Vision3-inspired color reproduction, painterly composition, sculptural human silhouettes, ancient brutalist architecture, monumental environmental scale, extreme human-to-environment scale contrast, carefully choreographed flowing fabrics, ritualistic visual staging, natural directional sunlight, dramatic chiaroscuro lighting, deep organic shadows, soft highlight roll-off, desaturated earthy tones, selective blood-red accents, muted blue-grey skies, authentic skin pores and imperfections, subtle photochemical film grain, physically grounded materials, architectural symmetry, intentional negative space, restrained cinematic color grading, timeless atmosphere, sophisticated high-fashion editorial direction.")
AVOID = "Avoid oversaturated colors, artificial HDR, plastic skin, excessive digital sharpness, generic fantasy aesthetics, artificial glow and conventional vintage overlays."
STYLE_NORED = STYLE.replace(" selective blood-red accents,", "")
STYLE_NIGHT = STYLE_NORED.replace("natural directional sunlight", "natural directional moonlight and firelight")
assert STYLE_NORED != STYLE and STYLE_NIGHT != STYLE_NORED

def style_par(s, cam):
    return f"Camera: {cam}\n\nStyle: {s}\n\n{AVOID}"

# --- R01 and R04: the author's style block replaces the Finish paragraph (dawn, character stills)
for name, s, cam in (("R01_cael_identity.md", STYLE, "an 85 mm lens, deep focus."),
                     ("R04_captain_and_standard_bearer.md", STYLE_NORED, "a 50 mm lens, deep focus.")):
    p = refs / name; t = p.read_text()
    i = t.index("Finish: shot on 65 mm colour negative film"); j = t.index("\n\nNo text,", i)
    t = t[:i] + style_par(s, cam) + t[j:]
    note = ("\n\nThe author's style block (12 December, 18:40) replaces my finish paragraph, word for word"
            + ("." if s == STYLE else ", less “selective blood-red accents”, because no red may show in this still: my reading, for the author to overrule."))
    k = t.index("\n\nChoices of mine")
    t = t[:k] + note + t[k:]
    p.write_text(t)

INTRO = "New look, 12 December: the author's direction, Monumental Mythological Realism (`design/VISUAL_BIBLE.md`), with Solforiz's sacred green, all costumes redone and the ward a pale shaft of light. The light, as the author set it: Beat 1 (the war and the fall) at night, Beat 2 (the fleet) at dawn."
NIGHT_WHY = "At night, 12 December: the first pass of the new look was lit at dawn, from my misreading of the light. The author's light is night for Beat 1, and this place belongs to Beat 1. So the dawn still is relit for night: it is attached as the only reference, with the instruction to keep everything and change the time."
STYLE_NOTE = "- **The author's style block** (12 December, 18:40) goes in word for word, with two changes of mine for the night: “natural directional sunlight” becomes “natural directional moonlight and firelight”, and “selective blood-red accents” is left out because no red may show here.\n- **Your image 8 is left off:** it is a daylight picture and would pull the light back toward day."

def write(name, title, choices, ref_lines, aspect, look, prompt, keep_log=True):
    p = refs / name
    log = ""
    if keep_log and p.exists():
        t = p.read_text(); log = t[t.index("## Take log"):]
    else:
        log = "## Take log\n"
    body = f"""# King of Kings · RUN:TIME · {title}

{INTRO}

{NIGHT_WHY}

Choices of mine, for the author to overrule:
{choices}
{STYLE_NOTE}

## References, in this order

{ref_lines}

## Settings

- Higgsfield `nano_banana_3`, resolution 2k, aspect {aspect}, thinking level high, png, one image, the picture above as the only image reference. Quoted at 0.75 credits.

## What to look for when it comes back

{look}

## The prompt

```text
{prompt}
```

"""
    p.write_text(body + log)

# --- R05 the city at night
write("R05_solforiz_and_the_crown.md", "R05 · Solforiz and the Crown, at night · environment master",
"""- **The same city, relit:** the dawn still (job 495e8c9c) keeps its architecture, banners, Crown, camera and composition.
- **Night:** a thin crescent moon high at the upper left, half veiled by smoke; cold moonlight on the left faces; the lower and middle terraces burning, their square ports glowing from inside, smoke lit orange from below, embers rising; the Crown black against the moonlit cloud, with a faint glow deep in its ring.""",
"1. R05, the city at dawn, new look (Higgsfield job 495e8c9c-a08d-475d-a1d3-f3c83be7ebc1): everything but the time and the light",
"21:9",
"""- The same city and camera as Image 1, at night: nothing moved, nothing added but fire, smoke and the moon.
- The geometry drawn in firelight: terrace edges and ports glowing, the rest in deep shadow that holds detail.
- The green banners still readable; the Crown black on the summit; no red cloth anywhere.
- No daylight, no sun, no people; film grain.""",
f"""Image 1 is this city: keep its architecture, its terraces and their ports, the gate towers, the great stair, the paired green banners, the Crown and its cylinders, the causeway, the camera position and the composition exactly as they are. Change only the time and the light: it is now night, during the siege.

A photorealistic still from a monumental epic film, 21:9: Solforiz, the capital of an ancient desert empire, carved out of a mountain, seen from low on its causeway, exactly on the city's axis, at night under siege.

Night: the sky is a deep, muted blue-grey, almost black toward the top of the frame, with thin cloud and smoke across it, and a thin crescent moon high at the upper left, half veiled by smoke. Cold moonlight from the upper left lies along the left faces of the terraces, the rim of the Crown and the stones of the causeway in pale blue-grey, and leaves the rest of the city in deep shadow that still holds detail.

Fire: the lower and middle terraces are burning. Rows of the square ports glow deep orange from fires inside, and flames lick from a few of them; the light of the fires climbs the sandstone walls above them in warm amber and outlines the terrace edges, so the city's concentric geometry is drawn in firelight against the dark. Columns of smoke rise from the fires, lit orange from below, and lean to the right across the face of the city. Embers drift upward. The gateway between the gate towers glows from fires behind it. The green banners hang dark in the moonlight, the lower ends of some lit by the fires. The Crown stands black against the moonlit cloud at the summit, steam rising from its cylinders, a faint warm glow deep inside its ring.

The causeway runs from the bottom centre of the frame to the gate, dark, with a little moonlight along its stones; the plain on both sides is dark, with small fires burning out on it.

Palette: obsidian black #171713 in the night and the deepest shadows, a muted blue-grey #829498 in the sky, the moonlight and the smoke, sandstone #B6A58A and earth brown #68513D in the firelit stone, Solforiz's deep, muted sacred green #2A7A50 in the banners, and the fires as the only warm light. Desaturated and disciplined. No red cloth.

{style_par(STYLE_NIGHT, "a 40 mm lens, deep focus from the causeway to the Crown.")}

No people, no soldiers, no text, no letters, no watermark, no signature, no logo, no border, no red or crimson cloth, no violet, no emblems on the banners, no battlements, no crenellations, no turrets, no domes, no airships, no daylight, no sun.""")

# --- R12 the war from above at night
write("R12_the_war_from_above.md", "R12 · The war, from above, at night",
"""- **The same battle, relit:** the dawn still (job 146d475c) keeps the two armies, their formations, the camera height and the composition.
- **Night from above:** the five glowing arcs are the brightest light, with flame lances and fires where the fronts meet and muzzle flashes along the black blocks, each in white smoke lit from inside; cold moonlight glints on the black helmets and rifle barrels, so the blocks read as fine geometry; the pale flood is warm where the fire reaches it. Shadows spread out from the fires, not in long parallel lines.
- **The guns:** the wheeled field cannons at the lower left become long black barrels on low carriages with solid disc wheels, as the bible has them.""",
"1. R12, the war from above at dawn, new look (Higgsfield job 146d475c-f0c3-4309-8ef9-44f04d5f1462): everything but the time, the light and the guns",
"21:9",
"""- The same armies, formation and height as Image 1, at night.
- Fire as the main light: the arcs, the flames at the meeting, the muzzle flashes; moonlight on the helmets; no long parallel sun shadows.
- The guns at the lower left plain and black on disc wheels, not spoked field cannons.
- Thousands of real men, not toy figures; no red; film grain.""",
f"""Image 1 is this battle seen from directly above: keep the two armies, their uniforms, their formations, the plain, the camera height and the composition exactly as they are. Change only the time and the light, and the guns at the lower left: it is now night.

A photorealistic still from a monumental epic war film, 21:9, seen from directly above, very high, looking straight down at a battlefield at night. At the lower left, Aethelgard's army in perfect dark blocks of ranks and files; at the upper right, Solforiz's army in a looser pale flood under long green banners; at the centre, the two fronts meeting.

Night: there is no sun and no long parallel shadows. The battlefield is lit by the fire of the battle. The glowing arcs of molten glass falling from the upper edge of the frame are the brightest light in the frame, orange-white at their heads, bursting into rains of sparks over the black blocks and lighting the ground beneath them. Where the two fronts meet, the flames of the flame lances and small fires light the men around them in warm orange. Along the front ranks of the black blocks, a line of muzzle flashes, each in a small puff of white smoke lit from inside. The shadows spread outward from each fire and flash. Away from the fire, cold moonlight from the upper left glints in small points on the tops of the black helmets and along the rifle barrels, so each block reads as a fine, even geometric texture in the dark; the pale robes of Solforiz's army are warm where the fire reaches them and a cool blue-grey elsewhere; their green banners are dark, lit at their edges by the fire. Thin smoke drifts across both armies, lit orange from below.

The guns at the lower left corner: a row of heavy guns, each a long, plain, seamless black barrel on a low carriage with solid disc wheels, each firing with a flash and a long plume of white smoke. No spoked wheels, no old field cannon.

Palette: obsidian black #171713 in Aethelgard's army and the night, a muted blue-grey #829498 in the moonlight, the smoke and the cool shadows, sandstone #B6A58A and earth brown #68513D in Solforiz's army and the plain, Solforiz's deep, muted sacred green #2A7A50 only in their stoles and banners, and the fire as the only warm light. Desaturated and disciplined. No red.

{style_par(STYLE_NIGHT, "a 50 mm lens, deep focus. Thousands of real men, not toy figures, not a model, not a map, not a game screenshot.")}

No text, no letters, no watermark, no signature, no logo, no border, no red or crimson anything, no violet, no lasers or beams, no tracer lines, no airships or aircraft, no buildings, no snow, no daylight, no sun, no long parallel shadows.""")

# --- R14 the forecourt at night (new; R06 stays for the ward at dawn)
write("R14_forecourt_at_night.md", "R14 · The forecourt, the great stair and the arch, at night · environment master",
"""- **A second still of the forecourt:** R06 at dawn stays for the ward in Beat 2. Liora's arch in Beat 1 is at night, so this is R06 relit (job 79f43fbe), keeping its arch, round opening, stair, canyon walls, flag and camera.
- **Night:** the lamp in the round opening lit, a small warm flame behind its glass and the round mirror throwing its light back; the stair rising into the burning city, its top glowing orange in the smoke; a strip of moonlit sky between the walls; embers falling.
- **One fix:** the buildings at the top of the stair have flat tops, without the battlements the dawn still drew.""",
"1. R06, the forecourt at dawn, new look (Higgsfield job 79f43fbe-3d01-4083-bd7b-7fc1783b63c8): everything but the time, the light and the battlements",
"21:9",
"""- The same arch, opening, stair, walls, flag and camera as Image 1, at night.
- The lamp in the opening as a small warm light; the top of the stair burning far above; moonlight on the walls.
- Flat tops on the buildings at the top of the stair; no battlements.
- The bound green flag still reads green; no red, no people; film grain.""",
f"""Image 1 is this forecourt: keep the arch and its round opening, the lamp hanging in it, the bound green flag at the arch's left leg, the great stair, the sheer canyon walls, the paving, the camera position and the composition exactly as they are. Change only the time and the light, and the tops of the buildings at the head of the stair: it is now night, during the siege.

A photorealistic still from a monumental epic film, 21:9: the forecourt of Solforiz at the foot of its great stair, between sheer canyon walls of sandstone, with a freestanding arch of one plain sandstone block, cut through by a round opening, at the centre; seen at night.

Night: above, between the tops of the canyon walls, a strip of deep, muted blue-grey night sky with smoke across it. Cold moonlight falls from high on the left onto the upper half of the left wall in pale blue-grey; below, the forecourt lies in deep shadow that still holds detail.

The lamp hanging in the round opening is lit: a small, steady, warm flame behind its thick glass, its round mirror throwing the light forward, so a soft pool of warm light lies on the inner rim of the opening and on the paving under the arch. Far up the stair, the city is burning: the top of the stair and the buildings at its head glow orange in thick smoke, and that glow runs down the steps and along the inner faces of the canyon walls, fading toward the forecourt. Embers drift down through the dark. The bound green flag at the arch's left leg is lit faintly by the lamp, the green still clear between the turns of cord.

The buildings at the head of the stair have plain, flat tops, without battlements or crenellations.

Palette: obsidian black #171713 in the night and the deepest shadows, a muted blue-grey #829498 in the sky, the moonlight and the smoke, sandstone #B6A58A and earth brown #68513D in the stone, Solforiz's deep, muted sacred green #2A7A50 only in the bound flag, and the lamp and the fires as the only warm light. Desaturated and disciplined. No red. No violet.

{style_par(STYLE_NIGHT, "a 35 mm lens, deep focus from the paving to the fires above the stair.")}

No people, no text, no letters, no watermark, no signature, no logo, no border, no red or crimson anything, no violet, no battlements, no crenellations, no turrets, no domes, no airships, no daylight, no sun.""", keep_log=False)
print("ok")
