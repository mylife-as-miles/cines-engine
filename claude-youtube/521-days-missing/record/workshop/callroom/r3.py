def K(P,ay): return dict(P=P,at=(0.30,1.50,2.45),w=.34,h=.20,col=(1.0,.80,.56))
B=dict(gap=.13,depth=.15,space=.32,hall_shadow=False,shadow=.70)
RUNS=[("f1",dict(B,key=K(3000,0),aim=(-3.3,-1.9,2.15))),
      ("f2",dict(B,rows=("NOVEMBER","FIRST"),key=K(3000,0),aim=(-3.3,-1.9,2.15)))]
