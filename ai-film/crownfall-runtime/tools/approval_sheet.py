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
    ("R14", "prompts/refs/R14_forecourt_at_night.md", "still", 0.75),
    ("R15", "prompts/refs/R15_the_first_ship_sheet.md", "still", 0.75),
    ("TX", "prompts/TX_the-clash.md", "test", 8),
    ("TX2", "prompts/TX2_witness-experience-understand.md", "test", 21),
    ("G1", "prompts/G1_B1-1_cael-alone.md", "shot", 10),
    ("G2", "prompts/G2_B1-2_the-war-from-above.md", "shot", 12),
    ("G3", "prompts/G3_B1-3_into-the-war.md", "shot", 10),
    ("G4", "prompts/G4_B1-4-8_the-war-from-the-ground.md", "beat", 60),
    ("G5", "prompts/G5_B2-2_the-ruin-then-the-world.md", "shot", 20),
    ("G6", "prompts/G6_B2_the-fleet.md", "beat", 70),
    ("G5R", "prompts/G5R_B2-2_the-ruin-then-the-world_retake.md", "shot", 20),
]

# Packages shown but not yet up for approval.
HOLD = {"R08": "Left out under the deadline unless you want it: the beats can take Cael's face from R01 itself.",
        "R09": "Left out under the deadline unless you want it: the beats can take Liora's face from R02 itself."}

# Steps already made and kept: shown, marked made, not counted in what is left to spend.
DONE = {"R03": "Made 12 December on Nano Banana 3 (job 0bec4227) and kept for his face: the boy is among the last civilians.",
        "R02": "Made 12 December, new look (job 2985b8cd), and kept: her face held, the ceramic breast-piece, the long green stole, a warm low sun.",
        "R06": "Made 12 December, new look (job 79f43fbe), and kept for the ward in Beat 2, at dawn: the block arch with its round opening, the stair, the lamp, the bound flag.",
        "R07": "Made 12 December, new look (job 8fbc0fd8), and kept: the upside-down stepped temple with silver hoops and a lens in its keel.",
        "R10": "Made 12 December, new look (job c5dc3ba2), and kept: pale ceramic masks, hoods, green stoles, flame lance, curved blades.",
        "R11": "Made 12 December, new look (job 2c7d41e6), but no longer a reference: it shows the fleet over the ruin, which your notes on the previs ruled out. The fleet is now seen from orbit (G5) and far off along the horizon (G6).",
        "R01": "Made 12 December, second pass of the new look (job a0c3dca4), and kept: his face held; one sculpted black shell, a high collar, the crimson train across the stone, a low sun from the left.",
        "R04": "Made 12 December, second pass of the new look (job 9f3be15c), and kept for the faces and robes. Still short: the soldier wears a knight's great helm and carries a bolt-action rifle; the video prompts will write them right.",
        "R05": "Made 12 December, relit for night (job c8e1e94b), and kept: the same city under a crescent moon, the terraces burning, the Crown black against the cloud.",
        "R12": "Made 12 December, relit for night (job b44d1a79). It came back looking like dusk, so I graded it to night for free (tools/night_grade.py); the graded still is TX's reference.",
        "TX": "Made 12 December on HappyWan, 8 s at 480p (job a155ebd3), 8 credits. It passes: separate men, the lane closing, flash and smoke, arcs bursting, a cold blue night. It can stand in the cut as Beat 1's third shot.",
        "TX2": "Made 12 December on HappyWan, 21 s at 480p (job 985a81a6), 21 credits. It passes on what it was for: five separate shots cut exactly at 4, 7, 12 and 17 s, night in all of them, depth at ground level, a five-fingered hand. Four things to carry into the beats: Aethelgard's soldiers follow their still (crested helmets, wooden rifles), not the words; the held wide is the city still copied; the hand shot is over his shoulder and drifts instead of trembling; the arcs still carry smoke trails.",
        "G1": "Made 13 December (job 1fa81510), 10 credits. Passes; in the film, 0:00 to 0:05.",
        "G2": "Made 13 December (job 6c4ad5d9), 12 credits. Passes; in the film, 0:05 to 0:11.",
        "G3": "Made 13 December (job e41aacee), 10 credits. It came back as a near copy of the effects reel, so I left it out of the first cut. You asked for it at 0:11 to 0:15 and it is there now.",
        "G4": "Made 13 December (job 5e7258de), 60 credits. Passes, strong; in the film, 0:15 to 0:44.",
        "G5": "Made 13 December (job 870de082), 20 credits. It was at 0:50 to 1:00 until v5. You said it is nothing like your reference, so G5R replaced it in v6.",
        "G5R": "Made 13 December on your \"Yes, make G5R\" (job f5895d68), quoted at 20 credits. It followed your video, but it kept the video's wheel-shaped station and a second craft of the video's own design. On your \"Remove that giant rim and make that ship multiple\" (\"Several ships arriving\"), I edited it for free: the station and the other craft are out, and three more of our ships follow the first in from the left, all falling away toward the world. In the film, 0:50 to 1:00 (v6). Shot 1 still shows the summit whole, with chimneys.",
        "G6": "Made 13 December (job d8b94627), 70 credits. Passes, all three lines word for word; in the film, 0:44 to 0:50 and 1:00 to 1:27.",
        "R15": "Made 13 December on your \"Sure\" (job 9bf323b3), 0.75 credits: the first ship from five sides, from R07, with mirrored bands on the faces R07 does not show and no engines, as you chose. Four views agree with R07; the straight-up view put the bands' meeting in the keel's centre and lost the lens, so I painted it out for free. That edit is G5R's ship reference, for shape only.",
        "R14": "Made 12 December, relit for night (job be6bafcb). The lamp is lit and the stair top burns, but it came back looking like dusk; graded to night for free. R06 stays for the ward at dawn.",}

