import re, subprocess, sys
def norm(w): return re.sub(r"[^a-z0-9]", "", w.lower())
pdf='archive/S1_tim_hunt_cecc_written_submission_2024.pdf'
def words(page):
    html=subprocess.run(['pdftotext','-f',str(page),'-l',str(page),'-bbox',pdf,'-'],capture_output=True,text=True,check=True).stdout
    return [(m.group(5), float(m.group(1)), float(m.group(2)), float(m.group(3)), float(m.group(4))) for m in re.finditer(r'<word xMin="([\d.]+)" yMin="([\d.]+)" xMax="([\d.]+)" yMax="([\d.]+)">(.*?)</word>', html)]
def find(ws, phrase):
    target=[norm(w) for w in phrase.split() if norm(w)]; toks=[norm(w[0]) for w in ws]
    for i in range(len(toks)):
        j,k=i,0
        while j<len(toks) and k<len(target):
            if not toks[j]: j+=1; continue
            if toks[j]!=target[k]: break
            j+=1;k+=1
        if k==len(target):
            boxes=[w[1:] for w in ws[i:j] if norm(w[0])]; lines=[]
            for b in boxes:
                if lines and abs(b[1]-lines[-1][-1][1])<0.5*(b[3]-b[1]): lines[-1].append(b)
                else: lines.append([b])
            return lines
for page, ph in [(1,"the luggage belonged to her, to which she responded “yes”."),(1,"multiple times and each time she said “yes”"),(1,"she even paid a small excess weight fee since the luggage was slightly over the weight limit"),(2,"He’s an Army veteran, and a retired Chicago Police Sergeant of 32 years."),(2,"answered all their questions, produced the emails she received from the organizers"),(2,"not going to live long enough to see his daughter free,")]:
    L=find(words(page),ph); print(page, len(L) if L else None, ph[:50])
