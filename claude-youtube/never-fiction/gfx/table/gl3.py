"""The evidence table in motion: OpenGL off screen, built for this one table.

A frame is the mean of many moments. Each moment has its own instant inside the shutter, its own point of the lens, its own point of
every lamp (with a shadow map drawn from exactly there) and its own direction of room light. So motion blur, depth of field, soft
shadows and contact shade are all real averages, not effects. Light is linear; film.finish prints it. Meshes, matrices and the oak
come from the Blender stage (scenes/stages/evidence_export.py), so a cut between a Cycles still and a moving shot is the same table.
Lengths in metres, z up, the slip's middle at the origin.
"""
import math
import os
import sys
from pathlib import Path
import cv2
import moderngl
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import film as F  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
TEX, CACHE = ROOT / "out/gfx/tex", ROOT / "out/gfx/cache"
MM = .001
SH = 1536                                                            # shadow map size

VERT = """#version 450
in vec3 p; in vec3 n; in vec2 uv; uniform mat4 M, VP; out vec3 P, N, T, B; out vec2 UV;
void main(){ vec4 q=M*vec4(p,1.); P=q.xyz; mat3 R=mat3(M); N=normalize(R*n); T=normalize(R[0]); B=normalize(R[1]); UV=uv; gl_Position=VP*q; }"""
SHADE = """#version 450
in vec2 UV; uniform sampler2D tex; uniform int hasalpha; uniform float seed;
float ign(vec2 p){ return fract(52.9829189*fract(dot(p,vec2(.06711056,.00583715)))); }
void main(){ if(hasalpha==1 && textureLod(tex,UV,1.).a < .25+.5*fract(ign(gl_FragCoord.xy)+seed)) discard; }"""
FRAG = """#version 450
in vec3 P, N, T, B; in vec2 UV; out vec4 o;
uniform vec3 eye; uniform float seed;
uniform int kind; uniform sampler2D tex, tex2, tooth; uniform int hasalpha; uniform vec3 base; uniform float rough, metal, spec, glow; uniform vec2 size;
// lamp
uniform vec3 Lp, Ld, Lc; uniform vec2 Lk; uniform float Lr; uniform mat4 Ls; uniform sampler2DShadow Lm;
// two shaped lights (a window, a door ajar): S0 middle of the source, Sj this moment's point of it, Fc a point of the frame, Fd its normal, A corner on the table, I inverse of its sides
uniform vec3 S0[2], Sj[2], Fc[2], Fd[2], Gc[2]; uniform vec2 A[2]; uniform mat2 I[2]; uniform vec4 G[2]; uniform mat4 Gs[2]; uniform sampler2DShadow Gm[2]; uniform float Gsoft[2];
// a lit screen on the table: Tj this moment's point, its colour, the screen's own frame
uniform vec3 Tj, Tc, T0, Tu, Tv, Tn; uniform vec3 Tm[8]; uniform vec2 Tk; uniform mat4 Ts; uniform sampler2DShadow Tsm;
// room
uniform vec3 Dd, Dc; uniform mat4 Ds; uniform sampler2DShadow Dm;
const float PI=3.14159265;
float ign(vec2 p){ return fract(52.9829189*fract(dot(p,vec2(.06711056,.00583715)))); }
float shadow(sampler2DShadow m, mat4 S, float bias){ vec4 q=S*vec4(P,1.); vec3 c=q.xyz/q.w*.5+.5; if(any(lessThan(c.xy,vec2(.002)))||any(greaterThan(c.xy,vec2(.998)))) return 1.; return texture(m,vec3(c.xy,c.z-bias)); }
float pane(int w, vec3 from, vec3 dir){                               // is the way from a place in a direction free through the opening?
  float k=dot(Fc[w]-from,Fd[w])/dot(dir,Fd[w]); if(k<0.) return 0.; vec3 c=from+dir*k; vec3 q=S0[w]+(c-S0[w])*(-S0[w].z/(c.z-S0[w].z)); vec2 u=I[w]*(q.xy-A[w]); vec4 g=G[w]; vec2 e=max(g.zw*.16,vec2(.004));
  vec2 i=smoothstep(-e,e,u)*(1.-smoothstep(1.-e,1.+e,u)); if(g.z<=0.) return i.x*i.y; vec2 f=abs(fract(u*g.xy+.5)-.5)/g.xy; vec2 m=vec2(u.x*g.x<.5||u.x*g.x>g.x-.5?1.:smoothstep(g.z-e.x,g.z+e.x,f.x), u.y*g.y<.5||u.y*g.y>g.y-.5?1.:smoothstep(g.w-e.y,g.w+e.y,f.y)); return i.x*i.y*m.x*m.y; }
float ggx(vec3 n, vec3 v, vec3 l, float a, float f0){ vec3 h=normalize(v+l); float nh=max(dot(n,h),0.), nv=max(dot(n,v),1e-3), nl=max(dot(n,l),0.), a2=a*a; float d=nh*nh*(a2-1.)+1.; float D=a2/(PI*d*d);
  float k=a*.5; float V=1./((nv*(1.-k)+k)*(nl*(1.-k)+k)*4.); float fr=f0+(1.-f0)*pow(1.-max(dot(v,h),0.),5.); return D*V*fr*nl; }
vec3 env(vec3 r){                                                     // what a mirror would see from here
  vec3 c=mix(vec3(.0016,.0022,.0030),vec3(.0045,.0042,.0042),smoothstep(-.2,.9,r.z));
  if(r.z<-.02){ vec3 q=P+r*(-P.z/r.z); vec3 l=Lp-q; float w=smoothstep(Lk.x,Lk.y,dot(normalize(-l),Ld))/dot(l,l)*max(normalize(l).z,0.); c=vec3(.030,.017,.010)*(Lc*w+vec3(.03)); return c; }
  vec3 l=normalize(Lp-P); float s=Lr/length(Lp-P); c+=Lc*smoothstep(cos(s*1.35),cos(s*.9),dot(r,l))/(PI*Lr*Lr)*.22;
  float k=dot(T0-P,Tn)/dot(r,Tn); if(k>0.){ vec3 q=P+r*k-T0; vec2 u=vec2(dot(q,Tu)/dot(Tu,Tu),dot(q,Tv)/dot(Tv,Tv)); if(abs(u.x)<.5&&abs(u.y)<.5) c+=Tm[int((u.x+.5)*3.999)+4*int((u.y+.5)*1.999)]*3.; }
  return c; }
void main(){
  vec3 V=normalize(eye-P), n=normalize(N); if(dot(n,V)<0.) n=-n; vec3 al=base; float R=rough, F0=spec, mt=metal; vec3 em=vec3(0.);
  if(kind==1){ vec4 t=texture(tex,UV,-.6); if(hasalpha==1 && t.a<.02+.96*fract(ign(gl_FragCoord.xy)+seed)) discard; al=t.rgb; float l=dot(al,vec3(.33)); R=mix(.50,rough,smoothstep(.02,.4,l)); F0=.035;
    vec2 b=texture(tooth,UV*size/11.).rg-.5; n=normalize(n+(T*b.x+B*b.y)*.34*step(.2,l)); }
  else if(kind==2){ vec4 t=texture(tex,UV,-.5); al=t.rgb*base; R=t.a; vec3 q=texture(tex2,UV,-.3).rgb*2.-1.; n=normalize(T*q.x+B*q.y+n*max(q.z,.2)); F0=.036; }
  else if(kind==5){ em=texture(tex,UV).rgb*glow; al=vec3(.003); }
  else if(kind==3){ vec2 b=texture(tooth,UV*size+P.xz*40.).rg-.5; R=clamp(R+b.x*.10,.05,1.); }
  float a=max(R*R,.0025); vec3 c=vec3(0.), sp=vec3(0.);
  vec3 l=Lp-P; float d=length(l); l/=d; float nl=dot(n,l); float v=smoothstep(Lk.x,Lk.y,dot(-l,Ld)); if(nl>0.&&v>0.&&dot(N,l)*sign(dot(N,V))>0.){ v*=shadow(Lm,Ls,.00016/d)/(d*d); c+=Lc*nl*v; sp+=Lc*ggx(n,V,l,clamp(a+Lr*.5/d,0.,1.),F0)*v*PI; }
  for(int w=0;w<2;w++) if(Gc[w].b+Gc[w].r>0.){ l=normalize(Sj[w]-P); nl=dot(n,l); if(nl>0.){ v=pane(w,P,Sj[w]-P); if(v>0.){ v*=w==0?shadow(Gm[0],Gs[0],.00045):shadow(Gm[1],Gs[1],.00045); c+=Gc[w]*nl*v; sp+=Gc[w]*ggx(n,V,l,clamp(a+Gsoft[w],0.,1.),F0)*v*PI; } } }
  l=Tj-P; d=length(l); l/=d; nl=dot(n,l); v=max(dot(-l,Tn),0.); v=v*smoothstep(Tk.x,Tk.y,v); if(nl>0.&&v>0.){ v*=shadow(Tsm,Ts,.0009)/(d*d); c+=Tc*nl*v; sp+=Tc*ggx(n,V,l,clamp(a+.06/d*.3,0.,1.),F0)*v*PI; }
  nl=dot(n,Dd); if(nl>0.) c+=Dc*nl*2.*shadow(Dm,Ds,.0016);
  vec3 r=reflect(-V,n); float nv=max(dot(n,V),0.), fr=F0+(1.-F0)*pow(1.-nv,5.);
  if(kind==4){ vec3 e=env(r); float k=min(1.,(.04+.96*pow(1.-nv,5.))*1.7); o=vec4(e*k,k); return; }   // glass: the mirror over what lies behind
  vec3 dif=al*c*(1.-mt)/PI, s=sp/PI*mix(vec3(1.),al/max(F0,.02),mt);
  s+=env(r)*mix(vec3(fr),al*mix(1.,1.3,fr),mt)*(1.-smoothstep(.25,.75,R))*(mt>.5?1.:1.);
  o=vec4(dif+s+em,1.); }"""