# The cut as the edit uses it:
# (beat, number, name, seconds in the film as cut in v5, key colour, what happens, what is heard of the song);
# B2.3, the ward, was removed at the author's request on 13 December
FILM = 1998 / 24                # cut v5: 83.25 s
SHOTS = [
    ("B1", 1, "Cael alone", 120/24, "red", "Made on its own (G1). God's-eye view, at night: Cael walks alone up the lane between his army's black blocks, rank on rank, his crimson mantle a long red line behind him. Torches along the lane; moonlight on the helmets. An emperor's power.", "The song comes in: “33 hivers sous un ciel de verre”"),
    ("B1", 2, "The war from above", 144/24, "green", "Made on its own (G2), with the camera and the surge of your video of two armies closing. A high, steep view drifting forward along the lane: the black blocks and Solforiz's tide under green banners run at each other, meet along its whole length, and break under the arcs and the heavy guns' shells.", "“33 hivers…”, then “Où sont les enfants…”"),
    ("B1", 3, "Into the war", 95/24, "earth", "Made on its own (G3), with the camera and cuts of your effects reel. Ground level: close behind three running soldiers, a swing up to arcs of fire crossing the smoke, then a low wide where a heavy gun is struck and bursts and men run on in silhouette against the fire.", "“Où sont les enfants que la couronne a perdus”"),
    ("B1", 4, "Among them", 143/24, "earth", "Ground level, moving with Aethelgard's runners, steady: silhouettes crossing close to the lens, men in drifting smoke, explosions lighting the smoke from inside, and through it, enormous, the burning terraces and the Crown.", "“Ce masque sourit mais la porcelaine pleure”"),
    ("B1", 5, "The last salvo", 166/24, "fire", "Beyond Cael's open right hand, far up, the Crown; low in the frame, the heavy guns, barrels raised. The hand is the order: held for two seconds, it drops, and the guns fire. Fire blooms inside the ring.", "“Dans l'ombre du roi…”, then the build at 0:24"),
    ("B1", 6, "The city burns", 120/24, "fire", "Over Cael's still shoulder, symmetric, at night: the whole capital burning tier on tier up to the Crown, its long green banners burning and falling.", "The build"),
    ("B1", 7, "The last of them", 120/24, "green", "Liora, her green stole streaming, brings the last civilians down the great stair to the arch, the boy at her robe, through falling ash.", "The build"),
    ("B1", 8, "The fall", 155/24, "sand", "Held extreme wide: the Crown and the upper terraces slide down in fire and dust, the green banners with them. Below, the fighting goes on, small. The night begins to thin.", "The build"),
    ("B2", 1, "They turn", 144/24, "sky", "Dawn, a still wide of the wrecked field facing the ruin: a low sun through the smoke, the last tired fighting. A low hum rolls over the plain; blades stop; one by one both armies turn away from the ruin and look up, far past us. The captain turns last.", "The peak: “…born in the cinders and rain”"),
    ("B2", 2, "The ruined kingdom, then the world", 240/24, "sky", "Made on its own (G5), with the two camera moves of your third video. Four seconds: a slow push past a torn green banner and soldiers' helmets toward the ruin, its summit gone. Hard cut. Six seconds: the world from orbit at dawn, one vast ship in the foreground and hundreds beyond; the leading ships sink toward the surface, one far ahead of the rest.", "“We gave you our marrow…” · “Just to buy one more dawn…”"),
    ("B2", 4, "His face", 96/24, "earth", "Close, in the low sun: pores, dust, the set jaw. Nothing moves but his eyes.", "“…when the both of us fade”"),
    ("B2", 5, "The shaking hand", 119/24, "sky", "Extreme close-up, almost still: his open hand hanging at his side, trembling, the bandage soaked near-black. Beyond it, far across the plain: the fleet along the whole horizon.", "The peak, to the drop"),
    ("B2", 6, "The captain", 58/24, "sky", "Over Cael's shoulder, the captain: “We started this. Let's end this.”", "The song stops"),
    ("B2", 7, "The closed hand", 41/24, "sky", "He forces the hand shut. “Raise the banners.”", "No music"),
    ("B2", 8, "The banners", 171/24, "red", "Symmetric, down the line, looking away from the ruin toward the fleet: Aethelgard's own bound banners open, enormous blood-red silk, a field of red facing a horizon full of ships. “Vael-bryna!” (Burn the sky!) Not every man takes it up; Cael does not turn.", "No music: the cry, cloth, wind"),
    ("T", 0, "Title", 66/24, "black", "CROWNFALL: KING OF KINGS.", ""),
]

