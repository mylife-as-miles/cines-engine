"""Her photograph. A real print with a narrow yellowed border, a little curled, leans on the dark green wall of the village room
(romania_table), on the top of an old brown cupboard beside the window. Low winter sun comes through the gap of a plain curtain and lies on
it, one low patch; the curtain's folds are soft upright shadows on the wall on either side, never on her. Nothing shines or glows on the
print: its blacks stay the file's blacks. The camera comes slowly closer until her face is large. Nothing else of the film is ever here.

    <gfx python> gfx/photo/photo.py final 0.03a [1.01a 4.17a 4.22a]                 # out/clips/<id>.mp4, as long as the plan says and one second more
    <gfx python> gfx/photo/photo.py still [first|name|tune] T out.png [--size 1920x1080] [--n 64]
    <gfx python> gfx/photo/photo.py clip  [first|name|tune] out.mp4   [--size 1920x1080] [--n 40] [--step 4] [--from 0] [--to SECONDS]
    <gfx python> gfx/photo/photo.py check [first|name|tune] T        # her colours in the finished frame against the file
    <gfx python> gfx/photo/photo.py corners                          # how much room there is round the white border, first to last picture of every shot; do this whenever a camera changes

first: in the opening. name: the start of her chapter, closer and from her other side: she is right of the middle, the sun lies on the wall on
her left. In every shot the whole white border stays in the picture to the last frame, with a strip of the board under it (`corners` says where it is).
tune: the last picture of the film, hours on, held to the last note; the plan cuts it into two rows (4.17a, 4.22a) which run on without a seam: the second starts where the first ends.
The picture is never cropped, cut out, retouched or recoloured (surfaces.py); do not grade these shots again in the edit.
Lengths in metres: x right, y away from the camera, z up; the print's foot stands at x = 0, the wall is y = 0.
"""
import json
import math
import os
import sys
from pathlib import Path
import cv2
import moderngl
import numpy as np
sys.path[:0] = [str(Path(__file__).resolve().parent), str(Path(__file__).resolve().parents[1]), str(Path(__file__).resolve().parents[1] / "table")]
import film as F  # noqa: E402
import surfaces as S  # noqa: E402
from gl3 import halton, unit, side, view, persp, ortho  # noqa: E402

PW, PH, THICK = (S.WIDE + 2 * S.EDGE) / 1000, (S.WIDE * 2165 / 1845 + 2 * S.EDGE) / 1000, .00030                                # the print
FOOT, LEAN, CURL = -.034, 12.6, .0042                               # its foot stands this far before the wall; degrees; the sides come forward
X0 = -.42                                                           # the window's plane
SHM = 2048
NAME = dict(text="Maria", size=.0086, at=(.1040, .0655))            # the name on the wall: height of its capital, where its foot begins (x, z)
SHOTS = dict(
    first=dict(seconds=9.1, sun=(39.0, 25.0), sunrgb=(1.075, 1.0, .825), sune=.95, sky=(.66, .92, 1.34), skye=.040, room=(1.05, .96, .84), roome=.016, top=.525, open=(.30, .86), sway=.0042, drift=.010, gap=.026, cloth=(.02, .20), amb=(.215, .210, .190),
               eye=((.0378, -.4699, .1229), (.034, -.446, .120)), at=((.002, -.0198, .0745), (.0, -.020, .0742)), mug=0),
    tune=dict(seconds=11.0, sun=(44.0, 17.0), sunrgb=(1.13, .975, .69), sune=.90, sky=(.42, .80, 1.60), skye=.038, room=(1.0, .96, .98), roome=.011, top=.385, open=(.25, .62), sway=.0035, drift=-.012, gap=.024, cloth=(.02, .18), amb=(.200, .195, .185),
               eye=((-.030, -.452, .096), (-.030, -.452, .096)), at=((.0, -.020, .0752), (.0, -.020, .0752)), mug=0))
SHOTS["name"] = dict(SHOTS["first"], seconds=5.0, eye=((-.0483, -.4239, .1350), (-.0468, -.4021, .1315)), at=((-.0200, -.0200, .0708), (-.0200, -.0200, .0708)), mug=0, name=0, drift=.010)       # straight in, 5.7 %: the same direction at both ends
IDS = {"0.03a": ("first", 0.0), "1.01a": ("name", 0.0), "4.17a": ("tune", 0.0), "4.22a": ("tune", 3.0)}