def halton(i, b):
    f, r = 1.0, 0.0
    while i > 0: f /= b; r += f * (i % b); i //= b
    return r


def unit(v): v = np.asarray(v, float); return v / np.linalg.norm(v)
def side(f, up=(0, 0, 1)):
    r = np.cross(f, up); r = unit(r) if np.linalg.norm(r) > 1e-6 else np.array([1.0, 0, 0]); return r, np.cross(r, f)


def T3(x, y, z): m = np.eye(4); m[:3, 3] = x, y, z; return m
def Rz(d): a = math.radians(d); m = np.eye(4); m[:2, :2] = [[math.cos(a), -math.sin(a)], [math.sin(a), math.cos(a)]]; return m
def Rx(d): a = math.radians(d); m = np.eye(4); m[1:3, 1:3] = [[math.cos(a), -math.sin(a)], [math.sin(a), math.cos(a)]]; return m
def Ry(d): a = math.radians(d); m = np.eye(4); m[0, 0] = m[2, 2] = math.cos(a); m[0, 2], m[2, 0] = math.sin(a), -math.sin(a); return m
def S3(k): return np.diag([k, k, k, 1.0])
def put(x, y, rot=0.0, z=0.0, tilt=(0, 0)): return T3(x * MM, y * MM, z * MM) @ Rz(rot) @ Rx(tilt[0]) @ Ry(tilt[1])


