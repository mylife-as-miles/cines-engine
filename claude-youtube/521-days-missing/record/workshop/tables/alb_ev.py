_T=[('record',(.85,.78,.64)),('blotter',(.022,.105,.045)),('oxblood',(.12,.018,.018)),('desk brass',(.5,.33,.12)),('pen lacquer',(.19,.01,.016)),('pen brass',(.5,.33,.12)),('table wood',(.150,.066,.028)),('handled',(.75,.67,.51)),('stack',(.77,.69,.53)),('linen',(.62,.45,.22)),('wall',(.04,.105,.115)),('floor',(.08,.036,.017)),('pencil l',(.62,.42,.035)),('folder',(.055,.15,.17)),('mug glaze',(.05,.11,.3))]
def albedo(n,p):
    for k,v in _T:
        if n.startswith(k): return v
    if n not in _seen: _seen.add(n); print('?',n)
    return (.08,.06,.05)
_seen=set()
def emission(n,p):
    if 'glass' in n: return np.array((.12,.8,.25))
    if 'bulb' in n: return np.array((1,.83,.6))*12
def GLASS(o): return o.name in ('table air','cone_haze')