PAGE = r"""<title>King of Kings approval</title>
<meta name="claude:search" content="Approval page for an 83-second contest cut of the short film Crownfall: King of Kings, made with HappyWan on Higgsfield for the RUN:TIME hackathon: the contest rules and deadline, what is decided (the green, the song, the captain's line) and what is left to the author (the song and the contest rule, the resolution, the title credit), the cut as a timeline strip with its shot list, the credit cost, and every image and video prompt with references, settings, checks and a copy button. Like a call sheet or a production prompt book.">
<meta name="claude:viewport-fit-sides" content="cover">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link href="https://fonts.googleapis.com/css2?family=Cormorant+Garamond:wght@500;600&family=Inter:wght@400;500;600&display=swap" rel="stylesheet">
<style>
/* VOICE an approval package the author reads on a phone under a 22-hour deadline: decide, then go
   IDEA the film's own call sheet: bone on charcoal like its title cards, colour only where the film puts it
   PICTURE the cut as a strip at true time scale, each shot in its rationed colour, the three hand frames marked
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
<p class="lede">The RUN:TIME cut, as a musical: 83 seconds. Your song carries six HappyWan generations from the first shot to the captain's line, and stops dead at its own drop at 1:09. The ending plays in its own sound, then a title. All six have run; anything further waits for your go.</p>
<div class="deadline"><b id="left">Deadline</b><span>13 December 2026, 12:00 UTC (1:00 pm in Lagos)</span></div>
<ul class="rules">
<li>One video, 45–90 s, horizontal or square. This one is 83.25 s at 21:9.</li>
<li>Higgsfield models only; music, voices and dialogue AI-generated. You have said your song stays.</li>
<li>A green colour somewhere in the film.</li>
<li>Posted publicly on X by you, kept public until results; the X link submitted in a Higgsfield contest project.</li>
</ul>

<h2 class="sec">Now: Monumental Mythological Realism</h2>
<p class="lede"><b>The film is cut and with you: v6, 83 seconds.</b> All six generations ran on 13 December for the quoted 182 credits, and the retake G5R ran on your "Yes, make G5R" (quoted at 20). <b>0:50 to 1:00 is now G5R,</b> edited for free on your "Remove that giant rim and make that ship multiple": the station is gone, and four of our ships sweep in from the left and fall away toward the world. <b>The ward shot is out,</b> as you asked ("Pls remove 1:00 to 1:06"). Your song loses its French line there, so it still stops dead on the captain at 1:09. That join, at 1:02, is measured, not heard, so please listen to it. <b>0:11 to 0:15 is your G3 take,</b> as you asked; it is a near copy of the effects reel, and that is the risk you are taking with it. The cry came four seconds late in G6, so the ending is trimmed by a few frames at three cuts and the title is 2.75 s, to keep the army's roar in the picture.</p>
<div class="decide">
<div class="q"><h3>Your notes on the previs, answered</h3>
<p><b>The fleet came from the burning city.</b> It should not: it now comes down out of the dawn sky and stands far off along the open horizon, opposite the ruin, and both armies turn from the ruin to look at it. <b>Why was his hand raised all through the shot?</b> It had no reason to be. In Beat 1 the hand is now the order: held for two seconds, it drops, and the guns fire. In Beat 2 it hangs at his side and shakes, then closes into a fist. <b>Whose banners?</b> Aethelgard's own, bound in black until the end, then opened in red to face the fleet. The previs itself was not redone.</p></div>
<div class="q"><h3>The three videos, as references</h3>
<p>Each is cut to the seconds you named and given to the model for camera and motion only; the prompts forbid its figures, machines, light and colour. The third lies on its side in your upload, so I turned it upright (my reading of "inverted") and left out its first second, which is a title card. Two carry their makers' handles, which I blurred out of the model's copies. They are other artists' work, so they stay out of the repository and off this page.</p></div>
</div>
<div class="decide">
<div class="q"><h3>The look, in one line</h3>
<p>Scale for power, composition for order, colour for meaning. Five colours, and the environment desaturated. Crimson is Aethelgard's and green is Solforiz's, and they are the only saturated colours. Skin is slightly bronze, and highlights are warm against cool shadows. It is shot as if on 65 mm film, with grain and soft highlights, not digital sharpness.</p>
<div class="opt"><i style="background:#791E17"></i><div><b>Blood red #791E17:</b> Cael's mantle, and the banners when they open</div>
<i style="background:#171713"></i><div><b>Obsidian #171713:</b> Aethelgard's armour, the deepest shadows</div>
<i style="background:#B6A58A"></i><div><b>Sandstone #B6A58A:</b> Solforiz's stone and robes</div>
<i style="background:#829498"></i><div><b>Muted sky #829498:</b> every sky, the haze, cool shadows</div>
<i style="background:#68513D"></i><div><b>Earth brown #68513D:</b> robes, leather, the plain</div>
<i style="background:#2A7A50"></i><div><b>Sacred green #2A7A50:</b> Solforiz only, deep and muted: Liora's stole, the banners, the soldiers' stoles, the bound flag</div></div></div>
<div class="q"><h3>Futuristic and ancient, in everything</h3>
<p>Ancient forms (ceremonial armour, temple lamps, spears, stoles, stepped temples) are made with impossible precision: seamless, sculpted and machined, with no rivets or bolts. Then time has worn them, with dust, chips and fading. The riveted iron, greatcoats, respirators, canvas airship envelopes and the violet are all gone. Rifles are long and carried like spears, with leaf-shaped bayonets. Heavy guns are long black barrels on disc-wheeled carriages. Gunfire is flash and white smoke.</p></div>
<div class="q"><h3>Night, then dawn</h3>
<p><b>Beat 1 at night:</b> a thin crescent moon behind smoke gives a cold blue-grey key, and the fire of the war is the warm light: burning terraces, molten-glass arcs, flame lances, muzzle flashes, embers. It is chiaroscuro, with the architecture and the formations drawn in firelight. <b>Beat 2 at dawn:</b> the night thins, and a low sun clears the horizon behind the smoke as the fleet comes out of the morning haze. The night stills take no daylight reference, because a daylight picture pulls them toward day. Each is relit from its own dawn still, so the places stay the same.</p></div>
<div class="q"><h3>Your style block, in every prompt</h3>
<p>It is in all six prompts word for word, with your avoid line after it. The night test ran with it exactly as you wrote it and stayed night, with no stray red, so the two changes I had offered are dropped.</p></div>
<div class="q"><h3>Your notes on the test, in the beats</h3>
<p><b>Witness, experience, understand.</b> Beat 1 now goes from the god's-eye view (Cael alone, then the war from above) down a new angled aerial into the smoke, to ground level among the running soldiers, and then to quieter and quieter frames: the hand, his still shoulder, the civilians, the held wide of the fall. <b>The ground-level shot</b> has depth in three layers, with explosions lighting the smoke from inside and the burning city seen through it, as the great ships are in your reference. <b>From your list:</b> uneven explosions and smoke, haze that thickens with distance, ranks that lose their order once the bombardment begins, and a composed camera that never shakes. <b>The war's night colours</b> are yours: charcoal, steel grey, smoke blue, muted green and ember orange, with Cael's mantle the one red. <b>Beat 2</b> opens on a still wide of the wrecked field, reveals the fleet on a slow upward tilt, and holds his trembling hand in an extreme close-up against the ruin and the fleet.</p></div>
<div class="q"><h3>What I changed to fit them</h3>
<p><b>"The guns turn" is no longer a shot of its own.</b> The descent took its four seconds; the heavy guns now stand low in the salvo shot, barrels raised at the Crown, and fire there. <b>The war from above now comes before the ground-level shot,</b> not after it. Say so if you want either back as it was.</p></div>
<div class="q"><h3>The stills are guides, never frames</h3>
<p>As you said: the places are spatial guides only (where things stand, the geometry, the camera's side), and no shot opens on a still or copies one. <b>My reading, for you to confirm:</b> the character stills give face, build and costume only, never their pose, framing, background or light; and the first ship's still gives its design only. For Beat 1 the character stills are night-graded copies, made here for free, so no daylight picture pulls the night toward day. The soldiers' helmet (like the head of an ancient statue) and rifle (long, seamless, a blade beneath the muzzle) are written in words, replacing what R04 shows.</p></div>
<div class="q"><h3>The night test: passes</h3>
<p>Made on HappyWan, 8 s at 480p, 8 credits: thousands of separate men, the lane closing, gunfire as flash and white smoke, arcs bursting into sparks, in a cold blue night. What was short in it is written into Beat 1: the fronts meet along the whole lane with the front ranks buckling, the arcs carry no smoke trail, and smoke lies in columns and low banks. The take stays as an alternative for Beat 1's second shot.</p></div>
<div class="q"><h3>Kept</h3>
<p>Cael (R01), Liora (R02), the boy (R03), the captain's still (R04, for the faces), the city at night (R05), the forecourt at dawn for the ward (R06), the first ship (R07), Solforiz's soldiers (R10), the fleet (R11), and the war from above and the forecourt at night, graded (R12, R14). Cael's and Liora's sheets (R08, R09) are left out under the deadline.</p></div>
</div>

<h2 class="sec">Your direction, in the cut</h2>
<ul class="rules">
<li><b>God's-eye, then the ground:</b> the film opens from directly above on Cael walking alone between his army's black blocks, his mantle a red line. The war is seen from the same height, men turned to geometry, and then from among the soldiers in the smoke.</li>
<li><b>Monumental symmetry:</b> the city on its axis, the arch and the stair, the fleet coming on in mirrored ranks, and the banners opening down the line.</li>
<li><b>Sculptural close-ups against scale:</b> his face and his trembling hand in the dawn light are cut against the burning city and the fleet. Victory looks terrifyingly beautiful.</li>
<li><b>Colour means sides:</b> crimson is Aethelgard's and green Solforiz's. Everything else is sandstone, obsidian, earth and a muted sky.</li>
<li><b>Night, then dawn:</b> the war and the fall at night, lit by moon and fire. The fleet comes at dawn, out of the morning haze, and the ward is a pillar of pale light from the keel, like light into a temple.</li>
<li><b>Troy burning:</b> Cael is never triumphant. He stands still while Solforiz burns beyond his shoulder.</li>
<li><b>Your song as the film's voice:</b> it rises under the picture and stops on its own drop at 1:09, the moment the captain speaks.</li>
<li>No prompt names a film, a director or an artist. The film list stays in the bible.</li>
</ul>

<h2 class="sec">Decided</h2>
<div class="decide">
<div class="q"><h3>The green: Solforiz's sacred green</h3>
<div class="opt"><i style="background:#2A7A50"></i><div><b>Deep and muted, Solforiz only:</b> the long banners down the terraces, which burn and fall with the city. It is also Liora's stole, a stole on every soldier, and the signal flag bound in her arch. Under the pale ward, her stole is the last green standing.</div></div></div>
<div class="q"><h3>The music: your song, to 1:09</h3>
<p>The opening verse runs from 0:00 to 0:24. It then cuts straight to the build, on a section boundary and on the beat, and runs through the peak to the song's own drop at 1:09, where it stops. The second verse, the male voice, is left out, and so, since the ward shot went, is the French line "Saurez-vous aimer un miroir friné" (a second join at 1:02, from the end of "pain" to the breath before "We'd"). I measured both joins but couldn't hear them, so please listen to 0:24 and 1:02.</p></div>
<div class="q"><h3>The song: yours, as it is</h3>
<p>You've said you're good with “L'Échiquier de Sang”, so it isn't remade.</p></div>
<div class="q"><h3>The captain's line: yours</h3>
<p>“We started this. Let's end this.” replaces the Fifth Draft's line at this point. Cael answers: “Raise the banners.”</p></div>
</div>

<h2 class="sec">Still to decide</h2>
<div class="decide">
<div class="q"><h3>Resolution</h3>
<p><b>720p, as run:</b> 182 credits for the six, which left 361.58. The retake G5R is quoted at 720p too. The judges watch the picture. <b>480p:</b> about half (not quoted for this plan), your standing rule for takes, but softer on a big screen. 1080p is left out, as your rule says.</p></div>
<div class="q"><h3>Credit on screen</h3>
<p>Proposed: "A FILM BY OSITA MILES" under the title and nothing else, because the film has no room for a crawl.</p></div>
</div>

<h2 class="sec" id="cut">The cut</h2>
<div class="strip" id="strip" role="img" aria-label="The 83-second cut: Beat 1 from 0:00 to 0:44 in eight shots, Beat 2 from 0:44 to 1:20.5 in seven shots, title to 1:23. The song runs from the start to 1:09. The three hand frames are underlined."></div>
<div class="song" aria-hidden="true"><i style="left:0.84%;width:82.20%"></i><b style="left:29.23%"></b><b style="left:74.56%"></b></div>
<div class="beats" id="beats"></div>
<div class="ticks"><span style="left:0">0:00</span><span style="left:53.2%">0:44</span><span class="mid" style="left:83.2%">1:09</span><span style="right:0">1:23</span></div>
<p class="note">The underlined shots are the three hand frames. The thin bar under the strip is your song, from the start to 1:09, with its two joins marked at 0:24 and 1:02. B2.3, the ward, is cut, as you asked. Each shot is coloured by its key: crimson, earth, Solforiz green, fire, sandstone dust and the muted sky.</p>
<div id="shots"></div>

<h2 class="sec">Cost</h2>
<table id="cost"><thead><tr><th>Step</th><th>What</th><th class="n">Credits</th></tr></thead><tbody></tbody></table>
<p class="note">The six generations were quoted by Higgsfield on 12 December at 22:20 UTC with their exact prompts and references, at 720p, 21:9, sound on, one take each: 10, 12, 10, 60, 20 and 70 credits, 182 in all. A video reference added nothing to the price. Balance before: 543.58, after 8 on the night test and 21 on the second. On 13 December the quotes were renewed at the same prices and all six were run: 182 charged, balance 361.58. The retake G5R was quoted on 13 December at 04:23 UTC: 20 credits, which would leave 341.58. 480p was not quoted for this plan; it has been half. A quote is not always what the balance falls by, so the balance is read before and after each run.</p>

<h2 class="sec">The prompts, in order</h2>
<div class="steps" id="steps"></div>

<h2 class="sec">After it is made</h2>
<div class="after"><ol>
<li>I cut the six takes to the clock above and lay your song under them, with the takes' own effects low beneath it, then the subtitle and the title. I send you the finished file, checked for length, loudness and the green.</li>
<li>You post it publicly on X from your account.</li>
<li>On Higgsfield, you open the RUN:TIME contest, create its project, paste the X link and submit, before 12:00 UTC on 13 December.</li>
</ol></div>
<p class="foot">Built from <code>ai-film/crownfall-runtime/</code> by <code>tools/approval_sheet.py</code>. Ticks are kept in this browser only.</p>
</div></div>

<script id="data" type="application/json">__DATA__</script>
<script>
{
const {steps: DATA, shots: SHOTS, film: FILM} = JSON.parse(document.getElementById('data').textContent);
const COL = {red:'#791E17', earth:'#68513D', sand:'#8a7b62', fire:'#b4541c', green:'#2A7A50', sky:'#5d6f73', white:'#9aa3a0', black:'#171713'};
const HAND = new Set(['B1-5','B2-5','B2-7']);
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
  s.style.width = (d / FILM * 100) + '%'; s.style.background = COL[col];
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
const SUM = {}; SHOTS.forEach(([b, , , d]) => { SUM[b] = (SUM[b] || 0) + d; });
[['G1','Beat 1 · the war, at night',SUM.B1],['G5','Beat 2 · the fleet, at dawn',SUM.B2],['','Title',SUM.T]].forEach(([c,l,d]) => {
  const a = el(c ? 'a' : 'span', null, l); if (c) a.href = '#' + c;
  a.style.width = (d / FILM * 100) + '%'; beats.appendChild(a);
});
const cost = document.querySelector('#cost tbody'); let total = 0;
DATA.forEach(p => { const r = el('tr'); r.appendChild(el('td', null, p.code)); r.appendChild(el('td', null, p.title));
  r.appendChild(el('td', 'n', p.made ? 'made' : String(p.credits))); cost.appendChild(r); if (!p.made) total += p.credits; });
const tr = el('tr'); tr.appendChild(el('td')); tr.appendChild(el('td', null, 'Still to spend, one take each')); const tt = el('td', 'n'); tt.appendChild(el('b', null, String(Math.round(total * 100) / 100))); tr.appendChild(tt); cost.appendChild(tr);
const store = {get(k){try{return localStorage.getItem(k)}catch(e){return null}}, set(k,v){try{localStorage.setItem(k,v)}catch(e){}}};
const KIND = {still:'Reference still', test:'Video test', shot:'One shot, on its own', beat:'One take of several shots'};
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
        pkg["title"] = re.sub(r"^.*?·\s*(?:R\d\d|TX\d?|G\dR?)\s*·\s*", "", pkg["title"])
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
    blob = json.dumps({"steps": data, "shots": SHOTS, "film": FILM}, ensure_ascii=False).replace("</", "<\\/")
    assert abs(sum(s[3] for s in SHOTS) - FILM) < 1e-6, sum(s[3] for s in SHOTS)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(PAGE.replace("__DATA__", blob))
    for p in data:
        print(f"{p['code']:4} {p['chars']:6} chars  refs {len(p['refs'])}  {p['credits']:5} cr  {p['title'][:60]}")
    print(out, out.stat().st_size, "bytes")


if __name__ == "__main__":
    main()