def view(eye, f, up=(0, 0, 1)):
    r, u = side(f, up); m = np.eye(4); m[0, :3], m[1, :3], m[2, :3] = r, u, -np.asarray(f); m[:3, 3] = -m[:3, :3] @ np.asarray(eye); return m


def persp(l, asp, n, f, sx=0.0, sy=0.0): return np.array([[l / asp, 0, sx, 0], [0, l, sy, 0], [0, 0, (f + n) / (n - f), 2 * f * n / (n - f)], [0, 0, -1, 0]])
def ortho(s, n, f): return np.array([[1 / s, 0, 0, 0], [0, 1 / s, 0, 0], [0, 0, -2 / (f - n), -(f + n) / (f - n)], [0, 0, 0, 1]])


class Window:
    """The same as evidence_table.window: a patch drawn on the table (mm) and the direction its light comes from. power() in the stage's watts."""
    def __init__(s, at, along, up, cols, rows, azim, elev, bar=3.4, dist=.45, far=2.4, src=.022):
        a, e = math.radians(azim), math.radians(elev); s.d = np.array([math.sin(a) * math.cos(e), math.cos(a) * math.cos(e), math.sin(e)]); s.A, U, V = (np.array(q, float) * MM for q in (at, along, up)); s.mid = np.append(s.A + U / 2 + V / 2, 0.0)
        s.S, s.c, s.src = s.mid + s.d * far, s.mid + s.d * dist, src; s.I = np.linalg.inv(np.stack([U, V], 1)); s.G = (cols, rows, bar * MM / np.linalg.norm(U) / 2, bar * MM / np.linalg.norm(V) / 2)
        q = -s.d; s.r, s.u = side(q); s.size = max(np.linalg.norm(U), np.linalg.norm(V)) * .75 + .04; h = math.radians(12); s.k = math.tan(h) / (math.tan(h) - h) / (math.pi * far * far)


