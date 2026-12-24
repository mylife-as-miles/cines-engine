import sys,re
rec=open(sys.argv[1]).read().split('\n---\n',1)[1]
raw=open(sys.argv[2]).read()
norm=lambda s: re.sub(r'\s+',' ',s.replace('**','')).strip()
R=norm(raw)
for i,line in enumerate(rec.split('\n')):
    t=norm(line)
    if not t: continue
    if t not in R:
        print("NOT VERBATIM:", i, t[:160])
