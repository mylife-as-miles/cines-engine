// Baked once: the river bed. rgb = the stone's colour, a = height (m). Pebbles of five sizes, each its own rock.
in vec2 uv; layout(location=0) out vec4 o; layout(location=1) out vec4 o2; uniform float span; uniform vec2 mid;
vec3 rock(float r,vec2 p,float s){ vec3 c;
  if(r<.15) c=vec3(.10,.16,.23); else if(r<.29) c=vec3(.46,.27,.09); else if(r<.41) c=vec3(.33,.085,.045); else if(r<.56) c=vec3(.62,.54,.40);
  else if(r<.70) c=vec3(.13,.23,.15); else if(r<.80) c=vec3(.25,.12,.17); else if(r<.92) c=vec3(.30,.34,.36); else c=vec3(.045,.055,.07);
  float n=fbm(p*(26./s)*.06+r*91.), sp=vn(p*900.+r*33.); c*=.62+.80*n; c*=.82+.36*sp;
  float a=r*40., v=abs(dot(p,vec2(cos(a),sin(a)))/s*2.2+.5*fbm(p/s*2.+r*7.)-.55-.3*sin(r*70.)); if(fract(r*37.)>.62) c=mix(c,vec3(.80,.76,.66),smoothstep(.10,.04,v)*.8);
  return c; }
void main(){ vec2 p=(uv-.5)*span+mid; float z=.022*fbm(p*3.1)+.03*sin(p.x*1.3+.4)*sin(p.y*1.1)+.0035*vn(p*160.); vec3 C=vec3(.47,.36,.20)*(.65+.55*fbm(p*70.)); float ao=.55; float base=z;
  float S[5]=float[5](.40,.21,.115,.062,.031);
  for(int l=0;l<5;l++){ float s=S[l]; vec2 i=floor(p/s);
    for(int y=-1;y<=1;y++) for(int x=-1;x<=1;x++){ vec2 q=i+vec2(x,y); vec3 r=h32(q+float(l)*57.3), r2=h32(q*1.7+float(l)*11.9+4.4); if(r2.z>(l==0?.42:l==1?.62:.86)) continue;
      vec2 c=(q+.5+(r.xy-.5)*.62)*s, d=p-c; if(l<2&&length(c-vec2(.03,.0))<.17+s*.45) continue; float a=r.z*6.283; d=mat2(cos(a),-sin(a),sin(a),cos(a))*d;
      vec2 e=s*vec2(.43+.12*r2.x,.29+.12*r2.y); d+=.07*s*(vec2(fbm(d/s*2.2+r.xy*9.),fbm(d/s*2.2+r.yz*9.+3.))-.5); float k=pow(pow(abs(d.x/e.x),2.35)+pow(abs(d.y/e.y),2.35),1./2.35); if(k>=1.) { ao*=1.; continue; }
      float hh=s*(.17+.15*r.x)*pow(1.-pow(k,2.4),.52)+base*.9-.004+.0012*fbm(d*240.); if(hh>z){ z=hh; C=rock(r2.x*.999,d,s); C=mix(C,C*vec3(.55,.86,.36)+vec3(.0,.018,.0),.55*smoothstep(.45,.75,fbm(p*9.+float(l)))); ao=mix(.42,1.,smoothstep(1.,.62,k)); } } }
  o=vec4(C*ao,z); o2=vec4(z,ao,0.,1.); }
