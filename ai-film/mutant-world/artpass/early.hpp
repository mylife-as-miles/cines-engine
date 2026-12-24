#pragma once
#include "cai.hpp"

namespace early {
using ink=unsigned;
using C=cairo_t*;
struct point {
 double x,y;
 point operator+(point b)const{return{x+b.x,y+b.y};}
 point operator-(point b)const{return{x-b.x,y-b.y};}
 point operator*(double t)const{return{x*t,y*t};}
};
void tint(C c,ink rgb,double a=1){cairo_set_source_rgba(c,((rgb>>16)&255)/255.,((rgb>>8)&255)/255.,(rgb&255)/255.,a);}
double r(unsigned k){k^=k>>16;k*=0x7feb352d;k^=k>>15;k*=0x846ca68b;k^=k>>16;return (k+0.5)/4294967296.;}
void path(C c,std::initializer_list<point> l){
 cairo_new_path(c); bool first=true;
 for(auto p:l){if(first)cairo_move_to(c,p.x,p.y);else cairo_line_to(c,p.x,p.y);first=false;} 
}
void paint(C c,ink rgb,double w=0,ink line=0x251822){
 tint(c,rgb); if(w){cairo_fill_preserve(c);tint(c,line);cairo_set_line_width(c,w);cairo_stroke(c);}else cairo_fill(c);
}
void p(C c,ink rgb,std::initializer_list<point> l,double w=0,ink line=0x251822){
 path(c,l);cairo_close_path(c);paint(c,rgb,w,line);
}
void taper(C c,ink col,point tail,point head, double w,double bend=0){
 auto d=head-tail; double len=sqrt(d.x*d.x+d.y*d.y); if(len<.2 || w<.13)return;
 point n={-d.y/len,d.x/len};auto b=tail+d*.77+n*bend;
 auto u=b+n*w,v=b-n*w;
 cairo_move_to(c,tail.x,tail.y);cairo_curve_to(c,u.x,u.y,u.x,u.y,head.x,head.y);
 cairo_curve_to(c,v.x,v.y,v.x,v.y,tail.x,tail.y);paint(c,col);
}
void smear(C c,int f){
 if(f==326){
  // Form a single swept silhouette from elbow through the knuckles.
  constexpr ink sh=0xaf6048, lit=0xf9b986, mid=0xd88966, dark=0x653127;
  p(c,mid,{{202,175},{306,184},{276,174},{457,208},{548,200},{582,204},{606,219},{630,240},{634,265},{620,293},{600,306},{570,314},{465,314},{225,267},{297,272},{159,248},{214,243},{184,231},{223,218}});
  p(c,sh,{{103,222},{232,226},{301,247},{398,267},{421,280},{499,280},{536,296},{595,297},{582,305},{517,317},{323,286},{390,287},{189,257},{269,259}});
  p(c,sh,{{413,233},{552,241},{596,258},{569,258},{609,272},{563,269}});
  p(c,lit,{{272,178},{431,204},{506,200},{567,196},{588,200},{630,239},{585,213},{508,214},{536,208},{445,217}});
  p(c,dark,{{502,216},{576,214},{606,237},{595,244},{571,220}});
  p(c,dark,{{596,250},{617,268},{601,277},{613,266}});
  p(c,dark,{{436,282},{550,286},{575,295},{610,286},{588,300},{565,300},{542,290}});
  taper(c,dark,{110,255},{422,303},1.9,-3);
  taper(c,dark,{195,140},{357,188},1.9,-5);
  taper(c,dark,{126,238},{339,267},3.4,1);
  taper(c,dark,{180,171},{305,193},1.2,3);
  taper(c,0x9b4733,{190,215},{438,248},2.85,3);
  taper(c,0xab543f,{321,234},{479,253},1.3,-5);
  taper(c,sh,{266,227},{573,242},2.22,-4);
  taper(c,0x743928,{122,202},{290,232},2);
  taper(c,0xa4593e,{30,188},{225,211},1.45);
  taper(c,0x472132,{23,236},{316,276},1.45);
  taper(c,0xffcb99,{251,187},{456,226},3.6);
  taper(c,0xffcb99,{216,176},{423,216},1.2);
  taper(c,dark,{372,331},{560,329},1,-2);
  taper(c,0xffdbad,{260,301},{614,336},2.3,6);
 }
 if(f==358){
  // Replace the folded leg at the top of the knee drive with one stretched arc.
  constexpr ink sh=0xa9553b, lit=0xfbbb8a, mid=0xd58a67, dark=0x663329;
  p(c,mid,{{490,139},{614,182},{654,249},{731,262},{783,267},{803,289},{807,317},{797,343},{789,395},{773,426},{748,434},{613,431},{588,412},{545,326},{474,274}},1.7,dark);
  p(c,sh,{{502,142},{612,166},{692,263},{764,271},{734,291},{680,291},{698,316},{578,340},{549,319},{478,274}});
  p(c,lit,{{594,178},{648,217},{743,247},{786,272},{798,300},{772,279},{695,266},{650,256}});
  p(c,sh,{{568,334},{617,398},{687,413},{739,412},{760,393},{782,350},{785,371},{769,423},{744,435},{663,431},{615,432},{596,415}});
  p(c,0x353349,{{264,165},{335,78},{510,33},{584,40},{686,91},{710,125},{726,159},{722,181},{737,225},{734,267},{719,301},{697,331},{634,332},{609,346},{550,335},{485,310},{363,306},{320,296}});
  p(c,0x25233a,{{156,268},{417,250},{461,243},{526,213},{544,178},{536,229},{563,238},{586,212},{625,143},{594,244},{596,277},{648,286},{702,274},{739,202},{724,298},{703,317},{648,332},{602,346},{463,301},{174,293}});
  p(c,0x50415a,{{454,43},{499,26},{563,28},{628,52},{705,119},{592,65}});
  p(c,0x201c32,{{604,99},{644,130},{685,180},{656,123}});
  taper(c,0x1c1627,{262,18},{632,51},3,-28);
  taper(c,0x202038,{225,87},{647,63},2.5,-30);
  taper(c,0x191326,{162,283},{652,355},4.3,7);
  taper(c,0x261e33,{265,315},{556,352},1.6,8);
  taper(c,0x4a2636,{493,374},{730,434},2.3,21);
  taper(c,0xbc744e,{498,411},{696,448},3,13);
  taper(c,0xfddba7,{348,6},{660,56},2.1,-18);
  taper(c,dark,{685,301},{714,363},1.55,4);
  taper(c,dark,{704,388},{737,358},1.64,-7);
  taper(c,dark,{739,303},{793,328},1.25,-2);
  taper(c,dark,{767,332},{797,339},1.56,-3);
  taper(c,0x50415a,{182,144},{496,134},3.2,-3);
  taper(c,0x181833,{251,259},{511,241},2.5,12);
  taper(c,0x181833,{454,351},{658,347},2.1,-4);
  taper(c,0x514359,{249,152},{630,111},3,-35);
 }
}
void oilDrop(C c,point a,point v,double radius,int kind){
 if(radius<.45||a.x<-110||a.x>1400||a.y<-90||a.y>830)return;
 bool slick=kind==1;
 auto base=slick?0x170d20:kind==2?0x8e1e1d:0x392022;
 auto glint=slick?0xe2b7f7:kind==2?0xf58561:0x92614d;
 double L=radius+.32*min(hypot(v.x,v.y),radius*7.0);
 cairo_save(c);cairo_translate(c,a.x,a.y);cairo_rotate(c,atan2(v.y,v.x));
 cairo_move_to(c,-L,0);cairo_curve_to(c,-L*.37,-radius*.26,-radius*.25,-radius*1.5,radius*.6,-radius*.8);
 cairo_curve_to(c,radius*1.28,-radius*.2,radius*.87,radius*.77,radius*.22,radius*.91);
 cairo_curve_to(c,-radius*.35,radius*1.15,-L*.6,radius*.22,-L,0);
 paint(c,base);
 if(radius>1.5)taper(c,glint,{-L*.53,-radius*.39},{radius*.62,-radius*.45},radius*.17,-radius*.29);
 cairo_restore(c);
}
void flecks(C c,int dt,point root,int side,double power,int kind,int n,double scale=1){
 if(dt<0)return;
 for(int i=0;i<n;i++){
   int k=12345+n*9389+i*797;
   double t=dt-r(k+1)*min(dt*.4,3.9);
   double speed=power*(.24+.94*r(k+2)),vx=side*speed,vy=power*(r(k+3)*1.15-.8),g=.85+.78*r(k+5);
   double radius=(1.3+5.2*pow(r(k+6),4))*scale;
   point a=root+point{vx*t,(vy+.5*g*t)*t};
   if(!kind&&i%3!=2){taper(c,0xfee6b7,a-point{vx,(vy+g*t)}*.74,a,1.1*radius,-.12*radius);continue;}
   oilDrop(c,a,{vx,vy+g*t},radius,kind);
 }
}
void recoil(C c,int f) {
 if(f>=329&&f<=350){
  int t=f-329; flecks(c,t,{766,219},1,68,0,26,.7);
  if(t<=6){taper(c,0xffe0aa,{714.+70*t,225.-7*t},{972.+76*t,178.-16*t},2.0-.24*t,-10);taper(c,0x72302a,{764.+67*t,257.-13*t},{1136.+73*t,231.-12*t},1.72-.19*t);}
 }
 if(f>=339&&f<=355)flecks(c,f-339,{797,143},1,57,2,11,.66);
 if(f>=361&&f<=377){
  int t=f-361;flecks(c,t,{831,257},-1,46,2,17,.89);
  if(t<=7){
    taper(c,0xffdea6,{932.+55*t,449.+10*t},{1127.+67*t,460.+15*t},3.2-.32*t,12);
    taper(c,0xf4d8ac,{888.+48*t,457.+12*t},{1224.+61*t,486.+17*t},1.3-.16*t,17);
  }
 }
}
void steel(C c,int f){
 if(f==450 || f==451){
   int t=f-450;
   if(!t){
    p(c,0xbc6c50,{{226,36},{450,131},{580,288},{696,423},{614,403},{530,343},{550,367},{389,248},{475,286},{170,116},{433,242}});
    p(c,0xd98d67,{{260,43},{508,172},{591,217},{553,210},{719,369},{673,392},{493,294},{526,295}});
    for(int j=0;j<22;j++){
     double y=50+r(341+j)*172;
     double z=(y-50)/172;
     taper(c,j%5==0?0xffc890:0x492334,{122+r(j+22)*210,y-90},{533+r(j+52)*135,202+z*191},.6+r(j+42)*1.4,9);
    }
    p(c,0x6d3931,{{620,305},{678,338},{725,380},{716,351},{690,326}});
    p(c,0x6d3931,{{509,285},{638,382},{708,412},{634,389}});
    taper(c,0xffdfae,{181,190},{797,469},3.1,61);
    taper(c,0xf9b685,{339,231},{709,437},2.4,52);
   }
   taper(c,0xffedce,{714.,424.},{823.,447.},2.4);
 }
 if(f>=452 && f<=470){
  for(int i=0;i<8;i++){
    int t=f-452-i/2;if(t<0)continue;
    double vx=-7.-r(983+i)*11.,vy=-1-r(912+i)*4.,g=2+r(112+i);
    oilDrop(c,{860.+vx*t,451+vy*t+.5*g*t*t},{vx,vy+g*t},1+r(42+i)*2,2);
  }
 }
 if(f>=475&&f<=481){
  int t=f-475;
  double x=826-t*10.+cos(t*.5)*6,y=449-1.2*t;
  taper(c,0xffefce,{x-21,y-1},{x+8,y+2},1.8);
  if(t>1&&t<5)taper(c,0xfde4b5,{x-9,y-12},{x+1,y+12},.94);
 }
}
struct v3{ double x,y,z;v3 operator+(v3 b)const{return{x+b.x,y+b.y,z+b.z};}v3 operator*(double a)const{return{x*a,y*a,z*a};}};
v3 rot(v3 v,double a,double b,double d){
 double cx=cos(a),sx=sin(a),cy=cos(b),sy=sin(b),cz=cos(d),sz=sin(d);
 double k=v.y*cx-v.z*sx,l=v.y*sx+v.z*cx,m=v.x*cy-l*sy;
 return {m*cz-k*sz,m*sz+k*cz,v.x*sy+l*cy};
}
void block(C c,point at,double radius,int seed,double t,bool turf=false){
 if(at.x<-radius*2||at.y<-radius*2||at.x>1280+radius*2||at.y>720+radius*2||radius<.6)return;
 auto turn=[&](v3 v){return rot(v,2.+r(seed+2)*3+(.19-r(seed+9)*.35)*t,.2+r(seed+11)*4+(.16-r(seed+6)*.29)*t,r(4+seed)*8+(.25-r(seed+7)*.45)*t);};
 v3 vert[8];
 for(int j=0;j<8;j++){
   double dx=(j&1)?1:-1,dy=(j&2)?1:-1,dz=(j&4)?1:-1;
   double rough=turf?.45:.175;
   vert[j]=turn({dx*(1.-rough*r(seed+101+j)),dy*(.61+.53*r(seed+19)-rough*r(seed+201+j)),dz*(.63+.45*r(seed+89)-rough*r(seed+301+j))});
 }
 auto screen=[&](v3 v){return at+point{v.x,v.y}*(radius/(1-.055*v.z));};
 ink dark=turf?0x26141c:0x352536,lit=turf?0x9e5f3e:0xe3ae8b;
 double line=min(2.4,radius*.08+.28);
 for(int axis=0;axis<3;axis++){
   int e=(1<<axis),u=(1<<((axis+1)%3)),v=(1<<((axis+2)%3));
   v3 normal=turn({double(axis==0),double(axis==1),double(axis==2)});
   int bit=normal.z>0?e:0;
   normal=normal*(bit?1:-1);
   double value=.68*normal.x-.64*normal.y+.09*normal.z;
   ink tone=value>.65?(turf?0x764633:0xbd8775):value>.05?(turf?0x4d2a27:0x8b6262):value>-.38?(turf?0x391e20:0x694956):(turf?0x2b1821:0x442f42);
   point a=screen(vert[bit]),b=screen(vert[bit|u]),d=screen(vert[bit|v]),q=screen(vert[bit|v|u]);
   auto local=[=](double x,double y){return (a*(1-x)+b*x)*(1-y)+(d*(1-x)+q*x)*y;};
   p(c,tone,{a,b,q,d},line,dark);
   if(radius>=5){
    bool sun=value>0;
    p(c,sun?lit:dark,{local(.14,.02),local(.37,.03),local(.52,.058),local(.74,.04),local(.96,.035),local(.77,.09),local(.73,.07),local(.38,.11)});
    p(c,dark,{local(.66,.99),local(.73,.8),local(.73,.87),local(.83,.79),local(.88,.92),local(.97,.94),q});
    if(radius>13&&r(seed+33*axis)>.41){
     p(c,dark,{local(.02,.18),local(.31,.4),local(.52,.3),local(.61,.56),local(.76,.65),local(.59,.59),local(.48,.33),local(.31,.45),local(.02,.26)});
     taper(c,sun?lit:tone,local(.1,.3),local(.28,.46),.022*radius);
     p(c,dark,{local(.77,.54),local(.88,.56),local(.83,.62)});
     taper(c,dark,local(.18,.56),local(.28,.79),.022*radius);
    }
   }
 }
 for(int j=0;j<8;j++){
  if(vert[j].z<.02)continue;
  double a=.075+.22*r(seed+314+j);
  auto cut=[&](int e){return screen(vert[j]*(1-a)+vert[j^e]*a);};
  p(c,(vert[j].x-vert[j].y>.1)?lit:dark,{cut(1),cut(2),cut(4)});
 }
 if(turf&&radius>13){
    point o=screen(vert[2]),v=screen(vert[0])-o;
    taper(c,0xb77846,o,o+v*2,.037*radius,2.1);
    taper(c,0x966241,o,o+v*1.5+point{.48*radius,-.24*radius},.059*radius,-1.7);
 }
}
void pebbles(C c,int frame){
 if(frame<1695||frame>1734)return;
 double t=frame-1695;
 for(int j=0;j<108;j++){
   int k=22871+j*129;
   int sign=j%2?1:-1;
   double dt=t-floor(r(k+1)*6);
   if(dt<=0)continue;
   double x0=sign>0?937.+r(k+9)*61:364.-r(k+9)*74.;
   double y0=117+r(k+10)*53;
   double vx=sign*(9+r(k+2)*83);
   double vy=r(k+3)*77-55.,g=2.67+r(k+6)*1.2;
   point v={vx,vy+dt*g};
   point a={x0+dt*vx,y0+dt*(vy+dt*g*.5)};
   double rad=.7+pow(r(k+4),4)*10;
   if(j%3 && dt<6) taper(c,0x4b3543,a-v*.56,a,rad*.66);
   if(j%4==0)block(c,a,rad*.87,k,dt);
   else{
    double m=.46+r(k+30);
    p(c,j%5?0x503646:0x936364,{a+point{rad*.84,rad*.17},a+point{-rad*.41,rad*m},a+point{-rad*.8,-rad*.63},a+point{rad*.36,-rad*m}});
   }
 }
 // A shallow spall followed by nearer, heavier chunks crossing the lens.
 struct path3{double delay,x,y,vx,vy,g,depth,rad;};
 const path3 actors[]={
 {0,345,185,-55,-34,3.5,.006,16},{0,332,142,-58,-4,3,.068,24},
 {1,360,129,-18,-27,3.22,.002,9},{2,291,133,-39,19,3,.027,13},
 {3,352,151,-25,13,1.9,.085,25},{2,348,143,-8,-26,4,.009,12},
 {0,889,125,52,-25,3,.021,29},{0,946,157,33,13,4,.041,16},
 {1,941,134,60,-5,2,.044,12},{3,912,132,21,-9,2.67,.087,37},
 {4,945,125,15,-31,3.82,.016,18},{4,904,161,18,33,3.7,.048,16},
 {4,359,145,-28,-43,3.51,.003,12},{1,300,156,-22,-20,3.43,.009,9}};
 for(int j=0;j<int(size(actors));j++){
   auto m=actors[j];double u=t-m.delay;if(u<0)continue;
   double z=1-u*m.depth;if(z<.04)continue;
   point a={m.x+m.vx*u/z,m.y+u*(m.vy+u*m.g*.5)/z};
   block(c,a,m.rad/z*(u<.5?.31:1),(j==9?2432:340+j*231),u);
 }
}
void mud(C c,int f){
 if(f>=381&&f<=410){
   int dt=f-381;
   // Lateral skid. Field grasses tear up in a delayed arc behind the dragging heel and shoulder.
   for(int i=0;i<65;i++){
    int k=1369+i*732;
    double t=dt-floor(r(k+4)*6);
    if(t<0)continue;
    double vx=-(36+47*r(k+9)),vy=-(9+36*r(k+6));
    point a{436.+748*r(k+12)+vx*t,689.+vy*t+1.7*t*t};
    if(a.y>746||a.x<0)continue;
    if(i%3==0) {
      double rr=.6+r(k+11)*.69;
      taper(c,i%2?0x552d27:0xc48963,a,a+point{rr*(25.+12*sin(.51*t+i)),rr*14*cos(.81*t+i)},rr*2,-4.+sin(.52*t+i)*4);
    }else oilDrop(c,a,{vx,vy+3.4*t},1.1+4.7*r(k+8),0);
   }
 }
 if(f>=549&&f<570){
   // A few larger clods detach from the nearest, then the far sole. 
   for(int i=0;i<21;i++){
     int k=3423+i*11; int delay=int(r(k)*7.5);
     double t=f-549-delay;
     if(t<0)continue;
     point v{(r(k+1)-.5)*24.-3.,-5.+r(k+3)*11.};
     point a{535.+(i%2)*201.-delay*19.+r(k+4)*43.+v.x*t,475.-17.*delay+v.y*t+2.23*t*t};
     oilDrop(c,a,{v.x,v.y+4.46*t},2.2+5.*pow(r(k+7),3),0);
   }
 }
 if(f>=724&&f<=730){
   int t=f-724;
   if(t<=3){
    taper(c,0x521424,{582.+48*t,142.+47*t},{999.+118*t,336.+113*t},1.7+t*1.4,-58);
    taper(c,0x8b2e37,{689.+67*t,195.+44*t},{1091.+134*t,413.+135*t},4+t*1.2,-64);
    taper(c,0x3e1124,{712.+44*t,269.+42*t},{1026.+124*t,652.+130*t},1+t*2.3,-17);
   }
   if(t>=1)flecks(c,t-1,{768.,201.},1,122.,2,11,.71);
 }
 if(f>=741&&f<=777) {
   // Bird's-eye impact. Clods continue along their own projective paths, then contract as they fall.
   double dt=f-741;
   for(int i=0;i<92;i++){
    int k=87323+i*752;
    double t=dt-int(r(k+6)*3.4);if(t<0)continue;
    double duration=7.+r(k+7)*21;
    if(t>=duration)continue;
    double q=t/duration, h=4*q*(1-q);
    double len=58.+r(k+21)*291.;
    double angle=r(k+2)*6.283;
    double vx=cos(angle),vy=sin(angle);
    double dist=(44.+q*len)*(1.+.25*h);
    point a{531.+vx*dist+59*q,333.+vy*dist*.81-27.*h};
    double radius=(.6+3.8*r(k+9))*(1.2+.9*h)*min(1.,(1.-q)*5.5);
    if(i%9==3)block(c,a,radius*1.3,k,t,true);
    else oilDrop(c,a,{vx*len/duration,vy*len/duration},radius,0);
   }
 }
}
void burst(C c,int f){
 if(f<1161||f>1219)return;
 double dt=f-1161;
 // Pressurized ground, a low fast skirt of detached inked blades followed by heavy turf.
 for(int i=0;i<135;i++){
   int k=1937+i*311;
   int side=i%2?-1:1;
   double t=dt-floor(r(k+2)*8);
   if(t<0||t>33)continue;
   double vx=side*(42.+r(k+6)*96),vy=-5.+r(k+5)*24;
   point a{867.+113*side+vx*t,490.+41*r(k+12)+vy*t+.49*t*t};
   if(a.x<-95||a.x>1360||a.y>790)continue;
   double s=1.2+2.8*r(k+15),l=(.18+.85*r(k+20))*s*17;
   auto tail=a-point{l*side,s*6*sin(.27*t+6.1*r(k+2))};
   taper(c,i%5==0?0xdcb184:i%2?0x452524:0x77452e,tail,a,s,6*sin(t*.37+i*.2));
 }
 if(dt<11){
   double t=dt;
   for(int j=0;j<8;j++){
     int side=j%2?-1:1;
     double fd=t-floor(j/2.);if(fd<0)continue;
     double x=871.+side*(120+fd*147),y=525.+fd*16+j*4;
     taper(c,j%3==0?0xa76d50:0x412021,{x-92*side,y-12},{x+121*side,y+16},1.5,7);
   }
 }
 for(int j=0;j<202;j++){
   int k=15512+j*73;
   double delay=j<117?1+r(k+7)*10:18.+r(k+7)*12;
   double t=dt-floor(delay);
   if(t<0)continue;
   int side=j%2?-1:1;
   double x0=854.+side*(25.+r(k+8)*157),y0=509;
   double g=2.71+r(k+3)*2.82;
   double vx=side*(9.+r(k+2)*57.);
   double vy=-(21.+r(k+4)*98);
   double z=1-t*r(k+12)*.032;
   if(z<.1)continue;
   double size=(1.2+pow(r(k+6),4)*9)/z;
   point a={x0+t*vx/z,y0+t*(vy+.5*g*t)/z};
   point v={vx/z,(vy+t*g)/z};
   if(a.x<-120||a.y<-90||a.x>1400||a.y>800)continue;
   if(j%7==1)block(c,a,size,k,t,true);
   else if(j%10==0){
     taper(c,0x412422,a-v*.87,a,size*.92,r(k+3)*5);
     taper(c,0xbe7a4d,a-v*.72,a,size*.21,2.);
   }else oilDrop(c,a,v,size,0);
 }
 for(int i=0;i<18;i++){
   int k=1883+i*317,side=i%2?-1:1;
   double delay=i<11?2.+r(k)*9.:19.+r(k)*9.;
   double t=dt-floor(delay);
   double vx=side*(9+r(k+5)*32);
   double vy=-(18.+r(k+4)*38);
   double z=1-t*(.026+.049*r(k+8));
   if(t<0||z<.13)continue;
   point a={861.+169*side+t*vx/z,537.+t*(vy+1.32*t)/z};
   double size=(6.+22*r(k+1))/z;
   block(c,a,(t==0?.3:1.)*size,k,t,true);
 }
}
void oil(C c,int f){
 if(f>=1312&&f<=1320){
   // Pin-sized beads fling away from the growth as the jacket gives.
   for(int i=0;i<24;i++){
    int k=2194+i*793;
    double t=f-1312-floor(4*r(k));if(t<0)continue;
    double vx=(i%2?1.:-1.)*(13.+68*r(k+3)),vy=-(11.+70*r(k+1));
    oilDrop(c,{701.+73*(i%2)+vx*t,222.+vy*t+1.4*t*t},{vx,vy+2.8*t},2.+6.*r(k+6),1);
   }
 }
 if(f>=1321&&f<=1355){
   int seeds[][3]={{1321,643,481},{1336,954,547},{1342,326,593},{1348,869,617},{1353,454,599}};
   for(auto &m:seeds){
     if(f<m[0])continue;
     bool legs=m[0]>1321;
     for(int i=0;i<(legs?12:25);i++){
      int k=m[0]*11+i*31;
      double t=f-m[0];if(t<0)continue;
      double vx=(i%2?1.:-1.)*(3.+(legs?7:17)*r(k+3)),vy=-(6.+(legs?10:31)*r(k+1));
      double dy=t*(vy+1.25*t);
      if(dy>3)continue;
      oilDrop(c,{m[1]+vx*t,m[2]+dy},{vx,vy+2.5*t},1.+2.4*r(k+6),legs?0:1);
     }
   }
 }
 if(f>=1647&&f<=1656){
   // Two wind-ups alternately trace short and long views of the same arc.
   constexpr ink black=0x170f1e,pale=0xbf8bbb;
   if(f==1648||f==1649){
     double z=(f-1648)*67;
     taper(c,black,{1033,-67},{645-z,95.+z*.77},7,-27);
     taper(c,black,{840,-11},{610-z,107.+z*.75},3.2,-14);
     taper(c,pale,{931,-42},{651-z,83.+z*.82},1.66,-18);
     taper(c,black,{837,267},{1252,139.+z*.32},3.1,-37);
   }
   if(f==1650||f==1651){
     double z=(f-1650)*91;
     taper(c,black,{1026,-43},{549-z,201.+z*.81},6,82);
     taper(c,black,{868,-24},{511-z,220.+z},3,62);
     taper(c,pale,{832,-14},{556-z,201.+z*.78},1.9,54);
     taper(c,black,{569.-z,191.+z*.81},{770,275},8.,21);
   }
   if(f==1652||f==1653){
     double z=(f-1652)*61;
     taper(c,black,{557,43.+z*.4},{178.+z*.24,347.+z*.34},6.5,59.);
     taper(c,pale,{408.,93.+z*.4},{179.+z*.24,346.+z*.34},1.5,41.);
     taper(c,black,{192.+z*.24,325.+z*.34},{422.,398.+z*.14},8.6,37.);
     taper(c,black,{793.,257.},{1279.,218.},3.,27.);
   }
 }
 if(f>=1648&&f<1660){
   int t=f-1648;
   for(int j=0;j<19;j++){
     int k=j*71+2953;
     double dt=t-int(4*r(k));if(dt<0)continue;
     point a={703.-117*dt+37*r(k+3),104.+(25.+47*r(k+2))*dt};
     oilDrop(c,a,{-97,42},.74+r(k+4)*3.1,1);
   }
 }
 if(f>=1664&&f<=1666){
   int t=f-1664;
   double h[]={787.,679.,611.},v[]={252.,366.,410.};
   double wx[]={855.,737.,613.},wy[]={575.,561.,548.};point u{h[t],v[t]},w{wx[t],wy[t]};
   taper(c,0x1c101f,{1240.-t*61,1.},u,9.7,10.);
   taper(c,0x261420,{1268.,5.},u+point{43.,-19.},5.8,21.);
   taper(c,0xd5a0d3,{1120.,46.},u+point{21.,-23.},2.7,6.);
   taper(c,0x170f1b,{1280.,624.},w,9.7,9.);
   taper(c,0xc796c6,{1239.,597.},w+point{11.,9.},1.95,1.);
 }
 if(f>=1671&&f<=1691){
   flecks(c,f-1671,{596,454},-1,45,1,27,.86);
   flecks(c,f-1672,{583,416},1,40,1,16,.63);
 }
 if(f>=1699&&f<=1716){
   flecks(c,f-1699,{623,314},1,72,1,15,.8);
   flecks(c,f-1700,{618,431},1,83,1,12,.86);
 }
}
void grip(C c){
 // Clear the tangled fingers behind the knee and separate the two wraps. 
 constexpr ink line=0x2c1219,sun=0xa25b42,skin=0x82412e,shadow=0x542621;
 p(c,0x733f34,{{648,505},{681,492},{714,489},{746,536},{699,550},{671,549},{647,534}});
 p(c,skin,{{744,487},{723,517},{706,529},{694,534},{673,539},{659,537},{645,526},{645,519},{652,519},{666,526},{680,525},{662,520},{647,509},{644,503},{648,500},{669,509},{684,512},{665,494},{663,486},{667,484},{676,492},{693,500},{700,494},{716,479}},1.5,line);
 p(c,shadow,{{694,509},{722,504},{733,494},{717,520},{685,537},{663,535},{653,530},{681,531},{701,522},{680,519}});
 p(c,sun,{{665,523},{680,526},{689,520},{673,519},{686,517},{679,510},{692,513},{689,501},{707,506},{695,508},{709,513},{688,513},{696,520},{682,531}});
 p(c,skin,{{718,515},{694,527},{681,535},{670,539},{667,544},{677,545},{696,540},{715,531},{727,526}},1.3,line);
 p(c,0x6b3527,{{719,530},{715,540},{699,549},{679,554},{674,550},{692,541},{706,530}},1.3,line);
 p(c,0x522222,{{696,506},{700,497},{715,486},{718,493},{704,506}});
 p(c,0x814b41,{{705,482},{732,470},{746,496},{724,522},{705,516},{694,504},{695,492}},1.3,line);
 p(c,0xd38e78,{{705,479},{715,475},{710,495},{726,510},{737,508},{728,518},{709,511},{699,496}});
 p(c,0x6b1316,{{698,491},{707,494},{704,500},{708,500},{710,511},{706,508},{698,510},{693,500}});
 taper(c,line,{710,477},{724,515},1.4,9);
 p(c,0x591322,{{733,464},{777,444},{799,443},{832,449},{795,479},{762,506},{746,508},{732,518},{717,504},{704,482},{720,478}},1.5,line);
 p(c,0x751e29,{{724,482},{735,469},{772,449},{790,449},{752,473},{766,471},{735,488}});
 p(c,0x3b1319,{{720,483},{748,497},{792,483},{756,505},{743,502},{737,507}});
 taper(c,line,{721,474},{741,504},2.3,3);
 taper(c,line,{824,448},{758,483},2,7);
 // Near forearm, cuff, palm and spread fingers.
 p(c,0x221a2e,{{787,560},{822,538},{878,527},{888,569},{874,587},{835,595},{827,587},{808,582},{786,585}});
 p(c,skin,{{837,532},{811,547},{797,566},{779,584},{778,590},{784,592},{804,580},{817,563},{825,560},{811,591},{813,598},{820,595},{833,574},{841,562},{835,585},{838,593},{845,590},{855,566},{856,576},{857,582},{863,579},{869,563},{868,545},{851,532}},1.7,line);
 p(c,shadow,{{785,584},{806,573},{826,550},{842,549},{845,562},{841,562},{831,577},{819,592},{831,558},{814,564},{806,578},{782,591}});
 p(c,shadow,{{846,561},{859,553},{857,574},{864,572},{870,555},{866,544},{844,539}});
 p(c,0x673528,{{806,557},{816,539},{831,526},{837,533},{818,553},{802,561}},1.5,line);
 p(c,0x9c685b,{{811,541},{848,516},{869,522},{883,536},{878,550},{862,565},{849,554},{827,551},{818,556}},1.7,line);
 p(c,0xe9bb99,{{812,542},{844,519},{856,516},{840,540},{848,546},{833,541},{831,551},{821,555}});
 p(c,0x632e2b,{{844,539},{867,546},{881,539},{877,551},{864,564},{853,554}});
 p(c,0x931717,{{817,541},{829,545},{836,537},{846,540},{850,539},{859,545},{867,551},{860,564},{846,553},{839,554},{838,548},{824,552},{813,560}});
 p(c,0x580e1d,{{838,547},{853,547},{850,551},{860,559},{874,552},{858,567},{850,561},{848,576},{845,554}});
 taper(c,line,{822,535},{871,557},1.35,-5);
 taper(c,line,{829,528},{880,551},1.4,4);
 taper(c,line,{837,524},{883,544},1.6,4);
 p(c,0x351b1c,{{834,518},{838,488},{916,448},{908,502},{884,539},{863,528}},1.55,line);
 p(c,0x4e231e,{{848,522},{862,493},{901,476},{878,514},{871,510},{873,525}});
 taper(c,line,{845,511},{900,528},2.3,-4);
 taper(c,0xbb7658,{779,587},{802,567},1,1.9);
}
void draw(C c,int f,int src){
 cairo_save(c);cairo_set_line_join(c,CAIRO_LINE_JOIN_ROUND);
 smear(c,f);recoil(c,f);steel(c,f);pebbles(c,f);mud(c,f);burst(c,f);oil(c,f);
 if(src==452||src==453)grip(c);
 cairo_restore(c);
}
}
