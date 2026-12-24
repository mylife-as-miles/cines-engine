import pathlib, sys
p = pathlib.Path(sys.argv[1]) / "tools/approval_sheet.py"; t = p.read_text()
def rep(a, b):
    global t
    assert t.count(a) == 1, a[:70]; t = t.replace(a, b)

rep('''    ("R12", "prompts/refs/R12_the_war_from_above.md", "still", 0.75),\n''',
    '''    ("R12", "prompts/refs/R12_the_war_from_above.md", "still", 0.75),\n    ("R14", "prompts/refs/R14_forecourt_at_night.md", "still", 0.75),\n''')
rep('"TX": "Being rewritten for dawn and the new look: the war from above, 8 s at 480p.",',
    '"TX": "Being rewritten for night and the new look: the war from above, 8 s at 480p.",')
rep('"B1": "Being rewritten for dawn and the new look: Cael alone before his army, the charge, the war from above, the last salvo, the fall.",',
    '"B1": "Being rewritten for night and the new look: Cael alone before his army, the charge, the war from above, the last salvo, the fall.",')
rep('"B2": "Being rewritten for dawn and the new look: the fleet out of the morning haze, the pale shaft of light, the hand, the captain, the banners."}',
    '"B2": "Being rewritten for dawn and the new look: the night thinning, the fleet out of the morning haze, the pale shaft of light, the hand, the captain, the banners."}')
# R05 and R12 are relit for night: no longer done
import re
t = re.sub(r'\n        "R05": "Made 12 December, new look \(job 495e8c9c\)[^\n]*', '', t)
t = re.sub(r'\n        "R12": "Made 12 December, new look \(job 146d475c\)[^\n]*"\}', '}', t)
rep('"R06": "Made 12 December, new look (job 79f43fbe), and kept: the block arch with its round opening, the stair, the lamp, the bound flag.",',
    '"R06": "Made 12 December, new look (job 79f43fbe), and kept for the ward in Beat 2, at dawn: the block arch with its round opening, the stair, the lamp, the bound flag.",')
rep('"R11": "Made 12 December, new look (job 2c7d41e6), and kept for now: the fleet mirrored about the first ship. A little flat and rendered; the beats can fix the haze.",',
    '"R11": "Made 12 December, new look (job 2c7d41e6), and kept for now: the fleet at dawn, mirrored about the first ship. A little flat and rendered; the beats can fix the haze.",')

# Beat 1 at night
rep('"From directly above at first light: Cael walks alone down the lane between his army\'s black blocks, rank on rank, his crimson mantle a long red line behind him. Every man\'s shadow falls long to the right."',
    '"From directly above, at night: Cael walks alone down the lane between his army\'s black blocks, rank on rank, his crimson mantle a long red line behind him. Torches and the burning city light the lane; moonlight glints on the helmets."')
rep('a volley in flash and white smoke, the low sun through it."', 'a volley in flash and white smoke, lit by the fires in the dark."')
rep('"Straight down: the black blocks and Solforiz\'s pale flood under green banners meet across a narrowing lane. Arcs of molten glass fall and burst into sparks; flame lances at the meeting."',
    '"Straight down, at night: the black blocks and Solforiz\'s pale flood under green banners meet. Arcs of molten glass fall and burst into sparks, the brightest light; flame lances and muzzle flashes at the meeting."')
rep('"Over Cael\'s still shoulder, symmetric: the whole capital burning tier on tier up to the Crown, its long green banners burning."',
    '"Over Cael\'s still shoulder, symmetric, at night: the whole capital burning tier on tier up to the Crown, its long green banners burning against the moonlit smoke."')
rep('"Held wide: the Crown and the upper terraces slide down in fire and dust, the green banners with them. Below, the fighting goes on, small."',
    '"Held wide: the Crown and the upper terraces slide down in fire and dust, the green banners with them. Below, the fighting goes on, small. The night begins to thin."')
rep('"A vast shadow slides across both armies; the fighting stops. The captain looks up."',
    '"Dawn: a low sun through the smoke. A vast shadow slides across both armies; the fighting stops. The captain looks up."')

