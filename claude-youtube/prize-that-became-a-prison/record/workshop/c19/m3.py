exec(open('m2.py').read().split("W,Hh=210.,297.")[0])
W,Hh=210.,297.
for pg in J['pages']:
    C=[pg['corners'][k] for k in order]
    Hm=H([(0,0),(W,0),(W,Hh),(0,Hh)],C)
    print('==',pg['sheet'])
    us=np.linspace(5,205,9); vs=np.linspace(5,292,9)
    print(' raw luma grid (rows head->foot, cols left->right):')
    for v in vs: print('  ',' '.join('%5.1f'%bil(Lr,*ap(Hm,(u,v))) for u in us))
    print(' graded luma grid:')
    for v in vs: print('  ',' '.join('%5.1f'%bil(Lg,*ap(Hm,(u,v))) for u in us))
    for e,fn in {'head':lambda t,d:(t,d),'left':lambda t,d:(d,t*Hh/W)}.items():
        out=[]
        for t in np.linspace(0.1,0.9,9)*W:
            out.append('%.3f'%(bil(Lr,*ap(Hm,fn(t,3)))/bil(Lr,*ap(Hm,fn(t,20)))))
        print('  ',e,' '.join(out))
    # px per mm along edges
    print(' px/mm head %.2f foot %.2f'%(np.linalg.norm(np.subtract(C[1],C[0]))/W,np.linalg.norm(np.subtract(C[2],C[3]))/W))
