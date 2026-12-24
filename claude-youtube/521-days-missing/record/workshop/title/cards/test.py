"""stills of the words over the finished shots: python test.py OUT [passage ids]  -> OUT.jpg (1920 wide sheets), OUT-phone.jpg"""
import json, subprocess, sys, os, numpy as np, cv2
R='/home/user/cines-engine/claude-youtube/521-days-missing'; S=os.path.dirname(os.path.abspath(__file__))
out=sys.argv[1]; ids=[a for a in sys.argv[2:] if a[0].isdigit()]; 
lay=json.loads(subprocess.run(['python3','tools/voice_cards.py','--json']+ids,cwd=R,capture_output=True,text=True,check=True).stdout)
edl=json.load(open(R+'/design/edit/EDL_v2.json')); sh={s['id']:s for s in edl['shots']}; voice={v['id']:v for v in edl['voice']}
cards=json.load(open(R+'/design/edit/voice_cards.json'))['passages']
def cube():
    n=0; v=[]
    for l in open(R+'/design/edit/finish.cube'):
        q=l.split()
        if not q or q[0][0]=='#' or q[0] in('TITLE','DOMAIN_MIN','DOMAIN_MAX'): continue
        if q[0]=='LUT_3D_SIZE': n=int(q[1]); continue
        v.append([float(x) for x in q])
    return n,np.array(v,np.float32).reshape(n,n,n,3)            # b,g,r
N,C=cube()
def finish(im):                                                    # rgb float 0..1, trilinear
    q=np.clip(im,0,1)*(N-1); i=np.minimum(q.astype(int),N-2); f=q-i; r,g,b=i[...,0],i[...,1],i[...,2]; fr,fg,fb=[f[...,k:k+1] for k in range(3)]
    o=0
    for db in(0,1):
        for dg in(0,1):
            for dr in(0,1): o=o+C[b+db,g+dg,r+dr]*((fb if db else 1-fb)*(fg if dg else 1-fg)*(fr if dr else 1-fr))
    return o
def frame(shot,t):
    c=cv2.VideoCapture(f'{R}/out/film/shots/{shot}.mp4'); c.set(cv2.CAP_PROP_POS_FRAMES,int(round(t*24))); ok,f=c.read(); assert ok,(shot,t); return f[...,::-1].astype(np.float32)/255
def moments(i):
    """the fullest moments: when each line has just been completed, spread over the passage"""
    P=cards[i]; vs=voice[i]['start']; return P,vs
jobs=[]; M=json.load(open(S+'/moments.json')) if os.path.exists(S+'/moments.json') else {}
for i in ids or cards:
    P,vs=moments(i); W=P['words']
    ts=M.get(i) or [W[len(W)//4][2]+.1, W[len(W)//2][2]+.1, W[3*len(W)//4][2]+.1, W[-1][1]+.45]
    for t in ts:
        for s,ls in lay.items():
            q=sh[s]; a=vs+t-q['start']
            if 0<=a<q['frames']/24-1e-6:
                for l in ls:
                    if l['t0']<=a<l.get('t1',1e9) and any(True for _ in [0]) and abs((q['start']+l['t0']-l['in'])-(vs-1.0))<.002:
                        jobs.append(dict(plan=l['plan'],t=a-l['t0']+l['in'],shot=s,at=a,id=i,rel=round(t,2),out=f"{S}/st/{i.replace('.','_')}-{len(jobs):03d}.png"))
os.makedirs(S+'/st',exist_ok=True); json.dump(jobs,open(S+'/jobs.json','w'))
env=dict(os.environ,NODE_PATH=subprocess.run(['npm','root','-g'],capture_output=True,text=True).stdout.strip())
print(subprocess.run(['node',S+'/stills.js',S+'/jobs.json'],env=env,capture_output=True,text=True))
big,small=[],[]
for j in jobs:
    l=cv2.imread(j['out'],cv2.IMREAD_UNCHANGED).astype(np.float32)/255; a=l[...,3:]; f=frame(j['shot'],j['at']); f=finish(f*(1-a)+l[...,2::-1]*a)
    f=(np.clip(f,0,1)*255+.5).astype(np.uint8)[...,::-1]; cv2.imwrite(j['out'].replace('.png','.jpg'),f,[1,92])
    b=cv2.resize(f,(960,540),interpolation=cv2.INTER_AREA).copy(); cv2.putText(b,f"{j['id']} {j['shot']} +{j['rel']}",(8,16),0,.45,(0,220,255),1,cv2.LINE_AA); big.append(b); small.append(cv2.resize(f,(480,270),interpolation=cv2.INTER_AREA))
def sheet(v,c):
    while len(v)%c: v.append(np.zeros_like(v[0]))
    return np.vstack([np.hstack(v[k:k+c]) for k in range(0,len(v),c)])
cv2.imwrite(out+'.jpg',sheet(big,2),[1,90]); cv2.imwrite(out+'-phone.jpg',sheet(small,4),[1,92]); print(len(jobs),'stills')
for s,b in json.load(open(S+'/jobs.sizes.json')).items(): print(s,[(x['text'],x['size'],x['width']) for x in b if x['size']<62 or x['heavy']])
