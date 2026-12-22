// A day. One glazed tile with its printed date; it waits blank side up, lifts, turns over and rests. TILEV / TILEF / DEPTHF
uniform float wave, span, lead, aspan, rise, runAt, runK, lastK, clickK, lastW, turnD, stopK; uniform int part, flip; uniform vec3 lampP; const vec3 SIGE=vec3(1.,.25,.016);      // the signal as light: printed through haze and the curve it comes out as SIG
float comet(float k){ float d=k-runAt; return (d>0.?exp(-d/(4.2+.28*max(524.-runAt,0.))):exp(d/3.2))*runK; }        // the light's head, with a tail over the days it has left
#ifdef TILEV
in vec3 g, gn; in vec3 iC, iA, iT, iU, iCol; in vec4 iD, iM; in float iK;      // k, hash, day of month, column | motif a, motif b, mix, cold
out vec3 wp, N, lp, ln, TA, TT; flat out vec3 col; flat out vec4 D, M; flat out vec4 S;   // S: flight, click, run, run head
void main(){
  float k=iD.x, h=iD.y; vec3 p=g; float x=(iD.w-3.)*1.1; p.y*=1.+(x+g.x)*iK; float wv=k>520.5?lastW:k>stopK?-1e4:wave;      // the last day may keep its own time
 
  float a=sat((wave+lead-k)/aspan), e2=1.-pow(1.-a,3.); float q=sat((wv-k)/span), e=q*q*q*(q*(q*6.-15.)+10.); float s=max(0.,(wv-k-span)/7.);
  vec3 C=iC; vec3 n=gn; float fl=0.;
  if(part==0){ float an=-PI*(1.-e)*turnD-(1.-e2)*(3.+4.*h), an2=(h-.5)*1.1*sin(PI*q)+(1.-e2)*(h-.5)*5.; float c=cos(an), z=sin(an);
    p.yz=vec2(p.y*c-p.z*z,p.y*z+p.z*c); n.yz=vec2(n.y*c-n.z*z,n.y*z+n.z*c); c=cos(an2); z=sin(an2); p.xz=vec2(p.x*c-p.z*z,p.x*z+p.z*c); n.xz=vec2(n.x*c-n.z*z,n.x*z+n.z*c);
    float sn=max(0.,sin(PI*q)); C+=iU*(rise*(.62+.76*h)*pow(sn,.85)-.055*exp(-s*3.)*sin(min(s,2.)*9.)*step(1.,q))+iT*sn*.5; fl=max(sn,1.-e2); }
  C+=(iU*-6.5+iA*(h-.5)*9.+iT*(fract(h*7.3)-.2)*5.)*(1.-e2); p*=smoothstep(0.,.25,a);
  wp=C+iA*p.x+iT*p.y+iU*p.z; N=iA*n.x+iT*n.y+iU*n.z; TA=iA; TT=iT; lp=g; ln=gn; col=iCol; D=iD; M=iM;
  S=vec4(fl,exp(-s*1.6)*step(1.,q)*clickK,smoothstep(runAt-2.5,runAt+1.5,k)*runK,comet(k));
  gl_Position=a<.03?vec4(2.,2.,2.,1.):cam*vec4(wp,1.); gl_ClipDistance[0]=wp.z-waterZ+.02;
}
#endif
#ifdef RAILV
in vec3 rp, rn; in float rk; out vec3 wp, N, lp, ln, TA, TT; flat out vec3 col; flat out vec4 D, M, S;
void main(){ wp=rp; N=rn; lp=vec3(rk); ln=rn; TA=vec3(1.,0.,0.); TT=vec3(0.,1.,0.); col=vec3(0.); D=M=vec4(0.); S=vec4(0.,0.,smoothstep(runAt-2.5,runAt+1.5,rk)*runK,comet(rk)); gl_Position=cam*vec4(wp,1.); gl_ClipDistance[0]=wp.z-waterZ+.02; }
#endif
#ifdef DEPTHF
void main(){}
#endif
#ifdef TILEF
in vec3 wp, N, lp, ln, TA, TT; flat in vec3 col; flat in vec4 D, M, S; out vec4 o; uniform sampler2D numT; uniform sampler2DArray motT; uniform vec2 half_;
void main(){
  vec3 V=normalize(eye-wp), n=normalize(N); float sh=shade(wp,n);
  if(part==1){ float g=nz(wp.xy*.31); vec3 A=mix(vec3(.035,.026,.075),vec3(.075,.05,.12),g); vec3 C=lit(A,n,V,wp,.45,.05,.38,sh); C=mix(C,vec3(1.,.205,.012)*(.62+.25*g+1.4*S.w)*smoothstep(-.34,-.17,lp.z),sat(S.z*.95+S.w)); o=safe(vec4(mix(air(C,wp),C,sat(S.z+S.w)*.8)*exposure,1.)); return; }
  #ifdef RAILP
  if(lp.x>wave+lead-aspan*.7)discard;       // kept out of the tiles' program: a discard there would switch off early depth
#endif
  if(part==2){ vec3 A=mix(vec3(.10,.065,.16),vec3(.22,.13,.24),nz(wp.xy*.7+wp.z)); vec3 C=lit(A,n,V,wp,.24,.16,1.,sh); C+=SIGE*(S.w*1.4+S.z*.10); o=safe(vec4(air(C,wp)*exposure,1.)); return; }
  float front=step(0.,lp.z); vec2 u=lp.xy/half_; vec2 ed=half_-abs(lp.xy); float edge=min(ed.x,ed.y); vec2 q=lp.xy*.23+vec2(D.y*7.,D.y*13.);
  float top=smoothstep(.55,.95,abs(ln.z)); float n1=textureLod(noiseT,q,3.).r, n2=texture(noiseT,q*4.3+.2,2.2).r, n3=nz(q*17.);
  vec3 A; float rough=.24+.16*n2, F0=.045; vec3 nn=n; float inkm=0., C0=0.;
  if(front>.5){
    vec2 mu=vec2((lp.x+.5)*.5+floor(D.y*2.)*.5,-(lp.y+1.)*.5+fract(D.y*31.)); float m=mix(texture(motT,vec3(mu,M.x)).r,texture(motT,vec3(mu,M.y)).r,M.z);
    A=col*(.88+.20*n1+.12*(n2-.5)); float L=dot(A,vec3(.25,.65,.1));
    vec3 deepA=max(vec3(0.),mix(vec3(L),A,1.25))*.50, paleA=mix(A,vec3(1.,.97,.86),.30); float cd=M.w; A=mix(A*.92,mix(deepA,paleA,step(3.5,M.y)*step(M.y,4.5)),m*top*(.35+.65*step(L,.12)+.45));       // the drawing: thicker glaze, deeper; frost is paler
    A=mix(A,A*vec3(.60,.60,.74),(1.-smoothstep(.0,.20,edge))*.5*top);                          // glaze pools toward the edge
    // ice in the glaze, frost at the edges, snow lying on it
    if(cd>0.&&top>.05){ float ck=abs(nz(lp.xy*.21+D.y*9.)-.5), k2=abs(nz(lp.xy*.47+D.y*5.)-.5); A=mix(A,vec3(.75,.90,1.05),cd*(.55*smoothstep(.010,.0,ck)+.35*smoothstep(.009,.0,k2)));
      float ed2=1.-smoothstep(0.,.34,edge+.20*(n3-.5)); A=mix(A,vec3(.80,.90,1.04),cd*.62*ed2*ed2); rough=mix(rough,.16,cd*.7);
      vec2 w0=vec2(wp.x*.75+wp.y*.66,wp.y*.75-wp.x*.66), w2=w0*vec2(.034,.115); float f=.52*textureLod(noiseT,w2,2.).r+.28*textureLod(noiseT,w2*2.7+.3,2.).r+.10*nz(w0*vec2(.5,1.3))+.05*nz(w0*3.1)+.22*exp(-edge*6.);
      float th=mix(.95,.30,snow*cd); float sn=smoothstep(th,th+.24,f)*top, sr=1.; w2=w0*.16; sn*=sn*(3.-2.*sn);      // powder blown across the ice, deep along the joints
      A=mix(A,vec3(.90,.94,1.02),sn); rough=mix(rough,.8,sn); vec2 w3=w2*3.1+.3; float hx=textureLod(noiseT,w3+vec2(.02,0.),3.).r-textureLod(noiseT,w3-vec2(.02,0.),3.).r, hy=textureLod(noiseT,w3+vec2(0.,.02),3.).r-textureLod(noiseT,w3-vec2(0.,.02),3.).r;
      nn=normalize(nn-(vec3(1.,0.,0.)*hx+vec3(0.,1.,0.)*hy)*.45*sn*top+vec3(nz(w0*2.3)-.5,nz(w0*2.3+.4)-.5,0.)*.22*sn); inkm=-sn; }
    vec2 nu=(lp.xy*(flip==1?-1.:1.)-vec2(-.165,-.70))/vec2(.56); float dy=D.z-1.; if(abs(nu.x)<.5&&abs(nu.y)<.5&&top>.1){ vec2 cell=vec2(mod(dy,8.),floor(dy/8.)); vec2 c=(cell+vec2(nu.x+.5,.5-nu.y))/vec2(8.,4.); float t=texture(numT,c).r;
      vec3 ink=dot(col,vec3(.25,.65,.1))<.165?vec3(.96,.93,.84):vec3(.030,.040,.15); inkm=smoothstep(.35,.65,t)*(1.+inkm); A=mix(A,ink,inkm*.93*(.86+.2*n3)); rough=mix(rough,.38,inkm); }
    float clay=smoothstep(.015,-.03,lp.z-.035*(n2-.5)*2.-.0)*(1.-top); A=mix(A,vec3(.52,.40,.33)*(.8+.4*n3),clay); rough=mix(rough,.85,clay); F0=mix(F0,.03,clay);
    A=mix(A,mix(A,vec3(.95,.90,.82),.35),smoothstep(.04,.0,edge)*(1.-clay)*.6);
  }else{ A=mix(vec3(.030,.034,.17),vec3(.075,.065,.30),n1)*(.8+.5*n2); A=mix(A,col*.35,.22); rough=.2+.2*n2; float r=smoothstep(.012,.0,abs(edge-.13)); A+=r*vec3(.10,.10,.26)*top; }
  nn=normalize(nn+(TA*(n2-.5)+TT*(nz(q*4.3+.7)-.5))*.10*top+(TA*sign(lp.x)*smoothstep(.16,.02,ed.x)+TT*sign(lp.y)*smoothstep(.16,.02,ed.y))*.10*top*sign(n.z));
  float ao=mix(mix(.22,1.,smoothstep(-.13,.10,lp.z*sign(n.z+.001)))*mix(.8,1.,smoothstep(0.,.05,edge)),1.,max(S.x,top)); 
  vec3 C=lit(A,nn,V,wp,rough,F0,ao*(1.-C0),sh); if(lastK>0.&&D.x<520.5){ vec3 l=lampP-wp; float d2=dot(l,l); C+=(A+.03)*SIGE*lastK*3.2*(.35+.65*sat(dot(nn,l)/sqrt(d2+.01)))/(1.+d2*.9); }
  float seam=(1.-top)*smoothstep(.12,-.12,lp.z)+top*smoothstep(.055,.0,edge)*.55;
  float sm=0.; C+=S.y*(vec3(1.5,1.25,.85)*seam*.9*(1.-top*.5)+col*.55*top*front); { float se=sat(seam*1.25)*(1.-S.x), a1=sat(S.z*.95+S.w)*se, hw=smoothstep(.06,.50,S.w)*top*.95;
    C=mix(C,SIGE*1.55,a1); C=mix(C,SIGE*(1.30+.45*exp(-edge*7.))*(.86+.28*n1)*(1.-.60*abs(inkm)),hw); C+=SIGE*S.w*1.4*se; sm=max(a1,hw); }
  if(D.x>520.5) { float gl=lastK*(.85+.15*smoothstep(0.,.5,edge)); float gm=texture(motT,vec3((lp.x+.5)*.5,-(lp.y+1.)*.5,2.)).r; C=mix(C,vec3(1.,.205,.012)*(.80+.34*n1+.42*gm+.75*exp(-edge*6.5))+(C-A*.3)*.25,gl*top);      // lit from inside, a leaf in the glass
    C=mix(C,vec3(1.7,1.25,.75),inkm*gl*.85); C=mix(C,vec3(1.,.205,.012)*mix(.55,1.55,smoothstep(-.13,.11,lp.z)),lastK*(1.-top)); sm=max(sm,lastK); }
  o=safe(vec4(mix(air(C,wp),C,sm*.8)*exposure,1.));
}
#endif
