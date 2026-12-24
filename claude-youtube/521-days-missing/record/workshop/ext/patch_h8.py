D="/home/user/cines-engine/claude-youtube/521-days-missing/scenes/stages/"
import os
def edit(f,reps):
    s=open(D+f).read()
    for a,b in reps:
        assert s.count(a)==1,(f,s.count(a),a[:90]); s=s.replace(a,b)
    compile(s,f,"exec"); open(D+f+".tmp","w").write(s); os.replace(D+f+".tmp",D+f)
edit("house_exterior.py",[
('''the key, so the yellow house, the door and the grass keep their pigment; the shade is deep teal; the
               streetlamp lays a small pale-gold pool on the road; a dark vehicle stands unlit at the end of the drive.
''','''the key, so the yellow house, the door and the grass keep their pigment, with a cool edge on the
               ridge, the wires and the grass tips; the shade is deep teal; the streetlamp lays a pale-gold pool on
               the road and the verge and touches the house front (its next lamp along the road stands just outside
               the wide frame and lights the near verge); a dark vehicle stands unlit at the end of the drive.
'''),
('OCTOBER 2026 on the cap over the basement window','OCTOBER 2026 on the ledge over the basement window'),
])
edit("house_exterior_far.py",[
('near hills, a dark speck a third of the way in.','near hills, small and pale yellow a third of the way in, the lit streetlamp on its pole beside it.'),
('poles and the one streetlamp near the house;','poles;'),
])
edit("house_exterior_set.py",[
('(a lit head, a 70 degree pool on the road and a soft spill toward the house).','(a lit drop glass, a wide pool on the road and a soft spill toward the house); the\nnext lamp along the road stands west of the wide lens, outside its frame.'),
])
