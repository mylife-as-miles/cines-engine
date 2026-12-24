import pathlib, sys
p = pathlib.Path(sys.argv[1]) / "tools/approval_sheet.py"
t = p.read_text()
def rep(old, new):
    global t
    assert t.count(old) == 1, old[:60]
    t = t.replace(old, new)

rep('''HOLD = {"R08": "Made after the new R01, once you have seen it: your three-panel sheet of the new Cael.",
        "R09": "Made after the new R02, once you have seen it: your three-panel sheet of the new Liora.",''',
'''HOLD = {"R08": "Left out under the deadline unless you want it: the beats can take Cael's face from R01 itself.",
        "R09": "Left out under the deadline unless you want it: the beats can take Liora's face from R02 itself.",''')

rep('''DONE = {"R03": "Made 12 December on Nano Banana 3 (job 0bec4227) and kept for his face: the boy is among the last civilians."}''',
'''DONE = {"R03": "Made 12 December on Nano Banana 3 (job 0bec4227) and kept for his face: the boy is among the last civilians.",
        "R02": "Made 12 December, new look (job 2985b8cd), and kept: her face held, the ceramic breast-piece, the long green stole, a warm low sun.",
        "R05": "Made 12 December, new look (job 495e8c9c), and kept: the city on its axis, paired green banners, the Crown as a dark ring with steam.",
        "R06": "Made 12 December, new look (job 79f43fbe), and kept: the block arch with its round opening, the stair, the lamp, the bound flag.",
        "R07": "Made 12 December, new look (job 8fbc0fd8), and kept: the upside-down stepped temple with silver hoops and a lens in its keel.",
        "R10": "Made 12 December, new look (job c5dc3ba2), and kept: pale ceramic masks, hoods, green stoles, flame lance, curved blades.",
        "R11": "Made 12 December, new look (job 2c7d41e6), and kept for now: the fleet mirrored about the first ship. A little flat and rendered; the beats can fix the haze.",
        "R12": "Made 12 December, new look (job 146d475c), and kept: the war from above, black blocks against a pale flood with green, fire arcs, white smoke."}''')

old_start = '<p class="lede">Your new direction is written into a visual bible'
old_end = 'Each prompt is below with its references.</p>'
i = t.index(old_start); j = t.index(old_end, i) + len(old_end)
t = t[:i] + '''<p class="lede">The nine stills are made, for 6.75 credits. All the faces held. Seven are kept: Liora (R02), the city (R05), the forecourt (R06), the first ship (R07), Solforiz's soldiers (R10), the fleet (R11) and the war from above (R12). Two came out wrong. Cael (R01) and the captain's still (R04) look like medieval plate armour, the soldier wears a knight's helm and carries a modern bolt-action rifle, and the light is a flat blue dusk. I think the old face pictures, taken at night in the riveted costume, leaked through, and words like "plates" pulled the model toward knights. Up for your go now: a second pass of those two for 1.5 credits. It uses tight head crops from today's stills, and the armour is written as one carved shell of black stone. Both prompts are below. Your direction, the bible (<code>design/VISUAL_BIBLE.md</code>), is unchanged.</p>''' + t[j:]

rep('''<h3>Next, after these</h3>
<p>Cael's and Liora's sheets (R08 and R09, 1.5 credits) come once you have seen R01 and R02. Then the 8-second test of the war from above at dawn (TX, 8 credits at 480p), and the two beats. All of them are being rewritten for dawn and the new look, around your images: Cael alone before thousands, the banners across ancient stone, the fleet out of the haze, and his trembling hand cut against the destruction.</p>''',
'''<h3>Next, after these</h3>
<p>Under the deadline I'd leave out Cael's and Liora's sheets (R08 and R09); the beats can take the faces from R01 and R02 themselves. Say if you want the sheets. Next come the 8-second test of the war from above at dawn (TX, 8 credits at 480p) and the two beats. All three are being rewritten for dawn and the new look, around your images: Cael alone before thousands, the banners across ancient stone, the fleet out of the haze, and his trembling hand cut against the destruction.</p>''')

rep('Balance: 583.08 on 12 December, after 3.75 on the five stills of the night look.',
    'Balance: 576.33 on 12 December, after 6.75 on the nine stills of the new look.')
p.write_text(t)
print("ok")
