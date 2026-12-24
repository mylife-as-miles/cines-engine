import sys; sys.path.insert(0,'$WORK/lines/prep'); from ed import edit
edit('shots_lines.py',[
 ("(-.47, -1.05, 1.965), (0, -1.15, 1.945), (.47, -1.05, 1.955),","(-.47, -.98, 1.965), (0, -1.21, 1.945), (.47, -.98, 1.955),"),
 ("(-.585, 6.24, 2.00), (-.255, 6.43, 1.985), (.09, 6.62, 1.985),","(-.545, 6.24, 2.00), (-.235, 6.43, 1.985), (.09, 6.62, 1.985),"),
 ("if abs(t - s.LAND[i]) < h / 2: om += 2.6","if abs(t - s.LAND[i]) < h / 2: om += 1.7"),
 ("(.04, 4), (.58, 8), (.80, 6), (.96, 5), (1.12, 6), (1.36, 5), (1.62, 6), (2.12, 4), (3.20, 8), (3.5, 6), (9, 4))","(.04, 4), (.58, 8), (.64, 5), (.96, 9), (1.02, 5), (1.34, 9), (1.42, 5), (1.76, 9), (2.12, 5), (3.20, 9), (3.5, 6), (9, 4))"),
])
edit('shaders/lines_rooms.glsl',[
 ("min(lod,8.)).rgb*exp(-ex*2.);","min(lod,8.)).rgb*exp(-ex*2.);\n  vec3 w9=ow+dw*t-vC[i], i9=1./w9; for(int s=rg[i].x;s<rg[i].y;s++){ vec3 a=(so0[s]-vC[i])*i9, b=(so1[s]-vC[i])*i9, mn=min(a,b), mx=max(a,b); float n=max(mn.x,max(mn.y,mn.z)), f=min(mx.x,min(mx.y,mx.z)); if(n<f&&f>0.&&n<.97){ c=textureLod(cleanT,vec3(clamp(u,.03,.97),float(i)),6.).rgb*.75; break; } }     // the plate's own lens could not see this place: no second copy of what stands in front of it"),
])
