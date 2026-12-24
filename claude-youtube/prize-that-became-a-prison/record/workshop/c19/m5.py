exec(open('m2.py').read().split("W,Hh=210.,297.")[0])
W,Hh=210.,297.
for pg in J['pages']:
    C=[pg['corners'][k] for k in order]; Hm=H([(0,0),(W,0),(W,Hh),(0,Hh)],C)
    for e,fn in {'head':lambda t,d:(t,-d),'foot':lambda t,d:(t,Hh+d)}.items():
        ws=[]
        for t in np.linspace(0.15,0.85,8)*W:
            a=np.array(ap(Hm,fn(t,-8))); b=np.array(ap(Hm,fn(t,8)))
            n=(b-a)/np.linalg.norm(b-a); s=np.arange(0,np.linalg.norm(b-a),0.05)
            v=np.array([bil(Lr,*(a+n*x)) for x in s])
            lo,hi=v[-40:].mean(),v[:40].mean(); 
            f=(v-lo)/(hi-lo)
            i90=np.argmax(f<0.9); i10=np.argmax(f<0.1)
            ws.append(s[i10]-s[i90])
        print(pg['sheet'],e,'10-90%% width px %.2f-%.2f mean %.2f'%(min(ws),max(ws),np.mean(ws)))
