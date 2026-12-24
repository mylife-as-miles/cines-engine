def K(P,at,w=.34,h=.20): return dict(P=P,at=at,w=w,h=h,col=(1.0,.80,.56))
RUNS=[("v1",dict(gap=.10,key=K(1700,(0.7,0.9,2.05)),hall_shadow=False,shadow=.65)),
      ("v2",dict(gap=.13,key=K(2100,(0.3,1.5,2.45)),hall_shadow=False,shadow=.70)),
      ("v3",dict(gap=.13,depth=.14,rows=("NOVEMBER","FIRST"),key=K(2100,(0.3,1.5,2.45)),hall_shadow=False,shadow=.70))]
