import sys; sys.path.insert(0,'$WORK/lines/prep'); from ed import edit
edit('shaders/lines_rooms.glsl',[
 ("core=exp(-pow(x/w1,2.)*7.)*k;","core=exp(-pow(x/w1,2.)*mix(1.2,7.,smoothstep(.35,.95,k)))*k;"),
 ("g=mix(g,vec3(.34),smoothstep(-b,b,w)*.8)+vec3(.8,1.,1.3)*qU[i].w;","g=burn(mix(g,vec3(.34),smoothstep(-b,b,w)*.8),qU[i].w*.7);"),
])
