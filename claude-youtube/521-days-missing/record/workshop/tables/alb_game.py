import game_table as gt_
_seen=set()
def albedo(n,p):
    if n.startswith('pawn tone'):
        c=gt_.TONES[int(n.split()[2])]; return [v*.85+.02 for v in c]
    if n.startswith('table wood'): return (.105,.043,.020)
    if n.startswith('room wall'):
        k=.5+.5*math.sin(p.x*2.3+p.z*3.1)*math.cos(p.y*1.9-p.z*1.7); a,b=(.034,.075,.105),(.068,.138,.14); return [x*(1-k)+y*k for x,y in zip(a,b)]
    if n.startswith('table base'): return (.05,.022,.011)
    if n.startswith('floor'): return (.03,.02,.018)
    if n.startswith('shade enamel'): return (.7,.62,.5)
    if n.startswith('shade paint'): return (.02,.05,.04)
    if n not in _seen: _seen.add(n); print('?',n)
    return (.05,.045,.04)
def emission(n,p):
    if n=='signal thread': return np.array((1,.3,.03))*3.2
    if n=='bulb': return np.array((1,.8,.54))*20
def GLASS(o): return 'haze' in o.name