class Table:
    def __init__(s, w, h):
        os.environ.setdefault("LP_NUM_THREADS", os.environ.get("OMP_NUM_THREADS", "2")); s.c = c = moderngl.create_standalone_context(backend="egl"); s.w, s.h = w, h
        s.pm, s.ps = c.program(vertex_shader=VERT, fragment_shader=FRAG), c.program(vertex_shader=VERT, fragment_shader=SHADE)
        t = c.texture((w, h), 4, dtype="f4"); s.sum = c.framebuffer([t], c.depth_renderbuffer((w, h))); s.maps = {}
        for k in ("L", "G", "B", "T", "D"): d = c.depth_texture((SH, SH)); d.compare_func = "<="; d.filter = (moderngl.LINEAR, moderngl.LINEAR); d.repeat_x = d.repeat_y = False; s.maps[k] = (d, c.framebuffer(depth_attachment=d))
        z = np.load(CACHE / "table.npz"); s.mesh = {}; s.M0 = {}; s.mat = {}; s.stand = z["stand"]
        for k in z.files:
            if k.endswith(".v"):
                n = k[:-2]; v, i = c.buffer(z[k].tobytes()), c.buffer(z[n + ".i"].tobytes()); s.M0[n], s.mat[n] = z[n + ".m"], str(z[n + ".mat"])
                s.mesh[n] = (c.vertex_array(s.pm, [(v, "3f 3f 2f", "p", "n", "uv")], i), c.vertex_array(s.ps, [(v, "3f 12x 2f", "p", "uv")], i))
        s.tx = {}; r = np.random.default_rng(4); q = np.fft.irfft2(np.fft.rfft2(r.standard_normal((1024, 1024))) * np.exp(-.5 * (np.hypot(np.fft.fftfreq(1024)[:, None], np.fft.rfftfreq(1024)) / .11) ** 2)); gy, gx = np.gradient(q / q.std()); s.tx["tooth"] = s.tex(np.stack([np.clip(.5 + gx * .32, 0, 1), np.clip(.5 + gy * .32, 0, 1)], -1), "tooth", repeat=True)

    def tex(s, a, name=None, srgb=False, repeat=False):
        a = np.ascontiguousarray((a * 255 + .5).astype(np.uint8) if a.dtype != np.uint8 else a); s.c.pack_alignment = 1
        t = s.c.texture((a.shape[1], a.shape[0]), a.shape[2], a[::-1].tobytes(), alignment=1, internal_format={3: 0x8C41, 4: 0x8C43}[a.shape[2]] if srgb else None); t.repeat_x = t.repeat_y = repeat; t.build_mipmaps(); t.filter = (moderngl.LINEAR_MIPMAP_LINEAR, moderngl.LINEAR); t.anisotropy = 8.0; return t

    def pic(s, name):
        if name not in s.tx:
            if name == "oak": a, r = np.load(CACHE / "oak_colour.npy"), np.load(CACHE / "oak_rough.npy")[..., :1]; s.tx["oak"] = s.tex(np.dstack([a, r]), srgb=True); s.tx["oak2"] = s.tex(np.load(CACHE / "oak_normal.npy"))
            else: a = cv2.imread(str(TEX / f"{name}.png"), -1); s.tx[name] = s.tex(np.ascontiguousarray(a[..., [2, 1, 0, 3]] if a.shape[2] == 4 else a[..., ::-1]), srgb=True)
        return s.tx[name]

    def draw(s, scene, t, n=32, shutter=.5, seed=0):
        """scene(t) -> dict (see shots.py). Returns linear light, h x w x 3."""
        c, w, h = s.c, s.w, s.h; total = np.zeros((h, w, 3), np.float64); s.sum.use(); s.sum.clear(0, 0, 0, 0, 1.0); first = True; acc = None
        if not hasattr(s, "one"): s.one = c.framebuffer([c.texture((w, h), 4, dtype="f2")], c.depth_renderbuffer((w, h))); s.add = c.program(vertex_shader="#version 450\nout vec2 uv;void main(){uv=vec2(float((gl_VertexID<<1)&2),float(gl_VertexID&2));gl_Position=vec4(uv*2.-1.,0.,1.);}", fragment_shader="#version 450\nin vec2 uv;out vec4 o;uniform sampler2D a;uniform float k,lim;void main(){vec4 q=texture(a,uv);float m=max(q.r,max(q.g,q.b));o=q*k*min(1.,lim/max(m,1e-6));}"); s.vq = c.vertex_array(s.add, [])
        for i in range(n):
            k = i + 1 + seed * n; H = lambda b: halton(k, b); g = scene(t + ((i + .5) / n - .5) * shutter / F.FPS); s.moment(g, H, (i * .61803398875) % 1.0, i, n)
            s.sum.use(); c.disable(moderngl.DEPTH_TEST | moderngl.CULL_FACE); c.enable(moderngl.BLEND); c.blend_func = moderngl.ONE, moderngl.ONE; s.one.color_attachments[0].use(0); s.add["a"], s.add["k"], s.add["lim"] = 0, 1 / n, 12.0; s.vq.render(moderngl.TRIANGLES, 3); c.disable(moderngl.BLEND)
        return np.frombuffer(s.sum.read(components=4, dtype="f4"), np.float32).reshape(h, w, 4)[::-1, :, :3].copy()

    def moment(s, g, H, seed, i, n):
        c, p = s.c, s.pm; disc = lambda a, b, r: (r * math.sqrt(a) * math.cos(6.2831853 * b), r * math.sqrt(a) * math.sin(6.2831853 * b)); S = {}
        L = g["lamp"]; f = unit(np.array(L["to"]) - L["at"]); r, u = side(f); x, y = disc(H(2), H(3), L["radius"]); Lp = np.array(L["at"], float) + r * x + u * y; S["L"] = persp(1 / math.tan(math.radians(L["deg"] / 2 + 3)), 1, .05, 1.2) @ view(Lp, unit(np.array(L["to"]) - Lp))
        ws = []                                                                                                      # (window, colour x watts [or its parts' colours], name of its shadow map)
        for W, col, nm in ((g["window"], g["gold"], "G"), (g["door"], g["blue"], "B")):
            if W is None: ws.append(None); continue
            a, b = (H(5), H(7)) if nm == "G" else (H(7), (H(5) + .37) % 1.0); Sj = W.S + W.r * (a - .5) * W.src + W.u * (b - .5) * W.src; col = np.asarray(col, float); col = col[int(a * 4) + 4 * int(b * 2)] if col.ndim == 2 else col; S[nm] = ortho(W.size, -.25, .25) @ view(W.mid, unit(W.mid - Sj)); ws.append((W, Sj, col * W.k, nm))
        V = g.get("screen") or dict(at=(0, 0, 1), to=(0, 0, 0), size=(.1, .1), spread=150, power=0.0, parts=np.zeros((8, 3))); f = unit(np.array(V["to"]) - V["at"]); r, u = side(f); a, b = H(11), H(13); q = int(a * 4) + 4 * int(b * 2); tu, tv = -r * V["size"][0], u * V["size"][1]; Tj = np.array(V["at"], float) + tu * (a - .5) + tv * (b - .5); S["T"] = persp(1 / math.tan(math.radians(50)), 1, .02, 1.2) @ view(Tj, unit(np.array(V["to"]) - Tj))
        z = .06 + .94 * H(17); a = 6.2831853 * ((H(19) + i / n) % 1.0); D = np.array([math.cos(a) * math.sqrt(1 - z * z), math.sin(a) * math.sqrt(1 - z * z), z]); S["D"] = ortho(.30, -.35, .35) @ view(np.array(g.get("mid", (.02, .01, 0.0))), -D)
        put = lambda q, k, v: q[k].write(np.asarray(v, "f4").T.tobytes() if np.ndim(v) == 2 else np.asarray(v, "f4").tobytes()) if k in q else None
        items = g["items"]; c.enable(moderngl.DEPTH_TEST); c.disable(moderngl.BLEND | moderngl.CULL_FACE)
        for k, m in S.items():                                                                                       # shadows from exactly this moment's lights
            if k == "T" and V["power"] <= 0: continue
            s.maps[k][1].use(); s.maps[k][1].clear(depth=1.0); put(s.ps, "VP", m); put(s.ps, "seed", seed)
            for it in items:
                mt = it["mat"]
                if mt["kind"] == 4 or it.get("noshadow"): continue
                put(s.ps, "M", it["M"]); s.ps["hasalpha"] = int(mt.get("alpha", 0))
                if mt.get("alpha"): s.pic(mt["tex"]).use(0); s.ps["tex"] = 0
                s.mesh[it["mesh"]][1].render()
        C = g["cam"]; eye, at = np.array(C["eye"], float), np.array(C["at"], float); f = unit(at - eye); r, u = side(f); r, u = r * math.cos(C.get("roll", 0)) + u * math.sin(C.get("roll", 0)), u * math.cos(C.get("roll", 0)) - r * math.sin(C.get("roll", 0)); lens = C["mm"] / 18.0 * 16 / 9 * .5 * 2 / 2; lens = C["mm"] / 36.0 * 2 * s.w / s.h
        ax, ay = disc(H(23), (H(29) + i * .618) % 1.0, C["mm"] / 2000 / C["fstop"]); fd = C.get("focus") or float(np.linalg.norm(at - eye)); e = eye + r * ax + u * ay; m = np.eye(4); m[0, :3], m[1, :3], m[2, :3] = r, u, -f; m[:3, 3] = -m[:3, :3] @ e
        jx, jy = (H(31) - .5) * 2 / s.w, (H(37) - .5) * 2 / s.h; VP = persp(lens, s.w / s.h, .02, 4.0, -(lens / (s.w / s.h) * ax / fd) - jx, -(lens * ay / fd) - jy) @ m
        put(p, "VP", VP); put(p, "eye", e); put(p, "seed", seed); put(p, "Lp", Lp); put(p, "Ld", unit(np.array(L["to"]) - L["at"])); put(p, "Lc", np.array(L["rgb"]) * L["power"]); ca = math.cos(math.radians(L["deg"] / 2)); put(p, "Lk", (ca, ca + (1 - ca) * L.get("blend", 1.0))); put(p, "Lr", L["radius"]); put(p, "Ls", S["L"])
        z3, arr = np.zeros(3), lambda fn, d: np.concatenate([np.asarray(fn(*q) if q else d, "f4").ravel() for q in ws])
        for k, fn, d in (("S0", lambda W, Sj, c_, nm: W.S, z3), ("Sj", lambda W, Sj, c_, nm: Sj, z3), ("Fc", lambda W, Sj, c_, nm: W.c, z3), ("Fd", lambda W, Sj, c_, nm: W.d, z3), ("Gc", lambda W, Sj, c_, nm: c_, z3), ("A", lambda W, Sj, c_, nm: W.A, np.zeros(2)), ("I", lambda W, Sj, c_, nm: W.I.T, np.zeros(4)), ("G", lambda W, Sj, c_, nm: W.G, np.zeros(4)), ("Gs", lambda W, Sj, c_, nm: S[nm].T, np.zeros(16)), ("Gsoft", lambda W, Sj, c_, nm: np.array([W.src / 2.4]), np.zeros(1))):
            if k in p: p[k].write(arr(fn, d).astype("f4").tobytes())
        tc = np.asarray(V["parts"], float) * V["power"]; put(p, "Tj", Tj); put(p, "Tc", tc[q] * V["size"][0] * V["size"][1]); put(p, "T0", V["at"]); put(p, "Tu", tu); put(p, "Tv", tv); put(p, "Tn", unit(np.array(V["to"]) - V["at"])); put(p, "Tm", tc); ca = math.cos(math.radians(V["spread"] / 2)); put(p, "Tk", (ca, 1.0)); put(p, "Ts", S["T"])
        put(p, "Dd", D); put(p, "Dc", g["room"]); put(p, "Ds", S["D"])
        for j, k in enumerate(("L", "G", "B", "T", "D")): s.maps[k][0].use(4 + j)
        for nme, j in (("Lm", 4), ("Gm", (5, 6)), ("Tsm", 7), ("Dm", 8), ("tex", 0), ("tex2", 1), ("tooth", 2)):
            if nme in p: p[nme] = j
        s.tx["tooth"].use(2); s.one.use(); s.one.clear(0, 0, 0, 1, 1.0)
        for it in sorted(items, key=lambda q: q["mat"]["kind"] == 4):
            mt = it["mat"]; put(p, "M", it["M"]); p["kind"] = mt["kind"]; p["hasalpha"] = int(mt.get("alpha", 0)); put(p, "base", mt.get("base", (1, 1, 1))); put(p, "rough", mt.get("rough", .8)); put(p, "metal", mt.get("metal", 0.0)); put(p, "spec", mt.get("spec", .04)); put(p, "glow", mt.get("glow", 0.0)); put(p, "size", mt.get("size", (1, 1)))
            if "tex" in mt: s.pic(mt["tex"]).use(0)
            if mt["kind"] == 2: s.tx["oak2"].use(1)
            if mt["kind"] == 4: c.enable(moderngl.BLEND); c.blend_func = moderngl.ONE, moderngl.ONE_MINUS_SRC_ALPHA; s.one.depth_mask = False
            s.mesh[it["mesh"]][0].render()
            if mt["kind"] == 4: c.disable(moderngl.BLEND); s.one.depth_mask = True
