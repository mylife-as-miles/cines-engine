"""The evidence table in motion: OpenGL off screen, built for this one table. Two steps.

bake   Once per shot, for everything that lies still: how much of the lamp, of the window, of the room and of a lit screen reaches each
       point, as the mean of some two hundred points of every light with a true shadow map each. Kept in the thing's own paper (a light
       map) or in its corners. Without the lamp's cone and without the window's bars, so that the lamp can turn its head and the window's
       light can creep while the shadows stay true.
draw   A frame is the mean of a few moments; each has its own instant inside the shutter and its own point of the lens, so motion blur and
       depth of field are real averages. What moves is lit live, throws live shadows on what lies still, and is shadowed by it.

Light is linear; film.finish prints it. Metres, z up, the table's top is z = 0. Meshes and oak come from the Blender stage
(scenes/stages/evidence_export.py); the things of this film's own are in kit.py.

A shot is an object with   seconds, still (list of items), and functions of time  moving(t) -> items, camera(t), light(t)
An item is                 dict(mesh=name, M=4x4, mat=dict(kind=..., tex=...))
light(t) ->                lamp=dict(at, to, deg, blend, radius, rgb, power), window=Window or None, gold=rgb, room=rgb, screen=dict or None, glow=rgb
"""
import math
import os
import sys
from pathlib import Path
import cv2
import moderngl
import numpy as np
sys.path[:0] = [str(Path(__file__).resolve().parent), str(Path(__file__).resolve().parents[1])]
import film as F  # noqa: E402
from gl3 import CACHE, MM, TEX, Window, halton, ortho, persp, side, unit, view  # noqa: E402,F401

VERSION = "#version 450\n"
HEAD = """const float PI=3.14159265;
float ign(vec2 p){ return fract(52.9829189*fract(dot(p,vec2(.06711056,.00583715)))); }
"""
VERT = HEAD + """in vec3 p, n; in vec2 uv; uniform mat4 M, VP; uniform int base0; uniform sampler2D vmap; out vec3 P, N, T, B; out vec2 UV; out vec4 LM;
void main(){ vec4 q=M*vec4(p,1.); P=q.xyz; mat3 R=mat3(M); N=normalize(R*n); T=normalize(R[0]); B=normalize(R[1]); UV=uv; LM=vec4(0.);
#if LMODE==2
  int i=base0+gl_VertexID; LM=texelFetch(vmap,ivec2(i%4096,i/4096),0);
#endif
  gl_Position=VP*q; }"""
VUV = HEAD + """in vec3 p, n; in vec2 uv; uniform mat4 M; out vec3 P, N; void main(){ vec4 q=M*vec4(p,1.); P=q.xyz; N=normalize(mat3(M)*n); gl_Position=vec4(uv*2.-1.,0.,1.); }"""
VPT = HEAD + """in vec3 p, n; uniform mat4 M; uniform int base0; uniform vec2 dim; out vec3 P, N; void main(){ vec4 q=M*vec4(p,1.); P=q.xyz; N=normalize(mat3(M)*n); int i=base0+gl_VertexID; gl_Position=vec4((vec2(i%4096,i/4096)+.5)/dim*2.-1.,0.,1.); gl_PointSize=1.; }"""
SHADE = HEAD + """in vec2 UV; uniform sampler2D tex; uniform int hasalpha; uniform float seed;
void main(){ if(hasalpha==1 && textureLod(tex,UV,1.).a < .25+.5*fract(ign(gl_FragCoord.xy)+seed)) discard; }"""
SH = """float sh(sampler2DShadow m, mat4 S, vec3 P, float bias){ vec4 q=S*vec4(P,1.); if(q.w<=0.) return 1.; vec3 c=q.xyz/q.w*.5+.5; if(any(lessThan(c,vec3(.001)))||any(greaterThan(c,vec3(.999)))) return 1.; return texture(m,vec3(c.xy,c.z-bias)); }
"""
BAKE = HEAD + SH + """in vec3 P, N; out vec4 o; uniform vec3 Lp, Gd, Dd, Tj, Tn; uniform mat4 Ls, Gs, Ds, Ts; uniform sampler2DShadow Lm, Gm, Dm, Tm; uniform vec4 on; uniform float Ta;
void main(){ vec3 n=normalize(N); vec4 r=vec4(0.); vec3 l=Lp-P; float d=length(l); l/=d; float k=dot(n,l); if(k>0.&&on.x>0.) r.x=k/(d*d)*sh(Lm,Ls,P+n*.00010,.00010/d);
  k=dot(n,Gd); if(k>0.&&on.y>0.) r.y=k*sh(Gm,Gs,P+n*.00012,.00020); k=dot(n,Dd); if(k>0.) r.z=2.*k*sh(Dm,Ds,P+n*.0002,.0009);
  if(on.w>0.){ l=Tj-P; d=max(length(l),.004); l/=d; k=dot(n,l); float e=max(dot(-l,Tn),0.); if(k>0.) r.w=Ta*k*e/(d*d)*sh(Tm,Ts,P+n*.0002,.0006); } o=r; }"""