VERT = """#version 450
in vec3 p, n; in vec2 uv; uniform mat4 VP; uniform vec3 off; out vec3 P, N; out vec2 UV; void main(){ P=p+off; N=n; UV=uv; gl_Position=VP*vec4(P,1.); }"""
NONE = "#version 450\nvoid main(){}"
FRAG = """#version 450
in vec3 P, N; in vec2 UV; out vec4 o; uniform vec3 eye; uniform int kind; uniform sampler2D tex, nrm; uniform vec3 base; uniform float rough;
uniform vec3 Sd, Sc; uniform mat4 Sm; uniform sampler2DShadow Smap; uniform vec4 win, cur; uniform vec3 wave; uniform float X0; uniform vec2 cloth; uniform vec4 foot; uniform vec3 amb; uniform sampler2D ink; uniform vec4 inkbox;   // win: u0 u1 v0 v1; cur: the gap's two sides, sway, drift
uniform vec3 Kp, Kc; uniform mat4 Km; uniform sampler2DShadow Kmap;
uniform vec3 Dd, Dc, Bw, Bb; uniform mat4 Dm; uniform sampler2DShadow Dmap;
const float PI=3.14159265;
float sh(sampler2DShadow m, mat4 S, float bias){ vec4 q=S*vec4(P,1.); vec3 c=q.xyz/q.w*.5+.5; if(q.w<=0.||any(lessThan(c,vec3(.001)))||any(greaterThan(c,vec3(.999)))) return 1.; vec2 e=vec2(.75/2048.); float b=c.z-bias;
  return .25*(texture(m,vec3(c.xy+e*vec2(-.5,-.5),b))+texture(m,vec3(c.xy+e*vec2(.5,-.5),b))+texture(m,vec3(c.xy+e*vec2(-.5,.5),b))+texture(m,vec3(c.xy+e*vec2(.5,.5),b))); }
float bar(float x, float w){ return 1.-smoothstep(w*.5,w*.5+.0008,abs(x)); }
float curtain(vec3 from, vec3 d){                                                          // how much of the sun comes through the window on the way from here
  float k=(X0-from.x)/d.x; if(k<0.) return 0.; float u=-(from.y+k*d.y), v=from.z+k*d.z; float w=step(win.x,u)*step(u,win.y)*step(win.z,v)*step(v,win.w); if(w<=0.) return 0.;
  float hang=clamp(1.15-v*1.6,0.,1.), du=cur.z*hang*(sin(wave.x+v*5.)+.5*sin(wave.y+v*9.+u*6.)); float side=u<.5*(cur.x+cur.y)?-1.:1.; float e=(side<0.?cur.x-u:u-cur.y)-du*side; if(e<0.) return w;      // a plain cloth, hanging in folds
  float q=e*6.2832/.050+1.1*side+wave.z*.35+.55*sin(e*6.2832/.137+side), fold=.5+.5*cos(q); return w*mix(1.,mix(cloth.x,cloth.y,fold*fold*(3.-2.*fold)),smoothstep(0.,.006,e)); }
float ggx(vec3 n, vec3 v, vec3 l, float a, float f0){ vec3 h=normalize(v+l); float nh=max(dot(n,h),0.), nv=max(dot(n,v),1e-3), nl=max(dot(n,l),0.), a2=a*a; float d=nh*nh*(a2-1.)+1.; float k=a*.5; return a2/(PI*d*d)/((nv*(1.-k)+k)*(nl*(1.-k)+k)*4.)*(f0+(1.-f0)*pow(1.-max(dot(v,h),0.),5.))*nl; }
void main(){
  vec3 V=normalize(eye-P), n=normalize(N); if(dot(n,V)<0.) n=-n; vec3 g=n; vec3 al=base; float R=rough, F0=.04;
  if(kind==1){ vec4 t=texture(tex,UV,-.4); al=pow(t.rgb,vec3(2.2))*base; vec2 iq=(P.xz-inkbox.xy)/(inkbox.zw-inkbox.xy); if(inkbox.z>inkbox.x&&all(greaterThan(iq,vec2(0.)))&&all(lessThan(iq,vec2(1.)))) al=mix(al,vec3(.215,.170,.098),texture(ink,iq).r*.94); R=t.a; vec3 q=texture(nrm,UV,-.4).rgb*2.-1.; n=abs(g.z)>.5?normalize(vec3(q.x,q.y,q.z)):normalize(vec3(q.x,-q.z,q.y)); }
  else if(kind==2){ al=texture(tex,UV,-.7).rgb; F0=.006; }
  else if(kind==4){ float r=smoothstep(.0727,.0731,P.z); al=mix(base,vec3(.300,.190,.100),r); R=mix(R,.6,r); }
  float a=max(R*R,.003); vec3 c=vec3(0.), s=vec3(0.); float nl=dot(n,Sd);
  if(nl>0.&&dot(g,Sd)>0.){ float v=curtain(P,Sd); if(v>0.) v*=sh(Smap,Sm,.0011); c+=Sc*nl*v; s+=Sc*ggx(n,V,Sd,min(a+.01,1.),F0)*v; }
  vec3 l=Kp-P; float d2=dot(l,l); l/=sqrt(d2); nl=dot(n,l); float wl=max(-l.x,0.); if(nl>0.){ float v=sh(Kmap,Km,.0006)*wl/d2; c+=Kc*nl*v; s+=Kc*ggx(n,V,l,min(a+.20,1.),F0)*v; }
  nl=dot(n,Dd); if(nl>0.) c+=Dc*nl*sh(Dmap,Dm,.003);
  float h=max(P.z,0.), y=max(-P.y,0.); c+=Bb*clamp(.5-.5*n.z,0.,1.)*(1.-h/sqrt(h*h+.06))*smoothstep(-.002,.03,h); c+=Bw*clamp(.5+.5*n.y,0.,1.)*(1.-y/sqrt(y*y+.09))*smoothstep(-.002,.05,y);
  if(kind==1) c+=amb;                                                                      // the room's own light: no shadow here is black
  if(kind==1&&abs(g.z)>.5){ float q=2.*P.x/foot.y, d=abs(P.y-foot.x+foot.z*pow(abs(q),2.1)*(1.+.22*q)*.80*.976), i=1.-smoothstep(.97,1.05,abs(q)); c*=1.-i*(.62*exp(-d/.0022)+.30*exp(-d/.011)); s*=1.-i*exp(-d/.004); }      // under its foot no light gets in
  if(kind==2) s=vec3(0.);                                                                   // no shine on her
  o=vec4(al*c/PI+s,1.); }"""


