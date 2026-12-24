"""Stand-in composite test for search_pins (test only: the real search_desk.map plate does not exist yet). A dark office
wall, a desk lamp low at the board's upper left whose pool falls off across the board, a vignette, a thin dark frame
round the board; the page warped in by tools/composite.Composite as an albedo under that light (page_gain as given),
then the film's grade (scenes/shoot.py GRADE) by ffmpeg."""
import sys, subprocess, os
import numpy as np, cv2
sys.path.insert(0, '/home/user/cines-engine/claude-youtube/521-days-missing/tools')
import composite as C
src, out = sys.argv[1], sys.argv[2]; gain = float(sys.argv[3]) if len(sys.argv) > 3 else 1.3
W, H = 1920, 1080
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
lamp = np.exp(-(((xx - 520) / 760) ** 2 + ((yy - 300) / 560) ** 2))          # the pool, from the upper left
vig = 1 - 0.55 * (((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2) / 2
L = (0.012 + 0.42 * lamp) * vig
pins = np.float64([[250, 120], [1640, 170], [1590, 1010], [290, 1040]])     # the board's face, a little off-axis
plate = np.stack([L * 0.93, L * 0.97, L * 1.04], -1) * 0.55                   # the wall: dark paint
face = np.zeros((H, W), np.float32); cv2.fillConvexPoly(face, np.int32(pins), 1.0)
frame = np.zeros((H, W), np.float32)
c = pins.mean(0); outer = c + (pins - c) * 1.018                              # a thin dark frame round the face
cv2.fillConvexPoly(frame, np.int32(outer), 1.0); frame = np.clip(frame - face, 0, 1)
plate = plate * (1 - face[..., None]) + face[..., None] * np.stack([L] * 3, -1)  # the face: white under the lamp
plate = plate * (1 - frame[..., None]) + frame[..., None] * np.stack([L * 0.12] * 3, -1)
shadow = cv2.GaussianBlur(cv2.dilate(face + frame, np.ones((9, 9))), (0, 0), 14)   # the board's shadow on the wall
plate *= (1 - 0.35 * np.clip(shadow - face - frame, 0, 1))[..., None]
plate[1050:] *= 0.4
rgb = (C.lin_to_srgb(np.clip(plate, 0, 1)) * 255 + 0.5).astype(np.uint8)
img = cv2.cvtColor(cv2.imread(src), cv2.COLOR_BGR2RGB).astype(np.float32) / 255
class Tex:
    w, h = img.shape[1], img.shape[0]
    def get(self, k): return img
comp = C.Composite(rgb, pins, 'page', tex=Tex(), page_gain=gain)
f = comp.frame(0, np.float64([[1, 0, 0], [0, 1, 0]]))
tmp = out + '.raw.png'; cv2.imwrite(tmp, cv2.cvtColor(f, cv2.COLOR_RGB2BGR))
GRADE = "curves=r='0/0.02 0.5/0.46 1/0.95':g='0/0.03 0.5/0.5 1/0.97':b='0/0.06 0.5/0.56 1/1',hue=s=0.55,format=rgb24,vignette=angle=PI/4.4,noise=alls=6:allf=u"
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', tmp, '-vf', GRADE, '-q:v', '3', out], check=True)
os.remove(tmp); print(out)
