#!/usr/bin/env python3
"""Build the approval page for the RUN:TIME cut of Crownfall: King of Kings.

    python3 tools/approval_sheet.py [out/sheet/index.html]

Reads each package in prompts/ in the order of work (STEPS) with the parser of
SISYPHUS's prompt sheet, and writes one HTML page: the contest and its deadline,
the choices left to the author, the cut as a strip at true time scale with its
shot list, the cost, and every prompt with its references, settings, checks and
a copy button. The data sits in the page as JSON and is rendered as text.
"""
import importlib.util
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
_spec = importlib.util.spec_from_file_location(
    "sheet", ROOT.parent / "sisyphus/tools/prompt_sheet.py")
sheet = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(sheet)
sheet.ROOT = ROOT

STEPS = [
    ("R01", "prompts/refs/R01_cael_identity.md", "still", 0.75),
    ("R02", "prompts/refs/R02_liora_identity.md", "still", 0.75),
    ("R03", "prompts/refs/R03_boy_identity.md", "still", 0.75),
    ("R04", "prompts/refs/R04_captain_and_standard_bearer.md", "still", 0.75),
    ("R05", "prompts/refs/R05_solforiz_and_the_crown.md", "still", 0.75),
    ("R06", "prompts/refs/R06_forecourt_stair_arch.md", "still", 0.75),
    ("R07", "prompts/refs/R07_the_first_ship.md", "still", 0.75),
    ("R08", "prompts/refs/R08_cael_sheet.md", "still", 0.75),
    ("R09", "prompts/refs/R09_liora_sheet.md", "still", 0.75),
    ("R10", "prompts/refs/R10_solforiz_soldiers.md", "still", 0.75),
    ("R11", "prompts/refs/R11_the_fleet.md", "still", 0.75),
    ("R12", "prompts/refs/R12_the_war_from_above.md", "still", 0.75),
    ("R13", "prompts/refs/R13_forecourt_heavy_guns.md", "still", 0.75),
    ("TX", "prompts/TX_the-clash.md", "test", 8),
    ("B1", "prompts/B1_troy-burns.md", "beat", 90),
    ("B2", "prompts/B2_the-fleet.md", "beat", 90),
]

# Packages shown but not yet up for approval: rewritten for the new look once the stills are made.
HOLD = {"B1": "Being rewritten for the new shape: the war, Troy burns, the fall.",
        "B2": "Being rewritten for the new shape: the fleets of Kwind-09 and Korvenia, the hand, the captain, the banners."}

# Steps already made and kept: shown, marked made, not counted in what is left to spend.
DONE = {"R01": "Made 12 December on Nano Banana 3 (job aaadeaa3), the new costume: face held, greatcoat and plates as written.",
        "R02": "Made 12 December on Nano Banana 3 (job be3fb704) and kept.",
        "R03": "Made 12 December on Nano Banana 3 (job 0bec4227) and kept.",
        "R04": "Made 12 December on Nano Banana 3 (job 733c0b1d), the new costumes: both faces held, the banner bound near-black.",
        "R05": "Made 12 December on Nano Banana 3 (job 208efd5b): night, the moon, the iron ring Crown with its refinery, green banners. Short of it: the city is one tiered mound on the plain rather than cut into a mountain.",
        "R07": "Made 12 December on Nano Banana 3 (job bccd400a): the ship as designed, in the blue hour. Short of it: seen almost broadside rather than from below.",
        "R06": "Made 12 December on Nano Banana 3 (job b288e51c): the plain arch, the lantern and the bound green flag are right now. Short of it: the two guns are again antique cannon on wooden wheels, and the film now has no guns.",
        "R08": "Made 12 December on Nano Banana 3 (job 8410cb84): Cael's sheet, the same man and costume as R01.",
        "R09": "Made 12 December on Nano Banana 3 (job 889ece51): Liora's sheet, the same woman and costume as R02.",
        "R10": "Made 12 December on Nano Banana 3 (job e92bc447): the pressure-guard, hooded and masked, green sashes, spear, banner, blade and shield. Short of it: the masks read as old gas masks.",
        "R11": "Made 12 December on Nano Banana 3 (job dcec23b2): the first ship and dozens behind it in the blue hour, the army tiny below. Short of it: the silver ships came out as classic airships, not rounded hulls ringed with hoops.",
        "R12": "Made 12 December on Nano Banana 3 (job f72ae007): the two armies meeting from above at night, fire arcs and burning bolts, green banners. Short of it: the camera is less steep than asked and the gate is castle-like."}