# ---------------------------------------------------------------- things
def tri(P, uv, flip=False):
    """A grid of points (rows, columns, 3) as triangles with smooth normals."""
    du, dv = np.gradient(P, axis=1), np.gradient(P, axis=0); n = np.cross(du, dv); n /= np.linalg.norm(n, axis=-1, keepdims=True) + 1e-12; n = -n if flip else n; h, w = P.shape[:2]; i = np.arange(h * w).reshape(h, w)
    return np.concatenate([P, n, uv], -1).reshape(-1, 8).astype("f4"), np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[:-1, :-1], i[1:, 1:], i[1:, :-1]], -1).reshape(-1).astype("i4")


def place(u, v):
    """Where the point (u, v) of the print's face lies: u, v = 0..1 from its lower left corner."""
    x, y = (np.asarray(u, float) - .5) * PW, np.asarray(v, float) * PH; a = math.radians(LEAN); q = 2 * x / PW
    f = CURL * (np.abs(q) ** 2.1) * (1 + .22 * q) * (.80 + .35 * y / PH) + .0011 * np.clip(q * .5 + .5, 0, 1) ** 3 * np.clip(y / PH - .55, 0, 1) ** 2 * 9 + .0006 * np.sin(q * 2.2 + 3 * y / PH)      # forward of the plain sheet
    return np.stack([x, FOOT + y * math.sin(a) - f * math.cos(a), y * math.cos(a) + f * math.sin(a) + THICK], -1)


def sheet(nx=90, ny=100):
    u, v = np.meshgrid(np.linspace(0, 1, nx), np.linspace(0, 1, ny)); P = place(u, v); uv = np.stack([u, 1 - v], -1); front = tri(P, uv); n = front[0][:, 3:6].reshape(ny, nx, 3); n = np.where(n[..., 1:2] > 0, -n, n); front[0][:, 3:6] = n.reshape(-1, 3); B = P - n * THICK
    ring = np.concatenate([np.stack([P[0], B[0]], 1), np.stack([P[:, -1], B[:, -1]], 1), np.stack([P[-1, ::-1], B[-1, ::-1]], 1), np.stack([P[::-1, 0], B[::-1, 0]], 1)])
    return front, tri(B, uv), tri(ring, np.zeros(ring.shape[:2] + (2,)))


