D="/home/user/cines-engine/claude-youtube/521-days-missing/scenes/stages/"
import os
def edit(f,reps):
    s=open(D+f).read()
    for a,b,*n in reps:
        c=s.count(a); want=n[0] if n else 1
        assert c==want,(f,c,a[:100]); s=s.replace(a,b)
    compile(s,f,"exec"); open(D+f+".tmp","w").write(s); os.replace(D+f+".tmp",D+f)
edit("house_exterior_set.py",[
('def street_lamp(name, x, y, z, side, power, house=0.0):','def street_lamp(name, x, y, z, side, power, house=0.0, cone=158.0, blend=0.45, soft=0.22):'),
('''    out over 15 m, and (house) what it throws toward the front of the house. Its halo: a card of dusty air."""''','''    out over 15 m (cone, blend), and (house) what it throws toward the front of the house. soft: the radius of the lit
    glass, so the softness of its shadows. Its halo: a card of dusty air."""'''),
('spot(f"{name}_pool", power, 158.0, 0.45, 0.22, (0.0, 0.0, -1.0))','spot(f"{name}_pool", power, cone, blend, soft, (0.0, 0.0, -1.0))'),
('street_lamp("lamp_west", x, y, z0 + 6.9, 1.0, 24000.0)','street_lamp("lamp_west", x, y, z0 + 6.9, 1.0, 30000.0, cone=170.0, blend=0.30, soft=0.45)'),
('    l3.energy, l3.color = 0.55, mt.AMBER\n','    l3.energy, l3.color = 1.2, mt.AMBER\n'),
])
edit("house_exterior.py",[
('MOON_TRIM = {"road_far": 1.35}        # the valley floor sees the low moon at a graze: a little more, so its colours show\n',
 '# the valley floor sees the low moon at a graze: more of it and a little paler there, so the ground keeps its colours\nMOON_TRIM = {"road_far": (1.5, (0.80, 0.90, 1.0))}\n'),
('    bpy.data.objects["moon"].data.energy = MOON_W * MOON_TRIM.get(shot, 1.0)\n',
 '    k, rgb = MOON_TRIM.get(shot, (1.0, MOON_RGB))\n    moon = bpy.data.objects["moon"].data\n    moon.energy, moon.color = MOON_W * k, rgb\n'),
])
