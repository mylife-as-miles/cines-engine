// Bubbles and drifting motes: one vertex per corner. a = (x, y, z, radius), b = (kind, brightness, softness, seed)
#ifdef VERT
in vec2 g; in vec4 a, b; uniform mat4 cam; uniform vec3 right, up, eye; uniform float px, foc; out vec2 u; out vec4 k; out vec3 lite;
void main(){ u=g; k=b; float d=length(a.xyz-eye), r=a.w, coc=abs(d-foc)/max(foc,.1)*.0060*b.z; float R=max(r+coc*d,px*d*.8); k.y*=min(1.,(r*r)/(R*R)*(b.x<.5?1.:2.4)); k.z=coc*d/R;
  float ca=caustic(a.xyz,6,false); lite=vec3(1.6,1.35,.75)*ca*exp(-EXT*(H-a.z)*.5)*exp(-EXT*.5*d)+vec3(.05,.20,.20); gl_Position=cam*vec4(a.xyz+(right*g.x+up*g.y)*R,1.); }
#else
in vec2 u; in vec4 k; in vec3 lite; out vec4 o; uniform vec3 right, up;
void main(){ float r=length(u); if(r>1.) discard; float soft=sat(k.z*1.2);
  if(k.x>.5){ o=vec4(lite*k.y*1.5*smoothstep(1.,.2,r),0.); return; }
  float rim=smoothstep(.62,.96,r)*smoothstep(1.,.95,r), hi=smoothstep(.30,.0,length(u-vec2(.32,.42)))+.6*smoothstep(.22,.0,length(u+vec2(.36,.40)));
  float ring=mix(rim,.35*smoothstep(1.,.75,r),soft); o=vec4(lite*(ring*1.25+hi*2.6*(1.-soft)+.05)*k.y*(1.+u.y*.5),(.10+.35*rim)*k.y*(1.-soft)); }
#endif