def lathe(prof, at, seg=128):
    p = np.array(prof, float) * .001 * CUP; a = np.linspace(0, 2 * np.pi, seg + 1); P = np.stack([p[:, 0, None] * np.cos(a) + at[0], p[:, 0, None] * np.sin(a) + at[1], np.repeat(p[:, 1, None], seg + 1, 1)], -1); return tri(P, np.zeros(P.shape[:2] + (2,)))


def handle(at, turn, n=60, m=20):
    """The mug's ear: a band bent to a D."""
    t = np.linspace(-1.35, 1.35, n); cx = 38.5 + 24 * np.cos(t * 1.10) ** .85 * (np.cos(t * 1.10) > 0); cz = 48 + 26 * np.sin(t * 1.10); c = np.stack([cx, cz], 1); d = np.gradient(c, axis=0); d /= np.linalg.norm(d, axis=1, keepdims=True); nn = np.stack([-d[:, 1], d[:, 0]], 1); a = np.linspace(0, 2 * np.pi, m + 1)
    r = c[:, None, 0] + nn[:, None, 0] * 2.3 * np.cos(a)[None]; z = c[:, None, 1] + nn[:, None, 1] * 2.3 * np.cos(a)[None]; w = np.repeat(6.2 * np.sin(a)[None], n, 0); k = math.radians(turn); P = np.stack([r * math.cos(k) - w * math.sin(k), r * math.sin(k) + w * math.cos(k), z], -1) * .001 * CUP; P[..., 0] += at[0]; P[..., 1] += at[1]; return tri(P, np.zeros(P.shape[:2] + (2,)))


CUP = .86
MUG = [(0, 1.2), (30, 1.2), (33, 0), (36, .6), (38.3, 2.6), (39.2, 6), (39.4, 12), (39.6, 84), (40.2, 86.2), (40.6, 87.0), (40.2, 87.9), (39.4, 88.0), (38.8, 87.2), (38.6, 85), (38.4, 12), (37, 6), (32, 3.4), (0, 3.2)]
TEA = [(0, 71), (37.0, 71), (38.5, 71.6)]


