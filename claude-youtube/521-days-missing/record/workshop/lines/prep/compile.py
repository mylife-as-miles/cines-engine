import sys; sys.path.insert(0,'$WORK/lines/work/gfx3')
import gl as G, shots_lines as L
g=G.GL(64,36); k=L.Kit(g,'lines_rooms')
for v,f in (('SCENE',None),('LINEV','LINEF'),('OVER',None),('WIPE',None)):
    try: p=k.prog(v,f); print(v,'ok',len(list(p)),'uniforms')
    except Exception as e: print(v,'FAILED'); print(str(e)[:1800])