FRAG = HEAD + SH + """in vec3 P, N, T, B; in vec2 UV; in vec4 LM; out vec4 o;
uniform vec3 eye; uniform float seed; uniform sampler2D tex, tex2, tooth, lmap; uniform vec3 base; uniform float rough, metal, spec, glow; uniform vec2 size;
uniform vec3 Lp, L0, Ld, Lc; uniform vec2 Lk; uniform float Lr; uniform mat4 Ls; uniform sampler2DShadow Lm, Lq;      // lamp: this moment's point, its middle; Lm all, Lq only what moves
uniform vec3 S0, Sj, Gd, Gc, Fc, Fd; uniform vec2 A; uniform mat2 I; uniform vec4 G; uniform float Gsoft; uniform mat4 Gs; uniform sampler2DShadow Gm, Gq;                      // window
uniform vec3 Dd, Dc; uniform mat4 Ds; uniform sampler2DShadow Dm, Dq;                                                  // room
uniform vec3 Tc, Tj, Tn, Qa, Qx, Qy; uniform mat4 Ts; uniform sampler2DShadow Tm; uniform float Ta;                                // a lit screen: its light
uniform vec3 wall, ground; uniform vec4 pic;                                                                           // what a mirror sees: the room above, the table; pic: the window as an object in a wall 1.7 m behind the table (its middle x and z, half width, half height, m)
uniform float thru, press, leak;                                                                                        // paper: how much light comes through it, how deep its letters are pressed in; leak: what a moving sheet lets through to what lies below
uniform sampler2D ink; uniform vec4 inkbox;                                                                            // words that lie on a thing's own picture, in its uv
float pane(vec3 from, vec3 dir){ float k=dot(Fc-from,Fd)/dot(dir,Fd); if(k<0.) return 0.; vec3 c=from+dir*k; vec3 q=S0+(c-S0)*(-S0.z/(c.z-S0.z)); vec2 u=I*(q.xy-A); vec2 e=max(G.zw*.16,vec2(.004));
  vec2 i=smoothstep(-e,e,u)*(1.-smoothstep(1.-e,1.+e,u)); if(G.z<=0.) return i.x*i.y; vec2 f=abs(fract(u*G.xy+.5)-.5)/G.xy; vec2 m=vec2(u.x*G.x<.5||u.x*G.x>G.x-.5?1.:smoothstep(G.z-e.x,G.z+e.x,f.x), u.y*G.y<.5||u.y*G.y>G.y-.5?1.:smoothstep(G.w-e.y,G.w+e.y,f.y)); return i.x*i.y*m.x*m.y; }
vec3 edge(vec3 a, vec3 b){ float x=dot(a,b); float y=abs(x), v=(.8543985+(.4965155+.0145206*y)*y)/(3.4175940+(4.1616724+y)*y), t=x>0.?v:.5/sqrt(max(1.-x*x,1e-7))-v; return cross(a,b)*t*6.2831853; }
float ggx(vec3 n, vec3 v, vec3 l, float a, float f0){ vec3 h=normalize(v+l); float nh=max(dot(n,h),0.), nv=max(dot(n,v),1e-3), nl=max(dot(n,l),0.), a2=a*a; float d=nh*nh*(a2-1.)+1.; float k=a*.5; float x=1.-max(dot(v,h),0.); x*=x*x*x*x; return a2/(PI*d*d)/((nv*(1.-k)+k)*(nl*(1.-k)+k)*4.)*(f0+(1.-f0)*x)*nl; }
vec3 env(vec3 r){ vec3 c=mix(wall*.35,wall,smoothstep(-.2,.9,r.z));
  if(r.z<-.02){ vec3 q=P+r*(-P.z/r.z); vec3 l=L0-q; float w=smoothstep(Lk.x,Lk.y,dot(normalize(-l),Ld))/dot(l,l)*max(normalize(l).z,0.); return ground*(Lc*w/PI+vec3(.03)); }
  vec3 l=normalize(L0-P); float s=Lr/length(L0-P); c+=Lc*smoothstep(cos(s*1.35),cos(s*.9),dot(r,l))/(PI*Lr*Lr)*.22;
#if PICW
  if(r.y>.02){ vec3 q=P+r*((1.7-P.y)/r.y); vec2 u=(q.xz-pic.xy)/pic.zw; vec2 d=abs(vec2(u.x,u.y-.40))*pic.zw; float w=(1.-smoothstep(.985,1.015,abs(u.x)))*(1.-smoothstep(.985,1.015,abs(u.y)))*smoothstep(.015,.021,d.x)*smoothstep(.013,.019,d.y); float e=abs(u.x)-.50-.10*u.y*u.y, cu=smoothstep(0.,.05,e); w*=mix(.80+.20*smoothstep(-1.,1.,u.y),.34+.13*sin(u.x*41.+1.3*sin(u.y*2.))+.05*sin(u.x*97.),cu); c+=Gc*vec3(1.,1.03,1.)*w*.74; }
#endif
  return c; }
void main(){
  vec3 V=normalize(eye-P), g=normalize(N); if(dot(g,V)<0.) g=-g; vec3 n=g, al=base; float R=rough, F0=spec, mt=metal; vec3 em=vec3(0.);
#if KIND==1
  vec4 t=texture(tex,UV,-.6);
  #if ALPHA
  if(t.a<.02+.96*fract(ign(gl_FragCoord.xy)+seed)) discard;
  #endif
  al=t.rgb*base;
  #if INKED
  vec2 kk=(UV-inkbox.xy)*inkbox.zw; if(all(greaterThan(kk,vec2(0.)))&&all(lessThan(kk,vec2(1.)))) al*=1.-texture(ink,kk,-.5).r;
  #endif
  if(press>0.){ vec3 q=L0-P; q-=g*dot(q,g); q=normalize(q); vec3 px=dFdx(P), py=dFdy(P); float aa=dot(px,px), bb=dot(px,py), cc=dot(py,py), x=dot(q,px), y=dot(q,py), dd=max(aa*cc-bb*bb,1e-20); vec2 s_=(x*cc-y*bb)/dd*dFdx(UV)+(y*aa-x*bb)/dd*dFdy(UV); s_*=.00015;      // a place .15 mm nearer to the lamp, in uv
    #if INKED
    n=normalize(n+q*press*(texture(ink,kk+s_*inkbox.zw,-.5).r-texture(ink,kk-s_*inkbox.zw,-.5).r));
    #else
    n=normalize(n-q*press*dot(texture(tex,UV+s_,-.6).rgb-texture(tex,UV-s_,-.6).rgb,vec3(.33)));
    #endif
  }
  float lu=dot(al,vec3(.33)); R=mix(.62,rough,smoothstep(.02,.4,lu)); F0=mix(.006,.030,smoothstep(.02,.4,lu)); vec2 b=texture(tooth,UV*size/11.).rg-.5; n=normalize(n+(T*b.x+B*b.y)*.34*step(.2,lu));
#elif KIND==2
  vec4 t=texture(tex,UV,-.5); al=t.rgb*base; R=max(t.a,.50); vec3 q_=texture(tex2,UV,.9).rgb*2.-1.; n=normalize(T*q_.x+B*q_.y+n*max(q_.z,.75)); F0=.030;
#elif KIND==3
  vec2 b=texture(tooth,UV*size+P.xz*40.).rg-.5; R=clamp(R+b.x*.10,.05,1.);
#elif KIND==5
  em=texture(tex,UV).rgb*glow; al=vec3(.003); if(press>0.){ vec2 q=texture(tex2,UV,-.6).rg*press; R=mix(rough,.36,q.r*.85); al+=.16*q.g; em*=1.-.05*q.r-.25*q.g; }      // finger marks spread the lamp's light, dust catches it
#elif KIND==6
  vec2 uu=UV*size; al=texture(tex,uu,-.4).rgb*base*(.80+.40*texture(tooth,uu*.231).r); vec2 q_=texture(tex2,uu,-.3).rg*2.-1.; n=normalize(n+(T*q_.x+B*q_.y)*.9);
#elif KIND==8
  vec4 t=texture(tex,UV,-.7); al=t.rgb*base; R=clamp(.30+.34*t.a,.3,.75); { float h=dot(t.rgb,vec3(.5,.4,.1))*.0011+(texture(tooth,UV*52.).r-.5)*.00009; vec3 px=dFdx(P), py=dFdy(P), rx=cross(py,g), ry=cross(g,px); float dt=dot(px,rx); n=normalize(abs(dt)*g-sign(dt)*(dFdx(h)*rx+dFdy(h)*ry)); }      // skin: its own fine relief
#elif KIND==9
  vec4 t=texture(tex,UV*size,-.3); float tl=dot(t.rgb,vec3(.33)); al=base*(.55+.9*tl); { float h=tl*.0005; vec3 px=dFdx(P), py=dFdy(P), rx=cross(py,g), ry=cross(g,px); float dt=dot(px,rx); n=normalize(abs(dt)*g-sign(dt)*(dFdx(h)*rx+dFdy(h)*ry)); }
#elif KIND==7
  { float q=UV.y*3.+UV.x/metal, f=fract(q)-.5, far=smoothstep(.22,.60,fwidth(q)), h=.00018*cos(2.9*f)*(1.-far); vec3 px=dFdx(P), py=dFdy(P), rx=cross(py,g), ry=cross(g,px); float dt=dot(px,rx); n=normalize(abs(dt)*g-sign(dt)*(dFdx(h)*rx+dFdy(h)*ry));
    float ft=texture(tooth,vec2(UV.x*.055+.13*floor(q),q*.42)).r-.5, fi=texture(tooth,vec2(UV.x*.17,q*1.1)).r-.5; n=normalize(n+normalize(cross(g,V)+1e-5)*fi*.35*(1.-far)); al*=mix((1.-.62*smoothstep(.26,.50,abs(f)))*(1.+1.5*ft*.5+.7*fi),.84,far); mt=0.; }
#endif
  vec3 r=reflect(-V,n); float nv=max(dot(n,V),0.), x5=1.-nv; x5*=x5*x5*x5*x5;
#if KIND==4
  { vec3 q=env(r); float h=min(1.,(.04+.96*x5)*1.7); o=vec4(q*h,h); return; }                                            // glass: the mirror over what lies behind
#else
  float a=max(R*R,.0025); vec3 c=vec3(0.), sp=vec3(0.);
  #if LMODE==1
  vec4 lm=texture(lmap,UV);
  #else
  vec4 lm=LM;
  #endif
  vec3 l=L0-P; float d=length(l); l/=d; float v=smoothstep(Lk.x,Lk.y,dot(-l,Ld)), e, nl=dot(n,l), k;
  #if LMODE==0
  #if KIND==8
  { vec3 j=vec3(fract(seed*7.31),fract(seed*3.17),fract(seed*5.53))-.5; float w=sh(Lm,Ls,P+g*.0007+l*.0022+j*.0032,.0006/d)/(d*d); vec3 k3=vec3(.25,.15,.11), q=clamp((nl+k3)/(1.+k3),0.,1.); c+=Lc*v*q*q*(1.5-.5*q)*w; k=nl>0.?nl*sh(Lm,Ls,P+g*.0004,.0003/d)/(d*d):0.; e=0.; }
  #else
  e=dot(g,l)>0.&&nl>0.?nl*sh(Lm,Ls,P+g*.00016,.00013/d)/(d*d):0.; k=e;
  #endif
  #else
  { float q=max(dot(g,l),.05); k=lm.x;
    #if MOVING
    k*=mix(leak,1.,sh(Lq,Ls,P,.00010/d));
    #endif
    e=k*clamp(nl/q,0.,2.2); k=k/q*max(nl,0.); }
  #endif
  c+=Lc*e*v;
  #if KIND==1&&LMODE==0
  if(thru>0.) c+=Lc*v*max(-dot(g,l),0.)*sh(Lm,Ls,P-g*.0009,.0005/d)/(d*d)*thru*vec3(1.,.80,.52);                    // a leaf between the lamp and us
  #endif
  #if KIND!=6
  sp+=Lc*ggx(n,V,l,clamp(a+Lr*.5/d,0.,1.),F0)*v*PI*(k/max(max(nl,0.),.02));
  #endif
#if WIN
  nl=dot(n,Gd);
  #if PANES
  v=pane(P,(LMODE==0?Sj:S0)-P);
  #else
  v=1.;
  #endif
  #if LMODE==0
  k=dot(g,Gd)>0.&&nl>0.?sh(Gm,Gs,P+g*.0002,.0004):0.; e=k*max(nl,0.);
  #else
  { float q=max(dot(g,Gd),.05); k=lm.y/q;
    #if MOVING
    k*=sh(Gq,Gs,P,.0003);
    #endif
    e=k*q*clamp(nl/q,0.,2.2); }
  #endif
  c+=Gc*e*v; sp+=Gc*ggx(n,V,Gd,clamp(a+Gsoft,0.,1.),F0)*v*PI*k;
#endif
#if LMODE==0
  nl=dot(n,Dd); if(nl>0.) c+=Dc*nl*2.*sh(Dm,Ds,P+g*.0003,.0012);
#elif MOVING
  c+=Dc*lm.z*mix(1.,sh(Dq,Ds,P,.0006),clamp(2.*Dd.z,0.,1.));
#else
  c+=Dc*lm.z;
#endif
#if SCR==2
  { vec3 a=normalize(Qa-Qx-Qy-P), b=normalize(Qa+Qx-Qy-P), e_=normalize(Qa+Qx+Qy-P), f_=normalize(Qa-Qx+Qy-P); vec3 F=edge(a,b)+edge(b,e_)+edge(e_,f_)+edge(f_,a); if(dot(F,Qa-P)<0.) F=-F; float q=dot(n,F), m=length(F);
    c+=Tc*.5*max(q,(KIND==8||KIND==9)?.22*m*(.5+.5*q/max(m,1e-5)):0.)*smoothstep(0.,.0004,dot(P-Qa,Tn))*sh(Tm,Ts,P+g*.0004,.0010); }                     // a lit screen that moves: the whole of it at once (Lambert's edges)
#elif SCR
  #if LMODE==0
  l=Tj-P; d=max(length(l),.004); l/=d; c+=Tc*Ta*max(dot(n,l),0.)*max(dot(-l,Tn),0.)/(d*d)*sh(Tm,Ts,P+g*.0003,.0008);
  #elif MOVING
  c+=Tc*lm.w*sh(Tm,Ts,P+g*.0004,.0009);
  #else
  c+=Tc*lm.w;
  #endif
#endif
  float fr=F0+(1.-F0)*x5; vec3 s=sp/PI*mix(vec3(1.),al/max(F0,.02),mt);
  #if KIND==2
  s=min(sp,.05+.35*c)/PI;
  #endif
  #if KIND==6
  c*=1.+.55*x5; s=vec3(0.);
  #elif KIND==9
  c*=1.+1.1*x5; s=vec3(0.);
  #elif KIND==8
  s*=.9; s+=(wall*.6+Dc*.25)*fr*.5;
  #elif KIND!=1&&KIND!=7&&KIND!=2
  #if KIND==5
  if(press>0.){ float q=texture(tex2,UV,-.6).r*press; vec3 b=normalize(L0-P); float k_=acos(clamp(dot(r,b),-1.,1.)); s*=.32*q; s+=fr*mix(1.,.7,q)*(min(env(r),vec3(.2))+normalize(Lc+1e-6)*(1.9*(1.-smoothstep(.075,.150,k_))+3.6*(1.-smoothstep(.030,.052,k_)))); }      // a lamp in clean glass: its bright mouth in the softer shade
  else
  #endif
  s+=env(r)*mix(vec3(fr),al*mix(1.,1.3,fr),mt)*(1.-smoothstep(.22,.45,R));
  #endif
  o=vec4(al*c*(1.-mt)/PI+s+em,1.);
#endif
}"""
FLAGS = ("KIND", "LMODE", "ALPHA", "INKED", "MOVING", "WIN", "PANES", "SCR", "PICW")