class Scene:
    def __init__(s, w, h, mug=(.232, -.050)):
        os.environ.setdefault("LP_NUM_THREADS", os.environ.get("OMP_NUM_THREADS", "2")); s.c = c = moderngl.create_standalone_context(backend="egl"); s.w, s.h = w, h; s.p = c.program(vertex_shader=VERT, fragment_shader=FRAG); s.q = c.program(vertex_shader=VERT, fragment_shader=NONE); s.obj = {}
        def add(name, mesh, **m): v, i = c.buffer(mesh[0].tobytes()), c.buffer(mesh[1].tobytes()); s.obj[name] = (c.vertex_array(s.p, [(v, "3f 3f 2f", "p", "n", "uv")], i), c.vertex_array(s.q, [(v, "3f 20x", "p")], i), m)
        x, y, W, H = S.WALL; u, v = np.meshgrid((0, 1.0), (0, 1.0)); add("wall", tri(np.stack([x + u * W, u * 0, y + v * H], -1), np.stack([u, v], -1), False), kind=1, tex="wall", base=(1, 1, 1))
        x, y, W, H = S.BOARD; add("board", tri(np.stack([x + u * W, y + v * H, u * 0], -1), np.stack([u, v], -1)), kind=1, tex="board")
        f, b, e = sheet(); add("print", f, kind=2, tex="print", rough=.52); add("back", b, kind=0, base=(.80, .79, .76), rough=.7); add("edge", e, kind=0, base=(.86, .85, .82), rough=.7)
        if mug: add("mug", lathe(MUG, mug), kind=4, base=(.105, .046, .019), rough=.24); add("ear", handle(mug, -28), kind=4, base=(.105, .046, .019), rough=.24); add("tea", lathe(TEA, mug), kind=0, base=(.060, .018, .006), rough=.12)
        s.tx = {}; c.pack_alignment = 1
        for n in ("wall", "board"): s.tx[n] = s.tex(np.load(S.CACHE / f"photo_{n}.npy")); s.tx[n + "_n"] = s.tex(np.load(S.CACHE / f"photo_{n}_n.npy"))
        s.tx["print"] = s.tex(np.load(S.CACHE / "photo_print.npy")); s.maps = {}; s.tx["ink"], s.ink = s.name()
        for k in "SKD": d = c.depth_texture((SHM, SHM)); d.compare_func = "<="; d.filter = (moderngl.LINEAR, moderngl.LINEAR); d.repeat_x = d.repeat_y = False; s.maps[k] = (d, c.framebuffer(depth_attachment=d))
        s.one = c.framebuffer([c.texture((w, h), 4, dtype="f2")], c.depth_renderbuffer((w, h))); s.sum = c.framebuffer([c.texture((w, h), 4, dtype="f4")])
        s.add = c.program(vertex_shader="#version 450\nvoid main(){vec2 u=vec2(float((gl_VertexID<<1)&2),float(gl_VertexID&2));gl_Position=vec4(u*2.-1.,0.,1.);}", fragment_shader="#version 450\nout vec4 o;uniform sampler2D a;uniform float k,lim;void main(){vec4 q=texelFetch(a,ivec2(gl_FragCoord.xy),0);o=q*k*min(1.,lim/max(max(q.r,max(q.g,q.b)),1e-6));}"); s.va = c.vertex_array(s.add, [])

    def name(s, px=300):
        """Her name as it stands on the wall: how much of each sample is ink, and the wall's x, z from its lower left to its upper right corner."""
        import skia
        from prints import font
        f = font("serif", 100, 540); cap = -f.getBounds([f.unicharToGlyph(ord("M"))])[0].top(); f = font("serif", 100 * px / cap, 540); W, H, m = round(f.measureText(NAME["text"]) + px), round(px * 2.0), px // 2; q = skia.Surface.MakeRasterN32Premul(W, H); c = q.getCanvas(); c.clear(0); c.drawString(NAME["text"], m, H - m, f, skia.Paint(AntiAlias=True, Color=0xFFFFFFFF))
        k = NAME["size"] / px; x, z = NAME["at"]; return s.tex(q.toarray()[::-1, :, 3:4].copy()), (x - m * k, z - m * k, x + (W - m) * k, z + (H - m) * k)

    def tex(s, a, repeat=False):
        t = s.c.texture((a.shape[1], a.shape[0]), a.shape[2], np.ascontiguousarray(a).tobytes(), alignment=1, dtype="f2" if a.dtype == np.float16 else "f1"); t.repeat_x = t.repeat_y = repeat; t.build_mipmaps(); t.filter = (moderngl.LINEAR_MIPMAP_LINEAR, moderngl.LINEAR); t.anisotropy = 8.0; return t

    def draw(s, name, t, n=32, seed=0, shutter=.5):
        """Linear light, h x w x 3."""
        q = SHOTS[name]; c = s.c; s.sum.use(); s.sum.clear(0, 0, 0, 0)
        for i in range(n):
            s.moment(q, t + ((i + .5) / n - .5) * shutter / F.FPS, i, n, seed); s.sum.use(); c.disable(moderngl.DEPTH_TEST); c.enable(moderngl.BLEND); c.blend_func = moderngl.ONE, moderngl.ONE; s.one.color_attachments[0].use(0); s.add["a"], s.add["k"], s.add["lim"] = 0, 1 / n, 30.0; s.va.render(moderngl.TRIANGLES, 3); c.disable(moderngl.BLEND)
        return np.frombuffer(s.sum.read(components=4, dtype="f4"), np.float32).reshape(s.h, s.w, 4)[::-1, :, :3].copy()

    def camera(s, q, t, lens=(0, 0), jit=(0, 0)):
        u = min(max(t / q["seconds"], 0), 1); u = 1.06 * u - .06 * u ** 5 if u < 1 else 1.0; u = u * .92 + .08 * u * u * (3 - 2 * u); (e0, e1), (a0, a1) = (np.array(k, float) for k in q["eye"]), (np.array(k, float) for k in q["at"]); at = a0 + (a1 - a0) * u; d0, d1 = e0 - a0, e1 - a1
        d = unit(unit(d0) * (1 - u) + unit(d1) * u) * np.linalg.norm(d0) * (np.linalg.norm(d1) / np.linalg.norm(d0)) ** u; eye = at + d; f = unit(-d); r, up = side(f); mm, N = 50.0, 5.6; focus = float(np.dot(place(.52, .62) - eye, f)); k = mm / 36 * 2 * s.w / s.h; ax, ay = lens[0] * mm / 2000 / N, lens[1] * mm / 2000 / N; e = eye + r * ax + up * ay
        m = np.eye(4); m[0, :3], m[1, :3], m[2, :3] = r, up, -f; m[:3, 3] = -m[:3, :3] @ e; return e, persp(k, s.w / s.h, .05, 4.0, -(k / (s.w / s.h) * ax / focus) - jit[0], -(k * ay / focus) - jit[1]) @ m

    def sunward(s, q): a, e = (math.radians(k) for k in q["sun"]); return np.array([-math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e)])

    def gap(s, q):
        """Where the curtain must stay open so that no thread's shadow can reach the print."""
        d = s.sunward(q); g = np.linspace(0, 1, 9); P = place(*np.meshgrid(g, g)).reshape(-1, 3); k = (X0 - P[:, 0]) / d[0]; u = -(P[:, 1] + k * d[1]); v = P[:, 2] + k * d[2]; return u.min() - q["gap"], u.max() + q["gap"], v.min(), v.max()

    def moment(s, q, t, i, n, seed):
        c, p = s.c, s.p; H = lambda b: halton(i + 1 + seed * n, b); disc = lambda a, b: (math.sqrt(a) * math.cos(6.2831853 * b), math.sqrt(a) * math.sin(6.2831853 * b)); put = lambda o, k, v: o[k].write(np.asarray(v, "f4").T.tobytes() if np.ndim(v) == 2 else np.asarray(v, "f4").tobytes()) if k in o else None
        d = s.sunward(q); r, up = side(-d); x, y = disc(H(2), H(3)); d = unit(d + (r * x + up * y) * .030); mid = np.array([.03, -.05, .05]); M = dict(S=ortho(.30, -.5, .5) @ view(mid, -d)); g0, g1, v0, v1 = s.gap(q)
        K = np.array([X0 - .005, -.06 - 1.0 * H(5), .06 + .95 * H(7)]); M["K"] = persp(.85, 1, .12, 2.2) @ view(K, unit(np.array([.05, -.08, .03]) - K))
        z = .04 + .96 * H(11); a = math.pi * (1 + H(13)); k = math.sqrt(1 - z * z); D = np.array([math.cos(a) * k, math.sin(a) * k, z]); M["D"] = ortho(.42, -.7, .7) @ view(np.array([.0, -.08, .05]), -D)
        c.enable(moderngl.DEPTH_TEST); c.disable(moderngl.BLEND | moderngl.CULL_FACE)
        for k, m in M.items():
            s.maps[k][1].use(); s.maps[k][1].clear(depth=1.0); put(s.q, "VP", m)
            for k_, o in s.obj.items():
                if q["mug"] or k_ not in ("mug", "ear", "tea"): o[1].render()
        e, VP = s.camera(q, t, disc(H(17), (H(19) + i * .618) % 1.0), ((H(23) - .5) * 2 / s.w, (H(29) - .5) * 2 / s.h)); paper = S.REF * math.pi                                    # what the print must get in all to show her colours
        sky, room = np.array(q["sky"]) * q["skye"], np.array(q["room"]) * q["roome"]; sun = np.array(q["sunrgb"]) * q["sune"]; nl = s.facing(q)
        put(p, "VP", VP); put(p, "eye", e); put(p, "X0", X0); put(p, "cloth", q["cloth"]); put(p, "foot", (FOOT, PW, CURL, 0)); put(p, "amb", paper * np.array(q["amb"])); put(p, "Sd", d); put(p, "Sc", paper * sun / nl * (1 - q["skye"] - q["roome"] - .05)); put(p, "Sm", M["S"]); put(p, "win", (q["open"][0], q["open"][1], .020, q["top"])); put(p, "cur", (g0, g1, q["sway"], q["drift"] * t / q["seconds"])); put(p, "wave", (t * .85, t * 1.37 + 1, t * .31))
        put(p, "Kp", K); put(p, "Kc", paper * sky * .95 * 1.0 * 1.55); put(p, "Km", M["K"]); put(p, "Dd", D); put(p, "Dc", paper * room * 2.4); put(p, "Dm", M["D"]); put(p, "Bb", paper * sun * np.array((.62, .46, .28)) * .17); put(p, "Bw", paper * sun * np.array((.60, .47, .28)) * .10)
        for j, k in enumerate("SKD"): s.maps[k][0].use(4 + j); p[k + "map"] = 4 + j
        p["tex"] = 0; p["nrm"] = 1 if "nrm" in p else 0; s.tx["ink"].use(3); p["ink"] = 3; s.one.use(); s.one.clear(.02, .02, .025, 1, 1.0)
        for k_, o in s.obj.items():
            if k_ in ("mug", "ear", "tea") and not q["mug"]: continue
            m = o[2]; p["kind"] = m["kind"]; put(p, "base", m.get("base", (1, 1, 1))); put(p, "rough", m.get("rough", .8)); put(p, "inkbox", s.ink if k_ == "wall" and q.get("name") else (0, 0, 0, 0))
            if "tex" in m: s.tx[m["tex"]].use(0)
            if m["kind"] == 1: s.tx[m["tex"] + "_n"].use(1)
            o[0].render()

    def facing(s, q):
        """The sun's cosine at the middle of her picture."""
        a, b, c_ = place(.5, .6), place(.51, .6), place(.5, .61); n = np.cross(b - a, c_ - a); n = unit(n if n[1] < 0 else -n); return float(np.dot(n, s.sunward(q)))

    def look(s, name, t):
        """For every pixel: which point of her picture it shows (0..1 from its upper left corner), nan elsewhere."""
        e, VP = s.camera(SHOTS[name], t); g = np.linspace(0, 1, 41); u, v = np.meshgrid(g, g); P = place((S.EDGE + u * S.WIDE) / (S.WIDE + 2 * S.EDGE), 1 - (S.EDGE + v * (PH * 1000 - 2 * S.EDGE)) / (PH * 1000)); q = np.concatenate([P, np.ones(P.shape[:2] + (1,))], -1) @ VP.T; xy = np.stack([(q[..., 0] / q[..., 3] * .5 + .5) * s.w, (.5 - q[..., 1] / q[..., 3] * .5) * s.h], -1).astype(np.float32); o = np.full((s.h, s.w, 2), np.nan, np.float32)
        for i in range(40):
            for j in range(40):
                a = np.array([xy[i, j], xy[i, j + 1], xy[i + 1, j + 1], xy[i + 1, j]]); x0, y0 = np.maximum(np.floor(a.min(0)).astype(int), 0); x1, y1 = np.minimum(np.ceil(a.max(0)).astype(int) + 1, (s.w, s.h))
                if x1 <= x0 or y1 <= y0: continue
                m = cv2.getPerspectiveTransform(a, np.array([[g[j], g[i]], [g[j + 1], g[i]], [g[j + 1], g[i + 1]], [g[j], g[i + 1]]], np.float32)); X, Y = np.meshgrid(np.arange(x0, x1) + .5, np.arange(y0, y1) + .5); W = m[2, 0] * X + m[2, 1] * Y + m[2, 2]; U, Vv = (m[0, 0] * X + m[0, 1] * Y + m[0, 2]) / W, (m[1, 0] * X + m[1, 1] * Y + m[1, 2]) / W
                k = (U >= g[j]) & (U < g[j + 1]) & (Vv >= g[i]) & (Vv < g[i + 1]); o[y0:y1, x0:x1][k] = np.stack([U, Vv], -1)[k]
        return o


