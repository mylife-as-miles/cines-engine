D="$WORK/bsmt/new/"
def r(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:90]); s=s.replace(a,b)
p=D+"basement_room_mats.py"; s=open(p).read()
r('rgb=(0.500, 0.262, 0.058), pitch','rgb=(0.480, 0.272, 0.066), pitch')
r('_mix(nt, _maprange(nt, weave, 0.15, 0.75, 0.55, 0.0), col, c(0.42))','_mix(nt, _maprange(nt, weave, 0.15, 0.75, 0.30, 0.0), col, c(0.48))       # felted: the weave shows through the nap, no more')
r('0.85, 0.00085, normal=n0)','0.50, 0.00060, normal=n0)')
r('_bump(nt, b, nap, 0.55, 0.0006, normal=n1)','_bump(nt, b, nap, 0.70, 0.0008, normal=n1)')
open(p,"w").write(s)
p=D+"basement_room_set.py"; s=open(p).read()
r("half=(0.46, 0.30), n=210000","half=(0.46, 0.30), n=300000")
r("r.gamma(3.0, 0.0011, (n, 1)) + 0.0012","r.gamma(3.0, 0.0013, (n, 1)) + 0.0014")
r("r.uniform(0.000022, 0.000040, n)","r.uniform(0.000030, 0.000056, n)")
open(p,"w").write(s)
p=D+"basement_room.py"; s=open(p).read()
r("rake=175.0","rake=135.0")
r('''    spill, tint = SPILL''','''    if cam.get("state") in SPILL:
        G["card"].hide_render = True                 # a lit display outshines the window in the glass, and must stay an even white
    spill, tint = SPILL''')
open(p,"w").write(s)