# The cut as the edit uses it:
# (beat, number, name, seconds in the film, key colour, what happens, what is heard of the song)
SHOTS = [
    ("B1", 1, "The last salvo", 8, "amber", "Pre-dawn. Beyond Cael's open right hand, far up, the Crown's last shutter stalled halfway. The second salvo goes in, fire blooming through the opening. His hand comes down; the shutter drops.", "The song comes in: “33 hivers sous un ciel de verre”"),
    ("B1", 2, "Troy burns", 6, "fire", "Over Cael's still shoulder at the breach: the whole capital burning tier on tier up to the Crown, its long green banners burning. He does not move.", "“Où sont les enfants que la couronne a perdus”"),
    ("B1", 3, "The last of them", 6, "green", "Liora, her green sash across her coat, drives the last civilians down the stair through falling ash, the boy at her coat, to the arch: an amber lantern, a green flag furled beside it.", "“Ce masque sourit mais la porcelaine pleure”"),
    ("B1", 4, "His face", 5, "fire", "Close, in profile: firelight moving on his face. Nothing in it moves but the light.", "“Dans l'ombre du roi nous ne sommes plus”"),
    ("B1", 5, "The fall", 8, "fire", "Held wide: a burning tower falls across the retaining wall; terrace after terrace slides down in fire and dust, its green banners with it.", "The build begins"),
    ("B1", 6, "The arch", 5, "slate", "The dust wall rolls in. Liora pulls the boy under the arch; the lantern smashes; she pulls its mirror free.", "The build"),
    ("B1", 7, "Blue hour", 6, "sky", "The skyline is gone. The night thins to the cold blue hour, a pale band at the horizon, smoke over the ruins; embers fall like snow. The standard-bearer lifts his bound banner. No one answers.", "The build"),
    ("B2", 1, "The shadow", 6, "sky", "A vast shadow slides across the army. The captain looks up.", "The peak: “…born in the cinders and rain”"),
    ("B2", 2, "The fleet", 11, "sky", "Out of the smoke and dust, the first ship, a monolithic slab of iron and silver plates, larger than the gate towers. Then two more; then a formation filling the sky: the fleet of Kwind-09 and Korvenia.", "“We gave you our marrow…” · “Just to buy one more dawn…”"),
    ("B2", 3, "The ward", 7, "violet", "The arch gives. Liora throws four mirror flashes at the ship's belly; violet light drops from the keel and the falling stones stop above their heads. Her green sash under the violet.", "“Saurez-vous aimer un miroir fidèle”"),
    ("B2", 4, "The boy", 3, "violet", "The boy points at Cael. Liora lowers his hand and covers her own wrist.", "“…when the both of us fade”"),
    ("B2", 5, "The shaking hand", 5, "sky", "His open hand, half raised, shaking, the bandage soaked near-black. Beyond it, where the Crown stood: the fleet.", "The peak, to the drop"),
    ("B2", 6, "The captain", 2.5, "sky", "Over Cael's shoulder, the captain: “We started this. Let's end this.”", "The song stops"),
    ("B2", 7, "The closed hand", 2, "sky", "He forces the hand shut. “Raise the banners.”", "No music"),
    ("B2", 8, "The banners", 6, "red", "From a rubble mound behind the army: the standard-bearer's banner opens, deep crimson. “Vael-bryna!” (Burn the sky!) The line takes it up; not every man; Cael does not turn. Weapon housings open along the nearest hull.", "No music: the cry, cloth, engines"),
    ("T", 0, "Title", 3.5, "black", "CROWNFALL: KING OF KINGS. A lock closes; one engine stroke.", ""),
]

