exec(open("m.py").read())
for cam in ("seated","seated_called"):
    g=load("graded",cam)
    print(cam)
    for nm,box in (("Lhand",(465,530,345,395)),("Rhand",(395,450,365,415)),("knees",(425,550,410,480)),("face",(345,410,60,150)),("face2",(335,415,50,160)),("top28 all",(0,1280,0,200)),("top28 excl dawn",(450,1280,0,195)),("bg rows",(450,1280,200,400)),("bg rows2",(800,1280,200,380))):
        print(" ",nm,box,stats(g,*box))