_s = {}


def scene(w, h):
    if (w, h) not in _s: _s[w, h] = Scene(w, h)
    return _s[w, h]


PRINT = dict(sat=1.0, lift=0.0, glow=0, vig=.10, grain=.010)


def draw(name, t, w=1920, h=1080, frame=0, n=32): return F.finish(scene(w, h).draw(name, t, n), frame, **PRINT)


class Between:
    """Nothing here moves fast: every `step`th frame is drawn, the ones between are made from their two neighbours, each turned to this
    frame's camera through the plane of her print."""
    def __init__(s, name, w, h, n, step, t0): s.q, s.sc, s.name, s.w, s.h, s.n, s.step, s.t0, s.keep = SHOTS[name], scene(w, h), name, w, h, n, step, t0, {}

    def key(s, k):
        if k not in s.keep:
            for q in [q for q in s.keep if q < k - 1]: del s.keep[q]
            s.keep[k] = s.sc.draw(s.name, s.t0 + k * s.step / F.FPS, s.n)
        return s.keep[k]

    def seen(s, t): P = place(np.array([0, 1, 1, 0.]), np.array([0, 0, 1, 1.])); q = np.c_[P, np.ones(4)] @ s.sc.camera(s.q, t)[1].T; return np.stack([(q[:, 0] / q[:, 3] * .5 + .5) * s.w - .5, (.5 - q[:, 1] / q[:, 3] * .5) * s.h - .5], -1).astype(np.float32)

    def __call__(s, t, w, h, i):
        k, r = divmod(i, s.step)
        if r == 0: return s.key(k)
        me, o = s.seen(t), 0; still = s.q["eye"][0] == s.q["eye"][1]
        for j, a in ((k, 1 - r / s.step), (k + 1, r / s.step)): o = o + a * (s.key(j) if still else cv2.warpPerspective(s.key(j), cv2.getPerspectiveTransform(me, s.seen(s.t0 + j * s.step / F.FPS)), (w, h), flags=cv2.INTER_CUBIC | cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_REPLICATE))
        return np.maximum(o, 0)