PAGE = r"""<title>King of Kings approval</title>
<meta name="claude:search" content="Approval page for a 90-second contest cut of the short film Crownfall: King of Kings, made with HappyWan on Higgsfield for the RUN:TIME hackathon: the contest rules and deadline, what is decided (the green, the song, the captain's line) and what is left to the author (the song and the contest rule, the resolution, the title credit), the cut as a timeline strip with its shot list, the credit cost, and every image and video prompt with references, settings, checks and a copy button. Like a call sheet or a production prompt book.">
<meta name="claude:viewport-fit-sides" content="cover">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link href="https://fonts.googleapis.com/css2?family=Cormorant+Garamond:wght@500;600&family=Inter:wght@400;500;600&display=swap" rel="stylesheet">
<style>
/* VOICE an approval package the author reads on a phone under a 22-hour deadline: decide, then go
   IDEA the film's own call sheet: bone on charcoal like its title cards, colour only where the film puts it
   PICTURE the 90 s cut as a strip at true time scale, each shot in its rationed colour, the three hand frames marked
   COLOUR bone paper / charcoal ink; the film's slate, amber, ochre, gold, violet, red and the one green in the strip only
   TYPE Cormorant Garamond small capitals, widely spaced (the bible's titles) + Inter for text
   LAYOUT one column: deadline, decisions, strip and shots, cost, then the prompts in order; phone: same order */
:root{color-scheme:light dark;--bg:light-dark(#f4f1ea,#141414);--ink:light-dark(#141414,#e9e4d8);--soft:light-dark(#5c5850,#a8a296);--rule:light-dark(#d9d2c2,#2e2c28);--card:light-dark(#fbf9f4,#1c1b19);--btn:light-dark(#2b3640,#d9d2c2);--btnink:light-dark(#ffffff,#141414);--mark:light-dark(#2b3640,#d9d2c2);
--slate:#2B3640;--ash:#8E887D;--amber:#E08A3A;--ochre:#B59A6A;--gold:#ECD29A;--violet:#7C4DF0;--red:#8E1B1B;--white:#F2F4F1;--green:#3DAA6B}
:root[data-theme=light]{color-scheme:light}
:root[data-theme=dark]{color-scheme:dark}
*{box-sizing:border-box;min-width:0}
body{background:var(--bg);color:var(--ink);font:16px/1.55 Inter,system-ui,sans-serif;margin:0;overflow-x:clip}
.band{padding-block:clamp(20px,3vw,40px);padding-left:max(5vw,16px,env(safe-area-inset-left,0px));padding-right:max(5vw,16px,env(safe-area-inset-right,0px))}
.wrap{max-width:980px;margin:0 auto}
.caps{font-family:"Cormorant Garamond",Georgia,serif;font-variant:small-caps;font-variant-numeric:lining-nums;letter-spacing:.08em}
h1{font:600 clamp(32px,6vw,52px)/1.05 "Cormorant Garamond",Georgia,serif;font-variant:small-caps;letter-spacing:.06em;margin:0 0 8px}
h2.sec{font:600 26px/1.15 "Cormorant Garamond",Georgia,serif;font-variant:small-caps;letter-spacing:.08em;margin:28px 0 10px}
.lede{color:var(--soft);margin:0 0 16px;max-width:66ch}
.deadline{display:flex;flex-wrap:wrap;gap:4px 16px;align-items:baseline;border-top:1px solid var(--rule);border-bottom:1px solid var(--rule);padding:10px 0}
.deadline b{font:600 22px/1.2 "Cormorant Garamond",Georgia,serif;font-variant-numeric:lining-nums tabular-nums}
.deadline span{color:var(--soft);font-size:14px}
.rules{margin:10px 0 0;padding-left:20px;font-size:15px}
.rules li{margin:3px 0}
.decide{display:grid;gap:12px}
.q{background:var(--card);border:1px solid var(--rule);border-left:4px solid var(--mark);border-radius:6px;padding:14px 16px}
.q h3{margin:0 0 6px;font-size:16px}
.q p{margin:4px 0;font-size:15px}
.opt{display:grid;grid-template-columns:auto 1fr;gap:4px 10px;margin:8px 0 0;font-size:15px}
.opt i{width:14px;height:14px;border-radius:3px;margin-top:4px;display:block}
.strip{display:flex;height:56px;border:1px solid var(--rule);border-radius:4px;overflow:hidden}
.seg{display:flex;align-items:flex-end;justify-content:center;font-size:12px;padding-bottom:3px;border-right:1px solid var(--bg);color:#fff;font-variant-numeric:tabular-nums}
.seg.hand{box-shadow:inset 0 -6px 0 #f4f1ea}
.song{position:relative;height:6px;margin-top:4px}
.song i{position:absolute;top:0;height:6px;border-radius:3px;background:var(--ochre)}
.song b{position:absolute;top:-3px;width:2px;height:12px;background:var(--ink)}
.shot .hd{color:var(--soft);font-size:14px;font-style:italic;margin-top:2px}
.seg span{display:none}
.beats{display:flex;margin-top:8px;font-size:14px}
.beats a{display:block;border-top:2px solid var(--ink);padding-top:6px;color:var(--ink);text-decoration:none;font-weight:600;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.beats span{display:block;border-top:2px solid var(--ink);padding-top:6px;color:var(--soft);white-space:nowrap;overflow:hidden}
.beats a+a,.beats span{margin-left:4px}
.ticks{position:relative;height:20px;color:var(--soft);font-size:13px;margin-top:6px;font-variant-numeric:tabular-nums}
.ticks span{position:absolute;top:0;white-space:nowrap}
.note{color:var(--soft);font-size:14px;margin:8px 0 0}
table{border-collapse:collapse;width:100%;font-size:15px}
th,td{text-align:left;vertical-align:top;padding:7px 8px;border-bottom:1px solid var(--rule)}
th{font-weight:600;font-size:13px;color:var(--soft)}
td.n,th.n{text-align:right;font-variant-numeric:tabular-nums;white-space:nowrap}
.shot{display:grid;grid-template-columns:52px 1fr;gap:4px 12px;padding:8px 0;border-bottom:1px solid var(--rule);font-size:15px}
.shot .tc{font-variant-numeric:tabular-nums;color:var(--soft);font-size:13px}
.shot .nm{font-weight:600}
.shot .sw{display:inline-block;width:10px;height:10px;border-radius:2px;margin-right:6px;vertical-align:0}
.steps{display:grid;gap:16px;margin-top:8px}
.card{background:var(--card);border:1px solid var(--rule);border-radius:8px;padding:16px}
.head{display:grid;grid-template-columns:auto 1fr auto;gap:12px;align-items:start}
.num{font:600 26px/1 "Cormorant Garamond",Georgia,serif;font-variant-numeric:lining-nums;width:44px}
.card h2{font:600 21px/1.2 "Cormorant Garamond",Georgia,serif;font-variant-numeric:lining-nums;margin:2px 0}
.meta{font-size:13px;color:var(--soft)}
.done{display:flex;gap:6px;align-items:center;font-size:14px;color:var(--soft);white-space:nowrap}
.done input{width:20px;height:20px;accent-color:var(--slate)}
.cols{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);gap:8px 24px;margin-top:12px}
.cols h3{font-size:14px;font-weight:600;margin:0 0 4px}
.cols ul,.cols ol{margin:0;padding-left:20px;font-size:14px}
.cols li{margin:2px 0}
.copybar{position:sticky;top:env(safe-area-inset-top,0px);z-index:2;display:flex;gap:12px;align-items:center;justify-content:space-between;background:var(--card);padding:10px 0;margin-top:12px;border-top:1px solid var(--rule)}
button{font:600 15px Inter,system-ui,sans-serif;background:var(--btn);color:var(--btnink);border:0;border-radius:6px;min-height:44px;padding:0 18px;cursor:pointer}
button:focus-visible{outline:3px solid var(--amber);outline-offset:2px}
button.ok{background:var(--green);color:#fff}
.chars{font-size:13px;color:var(--soft);font-variant-numeric:tabular-nums}
details{margin-top:4px}
summary{cursor:pointer;font-size:14px;font-weight:500;padding:6px 0}
pre{white-space:pre-wrap;overflow-wrap:anywhere;font:13px/1.5 ui-monospace,SFMono-Regular,Menlo,monospace;background:var(--bg);border:1px solid var(--rule);border-radius:6px;padding:12px;margin:6px 0 0;max-height:70vh;overflow:auto}
.missing{color:var(--soft);font-size:14px;margin-top:8px}
.made{font-size:14px;margin:8px 0 0;padding:6px 10px;border-left:3px solid var(--green);background:var(--bg)}
.after ol{padding-left:20px}
.after li{margin:4px 0}
.foot{color:var(--soft);font-size:13px}
@media(min-width:700px){.seg span{display:inline}}
@media(max-width:600px){.ticks .mid{display:none}.cols{grid-template-columns:minmax(0,1fr)}.head{grid-template-columns:auto 1fr}.done{grid-column:2}}
</style>

<div class="band"><div class="wrap">
<h1>Crownfall: King of Kings</h1>
<p class="lede">The RUN:TIME cut, as a musical: 90 seconds. Your song carries two HappyWan generations of 45 s from the last salvo to the captain's line, and stops dead at its own drop at 1:16. The ending plays in its own sound, then a title. Nothing is generated until you say go.</p>
<div class="deadline"><b id="left">Deadline</b><span>13 December 2026, 12:00 UTC (1:00 pm in Lagos)</span></div>
<ul class="rules">
<li>One video, 45–90 s, horizontal or square. This one is 90.0 s at 21:9.</li>
<li>Higgsfield models only; music, voices and dialogue AI-generated. You have said your song stays.</li>
<li>A green colour somewhere in the film.</li>
<li>Posted publicly on X by you, kept public until results; the X link submitted in a Higgsfield contest project.</li>
</ul>

<h2 class="sec">Now: the war, the armies and the fleets</h2>
<p class="lede">You asked where the war is: both armies, the Kwind-09 and Korvenian fleets, how many ships are in the air, and the opening from your two reels, soldiers running under ships blasting, then two armies colliding, then the destruction. Your answers on 12 December: the weapons should be beautiful medieval sci-fi, and then a mix of advanced and medieval like Dune or Mad Max: guns, blades and fire arcs; Solforiz's soldiers are a desert pressure-guard; the clash is seen from above; the fleet is two kinds of ship in one; Liora is cut to two shots. The five stills were made on your go (3.75 credits); what each got right, and what it fell short of, is written on it below. Up for your go now: the forecourt without its cannon (R13, 0.75) and the 8-second test of the clash from above (TX, 8 credits at 480p). The two beats are being rewritten while those are made.</p>
<div class="decide">
<div class="q"><h3>The new shape, 90 seconds</h3>
<p><b>0:00 The war, at night.</b> Aethelgard's infantry in greatcoats charge across the glass plain through haze. Molten glass arcs down from the terraces, and burning bolts streak back from Aethelgard's engines. Solforiz's pressure-guard pours out of the gate under green banners, and the armies collide, seen from above. <b>0:22 Troy burns.</b> The last salvo goes through Cael's open hand. He watches the city burn with its banners, Liora brings the last civilians to the arch, and the upper city falls. <b>0:44 The fleet, in the blue hour.</b> A shadow crosses both armies and the fighting stops. The first ship comes out of the smoke, then the fleets of Kwind-09 and Korvenia, dozens of ships. Liora's mirror brings the violet ward, and Cael's hand shakes. <b>1:16</b> The captain's line, where the music stops, then the banners and the title.</p></div>
<div class="q"><h3>R10, Solforiz's soldiers (0.75)</h3>
<p>Three men side by side, full length. Plated respirator hoods with dark glass eyes hide every face. They wear long ash-and-umber coats and wraps, rusted plate, and a glass-green sash on every chest. They carry spears with black glass blades and curved blades, and one holds a green banner. The light is Beat 1's night. Reference: your reel's first frame.</p></div>
<div class="q"><h3>R11, the fleet of Kwind-09 and Korvenia (0.75)</h3>
<p>The first ship leads, as designed. Behind it, dozens of ships of two kinds fill the sky in layers of haze to the horizon. Kwind-09's are black riveted iron and copper, square and gridded, under canvas envelopes. Korvenia's are fewer: polished silver, rounded, ringed with hoops, with violet light under each keel. Tiny army ranks and the broken gate towers below give the size. It is the blue hour. References: the ship (R07) and your reel's frame.</p></div>
<div class="q"><h3>R12, the war from above (0.75, made after R10)</h3>
<p>From high and steep over the glass plain, about sixty degrees down. Aethelgard's dark blocks charge behind shields and spears from the lower left, with siege engines behind them. Solforiz pours out of the gate at the upper right under green banners. An open lane of wet glass narrows between them, and the fronts meet at the centre. Arcs of molten glass and burning bolts cross the frame, under moonlight, blue haze and embers. References: R10, R04 and your reel's frame.</p></div>
<div class="q"><h3>R06, the forecourt again (0.75), and R08, Cael's sheet (0.75)</h3>
<p>As before. The forecourt's walls become sheer slabs with riveted iron bolted over them, and the arch becomes one block. The siege guns sit on steel carriages, and the flag is bound into a bundle. Cael's sheet is your template with the new Cael. The city (R05) and the ship (R07) are kept unless you say otherwise.</p></div>
<div class="q"><h3>Now up for your go: R13, the forecourt with heavy guns (0.75)</h3>
<p>The forecourt came back right this time: the plain arch, the lantern and the bound green flag. But its two guns are old cannon on wooden wheels. As you chose, one edit of that picture swaps them for two wrecked heavy guns of Mad Max make: riveted iron barrels on low steel carriages with iron wheels, one tipped over. Everything else is kept. Both beats use the forecourt.</p></div>
<div class="q"><h3>Now up for your go: TX, the clash from above (8 s, 480p, 8 credits)</h3>
<p>The model has never made two armies of thousands meeting, seen from above, so it gets 8 seconds before 180 credits go on the beats. The camera drifts down over the war still as the fronts run at each other and meet at about 4 seconds. Rifle volleys and heavy guns fire with flash and smoke, fire arcs fall, and flame lances spurt at the meeting. It shows whether the crowds move as men or melt, whether they really collide, and whether the gunfire and the arcs read as flash, smoke and molten glass rather than beams. If it fails, the clash is cut down or seen lower and nearer.</p></div>
</div>

<h2 class="sec">Your direction, in the cut</h2>
<ul class="rules">
<li><b>Troy burning:</b> Cael is never triumphant. He stands still while Solforiz burns beyond his shoulder, then we see his face close, with nothing moving in it but the firelight. Reviews of <i>The Odyssey</i> describe Odysseus watching Troy with that horrified complicity.</li>
<li><b>Your song as the film's voice:</b> it rises under the picture and isn't cut to the beat. It stops on its own drop at 1:16, the moment the captain speaks.</li>
<li><b>Scale, haze, machinery, a still camera:</b> every wide has layers of haze. The Crown and the fleet are dark, monolithic iron, and people stay small.</li>
<li><b>Formations and banners:</b> Solforiz's green banners burn on every terrace. Aethelgard's army stands small in the blue hour with its banners bound, and the film ends as they open down the line.</li>
<li><b>Night, then the blue hour, from your reel:</b> Beat 1 burns at night under a crescent moon, cold blue haze against fire. After the fall the night thins to the blue hour before sunrise, with a pale band at the horizon and no sun, so the crimson banners are the only red.</li>
<li><b>Solforiz is Mad Max and Dune, not medieval:</b> Dogan Ural's few colossal plain monoliths carved from the mountain, wearing rusted salvaged iron. Aethelgard is an industrial army in greatcoats and flat black plate.</li>
<li><b>The beauty of destruction:</b> fire blooms inside the dust of the fall. Embers rise, then fall like snow on the survivors.</li>
<li>No prompt names a film. The last wide is taken from a mound of rubble behind the army, not from the air.</li>
</ul>

<h2 class="sec">Decided</h2>
<div class="decide">
<div class="q"><h3>The green: Solforiz</h3>
<div class="opt"><i style="background:#2A7A50"></i><div><b>Solforiz glass-green:</b> its long banners down the terraces and on the Crown, which burn and fall with the city. Liora wears it as a signal keeper's sash, and a green signal flag hangs furled in her arch. Under the violet ward, her sash is the last green standing. The lantern is plain glass with an amber flame.</div>
<i style="background:#4F8A78"></i><div><b>If you'd rather have Kwind-09:</b> verdigris on the ships' iron. I'd only change the fleet prompts.</div></div></div>
<div class="q"><h3>The music: your song, to 1:16</h3>
<p>The opening verse runs from 0:00 to 0:24. It then cuts straight to the build, on a section boundary and on the beat, and runs through the peak to the song's own drop at 1:16, where it stops. The second verse, the male voice, is left out. I measured the join but couldn't hear it, so please listen to 0:24 in the file I sent.</p></div>
<div class="q"><h3>The song: yours, as it is</h3>
<p>You've said you're good with “L'Échiquier de Sang”, so it isn't remade.</p></div>
<div class="q"><h3>The captain's line: yours</h3>
<p>“We started this. Let's end this.” replaces the Fifth Draft's line at this point. Cael answers: “Raise the banners.”</p></div>
</div>

<h2 class="sec">Still to decide, after the stills</h2>
<div class="decide">
<div class="q"><h3>Resolution of the two beats</h3>
<p><b>720p, recommended:</b> 90 credits a beat. The judges watch the picture, and it leaves room for three or four retakes. <b>480p:</b> 45 a beat, your standing rule for takes, but softer on a big screen. 1080p is left out, as your rule says.</p></div>
<div class="q"><h3>Credit on screen</h3>
<p>Proposed: "A FILM BY OSITA MILES" under the title and nothing else, because 90 s leaves no room for a crawl.</p></div>
</div>

<h2 class="sec" id="cut">The cut</h2>
<div class="strip" id="strip" role="img" aria-label="The 90-second cut: Beat 1 from 0:00 to 0:44 in seven shots, Beat 2 from 0:44 to 1:26.5 in eight shots, title to 1:30. The song runs from the start to 1:16. The three hand frames are underlined."></div>
<div class="song" aria-hidden="true"><i style="left:0.78%;width:83.53%"></i><b style="left:27.03%"></b></div>
<div class="beats" id="beats"></div>
<div class="ticks"><span style="left:0">0:00</span><span style="left:48.9%">0:44</span><span class="mid" style="left:84.4%">1:16</span><span style="right:0">1:30</span></div>
<p class="note">The underlined shots are the three hand frames. The thin bar under the strip is your song, from the first salvo to 1:16, with the join marked at 0:24. Each shot is coloured by its key: gun-flash amber, fire, night slate, Solforiz green, the blue hour, ward violet and the crimson banners.</p>
<div id="shots"></div>

<h2 class="sec">Cost</h2>
<table id="cost"><thead><tr><th>Step</th><th>What</th><th class="n">Credits</th></tr></thead><tbody></tbody></table>
<p class="note">Quoted by Higgsfield on 12 December: the stills on Nano Banana 3 at 2k, the beats at 720p. At 480p the two beats cost 90 in all. Balance: 591.33, after 14 credits on the first stills, 5.25 on the second, 2.25 on the environments again and 0.75 on the city's fourth pass. Steps already made are marked and left out of the total. Everything is filed in your Higgsfield project Runtime Hackathon.</p>

<h2 class="sec">The prompts, in order</h2>
<div class="steps" id="steps"></div>

<h2 class="sec">After it is made</h2>
<div class="after"><ol>
<li>I lay your song under the two beats, with the takes' own effects low beneath it, then the subtitle and the title. I send you the finished 90 s file, checked for length, loudness and the green.</li>
<li>You post it publicly on X from your account.</li>
<li>On Higgsfield, you open the RUN:TIME contest, create its project, paste the X link and submit, before 12:00 UTC on 13 December.</li>
</ol></div>
<p class="foot">Built from <code>ai-film/crownfall-runtime/</code> by <code>tools/approval_sheet.py</code>. Ticks are kept in this browser only.</p>
</div></div>

<script id="data" type="application/json">__DATA__</script>
<script>
{
const {steps: DATA, shots: SHOTS} = JSON.parse(document.getElementById('data').textContent);
const COL = {slate:'#2B3640', amber:'#9a5a22', fire:'#b4541c', green:'#2A7A50', sky:'#3b5a78', violet:'#7C4DF0', red:'#5e0f14', black:'#000'};
const HAND = new Set(['B1-1','B2-5','B2-7']);
function el(tag, cls, text){const e=document.createElement(tag); if(cls) e.className=cls; if(text!=null) e.textContent=text; return e;}
const deadline = Date.UTC(2026, 11, 13, 12, 0, 0);
function tick(){
  const ms = deadline - Date.now(), left = document.getElementById('left');
  if (ms <= 0) { left.textContent = 'Entries are closed'; return; }
  const h = Math.floor(ms / 3600000), m = Math.floor(ms % 3600000 / 60000);
  left.textContent = h + ' h ' + String(m).padStart(2, '0') + ' min left';
}
tick(); setInterval(tick, 30000);
const strip = document.getElementById('strip'), shots = document.getElementById('shots');
let t = 0;
const fmt = s => { const r = Math.round(s * 10) / 10, m = Math.floor(r / 60), x = Math.round((r - m * 60) * 10) / 10;
  return m + ':' + (x % 1 ? x.toFixed(1).padStart(4, '0') : String(x).padStart(2, '0')); };
SHOTS.forEach(([b, n, name, d, col, what, heard]) => {
  const s = el('div', 'seg' + (HAND.has(b + '-' + n) ? ' hand' : ''));
  s.style.width = (d / 90 * 100) + '%'; s.style.background = COL[col];
  s.appendChild(el('span', null, b === 'T' ? 'T' : String(n))); strip.appendChild(s);
  const row = el('div', 'shot');
  row.appendChild(el('div', 'tc', fmt(t)));
  const body = el('div'); const nm = el('div', 'nm');
  const sw = el('span', 'sw'); sw.style.background = COL[col]; nm.appendChild(sw);
  nm.appendChild(document.createTextNode((b === 'T' ? '' : b + '.' + n + '  ') + name + (HAND.has(b + '-' + n) ? ' (hand frame)' : '')));
  body.appendChild(nm); body.appendChild(el('div', null, what)); if (heard) body.appendChild(el('div', 'hd', heard)); row.appendChild(body); shots.appendChild(row);
  t += d;
});
const beats = document.getElementById('beats');
[['B1','Beat 1 · Troy burns',44],['B2','Beat 2 · the fleet',42.5],['','Title',3.5]].forEach(([c,l,d]) => {
  const a = el(c ? 'a' : 'span', null, l); if (c) a.href = '#' + c;
  a.style.width = (d / 90 * 100) + '%'; beats.appendChild(a);
});
const cost = document.querySelector('#cost tbody'); let total = 0;
DATA.forEach(p => { const r = el('tr'); r.appendChild(el('td', null, p.code)); r.appendChild(el('td', null, p.title));
  r.appendChild(el('td', 'n', p.made ? 'made' : String(p.credits))); cost.appendChild(r); if (!p.made) total += p.credits; });
const tr = el('tr'); tr.appendChild(el('td')); tr.appendChild(el('td', null, 'Still to spend, one take each')); const tt = el('td', 'n'); tt.appendChild(el('b', null, String(Math.round(total * 100) / 100))); tr.appendChild(tt); cost.appendChild(tr);
const store = {get(k){try{return localStorage.getItem(k)}catch(e){return null}}, set(k,v){try{localStorage.setItem(k,v)}catch(e){}}};
const KIND = {still:'Reference still', test:'Video test', beat:'Video beat'};
function list(title, arr, ordered){
  const box = el('div'); if (title) box.appendChild(el('h3', null, title));
  const l = el(ordered ? 'ol' : 'ul');
  (arr.length ? arr : ['none']).forEach(x => l.appendChild(el('li', null, x)));
  box.appendChild(l); return box;
}
async function copy(text, btn){
  let ok = false;
  try { await navigator.clipboard.writeText(text); ok = true; } catch (e) {
    const ta = document.createElement('textarea'); ta.value = text; ta.setAttribute('readonly','');
    ta.style.position='fixed'; ta.style.opacity='0'; document.body.appendChild(ta); ta.select();
    try { ok = document.execCommand('copy'); } catch (e2) { ok = false; }
    ta.remove();
  }
  btn.textContent = ok ? 'Copied' : 'Select the text below'; btn.classList.toggle('ok', ok);
  setTimeout(() => { btn.textContent = 'Copy prompt'; btn.classList.remove('ok'); }, 2200);
  if (!ok) { const pre = btn.closest('.card').querySelector('pre'); pre.closest('details').open = true;
    const r = document.createRange(); r.selectNodeContents(pre); const s = getSelection(); s.removeAllRanges(); s.addRange(r); }
}
const steps = document.getElementById('steps');
DATA.forEach((p, i) => {
  const c = el('section', 'card'); c.id = p.code;
  const h = el('div', 'head');
  h.appendChild(el('div', 'num', p.code));
  const tt = el('div'); tt.appendChild(el('h2', null, p.title));
  tt.appendChild(el('div', 'meta', KIND[p.kind] + ' · ' + p.credits + ' credits')); h.appendChild(tt);
  const lab = el('label', 'done'); const cb = document.createElement('input'); cb.type = 'checkbox';
  cb.checked = p.made ? store.get('kok-done-' + p.code) !== '0' : store.get('kok-done-' + p.code) === '1'; cb.addEventListener('change', () => store.set('kok-done-' + p.code, cb.checked ? '1' : '0'));
  lab.appendChild(cb); lab.appendChild(document.createTextNode('made')); h.appendChild(lab);
  c.appendChild(h);
  if (!p.prompt) { c.appendChild(el('p', 'missing', p.hold || 'This package is still being written.')); steps.appendChild(c); return; }
  if (p.made) c.appendChild(el('p', 'made', p.made));
  if (p.why) c.appendChild(el('p', 'meta', p.why));
  const cols = el('div', 'cols');
  cols.appendChild(list('References, in this order', p.refs, true));
  cols.appendChild(list('Settings', p.settings));
  c.appendChild(cols);
  if (p.look.length) { const lk = el('details'); lk.appendChild(el('summary', null, 'What to check when it comes back')); const cl = el('div','cols'); cl.appendChild(list('', p.look)); lk.appendChild(cl); c.appendChild(lk); }
  const bar = el('div', 'copybar'); const b = el('button', null, 'Copy prompt'); b.type = 'button';
  b.addEventListener('click', () => copy(p.prompt, b)); bar.appendChild(b);
  bar.appendChild(el('span', 'chars', p.chars.toLocaleString('en-GB') + ' characters')); c.appendChild(bar);
  const d = el('details'); d.appendChild(el('summary', null, 'Show the whole prompt')); d.appendChild(el('pre', null, p.prompt)); c.appendChild(d);
  steps.appendChild(c);
});
}
</script>
"""


