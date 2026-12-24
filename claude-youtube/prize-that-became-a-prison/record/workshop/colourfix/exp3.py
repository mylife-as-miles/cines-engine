import subprocess, numpy as np
exec(open("exp2.py").read().split("T=[")[0])
for fl in ["bicubic","bicubic+accurate_rnd","bicubic+full_chroma_int","bicubic+accurate_rnd+full_chroma_int","bilinear+accurate_rnd+full_chroma_int","point+accurate_rnd+full_chroma_int"]:
    report("fixa dec "+fl, dec("fixa.mp4", vf=f"scale=in_color_matrix=bt709:in_range=tv:flags={fl},format=rgb24"))
