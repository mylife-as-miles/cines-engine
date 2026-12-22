#version 450
// The river from inside: ripples, the light they focus (caustics from the surface's own curvature), sky, small noise.
uniform float T;
const float H=1.5;                                    // the depth of the pool, metres
const vec3 L=normalize(vec3(.34,.52,.80));            // towards the sun, as bent by the water
float sat(float x){return clamp(x,0.,1.);}
float h21(vec2 p){p=fract(p*vec2(.1031,.1030)); p+=dot(p,p.yx+33.33); return fract((p.x+p.y)*p.x);}
vec3 h32(vec2 p){vec3 q=fract(p.xyx*vec3(.1031,.1030,.0973)); q+=dot(q,q.yxz+33.33); return fract((q.xxy+q.yzz)*q.zyx);}
float vn(vec2 p){vec2 i=floor(p),f=fract(p); f=f*f*(3.-2.*f); return mix(mix(h21(i),h21(i+vec2(1,0)),f.x),mix(h21(i+vec2(0,1)),h21(i+1.),f.x),f.y);}
float fbm(vec2 p){float a=.5,s=0.; for(int i=0;i<5;i++){s+=a*vn(p); p=mat2(1.6,1.2,-1.2,1.6)*p+7.3; a*=.5;} return s;}
float h31(vec3 p){p=fract(p*.1031); p+=dot(p,p.zyx+31.32); return fract((p.x+p.y)*p.z);}
float vn3(vec3 p){vec3 i=floor(p),f=fract(p); f=f*f*(3.-2.*f);
  return mix(mix(mix(h31(i),h31(i+vec3(1,0,0)),f.x),mix(h31(i+vec3(0,1,0)),h31(i+vec3(1,1,0)),f.x),f.y),
             mix(mix(h31(i+vec3(0,0,1)),h31(i+vec3(1,0,1)),f.x),mix(h31(i+vec3(0,1,1)),h31(i+vec3(1,1,1)),f.x),f.y),f.z);}
// slope and curvature of the surface: g = gradient, c = (xx, yy, xy)
void waves(vec2 p,int n,out vec2 g,out vec3 c){
  g=vec2(0.); c=vec3(0.); p+=.05*vec2(sin(p.y*5.1+T*.9),cos(p.x*4.3-T*.7));
  for(int i=0;i<n;i++){ float f=float(i), a=f*2.3999+.5, k=6.8*pow(1.27,f)*(1.+.15*sin(f*9.1)); vec2 d=vec2(cos(a),sin(a));
    float w=sqrt(9.81*k)*.34, q=1.05/pow(k,1.72)*(1.-.35*exp(-f)); float ph=dot(d,p)*k-w*T+f*4.17, s=sin(ph), o=cos(ph);
    g+=d*k*q*o*4.4; c-=vec3(d.x*d.x,d.y*d.y,d.x*d.y)*k*k*q*s*4.4; }}
float caustic(vec3 p,int n,bool fine){ float d=max(H-p.z,.02); vec2 q=p.xy+L.xy/L.z*d, g; vec3 c; waves(q,n,g,c); float k=.25*d;
  if(fine){ waves(q+g*k*.8,n,g,c); }
  float J=(1.-k*c.x)*(1.-k*c.y)-k*k*c.z*c.z; return fine?.78/(sqrt(J*J+.05)+.10):.62/(abs(J)+.16); }
vec3 sky(vec3 d){ float z=max(d.z,0.), f=sat(dot(normalize(d.xy+1e-4),normalize(L.xy))*.5+.5);
  vec3 c=mix(mix(vec3(1.55,.80,.62),vec3(4.2,1.85,.62),f*f*f),vec3(.30,.62,1.30),smoothstep(.08,.80,z));
  c=mix(c,vec3(2.5,1.30,.82),.55*smoothstep(.45,.7,fbm(d.xy/(z+.18)*1.4+3.)));
  return c+vec3(16.,9.,3.6)*pow(sat(dot(d,normalize(vec3(L.xy,.42)))),220.); }
const vec3 EXT=vec3(1.05,.34,.40);
vec3 fog(vec3 rd){ float s=pow(sat(dot(rd,L)*.5+.5),3.); return mix(vec3(.002,.060,.098),vec3(.050,.31,.215),s)+vec3(.05,.085,.03)*sat(rd.z); }
