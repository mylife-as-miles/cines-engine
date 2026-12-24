f='$WORK/lines/work/gfx3/shaders/lines_rooms.glsl'; a=open(f).read()
i=a.index("// one ray into a room, in the glass's own axes"); j=a.index("  float body=0.; for(int f=rg[i].z;")
new='''// light of her line on a table: lying on it and mirrored in it
vec3 shine(vec3 wp,vec3 R){ return SIG*(glint(wp,R,.020,.10)*.46+min(near(wp,20.),2.)*.10); }
bool slab(vec3 o,vec3 iv,int s,out float n,out float f,out vec3 mn){ vec3 a=(so0[s]-o)*iv, b=(so1[s]-o)*iv, mx=max(a,b); mn=min(a,b); n=max(mn.x,max(mn.y,mn.z)); f=min(mx.x,min(mx.y,mx.z)); return n<f&&f>0.; }
// one ray into a room, in the glass's own axes: x across, y up, z inward
vec3 room(int i,vec3 q,vec3 d,float t0,float px,out float tw){ float k=pnS[i].z; vec3 oc=q*k+vec3(0.,0.,pnS[i].w), ow=vC[i]+vM[i]*oc, dw=vM[i]*d, iv=1./dw, mn; float tp=t0*k, t=tp+.001, n, f, un=1.; bool on=false, top=false; int hs=-1, ts=rg[i].x;
  // what stands nearer than the glass is seen on the glass, as the plate's own lens saw it
  vec3 wg=vM[i]*(oc+d*tp), ig=1./wg; for(int s=rg[i].x;s<rg[i].y;s++) if(slab(vC[i],ig,s,n,f,mn)&&n>0.&&n<un){ un=n; on=true; top=s==ts&&mn.z>=n&&wg.z<0.; }
  if(!on){ vec3 tb=(mix(bx0[i],bx1[i],greaterThan(dw,vec3(0.)))-ow)*iv; t=max(min(tb.x,min(tb.y,tb.z)),tp+.05); for(int s=rg[i].x;s<rg[i].y;s++) if(slab(ow,iv,s,n,f,mn)&&f>tp&&n<t){ top=s==ts&&mn.z>=n&&dw.z<0.; t=max(n,tp+.002); hs=s; } }
  vec3 p=oc+d*t; vec2 u=pic(i,p); float ex=length(max(abs(u-.5)-.5,0.)), lk=px*TW/(2.*vT[i].x), lod=max(0.,log2(lk*t/p.z))+ex*16.; vec3 c=textureLod(cleanT,vec3(clamp(u,.002,.998),float(i)),min(lod,8.)).rgb*exp(-ex*2.);
  // a place that the plate's lens could not see gets no second copy of what stands in front of it: soft light on a wall, the dark under a table
  if(!on){ vec3 wh=ow+dw*t-vC[i], ih=1./wh; for(int s=rg[i].x;s<rg[i].y;s++) if(s!=hs&&slab(vC[i],ih,s,n,f,mn)&&n<.97){ c=textureLod(cleanT,vec3(clamp(u,.03,.97),float(i)),6.).rgb*(wh.z+vC[i].z<so0[s].z?.09:.75); top=false; break; } }
  if(i==2&&top&&tP[NT-2].w>.01){ vec3 r=vec3(dw.xy,-dw.z)*vM[i], R=pnX[i]*r.x+vec3(0.,0.,r.y)+pnN[i]*r.z, w=p*un; w.z-=pnS[i].w; c+=shine(pnC[i].xyz+(pnX[i]*w.x+vec3(0.,0.,w.y)+pnN[i]*w.z)/k,R); }
'''
a=a[:i]+new+a[j:]
x="if(t<.02||x>24.) continue; s+=on*(exp(-x)*1.3+.05*exp(-x*.30))/(1.+t*.5); }"; assert a.count(x)==1; a=a.replace(x,"if(t<.02||x>24.) continue; s=max(s,on*(exp(-x)*1.5+.09*exp(-x*.30))/(1.+t*.5)); }")
open(f,'w').write(a)
