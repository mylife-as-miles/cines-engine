p="gfx3/shaders/lines.glsl"; s=open(p).read()
i=s.index("  vec3 hc=bC[24]; if(hc.r>.002){"); j=s.index("  vec3 C=mix(deep,R,min(1.,F*1.45+.20)); o=")
s=s[:i]+"""  vec3 hc=bC[24]; if(hc.r>.002&&herW>.001){ vec3 V=-d, w3=vec3(p,0.); vec2 vh=normalize(d.xy), vn=vec2(-vh.y,vh.x); float s=0.; vec2 sl=g*1.5; for(int i=0;i<12;i++){ float k=float(i)/11.; vec3 l=mix(bA[24].xyz,bB[24].xyz,pow(k,1.6)*.96+.04)-w3; float l2=dot(l,l); l/=sqrt(l2); vec3 H=normalize(l+V); vec2 q=H.xy/H.z+sl; float a=dot(q,vh), b=dot(q,vn);
      s+=(exp(-a*a*90.-b*b*1500.)*.95+exp(-a*a*26.-b*b*420.)*.20)*(i==11?5.:1.)*(.45+1./(1.+.05*l2)); }
    R+=hc*s*herW; }
"""+s[j:]
open(p,"w").write(s)
p="gfx3/shots_lines.py"; s=open(p).read()
assert s.count("herW=.30 *")==1; s=s.replace("herW=.30 *","herW=.95 *"); open(p,"w").write(s)
