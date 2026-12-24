"""Is the finished mix still right for the present edit list? Compares every line, room, picture sound and the length."""
import sys, os, json
R='/home/user/cines-engine/claude-youtube/521-days-missing'; os.chdir(R); sys.path.insert(0,'audio/tools'); import mix
e=json.load(open('design/edit/EDL_v2.json')); m=json.load(open('out/audio/mix_v2.json')); P=json.load(open('audio/score/placements_v2.json')); C=json.load(open('audio/cues_v2.json'))
c=mix.Clock(e['voice'],e['total_frames']/e['fps'],e['shots']); T=os.path.getmtime('out/audio/mix_v2.wav' if os.path.exists('out/audio/mix_v2.wav') else 'out/audio/mix_v2.m4a'); bad=[]
if abs(m['duration_s']-e['total_frames']/e['fps'])>.02: bad.append(('length',m['duration_s'],e['total_frames']/e['fps']))
B={b['id']:b for b in C['beds']}; S={s['id']:s for s in e['shots']}; Q={q['id']:q for q in P['cues']}
seen=set()
for p in m['placements']:
    if 'bed' in p:
        b=B.get(p['bed']); seen.add(p['bed'])
        if not b: bad.append(('room gone',p['bed'])); continue
        a,z=c.t(b['from'])[0],c.t(b['to'])[0]
        if abs(a-p['from'])>.02 or abs(z-p['to'])>.02 or b['sound']!=p['sound'] or b['lufs']!=p['lufs']: bad.append(('room',p['bed'],p['from'],p['to'],'->',round(a,2),round(z,2)))
    elif 'graphic' in p:
        s=S.get(p['graphic']); seen.add(p['graphic'])
        if not s or abs(s['start']-p['at'])>.02: bad.append(('picture sound',p['graphic'],p['at'],'->',s and s['start']))
        elif os.path.getmtime('audio/sfx/gfx/'+p['graphic']+'.flac')>T: bad.append(('picture sound is newer than the mix',p['graphic']))
    elif 'score' in p:
        a=c.t(Q[p['score']]['at'])[0]
        if abs(a-p['at'])>.02: bad.append(('score',p['score'],p['at'],'->',round(a,2)))
        if os.path.getmtime(p['file'])>T: bad.append(('score is newer than the mix',p['score']))
for i in B:
    if i not in seen: bad.append(('room not in the mix',i))
for s in S:
    if os.path.exists(f'audio/sfx/gfx/{s}.flac') and s not in seen: bad.append(('picture sound not in the mix',s))
L={r['id']:r for r in json.load(open(os.environ['S']+'/agents/music/lev_new.json'))}
for v in e['voice']:
    if v.get('text'):
        r=L.get(v['id'])
        if not r or abs(r['start']-v['start'])>.01: bad.append(('line',v['id'],r and r['start'],'->',v['start']))
        if v.get('file') and os.path.exists(v['file']) and os.path.getmtime(v['file'])>T-180: bad.append(('take is newer than the mix',v['file']))
print('the mix fits the present edit list' if not bad else '\n'.join(map(str,bad)))
