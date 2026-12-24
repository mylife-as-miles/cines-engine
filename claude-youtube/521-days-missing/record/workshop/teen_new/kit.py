import zipfile, glob, os
S = "$WORK"
out = "out/521_private_rebuild_kit.zip"
note = """521 Days Missing: private rebuild kit (23 December 2026)

KEEP THIS PRIVATE. Do not put it on GitHub or share it. The news clips in clips/ are the stations' own footage and in
places they show and name the protected child, and give the home town. Never cut those parts into a film.

Everything else needed is in the repository (branch ccr-1ecbd2a4-3qp65v):
claude-youtube/521-days-missing/HOW_IT_WAS_MADE.md

Unzip inside claude-youtube/521-days-missing/, then use  export CLIPS=$PWD/clips  and  FOOTAGE_SRC=$PWD/clips

clips/                a, b (the author's clips; b is the NBC report), d (KOAA), e, f (KUTV), h (KSL)
audio/vo/scratch/v2/  the narrator and real-voice takes used in the film
audio/sfx/            the effects and room sounds used
archive/media/photos/ the FBI's two photographs
out/screens/src/      three pictures tools/house_photos.py reads
out/audio/mix_v2.m4a  the finished sound mix
"""
files = [(f"{S}/footage/{d}/{n}.mp4", f"clips/{n}.mp4") for d, n in (("in1", "a"), ("in1", "b"), ("in2", "d"), ("in2", "e"), ("in2", "f"), ("in4", "h"))]
for pat in ("audio/vo/scratch/v2/*.wav", "audio/vo/scratch/v2/lines.json", "audio/sfx/**/*.flac", "archive/media/photos/*", "out/screens/src/*", "out/audio/mix_v2.m4a"):
    files += [(p, p) for p in sorted(glob.glob(pat, recursive=True))]
with zipfile.ZipFile(out, "w", zipfile.ZIP_STORED) as z:
    z.writestr("KIT.txt", note)
    for src, name in files:
        z.write(src, name)
bad = zipfile.ZipFile(out).testzip()
print(len(files), "files,", round(os.path.getsize(out) / 1e6), "MB, test:", bad or "ok")
