import sys; sys.path.insert(0,'$WORK/lines/prep'); from ed import edit
edit('shaders/lines_rooms.glsl',[
 ("float t=max(min(tb.x,min(tb.y,tb.z)),tp+.05), top=0.;","float t=max(min(tb.x,min(tb.y,tb.z)),tp+.05), top=0.; int hs=-1;"),
 ("t=max(n,tp+.002); } }","t=max(n,tp+.002); hs=s; } }"),
 ("for(int s=rg[i].x;s<rg[i].y;s++){ vec3 a=(so0[s]-vC[i])*i9","for(int s=rg[i].x;s<rg[i].y;s++){ if(s==hs) continue; vec3 a=(so0[s]-vC[i])*i9"),
 ("if(n<f&&f>0.&&n<.97){","if(n<f&&f>pnS[i].w/p.z&&n<.97){"),
])