class Engine:
    ANISO = float(os.environ.get("GFX_ANISO", 1))

    def __init__(s, w, h, sh=2048):
        os.environ.setdefault("LP_NUM_THREADS", os.environ.get("OMP_NUM_THREADS", "2")); s.c = c = moderngl.create_standalone_context(backend="egl"); s.w, s.h, s.SH = w, h, sh; c.pack_alignment = 1
        s.ps, s.pu, s.pv = (c.program(vertex_shader=VERSION + "#define LMODE 0\n" + a, fragment_shader=VERSION + b) for a, b in ((VERT, SHADE), (VUV, BAKE), (VPT, BAKE))); s.variants = {}
        s.one = c.framebuffer([c.texture((w, h), 4, dtype="f2")], c.depth_renderbuffer((w, h))); s.sum = c.framebuffer([c.texture((w, h), 4, dtype="f4")]); s.maps = {}
        for k in ("L", "G", "D", "T", "Lq", "Gq", "Dq"): z = sh if k in "LGDT" else 1024; d = c.depth_texture((z, z)); d.compare_func = "<="; d.filter = (moderngl.LINEAR, moderngl.LINEAR); d.repeat_x = d.repeat_y = False; s.maps[k] = (d, c.framebuffer(depth_attachment=d))
        s.add = c.program(vertex_shader="#version 450\nvoid main(){vec2 u=vec2(float((gl_VertexID<<1)&2),float(gl_VertexID&2));gl_Position=vec4(u*2.-1.,0.,1.);}", fragment_shader="#version 450\nout vec4 o;uniform sampler2D a;uniform float k,lim;void main(){vec4 q=texelFetch(a,ivec2(gl_FragCoord.xy),0);o=q*k*min(1.,lim/max(max(q.r,max(q.g,q.b)),1e-6));}"); s.va = c.vertex_array(s.add, [])
        s.mesh, s.M0, s.mat, s.tx = {}, {}, {}, {}; z = np.load(CACHE / "table.npz"); s.stand = z["stand"]
        for k in z.files:
            if k.endswith(".v"):
                n = k[:-2]; v = z[k].copy(); v[:, 3:6] *= -1 if "watch_dial" in n and v[:, 5].mean() < 0 else 1; s.put(n, v, z[n + ".i"]); s.M0[n], s.mat[n] = z[n + ".m"], str(z[n + ".mat"])
        r = np.random.default_rng(4); q = np.fft.irfft2(np.fft.rfft2(r.standard_normal((1024, 1024))) * np.exp(-.5 * (np.hypot(np.fft.fftfreq(1024)[:, None], np.fft.rfftfreq(1024)) / .11) ** 2)); gy, gx = np.gradient(q / q.std()); s.tx["tooth"] = s.tex(np.stack([np.clip(.5 + gx * .32, 0, 1), np.clip(.5 + gy * .32, 0, 1)], -1), repeat=True); s.tx["none"] = s.tex(np.zeros((2, 2, 1), np.uint8))
        s.baked = None

    # ---- things
    def put(s, name, v, i):
        """A mesh: v = rows of x y z nx ny nz u v, i = triangles. Calling it again for a name replaces it (threads, a turning page)."""
        v, i = np.ascontiguousarray(v, "f4"), np.ascontiguousarray(i, "i4").ravel(); o = s.mesh.get(name)
        if o and o["n"] == len(v) and o["k"] == len(i): o["vb"].write(v.tobytes()); return
        if o: [q.release() for q in [*o["main"].values(), *o["all"]]]
        c = s.c; vb, ib = c.buffer(v.tobytes()), c.buffer(i.tobytes()); A = lambda p, *q: c.vertex_array(p, [(vb, *q)], ib, skip_errors=True)
        o = dict(n=len(v), k=len(i), vb=vb, ib=ib, main={}, shade=A(s.ps, "3f 3f 2f", "p", "n", "uv"), uv=A(s.pu, "3f 3f 2f", "p", "n", "uv"), pt=c.vertex_array(s.pv, [(vb, "3f 3f 2x4", "p", "n")], skip_errors=True)); o["all"] = [o["shade"], o["uv"], o["pt"], vb, ib]; s.mesh[name] = o; s.M0.setdefault(name, np.eye(4))

    def program(s, key):
        if key not in s.variants: d = VERSION + "".join(f"#define {k} {int(v)}\n" for k, v in zip(FLAGS, key)); s.variants[key] = s.c.program(vertex_shader=d + VERT, fragment_shader=d + FRAG)
        return s.variants[key]

    def vao(s, name, key):
        o = s.mesh[name]
        if key not in o["main"]: o["main"][key] = s.c.vertex_array(s.program(key), [(o["vb"], "3f 3f 2f", "p", "n", "uv")], o["ib"], skip_errors=True)
        return o["main"][key]

    def tex(s, a, srgb=False, repeat=False, linear=False):
        a = np.ascontiguousarray(a if a.dtype in (np.uint8, np.float16) else (np.clip(a, 0, 1) * 255 + .5).astype(np.uint8)); t = s.c.texture((a.shape[1], a.shape[0]), a.shape[2], a[::-1].tobytes(), alignment=1, dtype="f2" if a.dtype == np.float16 else "f1", internal_format={3: 0x8C41, 4: 0x8C43}[a.shape[2]] if srgb else None); t.repeat_x = t.repeat_y = repeat; t.build_mipmaps(); t.filter = (moderngl.LINEAR_MIPMAP_LINEAR, moderngl.LINEAR); t.anisotropy = s.ANISO; return t

    def pic(s, name):
        if name not in s.tx:
            if name == "oak": a, r = np.load(CACHE / "oak_colour.npy"), np.load(CACHE / "oak_rough.npy")[..., :1]; s.tx["oak"] = s.tex(np.dstack([a, r]), srgb=True); s.tx["oak2"] = s.tex(np.load(CACHE / "oak_normal.npy"))
            else: a = cv2.imread(str(TEX / f"{name}.png"), -1); assert a is not None, name; a = a[..., None] if a.ndim == 2 else a; s.tx[name] = s.tex(np.ascontiguousarray(a[..., [2, 1, 0, 3]] if a.shape[2] == 4 else a[..., ::-1]), srgb=a.shape[2] > 1 and not name.endswith("_n"), repeat=name.startswith("felt"))
        return s.tx[name]

    # ---- light
    @staticmethod
    def uni(p, k, v):
        if k in p: p[k].write(np.asarray(v, "f4").T.tobytes() if np.ndim(v) == 2 else np.asarray(v, "f4").tobytes())

    def lamps(s, g, H, i, n, mid, wide=40.0):
        """This moment's point of every light and the way its shadows fall."""
        disc = lambda a, b, r: (r * math.sqrt(a) * math.cos(6.2831853 * b), r * math.sqrt(a) * math.sin(6.2831853 * b)); S, V = {}, {}; L = g["lamp"]; f = unit(np.array(mid) - L["at"]); r, u = side(f); x, y = disc(H(2), H(3), L["radius"]); V["Lp"] = np.array(L["at"], float) + r * x + u * y; j = 2 / s.SH * g.get("even", 1.0); S["L"] = persp(1 / math.tan(math.radians(wide)), 1, .05, 1.2, (H(29) - .5) * 2 * j, (H(31) - .5) * 2 * j) @ view(V["Lp"], f)      # the map's grid lies a little elsewhere each time: no teeth on a shadow's edge
        W = g.get("window")
        if W is not None: V["Sj"] = W.S + W.r * (H(5) - .5) * W.src * 2 + W.u * (H(7) - .5) * W.src * 2; V["Gd"] = unit(V["Sj"] - W.mid); m = np.array(mid); S["G"] = ortho(.26, -.35, .35) @ view(m, -V["Gd"])
        z = .05 + .95 * H(17); a = 6.2831853 * ((H(19) + i / n) % 1.0); V["Dd"] = np.array([math.cos(a) * math.sqrt(1 - z * z), math.sin(a) * math.sqrt(1 - z * z), z]); S["D"] = ortho(.30, -.35, .35) @ view(np.array(mid), -V["Dd"])
        T = g.get("screen")
        if T: f = unit(np.array(T["normal"], float)); r, u = np.array(T["x"], float), np.array(T["y"], float); V["Tj"] = np.array(T["at"], float) + r * (H(11) - .5) * .96 + u * (H(13) - .5) * .96; V["Tn"] = f; V["Ta"] = float(np.linalg.norm(np.cross(r, u))); S["T"] = persp(1 / math.tan(math.radians(66)), 1, .004, 1.0) @ view(V["Tj"], f, (0, 0, 1) if abs(f[2]) < .9 else (0, 1, 0))
        return S, V

    def shade(s, k, m, items, seed):
        c, p = s.c, s.ps; s.maps[k][1].use(); s.maps[k][1].clear(depth=1.0); c.enable(moderngl.DEPTH_TEST); c.disable(moderngl.BLEND | moderngl.CULL_FACE); s.uni(p, "VP", m); s.uni(p, "seed", seed)
        for it in items:
            mt = it["mat"]
            if mt["kind"] in (4, 6) or it.get("noshadow"): continue
            s.uni(p, "M", it["M"]); p["hasalpha"] = int(mt.get("alpha", 0))
            if mt.get("alpha"): s.pic(mt["tex"]).use(0); p["tex"] = 0
            s.mesh[it["mesh"]]["shade"].render()

    def bake(s, shot, n=192, t=0.0):
        """Light the still things of a shot."""
        c = s.c; g = shot.light(t); st = shot.still; base, off = {}, 0; s.fb = {}; s.lit = []
        for j, it in enumerate(st):
            k = it["mesh"]; r = it.get("map", 0)
            if r:
                if "span" in it: a, b = it["span"]
                else: v = np.frombuffer(s.mesh[k]["vb"].read(), "f4").reshape(-1, 8)[:, :3]; e = v.max(0) - v.min(0); a, b = (e[q] * np.linalg.norm(it["M"][:3, q]) / MM for q in sorted(sorted(range(3), key=lambda q: -e[q])[:2]))
                tw, th = (int(np.clip(q / r, 16, 3000)) for q in (a, b)); f = c.framebuffer([c.texture((tw, th), 4, dtype="f4")]); f.use(); f.clear(0, 0, 0, 0); s.fb[j] = f
            else: base[j] = off; off += s.mesh[k]["n"]
        vh = max(1, math.ceil(off / 4096)); vf = c.framebuffer([c.texture((4096, vh), 4, dtype="f4")]); vf.use(); vf.clear(0, 0, 0, 0); mid = getattr(shot, "mid", (0.0, 0.0, 0.0)); w = s.uni
        for i in range(n):
            H = lambda b: halton(i + 1, b); S, V = s.lamps(g, H, i, n, mid, getattr(shot, "wide", 40.0)); seed = (i * .61803398875) % 1.0
            for k, m in S.items(): s.shade(k, m, st, seed)
            c.disable(moderngl.DEPTH_TEST | moderngl.CULL_FACE); c.enable(moderngl.BLEND | moderngl.PROGRAM_POINT_SIZE); c.blend_func = moderngl.ONE, moderngl.ONE
            for p in (s.pu, s.pv):
                for k, v in V.items():
                    if k != "Sj": w(p, k, v)
                for k, m in S.items(): w(p, k + "s", m)
                for q, k in enumerate("LGDT"): s.maps[k][0].use(4 + q); p[k + "m"] = 4 + q
                w(p, "on", (1, "G" in S, 1, "T" in S))
            w(s.pv, "dim", (4096, vh))
            for j, it in enumerate(st):
                if it["mat"]["kind"] == 4: continue
                if j in s.fb: s.fb[j].use(); w(s.pu, "M", it["M"]); s.mesh[it["mesh"]]["uv"].render()
                else: vf.use(); w(s.pv, "M", it["M"]); s.pv["base0"] = base[j]; s.mesh[it["mesh"]]["pt"].render(moderngl.POINTS, s.mesh[it["mesh"]]["n"])
            c.disable(moderngl.BLEND)
        def done(f): a = np.frombuffer(f.read(components=4, dtype="f4"), np.float32) / n; t = c.texture(f.size, 4, a.tobytes(), dtype="f4"); t.repeat_x = t.repeat_y = False; return t
        s.lmap = {j: done(f) for j, f in s.fb.items()}; s.vmap = done(vf); s.vmap.filter = moderngl.NEAREST, moderngl.NEAREST; s.base0 = base; s.baked = shot

    # ---- picture
    def draw(s, shot, t, n=14, shutter=.5, seed=0):
        """Linear light, h x w x 3."""
        if s.baked is not shot: s.bake(shot)
        c = s.c; s.sum.use(); s.sum.clear(0, 0, 0, 0)
        for i in range(n):
            s.moment(shot, t + ((i + .5) / n - .5) * shutter / F.FPS, i, n); s.sum.use(); c.disable(moderngl.DEPTH_TEST | moderngl.CULL_FACE); c.enable(moderngl.BLEND); c.blend_func = moderngl.ONE, moderngl.ONE; s.one.color_attachments[0].use(0); s.add["a"], s.add["k"], s.add["lim"] = 0, 1 / n, 12.0; s.va.render(moderngl.TRIANGLES, 3); c.disable(moderngl.BLEND)
        return np.frombuffer(s.sum.read(components=4, dtype="f4"), np.float32).reshape(s.h, s.w, 4)[::-1, :, :3].copy()

    def lens(s, C, i, n, still=False):
        H = lambda b: halton(i + 1, b); eye, at = np.array(C["eye"], float), np.array(C["at"], float); f = unit(at - eye); r, u = side(f, C.get("up", (0, 0, 1))); q = C.get("roll", 0.0); r, u = r * math.cos(q) + u * math.sin(q), u * math.cos(q) - r * math.sin(q); k = C["mm"] / 36.0 * 2 * s.w / s.h
        a, b = H(2), (H(3) + i * .0) % 1.0; R = 0.0 if still else C["mm"] / 2000 / C["fstop"]; ax, ay = R * math.sqrt(a) * math.cos(6.2831853 * b), R * math.sqrt(a) * math.sin(6.2831853 * b); fd = C.get("focus") or float(np.linalg.norm(at - eye)); e = eye + r * ax + u * ay; m = np.eye(4); m[0, :3], m[1, :3], m[2, :3] = r, u, -f; m[:3, 3] = -m[:3, :3] @ e; jx, jy = (0.0, 0.0) if still else ((H(5) - .5) * 2 / s.w, (H(7) - .5) * 2 / s.h); sx, sy = C.get("shift", (0, 0))
        return e, persp(k, s.w / s.h, .02, 4.0, -(k / (s.w / s.h) * ax / fd) - jx + sx, -(k * ay / fd) - jy + sy) @ m

    def moment(s, shot, t, i, n):
        c, w = s.c, s.uni; g = shot.light(t); mv = shot.moving(t) if hasattr(shot, "moving") else []; H = lambda b: halton(i + 1, b); mid = getattr(shot, "mid", (0.0, 0.0, 0.0)); S, V = s.lamps(g, H, i, n, mid, getattr(shot, "wide", 40.0)); seed = (i * .61803398875) % 1.0
        if mv:
            for k, m in S.items(): s.shade(k, m, shot.still + mv, seed)
            for k in "LGD":
                if k in S: s.shade(k + "q", S[k], mv, seed)
        e, VP = s.lens(shot.camera(t), i, n); L = g["lamp"]; W = g.get("window"); T = g.get("screen"); ca = math.cos(math.radians(L["deg"] / 2)); moving = bool(mv)
        U = dict(VP=VP, eye=e, seed=seed, Lp=V["Lp"], L0=L["at"], Ld=unit(np.array(L["to"]) - L["at"]), Lc=np.array(L["rgb"]) * L["power"], Lk=(ca, ca + (1 - ca) * L.get("blend", 1.0)), Lr=L["radius"], Ls=S["L"], Dd=V["Dd"], Dc=g["room"], Ds=S["D"], wall=g.get("wall", (.0045, .0042, .0042)), ground=g.get("ground", (.030, .017, .010)), pic=g.get("pic", (0, 0, 0, 0)), leak=g.get("leak", 0.0))
        if W is not None: U.update(S0=W.S, Sj=V["Sj"], Gd=unit(W.S - W.mid), Gc=np.array(g["gold"]) * W.k, Fc=W.c, Fd=W.d, A=W.A, I=W.I, G=W.G, Gsoft=W.src / 2.4, Gs=S["G"])
        if T: U.update(Tc=T["rgb"], Tj=V["Tj"], Tn=V["Tn"], Ts=S["T"], Ta=V["Ta"], Qa=T["at"], Qx=np.array(T["x"], float) / 2, Qy=np.array(T["y"], float) / 2)
        for j, q in enumerate(("L", "G", "D", "T", "Lq", "Gq", "Dq")): s.maps[q][0].use(8 + j)
        s.tx["tooth"].use(2); s.vmap.use(4); s.one.use(); s.one.clear(0, 0, 0, 1, 1.0); c.enable(moderngl.DEPTH_TEST); c.disable(moderngl.BLEND | moderngl.CULL_FACE); seen = set()
        al = [(it, 1 if j in s.lmap else 2, j) for j, it in enumerate(shot.still)] + [(it, 0, -1) for it in mv]
        for it, mode, j in sorted(al, key=lambda q: (q[0]["mat"]["kind"] == 4) * 2 + (q[0]["mat"]["kind"] in (2, 6))):
            mt = it["mat"]; mt = {**mt, **it["live"](t)} if "live" in it else mt; kd = mt["kind"]; key = (kd, mode, bool(mt.get("alpha")), "ink" in mt, moving and mode > 0, W is not None, bool(g.get("panes", 1)), (2 if T.get("live") else 1) if T else 0, "pic" in g); p = s.program(key)
            if key not in seen:
                seen.add(key); [w(p, k, v) for k, v in U.items()]
                for k, q in (("Lm", 8), ("Gm", 9), ("Dm", 10), ("Tm", 11), ("Lq", 12), ("Gq", 13), ("Dq", 14), ("tex", 0), ("tex2", 1), ("tooth", 2), ("lmap", 3), ("vmap", 4), ("ink", 5)):
                    if k in p: p[k] = q
            w(p, "M", it["M"])
            if mode == 1: s.lmap[j].use(3)
            elif mode == 2 and "base0" in p: p["base0"] = s.base0[j]
            for k, v in (("base", (1, 1, 1)), ("rough", .8), ("metal", 0.0), ("spec", .04), ("glow", 0.0), ("size", (1, 1)), ("thru", 0.0), ("press", 0.0)): w(p, k, mt.get(k, v))
            if "tex" in mt: (s.pic(mt["tex"]) if isinstance(mt["tex"], str) else mt["tex"]).use(0)
            if "tex2" in mt or kd == 2: s.pic(mt.get("tex2", "oak2")).use(1)
            if "ink" in mt: (s.pic(mt["ink"]) if isinstance(mt["ink"], str) else mt["ink"]).use(5); w(p, "inkbox", mt["inkbox"])
            if kd == 4: c.enable(moderngl.BLEND); c.blend_func = moderngl.ONE, moderngl.ONE_MINUS_SRC_ALPHA; s.one.depth_mask = False
            s.vao(it["mesh"], key).render()
            if kd == 4: c.disable(moderngl.BLEND); s.one.depth_mask = True
