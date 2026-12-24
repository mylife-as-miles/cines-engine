from pathlib import Path
R = Path('/home/user/cines-engine/ai-film/princes-without-kingdoms')

def sub(path, old, new):
    p = R / path; t = p.read_text()
    assert t.count(old) == 1, (path, old[:60], t.count(old))
    p.write_text(t.replace(old, new))

OLD_STATUS = "Not made. The go of 15 December was interrupted before any still was sent, and the view has changed since, so it waits for a new go."
def status(job):
    return ("Made 15 December on the author's go (\"Yeah generate the environment\", then \"Pls generate the environments... "
            "We don't have time...\"): one take, job `" + job + "`, 0.75 credits, 3061×1312. The prompt went exactly as written "
            "below; the service reported the same character count and fingerprint as this file's. How it came back is in the "
            "take log. The author has not yet said whether to keep it.")

TAKES = {
 'korvenia': ('38373a05-1980-4c9e-85a7-5fd0b8118706', [
  "**Take 1, 15 December.** Job `38373a05-1980-4c9e-85a7-5fd0b8118706`, Nano Banana 3, 2k, 21:9, thinking high, no references, 0.75 credits. File `out/refs/env/ENV_korvenia.png` (not committed).",
  "**In front of what:** it passes. The chair is near and dark at the left edge and cut by the frame, then the lamp and the horn, then the floor, then the window, all seen at an angle. It does not look like a stage.",
  "**The light:** two sources as written, lamp gold at the table and the eclipse outside, with a few pinpoint lamps on the terraces.",
  "**Where it differs from the prompt:** almost the whole circle is in frame, cut only by the top edge, where the prompt asked for its lower curve running out of the top and the right. The eclipse's ring reads white with a faint violet glow, and the violet on the floor is faint. A plain door has appeared in the back wall.",
  "**How it looks:** beautiful, and real in scale. It reads as ancient more than as futuristic.",
  "**My verdict:** usable as the room's master. The author decides.",
 ]),
 'solforiz': ('a9a796c1-66b6-4935-8b32-b86fbc4cdbdb', [
  "**Take 1, 15 December.** Job `a9a796c1-66b6-4935-8b32-b86fbc4cdbdb`, Nano Banana 3, 2k, 21:9, thinking high, no references, 0.75 credits. File `out/refs/env/ENV_solforiz.png` (not committed).",
  "**In front of what:** it passes. The table and the stool are near at the extreme right and cut by the frame, then the empty boards, then the curtain at an angle, then the gap in the left third.",
  "**The light:** six flame lamps one above another on the post, and footlights along the stage edge. No electric bulbs.",
  "**Where it differs from the prompt:** the rock wall and the table at the right are lit more than those flames explain, by a soft light with no source the audience could name. There is little smoke haze. A door at the far end and ropes on a rail are the model's additions.",
  "**How it looks:** a real backstage, with depth. The red is rich and the floor reads as worn boards.",
  "**My verdict:** usable as the room's master. In the first frames the right side must be written darker.",
 ]),
 'aethelgard': ('0010299e-74d1-4624-92b6-93960b1951ad', [
  "**Take 1, 15 December.** Job `0010299e-74d1-4624-92b6-93960b1951ad`, Nano Banana 3, 2k, 21:9, thinking high, no references, 0.75 credits. File `out/refs/env/ENV_aethelgard.png` (not committed).",
  "**In front of what:** it passes. A sheet of smoked glass is near at the right edge, then the table, the crown on blue wool and the stone chair, then the path of light as a long diagonal, then the fins, then the slot and the door far off in the left third.",
  "**The light:** one cold source through the slot. No fire, no warmth.",
  "**Where it differs from the prompt:** the slot is wider than a blade and shows a snow mountain and sky. The near glass carries no readable reflection of the light. A dark strip lies on the floor in the foreground with no reason to be there. Thin copper lines are inlaid in the floor.",
  "**How it looks:** the strongest of the four for \"futuristic and ancient\": cut black stone, glass, one light.",
  "**My verdict:** usable as the room's master. Cael's displaced reflection will have to be asked for in the close-ups themselves.",
 ]),
 'kwind15': ('19b7f76c-dc24-4dd2-ab6e-0297af068b70', [
  "**Take 1, 15 December.** Job `19b7f76c-dc24-4dd2-ab6e-0297af068b70`, Nano Banana 3, 2k, 21:9, thinking high, no references, 0.75 credits. File `out/refs/env/ENV_kwind15.png` (not committed).",
  "**In front of what:** it fails the test set above. The desk came back about a fifth of the frame's width, not a third, seen from further back and from above a seated eye, square-on and centred: a stage seen from the stalls.",
  "**The room itself is right:** the dark panel under the desk, the wet riveted floor, steam at two drains, the copper lattice filling the frame, the cot, the coat by the hatch, the mug, the key, the microphone and the unlit amber lamp.",
  "**The light:** the green glass is the only thing lit, but a dim grey light with no source lies on the lattice and the floor.",
  "**Where it differs from the prompt:** the stool came back as a swivel chair with a small backrest.",
  "**Free fix, made:** a centre crop, 2040×874, `out/refs/env/ENV_kwind15_crop.png`, puts the desk at a third of the frame's width as the prompt asked. The camera's height stays as it came.",
  "**My verdict:** keep it as a map of the room and use the crop where a nearer view is wanted. A paid retake only if the author asks for one.",
 ]),
}
for stem, (job, bullets) in TAKES.items():
    f = f'prompts/refs/ENV_{stem}.md'
    sub(f, OLD_STATUS, status(job))
    sub(f, "## Take log\n\nNone yet.", "## Take log\n\n" + "\n".join("- " + b for b in bullets))

