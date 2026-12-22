#version 450
// The page's backdrop and lens. BG: the dark behind the sheets (light, and a far depth in a; no motion). DOF: a lens
// focus from the scene's light and depth (a), gathered on a rotated disc and along each point's own motion over the
// shutter; each moment of the frame turns the disc, so the frame's moments add up to a smooth blur.
in vec2 uv;
uniform vec3 fwd, rt, upv; uniform float lens, aspect;
float sat(float v){return clamp(v,0.,1.);}
#ifdef BG
layout(location=0) out vec4 o; layout(location=1) out vec2 ov;
uniform vec3 bgA, bgB, bgC; uniform float far;
void main(){
  vec2 q=uv*2.-1.; vec3 d=normalize(fwd*lens+rt*q.x*aspect+upv*q.y);
  float z=d.z, s=.5+.5*dot(normalize(d.xy+1e-5),normalize(vec2(-.8,.35)));
  vec3 c=mix(bgA,bgB,smoothstep(-.6,.5,z)); c=mix(c,bgC,pow(s,3.)*smoothstep(-.4,.2,z)*(1.-smoothstep(.2,.8,z)));
  o=vec4(c,far); ov=vec2(0.);
}
#endif
#ifdef DOF
out vec4 o;
uniform sampler2D sc, vt; uniform vec2 px; uniform float fd, K, rot, maxR, velK;
float coc(float z){return min(K*abs(1.-fd/max(z,1e-3)),maxR);}
void main(){
  vec4 c0=texture(sc,uv); float r0=coc(c0.a);
  vec2 vel=texture(vt,uv).xy*velK; float L=length(vel); if(L>maxR*3.)vel*=maxR*3./L;
  if(r0<.6&&dot(vel,vel)<1.){o=vec4(c0.rgb,1.);return;}
  vec3 acc=c0.rgb; float ws=1.;
  for(int i=0;i<28;i++){
    float a=float(i)*2.39996+rot, rr=sqrt((float(i)+.5)/28.)*r0; vec2 off=vec2(cos(a),sin(a))*rr+vel*(fract(float(i)*.618034+rot*.159)-.5);
    vec4 s=texture(sc,uv+off*px); float rs=coc(s.a);
    float w=r0<.6?1.:sat(rs-rr+1.)*(s.a<c0.a+2.*r0?1.:sat(rs/r0));
    acc+=s.rgb*w; ws+=w;}
  o=vec4(acc/ws,1.);
}
#endif