def clip(name, path, w, h, n, step, t0, t1): b = Between(name, w, h, n, step, t0); F.clip(lambda t, w, h, i: F.finish(b(t, w, h, i), i, **{**PRINT, "grain": 0}), t1 - t0, path, (w, h), t0, vf="grain")      # only the film's grain: no light is ever added to her photograph


def corners():
    """The white border must never leave the picture: its outer edge all round, in pixels of 1920 x 1080. No picture is drawn for it."""
    import types
    cut = {q["id"]: q["frames"] for q in json.loads((Path(__file__).resolve().parents[2] / "edit/cut.json").read_text())["shots"]}; me = types.SimpleNamespace(w=1920, h=1080); g = np.linspace(0, 1, 41); u, v = np.concatenate([g, g, g * 0, g * 0 + 1]), np.concatenate([g * 0, g * 0 + 1, g, g])
    for i, (m, t0) in IDS.items():
        for k in (0, cut[i] - 1, cut[i] + 23): P = place(u, v); q = np.c_[P, np.ones(len(P))] @ Scene.camera(me, SHOTS[m], t0 + k / F.FPS)[1].T; x, y = (q[:, 0] / q[:, 3] * .5 + .5) * 1920, (.5 - q[:, 1] / q[:, 3] * .5) * 1080; r = (y.min(), 1080 - y.max(), x.min(), 1920 - x.max()); print(f"{i} picture {k:3d}: over it {r[0]:4.0f}, under it {r[1]:4.0f} ({r[1] / 10.8:.1f} %), left {r[2]:4.0f}, right {r[3]:4.0f}" + ("" if min(r) > 10 else "   CUT"))