D = 'design/DECISIONS.md'
TIP_ROW_END = "Untried by us until the first short draft. |\n"
sub(D, TIP_ROW_END, TIP_ROW_END +
 "| 15 December | \"Yeah generate the environment\", then, while the prompts were being sent, \"Pls generate the environments... We don't have time...\" | The go for the four environment stills as re-staged after the StillsLab study. Carried out: one take each on Nano Banana 3, 2k, 21:9, no references, the prompts sent byte for byte as committed. Jobs `38373a05-1980-4c9e-85a7-5fd0b8118706` (Korvenia), `a9a796c1-66b6-4935-8b32-b86fbc4cdbdb` (Solforiz), `0010299e-74d1-4624-92b6-93960b1951ad` (Aethelgard), `19b7f76c-dc24-4dd2-ab6e-0297af068b70` (KWIND-15). Quoted 3 credits, charged 3. All four were sent in one batch for speed, not one first as a test. |\n"
 "| 15 December | \"WCC #8 project... Can you change the name the the Film name!?\" | **Not done: the service refused it.** The rename to \"Crownfall: Princes Without Kingdoms\" was tried three times and each time the project tools answered \"Project not found\", though the project is listed and takes generations. It does not appear in the Cinema Studio listing, which may be why those tools cannot reach it. The author can rename it in the Higgsfield app. |\n")
sub(D, "0.75 credits each, 3 in all (quoted 15 December). Not made; they wait for a new go. |",
 "0.75 credits each, 3 in all. **Made 15 December, one take each, charged 3 as quoted.** How each came back is in its file's take log: Korvenia, Solforiz and Aethelgard pass the toy test; KWIND-15 came back further off than asked and has a free crop beside it. The author has not yet said which to keep. |")
sub(D, "182.83 after the four casting stills, which were quoted at 3 and charged 3. |",
 "182.83 after the four casting stills, which were quoted at 3 and charged 3. Later that day the balance read 382.83, which is 200 more and not of this work's doing; 379.83 after the four environment stills, quoted at 3 and charged 3. |")
sub(D, "four environment masters (3 credits, quoted 15 December)", "four environment masters (3 credits, spent)")

sub('README.md', "it moved the four cameras, so the masters wait for a new go. Nothing else has been generated.",
 "it moved the four cameras. On the author's go (\"Yeah generate the environment\") the four masters were then made, one take each, 3 credits. How each came back is in its file's take log: three pass, and KWIND-15 came back further off than asked, with a free crop beside it. The author has not yet said which to keep. Nothing else has been generated.")
sub('prompts/README.md', "Written 15 December, re-staged the same day after the study. Waits for a new go",
 "Made 15 December on the author's go, one take each, 3 credits. Each file's take log says how it came back. Waits for the author's word on which to keep")

T = 'tools/worlds_sheet.py'
sub(T, "CREDITS_EACH, BALANCE = 0.75, 182.83", "CREDITS_EACH, BALANCE = 0.75, 379.83")
sub(T, '"__H1__": "The four worlds, moved after your frames"', '"__H1__": "The four worlds, first takes"')
sub(T, "Re-staged after the StillsLab study. Nothing has been generated.", "Made on your go, one take each. Each card shows the still, then how it came back.")
sub(T, '"__COST__": f"{total:g} of {BALANCE:g} credits"', '"__COST__": f"{total:g} credits spent, {BALANCE:g} left"')
t = (R / T).read_text()
a = t.index('ASK = """<section class="ask">'); b = t.index('<section class="ask">\n<h2>One thing only you can settle</h2>')
NEW = '''ASK = """<section class="ask">
<h2>How they came back</h2>
<p>Four stills, one take each, 3 credits. The prompts went exactly as you saw them. Nothing more is spent without your word.</p>
<ul>
<li><strong>Korvenia passes.</strong> The chair near and dark, the lamp, the great window, the black sun. Almost the whole circle is in frame, where I had asked for its lower curve only. It reads as ancient more than as futuristic.</li>
<li><strong>Solforiz passes.</strong> The table and stool near at the right, the empty boards, the red curtain, six flame lamps on the post. The rock wall at the right is lit more than the flames explain.</li>
<li><strong>Aethelgard passes,</strong> and is the strongest for "futuristic and ancient". The slot of light is wider than a blade and shows a mountain. The near glass carries no reflection.</li>
<li><strong>KWIND-15 does not pass the test I set.</strong> The room is right, but the desk came back small and far, square-on, like a stage seen from the stalls, and the stool is a chair with a back. A free crop brings the desk to the size I asked for.</li>
<li><strong>What I need from you:</strong> which to keep, and whether KWIND-15 is kept with its crop or made again.</li>
</ul>
</section>
'''
(R / T).write_text(t[:a] + NEW + t[b:])
print('ok')