def main():
    out = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "out/sheet/index.html"
    data = []
    for code, rel, kind, credits in STEPS:
        pkg = sheet.package(code, rel, kind)
        if pkg is None:
            pkg = {"code": code, "kind": kind, "title": rel.split("/")[-1], "refs": [], "settings": [],
                   "look": [], "prompt": "", "chars": 0}
        pkg["title"] = re.sub(r"^.*?·\s*(?:R\d\d|TX|B\d)\s*·\s*", "", pkg["title"])
        pkg["title"] = re.split(r"\s*·\s*beat\b", pkg["title"], flags=re.I)[0]
        pkg["credits"] = credits
        doc = (ROOT / rel).read_text() if (ROOT / rel).exists() else ""
        para = [b for b in doc.split("\n\n")[1:3] if b.strip() and not b.startswith(("#", "-", "Choices"))]
        pkg["why"] = sheet.clean(" ".join(para[0].split())) if para else ""
        if code in HOLD:
            pkg["prompt"], pkg["hold"] = "", HOLD[code]
        if code in DONE:
            pkg["made"] = DONE[code]
        data.append(pkg)
    blob = json.dumps({"steps": data, "shots": SHOTS}, ensure_ascii=False).replace("</", "<\\/")
    assert sum(s[3] for s in SHOTS) == 90, sum(s[3] for s in SHOTS)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(PAGE.replace("__DATA__", blob))
    for p in data:
        print(f"{p['code']:4} {p['chars']:6} chars  refs {len(p['refs'])}  {p['credits']:5} cr  {p['title'][:60]}")
    print(out, out.stat().st_size, "bytes")


if __name__ == "__main__":
    main()
