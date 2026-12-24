import json,re
p='gfx/data/articles.json'; d=json.load(open(p))
d['_']=("gfx/articles.html. Plain article cards about the disappearance, written for this film (the author, 22 Dec 2026: reword the headlines so a viewer cannot search one and find the girl's name). Each card says what one real article published before October 2026 said, in new words: the same facts and the same date line, nothing added, and no sentence or run of words copied from it. No quotation marks, because the words are no longer anyone's own. The real article each card follows is listed under sources, for the record only. Every name of the girl and her family and the town is a token the page draws as a solid redaction bar of one generic width per kind ({N} a name, {T} the town); no real letters are drawn under a mask. The photo slot is a masked panel. Nothing in sources is shown on screen (no masthead, logo, outlet name, byline or label). A URL or title that holds her name is withheld. Left out on purpose: the goodnight message and its endearment, quotes from relatives, the county, bylines, photographs, social handles and search terms.")
C=d['cards']
C['A'].update(headline="Almost seven months on, a mother in Utah holds on to the hope that her daughter {N} is alive and safe",
 paras=["{N}, who is 15, has been gone from the family home in {T}, Utah, for close to seven months. The last day her family saw her was May 29, 2025.",
 "Her mother puts their last messages at {9:44 p.m.} The phone went off eight minutes after that. At 10:37, she said, the line was still using data.",
 "The family did not find out that {N} had gone until the following morning."])
C['B'].update(headline="Sheriff still has no verified sighting of {15-year-old} {N}, {missing} from {Utah}",
 paras=["Nobody has seen {N} or had any word from her since May 29, 2025. She is 15 and was in {T}, Utah, that day."])
C['C'].update(headline="Close to four months without {N}, the teenager from Utah’s northeast",
 paras=["Friends, relatives and investigators are all still asking the same thing: where did {N} go? She was 15 when she walked out of her home in {T}, Utah, on May 29, 2025.",
 "For about 117 days she has not been in touch with anyone close to her, and her social media has been silent."])
C['D'].update(headline="A year on, a Utah family is still looking for its missing teenager",
 paras=["For a whole year {N}, a mother in Utah, has not been able to hold her daughter.",
 "{N} is 16 now. The last confirmed day anyone saw her in {T}, Utah, was May 29, 2025.",
 "People have told {N} and the sheriff’s office about a few sightings of {N}. None of them held up."])
json.dump(d,open(p,'w'),ensure_ascii=False,indent=1); open(p,'a').write('\n')
# longest run of words shared with the old text
import subprocess
old=json.loads(subprocess.check_output(['git','show','HEAD:./gfx/data/articles.json']))
tok=lambda s:re.findall(r"[a-z0-9:'-]+",re.sub(r'[{}]','',s.lower()).replace('’',"'"))
for k in C:
    o=[tok(x) for x in [old['cards'][k]['headline']]+old['cards'][k]['paras']]
    n=[tok(x) for x in [C[k]['headline']]+C[k]['paras']]
    best=[]
    for a in n:
        for b in o:
            for i in range(len(a)):
                for j in range(len(b)):
                    m=0
                    while i+m<len(a) and j+m<len(b) and a[i+m]==b[j+m]: m+=1
                    if m>=4: best.append((m,' '.join(a[i:i+m])))
    print(k,sorted(set(best),reverse=True)[:4], len(old['cards'][k]['headline']),'->',len(C[k]['headline']))
