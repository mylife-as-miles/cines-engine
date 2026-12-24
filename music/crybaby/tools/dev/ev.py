import sys
src=open('/home/user/cines-engine/music/crybaby/tools/render.py').read()
src=src[:src.index('# ---------------------------------------------------------------- render')]
g={'__file__':'/home/user/cines-engine/music/crybaby/tools/render.py','__name__':'x'}
exec(compile(src,'render_head','exec'),g)
ev=g['events']
for t in [180.3885,226.6136,157.1821,200.3688,170.3842,70.3872]:
    print(f'--- {t}')
    for e in ev:
        if abs(e['t']-t)<0.06 or abs(e['t']+e['dur']-t)<0.06:
            kind='ON ' if abs(e['t']-t)<0.06 else 'OFF'
            print(f"  {kind} bar {e['bar']} {e['hand']} midi {e['midi']} t {e['t']:.4f} end {e['t']+e['dur']:.4f} vel {e['vel']:.2f} rel {e['release']}")
