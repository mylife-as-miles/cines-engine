"""read.py PAGE [staff indices]  -> per staff, per bar: heads as written note names (no accidentals)"""
import sys, numpy as np
sys.path.insert(0,'.')
import omr
NAMES=['Picc','Fl','Ob','EH','Cl','BCl','Bsn','Cbsn','Hn13','Hn24','Tpt','Tbn','Tba','Timp','Toms','W','M','Vln1','Vln2','Vla','Vc','Cb']
CLEF={'Bsn':'b','Cbsn':'b','Tbn':'b','Tba':'b','Timp':'b','M':'b','Vc':'b','Cb':'b','Vla':'a','Toms':'t'}
BASE={'t':('E',4),'b':('G',2),'a':('F',3)}
L='CDEFGAB'
def name(step, clef):
    n,o=BASE[clef]; i=L.index(n)+o*7+int(round(step))
    return L[i%7]+str(i//7)
if __name__!="__main__": pass
else:
  p=sys.argv[1]; im=omr.load(p); S=omr.staves(im)
  want=[int(a) for a in sys.argv[2:]] or range(len(S))
  bl=[x for x in omr.barlines(im,S[0]) if x>154]
  for k in want:
      st=S[k]; nm=NAMES[k] if len(S)==22 else str(k); cl=CLEF.get(nm,'t')
      lo=(S[k-1][4]+st[0])/2 if k>0 else None; hi=(st[4]+S[k+1][0])/2 if k+1<len(S) else None
      print(f'--- {k} {nm}')
      for b,(a,c) in enumerate(zip(bl[:-1],bl[1:])):
          hs=omr.heads(im,st,a+2,c-2,lo,hi)
          print(f'  bar+{b}:', ' '.join(f"{name(s,cl)}{f}@{x-a:.0f}" for x,s,f in hs))
