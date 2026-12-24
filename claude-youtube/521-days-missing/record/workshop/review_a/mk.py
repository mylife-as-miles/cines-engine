import json,sys
out=sys.argv[1]
d=json.load(open('design/edit/EDL_v2.json'))
S=[s for s in d['shots'] if s['start_frame']<3556]
ids=sys.argv[2].split(',')
sel=[s for s in S if s['id'] in ids]
a=min(s['start_frame'] for s in sel); b=max(s['start_frame']+s['frames'] for s in sel)
T=[]
for s in sel:
    st,n=s['start_frame'],s['frames']
    T+= [st+n//3, st+2*n//3, st+n-1]
t0=(a-0.4)/24 if a else 0
ex='+'.join('gte(n_,%.4f)*lt(p_,%.4f)'%((f-0.4)/24-t0,(f-0.4)/24-t0) for f in T).replace('n_','t').replace('p_','prev_t')
print(f"{t0:.4f}|{(b-a)/24:.4f}|{ex}|{a}")
