import map_table_set as st_
_im=bpy.data.images.load('$WORK/tables/map.png'); _w,_h=_im.size
_px=np.empty(_w*_h*4,np.float32); _im.pixels.foreach_get(_px); _px=_px.reshape(_h,_w,4)[...,:3]          # row 0 = bottom, sRGB values
_px=np.where(_px<=.04045,_px/12.92,((_px+.055)/1.055)**2.4)
_c,_s=math.cos(math.radians(st_.SHEET_TURN)),math.sin(math.radians(st_.SHEET_TURN))
_T=[('table wood',(.15,.066,.028)),('wall',(.045,.11,.12)),('pin brass',(.6,.4,.14)),('pinboard',(.25,.14,.07)),('floor',(.075,.034,.018)),('string red',(.45,.02,.03)),('string',(.75,.68,.55)),('blind',(.42,.3,.16)),('window frame',(.3,.26,.19))]
_seen=set()
def albedo(n,p):
    if n.startswith('map paper'):
        x,y=p.x-st_.SHEET_C[0],p.y-st_.SHEET_C[1]; lx,ly=_c*x+_s*y,-_s*x+_c*y
        return _px[min(max(int((ly/.8+.5)*_h),0),_h-1),min(max(int((lx/1.2+.5)*_w),0),_w-1)]
    for k,v in _T:
        if n.startswith(k): return v
    if n not in _seen: _seen.add(n); print('?',n)
    return (.3,.25,.2)
def emission(n,p):
    if 'amber' in n.lower() or 'glow' in n.lower() and 'string' in n.lower(): return np.array((1.,.30,.03))*2.1
    if n.startswith('night'): return np.array((.24,.44,1.))*.32
    if 'bulb' in n: return np.array((1,.83,.6))*30
def GLASS(o): return 'haze' in o.name.lower() or 'air' in o.name.lower() or any(s.material and 'haze' in s.material.name for s in o.material_slots)
