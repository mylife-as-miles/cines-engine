import re
from pathlib import Path

P = Path("/home/user/cines-engine/ai-film/crownfall-runtime/tools/approval_sheet.py")
s = P.read_text()

def swap(old, new, count=1):
    global s
    assert s.count(old) == count, (old[:80], s.count(old))
    s = s.replace(old, new)

def between(start, end, new):
    global s
    i = s.index(start); j = s.index(end, i)
    s = s[:i] + new + s[j:]

# --- steps, holds, done
swap('    ("R13", "prompts/refs/R13_forecourt_heavy_guns.md", "still", 0.75),\n', '')
swap('prompts/B1_troy-burns.md', 'prompts/B1_the-war.md')

between('# Packages shown but not yet up for approval', '# The cut as the edit uses it:', '''# Packages shown but not yet up for approval.
HOLD = {"R08": "Made after the new R01, once you have seen it: your three-panel sheet of the new Cael.",
        "R09": "Made after the new R02, once you have seen it: your three-panel sheet of the new Liora.",
        "TX": "Being rewritten for dawn and the new look: the war from above, 8 s at 480p.",
        "B1": "Being rewritten for dawn and the new look: Cael alone before his army, the charge, the war from above, the last salvo, the fall.",
        "B2": "Being rewritten for dawn and the new look: the fleet out of the morning haze, the pale shaft of light, the hand, the captain, the banners."}

# Steps already made and kept: shown, marked made, not counted in what is left to spend.
DONE = {"R03": "Made 12 December on Nano Banana 3 (job 0bec4227) and kept for his face: the boy is among the last civilians."}

''')

# --- the shot list, dawn
between('SHOTS = [', 'PAGE = r"""', '''SHOTS = [
    ("B1", 1, "Cael alone", 5, "red", "From directly above at first light: Cael walks alone down the lane between his army's black blocks, rank on rank, his crimson mantle a long red line behind him. Every man's shadow falls long to the right.", "The song comes in: “33 hivers sous un ciel de verre”"),
    ("B1", 2, "The charge", 6, "earth", "Moving with the runners: Aethelgard's line in black sculpted armour charges across the dusty plain, rifles levelled like spears, a volley in flash and white smoke, the low sun through it.", "“33 hivers…”, then “Où sont les enfants…”"),
    ("B1", 3, "The war from above", 7, "green", "Straight down: the black blocks and Solforiz's pale flood under green banners meet across a narrowing lane. Arcs of molten glass fall and burst into sparks; flame lances at the meeting.", "“Où sont les enfants que la couronne a perdus”"),
    ("B1", 4, "The guns turn", 4, "earth", "The heavy guns, long black barrels on disc-wheeled carriages, swing up toward the Crown on the summit.", "“Ce masque sourit mais la porcelaine pleure”"),
    ("B1", 5, "The last salvo", 7, "fire", "Beyond Cael's open right hand, far up, the Crown. The salvo goes in; fire blooms inside the ring. His hand comes down.", "“Dans l'ombre du roi…”, then the build at 0:24"),
    ("B1", 6, "Troy burns", 5, "fire", "Over Cael's still shoulder, symmetric: the whole capital burning tier on tier up to the Crown, its long green banners burning.", "The build"),
    ("B1", 7, "The last of them", 5, "green", "Liora, her green stole streaming, brings the last civilians down the great stair to the arch, the boy at her robe, through falling ash.", "The build"),
    ("B1", 8, "The fall", 5, "sand", "Held wide: the Crown and the upper terraces slide down in fire and dust, the green banners with them. Below, the fighting goes on, small.", "The build"),
    ("B2", 1, "The shadow", 6, "sky", "A vast shadow slides across both armies; the fighting stops. The captain looks up.", "The peak: “…born in the cinders and rain”"),
    ("B2", 2, "The fleet", 10, "sky", "Out of the morning haze, the first ship, a stepped dark hull ringed in silver, larger than the gate towers; then dozens more of both kinds, in perfect order.", "“We gave you our marrow…” · “Just to buy one more dawn…”"),
    ("B2", 3, "The ward", 7, "white", "The arch gives. Liora flashes the lantern's mirror four times at the keel; a pillar of pale light falls from the ship's lens and the falling stones stop above their heads. Her green stole in the pale light.", "“Saurez-vous aimer un miroir fidèle”"),
    ("B2", 4, "His face", 4, "earth", "Close, in the low sun: pores, dust, the set jaw. Nothing moves but his eyes.", "“…when the both of us fade”"),
    ("B2", 5, "The shaking hand", 5, "sky", "His open hand, half raised, trembling, the bandage soaked near-black. Beyond it, where the Crown stood: the fleet.", "The peak, to the drop"),
    ("B2", 6, "The captain", 2.5, "sky", "Over Cael's shoulder, the captain: “We started this. Let's end this.”", "The song stops"),
    ("B2", 7, "The closed hand", 2, "sky", "He forces the hand shut. “Raise the banners.”", "No music"),
    ("B2", 8, "The banners", 6, "red", "Symmetric, down the line: the bound banners open, enormous blood-red silk flowing across the ancient stone. “Vael-bryna!” (Burn the sky!) Not every man takes it up; Cael does not turn.", "No music: the cry, cloth, wind"),
    ("T", 0, "Title", 3.5, "black", "CROWNFALL: KING OF KINGS.", ""),
]

''')

