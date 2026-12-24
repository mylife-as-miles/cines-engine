import sys; sys.path.insert(0,'$WORK/lines/prep'); from ed import edit
edit('shaders/lines_rooms.glsl',[
 # a flash overexposes the picture, it does not paint it white: glass and print start as one and the same light
 ("vec2 pic(int i,vec3 p){","vec3 burn(vec3 c,float h){ return min(c*(1.+2.3*h)+vec3(.13,.20,.31)*h,vec3(2.6)); }\nvec2 pic(int i,vec3 p){"),
 ("  if(i==0&&fl>.001){","  if(i==1&&fl>.001) c=burn(c,min(fl,1.)*(.55+.45*exp(-dot(u-.51,u-.51)*3.)));\n  if(i==0&&fl>.001){"),
 ("return mix(c,vec3(1.1,1.35,1.7),heat*.62)+vec3(.35,.55,.85)*heat*.35;","return burn(c,heat);"),
 # a ray that never meets the bent paper must not count as a hit
 ("vec2 p=lo.xy+ld.xy*t; for(int k=0;k<2;k++){ float z=bn*(p.x*p.x/hw-.33*hw)-.35*bn*p.y*p.y/hw; t=(z-lo.z)/ld.z; p=lo.xy+ld.xy*t; }\n    if(t<.06||",
  "vec2 p=lo.xy+ld.xy*t; if(abs(p.x)>hw*1.8||abs(p.y)>hw*1.8) continue; float z=0., z1=0.; for(int k=0;k<4;k++){ z1=z; z=bn*(p.x*p.x/hw-.33*hw)-.35*bn*p.y*p.y/hw; t=(z-lo.z)/ld.z; p=lo.xy+ld.xy*t; }\n    if(abs(z-z1)>.006||t<.06||"),
 # where her line goes through the glass it only glows: no ring, nothing that looks like a node
 ("win+=SIG*a.z*(exp(-pow((r-.040)/.011,2.))*.60+exp(-r*r/.0040)*.35+.05*exp(-r*r/.05)); }","win+=SIG*a.z*(exp(-r*r/.0024)*.50+.11*exp(-r*r/.016)+.030*exp(-r*r/.10)); }"),
 # calmer water, darker night: the rooms are the light
 ("vec3 n=normalize(vec3(w*.34,1.)), R=reflect(d,n);","vec3 n=normalize(vec3(w*.17*(1.+.6*sat(t*.12)),1.)), R=reflect(d,n);"),
 ("vec3 r=mirror(p,R,.050+.05*g,air(R,.30));","vec3 r=mirror(p,R,.050+.05*g,air(R,.75));"),
 ("r+=SIG*glint(p,R,.022,.060)*1.5;","r+=SIG*glint(p,R,.022,.060)*1.15;"),
 ("c*=.42+1.45*smoothstep(.32,.76,n);","c*=.50+1.10*smoothstep(.32,.76,n);"),
 ("return c+textureLod(farT,vec2(a/(2.*PI)+.5,(e+.12)/.6872),b*4.5).rgb*(.55+.9*n)*1.25; }","return c*.68+textureLod(farT,vec2(a/(2.*PI)+.5,(e+.12)/.6872),b*4.5).rgb*(.55+.9*n)*1.15; }"),
 # the line's own travel inside a moment
 ("layout(std430,binding=5) readonly buffer Th{vec4 th[];};      // position, arc length\nuniform int NP, first;","layout(std430,binding=5) readonly buffer Th{vec4 th[];};      // position, arc length\nlayout(std430,binding=6) readonly buffer Tm{vec4 tm[];};      // and where the same place is one moment later\nuniform int NP, first;"),
 ("vec3 r9=r-dE-cross(dW,r);","vec3 r9=r+tm[first+i].xyz-p-dE-cross(dW,r);"),
])
edit('shots_lines.py',[
 # centripetal: no overshoot where a short stretch meets a long one
 ("P = np.asarray(P, float); Q = np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]]); u = np.linspace(0, 1, 40, endpoint=False)[None, :, None]; a, b, c, d = (Q[i:len(Q) - 3 + i, None] for i in range(4))\n    o = np.vstack([(.5 * (2 * b + (c - a) * u + (2 * a - 5 * b + 4 * c - d) * u ** 2 + (3 * b - a - 3 * c + d) * u ** 3)).reshape(-1, 3), P[-1:]]);",
  "P = np.asarray(P, float); Q = np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]]); u = np.linspace(0, 1, 40, endpoint=False)[None, :, None]; a, b, c, d = (Q[i:len(Q) - 3 + i, None] for i in range(4)); h = np.maximum(np.linalg.norm(np.diff(Q, axis=0), axis=1), 1e-6)[:, None, None] ** .5; e, f, g = h[:-2], h[1:-1], h[2:]\n    m, n_ = f * ((b - a) / e - (c - a) / (e + f)) + (c - b), f * ((d - c) / g - (d - b) / (f + g)) + (c - b); o = np.vstack([(b + m * u + (3 * (c - b) - 2 * m - n_) * u ** 2 + (2 * (b - c) + m + n_) * u ** 3).reshape(-1, 3), P[-1:]]);"),
 ("yaw = math.radians(mixf((9., -3., -10.)[i], (-17., -13., -11.)[i], ss(2.5, 3.3, t)))","yaw = math.radians(mixf((-9., -2., 9.)[i], (-17., -13., -10.)[i], ss(2.3, 3.1, t)))"),
 ("(-.63, 6.35, 2.00), (-.27, 6.47, 1.985), (.09, 6.58, 1.985), (.22, 6.95, 1.80),","(-.585, 6.24, 2.00), (-.255, 6.43, 1.985), (.09, 6.62, 1.985), (.20, 7.00, 1.80),"),
 ("s.tb = c.buffer(reserve=(s.N1 + s.N2) * 16);","s.tb, s.tm = (c.buffer(reserve=(s.N1 + s.N2) * 16) for _ in range(2));"),
 ("s.tb.write(np.vstack([S1, S2]).astype(\"f4\").tobytes()); s.tb.bind_to_storage_buffer(5);","s.tb.write(np.vstack([S1, S2]).astype(\"f4\").tobytes()); s.tm.write(np.vstack([thread(C.line1(tt + h), s.N1)[0], thread(C.line2(tt + h), s.N2)[0]]).astype(\"f4\").tobytes()); s.tb.bind_to_storage_buffer(5); s.tm.bind_to_storage_buffer(6);"),
])
