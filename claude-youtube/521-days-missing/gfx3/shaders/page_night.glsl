#version 450
// The country at night under the page: dark ground with a slow relief (GROUND), lights for people (CAP: camera-facing
// discs drawn out along their motion, added), threads of light between them (THR: ribbons, added), one lit window (WIN). Light and view depth go to
// location 0 as in page.glsl; the ground also writes its motion on screen (the added lights leave motion and depth alone).
uniform mat4 cam, camP, camN; uniform vec3 eye, camF, rt, upv; uniform vec2 scrn; uniform float lens, seed;
float sat(float v){return clamp(v,0.,1.);}
float hash(vec2 p){return fract(sin(dot(p,vec2(127.1,311.7))+seed*17.)*43758.5453);}
float vnoise(vec2 p){vec2 i=floor(p),f=fract(p); f=f*f*(3.-2.*f);
  return mix(mix(hash(i),hash(i+vec2(1,0)),f.x),mix(hash(i+vec2(0,1)),hash(i+vec2(1,1)),f.x),f.y);}
float fbm(vec2 p){float a=0.,w=.5; for(int i=0;i<5;i++){a+=w*vnoise(p); p=p*2.03+vec2(17.1,9.3); w*=.5;} return a;}

#ifdef GROUND_VERT
in vec2 g; out vec3 wp; out vec4 q0, q1; uniform vec4 gbox;              // x0, y0, w, h of the ground
void main(){vec3 w=vec3(gbox.xy+g*gbox.zw,0.); wp=w; gl_Position=cam*vec4(w,1.); q0=camP*vec4(w,1.); q1=camN*vec4(w,1.);}
#endif
#ifdef GROUND_FRAG
in vec3 wp; in vec4 q0, q1; layout(location=0) out vec4 o; layout(location=1) out vec2 ov;
uniform sampler2D dens; uniform vec4 dbox;                               // where the people are: glow near (r), wide (g)
uniform vec3 moonD, moonC, glowC, fogC, amb; uniform float fogK, glowK; uniform vec4 lamp; uniform vec3 lampC;
void main(){
  vec2 p=wp.xy; float e=8., S=2600.;
  float h=fbm(p/S), hx=fbm((p+vec2(e,0))/S), hy=fbm((p+vec2(0,e))/S);
  vec3 N=normalize(vec3(-(hx-h)/e*1400.,-(hy-h)/e*1400.,1.));
  vec2 D=texture(dens,(p-dbox.xy)/dbox.zw).rg;
  float alb=.05*(.55+.9*fbm(p/640.+3.1))*(.8+.4*vnoise(p/90.));
  vec3 c=alb*(moonC*max(dot(N,moonD),0.)+amb+glowC*(D.r*1.6+D.g*.55)*glowK);
  vec3 dl=lamp.xyz-wp; c+=alb*lampC*lamp.w/(1.+dot(dl,dl)/900.)*max(dot(N,normalize(dl)),0.);
  float z=dot(wp-eye,camF);
  vec2 bq=abs((p-dbox.xy)/dbox.zw*2.-1.); float edge=smoothstep(.55,.92,max(bq.x,bq.y));   // the land runs out into haze, never to an edge
  c=mix(c,fogC,max(1.-exp(-max(z,0.)*fogK),edge));
  o=vec4(c,z); ov=(q1.xy/q1.w-q0.xy/q0.w)*.5*scrn;
}
#endif

#ifdef CAP_VERT
in vec3 p; in vec3 a; in vec3 col; out vec3 av; out vec3 cv;              // across, along (radii), half length (radii); colour
void main(){gl_Position=cam*vec4(p,1.); av=a; cv=col;}
#endif
#ifdef CAP_FRAG
in vec3 av; in vec3 cv; layout(location=0) out vec4 o;                     // a light, drawn out along its own motion over the moment
void main(){float u=max(abs(av.y)-av.z,0.), r2=av.x*av.x+u*u; o=vec4(cv*(exp(-r2*1.35)+.035*exp(-r2*.28)),0.);}
#endif

#ifdef THR_VERT
in vec3 p; in vec4 a; out vec4 av;                                        // across the ribbon (-1..1), colour
void main(){gl_Position=cam*vec4(p,1.); av=a;}
#endif
#ifdef THR_FRAG
in vec4 av; layout(location=0) out vec4 o;
void main(){float v=av.x*4.; o=vec4(av.yzw*(exp(-v*v*1.7)+.20*exp(-v*v*.20)),0.);}
#endif

#ifdef WIN_VERT
in vec2 g; out vec2 qv; out vec3 wp; out vec4 q0, q1; uniform vec3 wc, wa, wb;  // centre, half axes (across, up) of the wall
void main(){vec3 w=wc+wa*g.x+wb*g.y; wp=w; qv=g; gl_Position=cam*vec4(w,1.); q0=camP*vec4(w,1.); q1=camN*vec4(w,1.);}
#endif
#ifdef WIN_FRAG
in vec2 qv; in vec3 wp; in vec4 q0, q1; layout(location=0) out vec4 o; layout(location=1) out vec2 ov;
uniform vec4 wk; uniform vec3 wcol;                                       // window half size (of the wall), strength
float boxD(vec2 p, vec2 h){vec2 d=abs(p)-h; return length(max(d,0.))+min(max(d.x,d.y),0.);}
void main(){
  float m=max(length(fwidth(qv)),1e-4);
  if(qv.y>.95-.55*abs(qv.x)) discard;                                      // a gable: the wall reads as a house, dark against the haze
  float wd=boxD(qv,wk.xy), inW=smoothstep(m,-m,wd);
  float mull=max(smoothstep(.030+m,.030-m,abs(qv.x)),smoothstep(.022+m,.022-m,abs(qv.y-.06)));
  float lit=inW*(1.-mull), soft=.55+.45*smoothstep(-.4,.2,qv.y);           // the room's light, brighter high in the window
  vec3 wall=vec3(.0045,.0038,.0036)*(1.+wk.z*.8*exp(-wd*wd*30.));
  vec3 c=mix(wall,wcol*wk.z*soft*(.92+.08*sin(qv.x*31.+qv.y*17.)),lit);
  c+=wcol*wk.z*.18*exp(-max(wd,0.)*14.)*(1.-inW);                         // its light on the wall round it
  o=vec4(c,dot(wp-eye,camF)); ov=(q1.xy/q1.w-q0.xy/q0.w)*.5*scrn;
}
#endif