# --- the "Now" section
between('<h2 class="sec">Now: the war, the armies and the fleets</h2>', '<h2 class="sec">Your direction, in the cut</h2>', '''<h2 class="sec">Now: Monumental Mythological Realism</h2>
<p class="lede">Your new direction is written into a visual bible (<code>design/VISUAL_BIBLE.md</code>). It calls for analog film, minimalism, surreal scale, painterly and architectural frames, editorial costumes and mythological realism, in five colours, with everything futuristic and ancient at once. Your answers: Solforiz's sacred green, dawn with a low sun, every costume redone, and the ward as a pale shaft of light. Every still so far was lit at night and dressed in the old costumes, so all of them are redone, with the faces kept. Up for your go now: nine stills on Nano Banana 3, 6.75 credits. Each prompt is below with its references.</p>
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
<div class="q"><h3>Your images as references</h3>
<p>Image 8, the canyon, goes on every still for light, colour and finish. Image 14, the round hall, is for the city's concentric forms and the arch's round opening. Image 7, the crowd seen from above, is for the war from above: the geometry of ranks and a lane. The faces stay out because they resemble real actors, and the worms because they belong to another film. Image 7 is uploaded when you say go.</p></div>
<div class="q"><h3>R01 Cael · R02 Liora · R04 the captain, the standard-bearer and a soldier of the line</h3>
<p>Faces from the stills you approved. <b>Cael:</b> seamless sculpted obsidian armour with a high collar to the jaw over a black robe, and an enormous blood-red silk mantle whose train runs metres across the stone. The bandaged right forearm stays. <b>Liora:</b> a sandstone linen robe, a pale ceramic breast-piece, her mask hanging at her back, and an enormous sacred-green stole streaming behind her. <b>Your call:</b> I gave her the stole and not impossibly long hair, one impossible thing per figure. Say if you want the hair too. <b>R04</b> adds a soldier of the line, so the army has a uniform: a closed sculpted helmet with a slit of dark glass, a rifle carried like a spear and a tall shield. The banner stays bound in black, so no crimson shows until it opens.</p></div>
<div class="q"><h3>R10, Solforiz's soldiers</h3>
<p>Hooded sandstone and earth-brown robes, and smooth pale ceramic masks like ancient funerary masks with one slit of dark glass instead of gas masks. Each wears a green stole. They carry a black-glass spear, a flame lance, a cloth-wrapped rifle and curved blades, and the green banner streams many times a man's length.</p></div>
<div class="q"><h3>R05 the city · R06 the forecourt · R07 the first ship</h3>
<p>All three are framed in monumental symmetry, at first light. <b>The city:</b> causeway, gate, stair and Crown sit on one axis, with terraces carved from the mountain and green banners in pairs. The Crown becomes a plain ring of seamless dark stone with steam rising from inside. <b>The forecourt:</b> the arch is centred, the stair climbs through its round opening, and the bronze temple lamp with its mirror hangs inside. The flag is bound against the arch, and the guns are gone. <b>The first ship:</b> a colossal stepped hull ringed by three silver hoops, with a clear lens in its keel, held up by nothing, coming bow-on out of the haze over the tiny gate towers.</p></div>
<div class="q"><h3>R11 the fleet (after R07) · R12 the war from above (after R10 and R04)</h3>
<p><b>The fleet:</b> the first ship centred, and dozens of both kinds behind it in mirrored ranks, fading into the morning haze. Below them the army stands tiny. <b>The war from above:</b> straight down. Every man's dawn shadow is many times his length, so the armies become geometry: black rectangles against a pale flood with green. A lane runs between them, and the fronts meet at the centre. A volley rises in smoke puffs, molten-glass arcs fall, and flame lances flash.</p></div>
<div class="q"><h3>Next, after these</h3>
<p>Cael's and Liora's sheets (R08 and R09, 1.5 credits) come once you have seen R01 and R02. Then the 8-second test of the war from above at dawn (TX, 8 credits at 480p), and the two beats. All of them are being rewritten for dawn and the new look, around your images: Cael alone before thousands, the banners across ancient stone, the fleet out of the haze, and his trembling hand cut against the destruction.</p></div>
</div>

''')