if __name__ == "__main__":
    if sys.argv[1:] == ["corners"]: corners(); sys.exit()
    a = sys.argv[1:]; opt = lambda k, d: a[a.index(k) + 1] if k in a else d; w, h = (int(q) for q in opt("--size", "1920x1080").split("x")); n = int(opt("--n", 40 if a[0] in ("clip", "final") else 64))
    if a[0] == "still": F.still(draw(a[1], float(a[2]), w, h, 0, n), a[3])
    elif a[0] == "check": S.check(draw(a[1], float(a[2]), w, h, 0, n), scene(w, h).look(a[1], float(a[2])), a[1])
    elif a[0] == "final":
        root = Path(__file__).resolve().parents[2]; plan = {q["id"]: q["frames"] / F.FPS for q in json.loads((root / "edit/cut.json").read_text())["shots"]}
        for i in a[1:]:
            if i == "1.01a" and not (root / "out/gfx/ok/1.01a").exists(): print("1.01a waits for the lead's yes (out/gfx/ok/1.01a)"); sys.exit(3)
            if i in IDS: m, t0 = IDS[i]; clip(m, root / f"out/clips/{i}.mp4", 1920, 1080, n, 4, t0, t0 + plan[i] + 1.0)
    else: clip(a[1], a[2], w, h, n, int(opt("--step", 4)), float(opt("--from", 0)), float(opt("--to", SHOTS[a[1]]["seconds"])))