# The lede and the Now cards
i = t.index('<p class="lede">The nine stills are made'); j = t.index('</p>', i) + 4
t = t[:i] + '''<p class="lede">You're right: the film is night, then dawn. Beat 1, the war and the fall, is at night; Beat 2, the fleet, is at dawn. That was your first answer. When a later question of mine offered "dawn with a low sun" for both beats, I read its answer as replacing the night, and lit the stills that way. The nine stills are made (6.75 credits) and all the faces held. Your style block now goes into every prompt word for word. Up for your go: five stills for 3.75 credits. Three Beat 1 places are relit for night from their dawn stills: the city (R05), the war from above (R12) and the forecourt (R14). Cael (R01) and the captain's still (R04) get a second pass, because their armour came out as knight's plate.</p>''' + t[j:]

i = t.index('<div class="q"><h3>Your images as references</h3>'); j = t.index('<h2 class="sec">Your direction, in the cut</h2>')
t = t[:i] + '''<div class="q"><h3>Night, then dawn</h3>
<p><b>Beat 1 at night:</b> a thin crescent moon behind smoke gives a cold blue-grey key, and the fire of the war is the warm light: burning terraces, molten-glass arcs, flame lances, muzzle flashes, embers. It is chiaroscuro, with the architecture and the formations drawn in firelight. <b>Beat 2 at dawn:</b> the night thins, and a low sun clears the horizon behind the smoke as the fleet comes out of the morning haze. The night stills take no daylight reference, because a daylight picture pulls them toward day. Each is relit from its own dawn still, so the places stay the same.</p></div>
<div class="q"><h3>Your style block, in every prompt</h3>
<p>It replaces my finish paragraph, word for word, with your avoid line after it. <b>Two changes of mine, yours to overrule:</b> at night, "natural directional sunlight" becomes "natural directional moonlight and firelight"; and in stills where no red may show (the captain's still with the bound banner, the city, the war, the forecourt), "selective blood-red accents" is left out.</p></div>
<div class="q"><h3>Up for your go: five stills, 3.75 credits</h3>
<p><b>R05 the city, at night:</b> the same city and camera, with the terraces burning, their ports glowing, smoke lit from below and the Crown black against moonlit cloud. <b>R12 the war from above, at night:</b> the same battle, lit by the arcs, the flames and the muzzle flashes, with moonlight on the helmets. The wheeled field cannon become plain black barrels on disc wheels. <b>R14 the forecourt, at night:</b> the same arch and stair, the lamp lit in the round opening, the top of the stair burning, and flat tops where the dawn still drew battlements. R06 at dawn stays for the ward. <b>R01 Cael and R04 the captain, the standard-bearer and a soldier, second pass, at dawn:</b> they keep dawn because they hold faces and costume, and Cael's face, his hand and the captain's line are in Beat 2. Their faces come from tight head crops of today's stills, so the old night costume can't leak through. The armour is written as one shell carved from black stone, with no plates in it. The soldier's helmet is like a statue's head, and his rifle is "like no rifle of our world".</p></div>
<div class="q"><h3>Kept</h3>
<p>Liora (R02), the forecourt at dawn for the ward (R06), the first ship (R07), Solforiz's soldiers (R10) and the fleet (R11). The boy (R03) is kept from before.</p></div>
<div class="q"><h3>Next, after these</h3>
<p>Under the deadline I'd leave out Cael's and Liora's sheets (R08 and R09); the beats can take the faces from R01 and R02 themselves. Say if you want the sheets. Next come the 8-second test of the war from above at night (TX, 8 credits at 480p) and the two beats, Beat 1 at night and Beat 2 at dawn. They are built around your images: Cael alone before thousands, the banners across ancient stone, the fleet out of the haze, and his trembling hand cut against the destruction.</p></div>
</div>

''' + t[j:]
rep('<li><b>Dawn:</b> both beats take place in the first hours of light, with a low sun through smoke and haze. The fleet comes out of the morning haze, and the ward is a pillar of pale light from the keel, like light into a temple.</li>',
    '<li><b>Night, then dawn:</b> the war and the fall at night, lit by moon and fire. The fleet comes at dawn, out of the morning haze, and the ward is a pillar of pale light from the keel, like light into a temple.</li>')
rep('his face and his trembling hand in the low sun are cut against', 'his face and his trembling hand in the dawn light are cut against')
p.write_text(t)
print("ok")