# --- direction rules
between('<h2 class="sec">Your direction, in the cut</h2>', '<h2 class="sec">Decided</h2>', '''<h2 class="sec">Your direction, in the cut</h2>
<ul class="rules">
<li><b>God's-eye:</b> the film opens from directly above on Cael walking alone between his army's black blocks, his mantle a red line. The war is seen from the same height, men and shadows turned to geometry.</li>
<li><b>Monumental symmetry:</b> the city on its axis, the arch and the stair, the fleet coming on in mirrored ranks, and the banners opening down the line.</li>
<li><b>Sculptural close-ups against scale:</b> his face and his trembling hand in the low sun are cut against the burning city and the fleet. Victory looks terrifyingly beautiful.</li>
<li><b>Colour means sides:</b> crimson is Aethelgard's and green Solforiz's. Everything else is sandstone, obsidian, earth and a muted sky.</li>
<li><b>Dawn:</b> both beats take place in the first hours of light, with a low sun through smoke and haze. The fleet comes out of the morning haze, and the ward is a pillar of pale light from the keel, like light into a temple.</li>
<li><b>Troy burning:</b> Cael is never triumphant. He stands still while Solforiz burns beyond his shoulder.</li>
<li><b>Your song as the film's voice:</b> it rises under the picture and stops on its own drop at 1:16, the moment the captain speaks.</li>
<li>No prompt names a film, a director or an artist. The film list stays in the bible.</li>
</ul>

''')

swap('''<div class="q"><h3>The green: Solforiz</h3>
<div class="opt"><i style="background:#2A7A50"></i><div><b>Solforiz glass-green:</b> its long banners down the terraces and on the Crown, which burn and fall with the city. Liora wears it as a signal keeper's sash, and a green signal flag hangs furled in her arch. Under the violet ward, her sash is the last green standing. The lantern is plain glass with an amber flame.</div>
<i style="background:#4F8A78"></i><div><b>If you'd rather have Kwind-09:</b> verdigris on the ships' iron. I'd only change the fleet prompts.</div></div></div>''',
'''<div class="q"><h3>The green: Solforiz's sacred green</h3>
<div class="opt"><i style="background:#2A7A50"></i><div><b>Deep and muted, Solforiz only:</b> the long banners down the terraces, which burn and fall with the city. It is also Liora's stole, a stole on every soldier, and the signal flag bound in her arch. Under the pale ward, her stole is the last green standing.</div></div></div>''')

# --- strip, notes, colours
swap('Beat 1 from 0:00 to 0:44 in seven shots, Beat 2 from 0:44 to 1:26.5 in eight shots', 'Beat 1 from 0:00 to 0:44 in eight shots, Beat 2 from 0:44 to 1:26.5 in eight shots')
swap('Each shot is coloured by its key: gun-flash amber, fire, night slate, Solforiz green, the blue hour, ward violet and the crimson banners.',
     'Each shot is coloured by its key: crimson, earth, Solforiz green, fire, sandstone dust, the muted sky and the pale ward.')
swap("const COL = {slate:'#2B3640', amber:'#9a5a22', fire:'#b4541c', green:'#2A7A50', sky:'#3b5a78', violet:'#7C4DF0', red:'#5e0f14', black:'#000'};",
     "const COL = {red:'#791E17', earth:'#68513D', sand:'#8a7b62', fire:'#b4541c', green:'#2A7A50', sky:'#5d6f73', white:'#9aa3a0', black:'#171713'};")
swap("const HAND = new Set(['B1-1','B2-5','B2-7']);", "const HAND = new Set(['B1-5','B2-5','B2-7']);")
s = re.sub(r'Balance: 591\.33[^<]*\.', 'Balance: 583.08 on 12 December, after 3.75 on the five stills of the night look.', s)
P.write_text(s)
print("ok", len(s))
