exec(open("m.py").read())
g=load("graded","wide")
for nm,box in (("open floor",(500,900,480,700)),("near BL",(0,530,460,720)),("near BR",(990,1280,470,720)),("near mid R",(660,990,360,560)),
               ("front row backs",(600,950,300,345)),("front row backs2",(530,950,290,360)),
               ("case",(455,512,350,440)),("case top",(455,512,350,375)),("head",(555,590,268,312)),("shoulders",(540,600,305,345)),("apron behind",(600,700,250,300)),
               ("stub",(720,810,665,720)),("right wall",(1100,1280,0,280))):
    print(nm,box,stats(g,*box))
