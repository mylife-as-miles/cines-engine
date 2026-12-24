import courtroom_set as st_
_T=[('honey oak top',[c*1.02 for c in st_.WALNUT]),('honey oak',[c*.93 for c in st_.WALNUT]),('mahogany',[c*.93 for c in st_.PANEL]),('wall plaster',(.60,.49,.32)),('jamb',(.72,.62,.44)),('ceiling plaster',(.66,.55,.38)),
 ('well carpet',(.235,.020,.033)),('aisle',(.197,.0145,.031)),('dais carpet',(.15,.012,.026)),('chair leather',(.018,.095,.042)),('stone sill',(.5,.4,.27)),('window frame',(.06,.034,.02)),('bronze',(.35,.22,.08)),('downlight trim',(.3,.2,.08)),
 ('grille',(.3,.2,.08)),('blank pad',(.7,.58,.36)),('folder card',(.03,.075,.23)),('roller shade',(.6,.46,.27)),('plinth',(.045,.016,.009)),('reveal',(.018,.008,.005)),('white plastic',(.6,.53,.4))]
def albedo(n,p):
    if n.startswith('letter enamel'): return (.80,.71,.54)
    for k,v in _T:
        if n.startswith(k): return v
    return (.06,.05,.045)
def emission(n,p):
    if n.startswith('sky'):
        t=min(max((p.z-1)/14,0),1); S=st_.SKY
        for (a,ca),(b,cb) in zip(S,S[1:]):
            if a<=t<=b: f=(t-a)/(b-a); return np.array(ca)*(1-f)+np.array(cb)*f
    if n.startswith('outside brick'): return np.array((.30,.135,.12))
    if n.startswith('outside branches'): return np.array((.135,.07,.062))
    if n.endswith(' lens') and 'can_' in n: return np.array((1,.8,.54))*(18 if '3.8' in n else 4)
    if n.startswith('lamp globe'): return np.array((1,.8,.54))*5.5
    if n.startswith('washer lens'): return np.array((1,.8,.54))
    if n.startswith('green lamp glass'): return np.array((.12,1.1,.3))
    if n.startswith('roller shade'): return np.array((1.,.7,.38))*.55
def GLASS(o): return o.name.startswith(('haze','dust')) or '_glass' in o.name or 'glass' in o.name or 'dome' in o.name
