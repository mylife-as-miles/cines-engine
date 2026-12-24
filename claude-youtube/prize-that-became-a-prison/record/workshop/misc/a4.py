exec(open("m.py").read())
c=load("graded","seated_called"); s=load("graded","seated")
L=luma(c)
for box in ((620,770,560,640),(620,770,500,640),(600,800,480,650),(630,760,520,620)):
    print("called case spot",box,stats(c,*box))
for box in ((800,1000,520,640),(450,600,480,600),(800,1000,480,650),(780,1280,480,720),(600,800,650,720)):
    print("called around",box,stats(c,*box))
# row-wise profile in the column of the case
for y in range(400,720,20):
    print(y, [round(L[y:y+20, x:x+50].mean(),0) for x in range(450,1280,50)])
