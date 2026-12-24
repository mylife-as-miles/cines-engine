import ast
G=open('girl_room_mats.py').read(); H=open('../../../prize-that-became-a-prison/scenes/stages/home_mats.py').read()
T=open('game_table_mats.py').read()
def src(t,names):
    tr=ast.parse(t); L=t.split('\n'); d={}
    for n in tr.body:
        if isinstance(n,ast.FunctionDef): d[n.name]='\n'.join(L[n.lineno-1:n.end_lineno])
    return '\n\n\n'.join(d[k] for k in names)
head='''"""Materials for the other family's home (gamer_room; Cycles, Principled BSDF). Patterns run in object space in metres
(or in a mesh's UV where a function says so), at two scales, so nothing near a camera reads as one flat value.

Matt wall latex, satin enamel, the kitchen table's oak boards (grain, pores, cup rings, a worn front edge), oak strip
floor, laminate worktop, glazed wall tile, stoneware, chrome, plastics, upholstery cloth, coats, a runner, a lamp's
fabric shade, the phone's glass back and its amber leak, and the monitor's flat white face. Node helpers and the
general surfaces are copies of girl_room_mats.py, home_mats.py (the last film) and game_table_mats.py, so this stage owns
its own.
"""
import bpy  # noqa: F401  (first: bmesh and mathutils only exist once bpy is loaded)

M = {}


# ---------------------------------------------------------------- node helpers
'''
a=src(G,['_new','_n','_out','_link','_maprange','_math','_mix','_noise','_bump','_obj','_uv','_pos','_xyz','_combine','_ao','_band','_weave'])
a+='\n\n\n'+src(H,['_brick'])+'\n\n\n'+src(T,['_scratches'])+'\n\n\n'+src(G,['_remember'])
b='\n\n\n# ---------------------------------------------------------------- general surfaces\n'
b+=src(G,['pbr','wall_paint','enamel','oak_floor','veneer','fabric','rug','powder','plastic','metal','paper','leaf','contact','glow'])
b+='\n\n\n'+src(H,['laminate_counter','subway_tile','ceramic','chrome'])
open('gamer_room_mats.py','w').write(head+a+b+'\n')
