p="gfx3/shaders/lines_ring.glsl"; s=open(p).read()
def r(a,b,n=1):
    global s
    assert s.count(a)==n,(a[:70],s.count(a)); s=s.replace(a,b)
i=s.index("void main(){ vec4 c=texture(src,uv); float cc=c.a;"); j=s.index("#endif\n#ifdef JOIN")
s=s[:i]+"""void main(){ vec4 c=texture(src,uv); float cc=c.a; float big=abs(cc); for(int i=0;i<12;i++){ float r=(i<6?.35:.85)*maxr, a=float(i)*1.0472+(i<6?0.:.52); big=max(big,abs(texture(src,uv+vec2(cos(a),sin(a))*r*px).a)); }
  float Rr=clamp(big*1.08,1.5,maxr); vec3 S=c.rgb; float W=1.; vec3 Nn=vec3(0.); float Wn=0., ar=0.;
  for(int i=0;i<56;i++){ float r=sqrt((float(i)+.5)/56.)*Rr, a=float(i)*2.39996; vec4 s=texture(src,uv+vec2(cos(a),sin(a))*r*px); float k=s.a; float rs=k>cc+.5?min(abs(k),abs(cc)):abs(k); // what lies behind may not spill over what is sharp in front
    float w=smoothstep(r-1.5,r+1.,rs)/max(1.,rs*rs*.06+.6); S+=s.rgb*w; W+=w; if(k<-.6){ float g=smoothstep(r-1.5,r+1.,-k); Nn+=s.rgb*g; Wn+=g; ar+=g*Rr*Rr/(k*k+1.)/56.; } }     // ar: how much of this pixel the near glass covers
  vec3 far=S/W; float cov=sat(ar*1.7); o=vec4(Wn>0.?mix(far,Nn/Wn,cov):far,max(cov*smoothstep(.9,2.,big),smoothstep(.8,2.2,abs(cc)))); }
"""+s[j:]
r("body*=1.45*(1.-exp(-bm/1.45))/bm*","float lm=mix(.80,1.45,sat(dot(col,vec3(.30,.75,.05))*1.5)); body*=lm*(1.-exp(-bm/lm))/bm*")
r("s+=c*I*(.16+1.15*gl)*dk; } return s; }","float A=I*(.16+1.15*gl); s+=c*1.5*(1.-exp(-A/1.5))*dk; } return s; }")
open(p,"w").write(s)
