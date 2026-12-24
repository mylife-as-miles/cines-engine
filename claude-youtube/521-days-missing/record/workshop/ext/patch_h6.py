D="/home/user/cines-engine/claude-youtube/521-days-missing/scenes/stages/"
import os
def edit(f,reps):
    s=open(D+f).read()
    for a,b,*n in reps:
        c=s.count(a); want=n[0] if n else 1
        assert c==want,(f,c,a[:100]); s=s.replace(a,b)
    compile(s,f,"exec"); open(D+f+".tmp","w").write(s); os.replace(D+f+".tmp",D+f)
edit("house_exterior.py",[
('SCREEN = 5.0\n','# the streetlamp on the house front: less of its gold at the basement window, where the amber is the only warm thing\nLAMP_TRIM = {"window": 0.5}\nSCREEN = 5.0\n'),
('''        for o in lamp["lights"]:
            o.hide_render = day or not here
''','''        for o in lamp["lights"]:
            o.hide_render = day or not here
            if o.name.endswith("_house"):
                o.data.energy = o["base_energy"] * LAMP_TRIM.get(shot, 1.0)
'''),
])
edit("house_exterior_set.py",[
('''        ob.location = at
        _aim(ob, d)
        lights.append(ob)
''','''        ob.location = at
        ob["base_energy"] = w
        _aim(ob, d)
        lights.append(ob)
'''),
])
