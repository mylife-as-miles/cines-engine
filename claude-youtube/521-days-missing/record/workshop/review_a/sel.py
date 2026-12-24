import json,sys
d=json.load(open('design/edit/EDL_v2.json'))
S=[s for s in d['shots'] if s['start_frame']<3556]
fr=set()
for s in S:
    a=s['start_frame'];n=s['frames'];b=a+n-1
    for f in (a,a+1,a+2,a+n//4,a+n//2,a+3*n//4,b-2,b-1,b): fr.add(f)
fr=sorted(fr)
json.dump(fr,open(sys.argv[1]+'/frames.json','w'))
print(len(S),len(fr))
