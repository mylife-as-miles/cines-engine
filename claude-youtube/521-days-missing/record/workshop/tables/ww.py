import sys; R='/home/user/cines-engine/claude-youtube/521-days-missing/scenes'
sys.dont_write_bytecode=True
for p in (R+'/stages',R): sys.path.insert(0,p)
import words
for t in ("NOVEMBER 10, 2026","Indicted on one count:","transportation of a minor","with intent to engage in","criminal sexual activity","transportation of a minor with intent","to engage in criminal sexual activity","Indicted on one count: transportation","of a minor with intent to engage","in criminal sexual activity","Indicted on one count: transportation of a minor","with intent to engage in criminal sexual activity"):
    print(round(words.width(t,1.0),2),t)
