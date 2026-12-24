#pragma once
#include "cai.hpp"
// FOOTHOLD. Three hand-staged breaks: viaduct, tile diaphragm, street.
// Angles are radians. Anatomical positions and FX arcs are in 1280x720 shot space.
namespace masonry {
struct V{
 double x=0,y=0,z=0;
 V operator+(V p)const{return{x+p.x,y+p.y,z+p.z};}
 V operator-(V p)const{return{x-p.x,y-p.y,z-p.z};}
 V operator*(double k)const{return{x*k,y*k,z*k};}
 double dot(V p)const{return x*p.x+y*p.y+z*p.z;}
 V cross(V p)const{return{y*p.z-z*p.y,z*p.x-x*p.z,x*p.y-y*p.x};}
 double mag()const{return sqrt(dot(*this));}
 V unit()const{return *this*(1./(1.e-8+mag()));}
 V rot(V axis,double a)const{return *this*cos(a)+axis.cross(*this)*sin(a)+axis*(axis.dot(*this)*(1-cos(a)));}
};
inline V lerpV(V a,V b,double t){return a+(b-a)*t;}
inline V rgb(int x){return{double((x>>16)&255),double((x>>8)&255),double(x&255)};}
inline double r(int seed,int i){
 uint32_t x=uint32_t(seed)*334981417u+uint32_t(i)*418177511u+2347742359u;
 x^=x>>16; x*=0x7feb352du; x^=x>>15; x*=0x846ca68bu; x^=x>>16;
 return double(x>>8)/16777216.;
}
struct Paper {
 cairo_t *cr;
 void paint(V c,double a=1.){cairo_set_source_rgba(cr,c.x/255.,c.y/255.,c.z/255.,a);}
 void to(V p){cairo_line_to(cr,p.x,p.y);}
 void start(V p){cairo_move_to(cr,p.x,p.y);}
 void fill(V c,double a=1.){cairo_close_path(cr);paint(c,a);cairo_fill(cr);}
 void shape(std::initializer_list<V> ps,V c,double a=1.){start(*ps.begin());for(auto p:ps)to(p);fill(c,a);}
 void stroke(V c,double w,double a=1.){paint(c,a);cairo_set_line_width(cr,w);cairo_stroke(cr);}
 // Ink that thins out to nothing at both ends. The belly is always slightly uneven.
 void knife(V x,V y,double w,V col,double a=1.){
  V p={y.y-x.y,x.x-y.x,0}; p=p.unit()*w;
  shape({x,lerpV(x,y,.37)+p*.58,lerpV(x,y,.79)+p*.29,y,lerpV(x,y,.51)-p*.42},col,a);
 }
};
struct Light { V dark, mid, key, rim, line, air; V sun; };
const Light viaduct{rgb(0x392830),rgb(0x80504c),rgb(0xb07662),rgb(0xf4af81),rgb(0x2f1d26),rgb(0xba8069),V{.62,-.83,.34}.unit()};
const Light town{rgb(0x392830),rgb(0x68444a),rgb(0x9d6254),rgb(0xf3a279),rgb(0x291d27),rgb(0xc58977),V{.85,-.67,-.20}.unit()};
const Light tile{rgb(0x251921),rgb(0x70484b),rgb(0xb4776f),rgb(0xffbb93),rgb(0x23151d),rgb(0x975d57),V{-.76,-.95,.12}.unit()};
const Light wall{rgb(0x211b26),rgb(0x533a40),rgb(0x965151),rgb(0xef8d67),rgb(0x19131e),rgb(0x793d42),V{.98,-.40,-.44}.unit()};
struct Rock {int id; V pos; double width,aspect,depth,spin; const Light* key; double haze;};
inline void chunk(Paper &d,const Rock &k){
 // The same chipped edges are carried through rotation. Face breaks are pinned to the rock.
 int s=k.id;
 double side=k.width;
 if(side<.7)return;
 const Light &L=*k.key;
 V center=k.pos;
 double bw=side*std::max({1.,k.aspect,k.depth})*1.2;
 if(center.x< -bw||center.x>1280+bw||center.y< -bw||center.y>720+bw)return;
 double haze=k.haze;
 V hue=V{1.,.83,.86}*((r(s,0)-.42)*24.);
 auto shade=[&](V n){
  double li=n.dot(L.sun)+.15*(-n.y);
  V b=li<0 ? lerpV(L.dark,L.mid, std::max(0.,.80+li*1.18)) : lerpV(L.mid,L.key,std::min(1.,li*1.12));
  return lerpV(b+hue,L.air,haze);
 };
 V ink=lerpV(L.line,L.air,haze*.82);
 if(side<6.25 ||(side<26 && r(s,216)>.47)){
  double a=3.14159265*r(s,5)+k.spin;
  V x=V{cos(a),sin(a)}*(side*.6);
  V y=V{-x.y,x.x}*(.13+.66*r(s,33));
  d.shape({center-x,center+x*.31-y,center+x,center+y},lerpV(ink,L.mid,.3+r(s,15)*.7));
  return;
 }
 V axis=V{r(s,11)-.47,r(s,12)-.5,r(s,13)-.43}.unit();
 V b[3];
 for(int i=0;i<3;i++){
  b[i]=V{double(i==0),double(i==1),double(i==2)}
     .rot({1,0,0},r(s,5)*2.5).rot({0,1,0},r(s,6)*2.47).rot({0,0,1},r(s,7)*3.08).rot(axis,k.spin);
 }
 V pt[8]; V cut[8][3],raw[8][3];
 double size[3]={.5*side,.5*side*k.aspect,.5*side*k.depth};
 V eye={640.-center.x,360.-center.y,1940.};
 auto project=[&](V u){return (u-eye*(u.z/eye.z))*(eye.z/(eye.z-u.z))+center;};
 for(int i=0;i<8;i++){
  for(int a=0;a<3;a++)pt[i]=pt[i]+b[a]*((i>>a&1?1:-1)*size[a]*(.925+.15*r(s,i*3+a+511)));
 }
 double out=std::min(2.15,.58+side*.0115);
 // Angular micro silhouettes underneath bevels.
 for(int i=0;i<8;i++){
  double depth=.035+.188*pow(r(s,i+77),1.48);
  for(int a=0;a<3;a++){
   int j=i^(1<<a);
   double slice=depth*(.57+.99*r(s,i*3+a+21));
   raw[i][a]=lerpV(pt[i],pt[j],slice);
   cut[i][a]=project(raw[i][a]);
  }
 }
 for(int a=0;a<3;a++){
  int u=(a+1)%3,v=(a+2)%3, mask=(1<<u)|(1<<v);
  for(int sg=0;sg<2;sg++){
   V n=b[a]*(sg?1:-1);
   if(eye.dot(n)<size[a])continue;
   int z=sg<<a, w=z|(1<<u),x=z|mask,y=z|(1<<v);
   V col=shade(n);
   V line=lerpV(ink,col,.27);
   d.start(cut[z][u]);d.to(cut[w][u]);d.to(cut[w][v]);d.to(cut[x][v]);d.to(cut[x][u]);d.to(cut[y][u]);d.to(cut[y][v]);d.to(cut[z][v]);cairo_close_path(d.cr);
   d.paint(col);cairo_fill_preserve(d.cr);d.stroke(line,out);
   if(side<20)continue;
   auto uv=[&](double h,double j){return project(pt[z]+(pt[w]-pt[z])*h+(pt[y]-pt[z])*j);};
   int seed=s*7+a*2+sg;
   // Little chipped bites that catch the light at different angles.
   for(int h=0;h<2;h++){
    double p=.2+.48*r(seed,h+117);
    double wd=.025+.19*r(seed,h+112);
    double dz=(.019+.035*r(seed,h+170))*(h?-1:1);
    double m=h;
    d.shape({uv(p,m),uv(p+wd,m),uv(p+.58*wd,m+.38*dz),uv(p+.46*wd,m+dz)},h?line:lerpV(col,L.rim,.56),.75);
   }
   if(n.dot(L.sun)>-.13 && side>25){
    V aa=cut[z][u],bb=cut[w][u];
    if(aa.y>cut[x][u].y){aa=cut[x][u];bb=cut[y][u];}
    d.knife(aa,lerpV(aa,bb,.76),std::min(3.,.018*side+.75),lerpV(L.rim,col,.32+haze*.6),.83);
   }
   if(side>42){
    // Forked crush marks, all positions in the rotating face's local coordinates.
    double xx=.3+.4*r(seed,9),offset=(r(seed,130)-.5)*.33;
    if(r(seed,180)>.32){
     V p=uv(xx,.01),q=uv(xx+offset,.22),n1=uv(xx+offset-.057,.254),n2=uv(xx+offset*.4-.07,.494);
     d.knife(p,q,out*1.1,line);d.knife(q,n1,out*.85,line);d.knife(n1,n2,out*.64,line);
     d.knife(q,uv(xx+offset+.15,.25),out*.72,line,.8);
    }
    if(side>62){
     double n=std::min(.21,.11+.10*r(seed,21));
     for(int j=0;j<3;j++){
      double h=.24+r(seed,30+j)*.49,v=.51+r(seed,34+j)*.26;
      d.shape({uv(h,v),uv(h+.02,v+.04),uv(h+n*r(seed,40+j),v+.02)},line,.21);
     }
     d.shape({uv(.08,.17),uv(.11,.51),uv(.12,.46),uv(.23,.79),uv(.46,.86),uv(.87,.85),uv(.84,.89),uv(.16,.91),uv(.07,.79)},line,.075);
    }
   }
  }
 }
 for(int i=0;i<8;i++){
  V n=(raw[i][1]-raw[i][0]).cross(raw[i][2]-raw[i][0]).unit();
  if(n.dot(pt[i])<0)n=n*(-1.);
  if(n.dot(eye-pt[i])<=0)continue;
  V col=shade(n);
  if(n.dot(L.sun)>.72)col=lerpV(col,L.rim,.24);
  d.start(cut[i][0]);d.to(cut[i][1]);d.to(cut[i][2]);cairo_close_path(d.cr);d.paint(col);cairo_fill_preserve(d.cr);d.stroke(lerpV(col,ink,.5),out*.74);
 }
}
struct Throw{
 vector<Rock> layers;
 void add(int id,V p,double w,double phi,const Light&L,double h=.09,double ratio=1,double depth=1){
   if(w<.7)return;
   layers.push_back({id,p,w,ratio,depth,phi,&L,h});
 }
 void render(Paper &d){
  std::stable_sort(layers.begin(),layers.end(),[](const Rock&a,const Rock&b){return a.pos.z<b.pos.z;});
  for(const auto&el:layers)chunk(d,el);
 }
};
// The field. Track the two edges of the passing pier independently.
inline void pier(Paper &d,int f,int src){
 Throw fx;
 if(f>=2497&&f<=2501){
  static const int col[]={438,556,744,852,1038,1184};
  double x=col[std::clamp(src-2496,0,5)],t0=f-2495;
  for(int i=99;i<158;i++){
   double t=t0-1.65*r(i,102); if(t<=0)continue;
   double speed=(.39+r(i,110))*93;
   double vx=speed*(.38+r(i,113)),vy=speed*(r(i,120)-.58)*1.72;
   double sz=(r(i,41)<.79?2.+8*r(i,64):12+20*r(i,64))*(.71+t*.14);
   V p={x+vx*t,396+vy*t+3*t*t+89*(r(i,122)-.5),speed};
   fx.add(i,p,sz,(r(i,129)-.5)*t*.78,viaduct,.1+.18*r(i,130),.46+.7*r(i,66),.69+.42*r(i,54));
  }
  fx.add(301,{x+54*t0,400-81*t0+4*t0*t0,201},36+t0*9,.37*t0,viaduct,.02,1.21,.92);
  fx.add(305,{x+97*t0,411+19*t0+5*t0*t0,164},27+t0*7,-.43*t0,viaduct,.04,.8,1.23);
  if(f<=2498){
   double a=112*t0;
   d.knife({x,380},{x+a,370-t0*47},1.3,rgb(0xe4b790),.75);
   d.knife({x,384},{x+a*.83,376+t0*37},1.4,rgb(0xe4b790),.75);
  }
 }
 if(f>=2499&&f<=2522){
  // The second spray races the tracking shot. Projected paths outrun the pan, then recoil.
  static const double left[]={30,243,396,572,748,935,1111,1280,1421,1538,1630,1715,1771,1813,1849,1877,1904,1926,1947,1967,1984,1998,2012,2025};
  double edge=left[std::clamp(src-2499,0,23)];
  for(int i=200;i<330;i++){
   double t=f-2498.46-r(i,122)*2.35;
   if(t<=0)continue;
   double speed=64+95*r(i,119);
   double a=(r(i,82)-.64)*1.4;
   double vx=cos(a)*speed,vy=sin(a)*speed*.8;
   double xx=edge-vx*t;
   if(xx>=edge)continue;
   double y=375+vy*t+t*t*(1.65+2*r(i,21))+65*(r(i,16)-.5);
   double gain=r(i,72);
   double w=gain<.73?1.8+r(i,61)*6.1:gain<.94?8+r(i,61)*12.:20+r(i,61)*13.;
   if(f>=2510){
    // Air beyond the new leading rock. Let its silhouette swallow the back plane.
    double sx=std::max(0.,double(f-2510));
    double rad=41.+6*sx+3.1*sx*sx+std::max(0.,sx-8)*155.;
    if(hypot(xx-701,y-352)<rad*.9)continue;
   }
   fx.add(i,{xx,y,speed},w*(.78+.03*t),(.15+.36*r(i,88))*t*(i%2?1:-1),viaduct,.13+.29*r(i,46),.5+.8*r(i,30),.6+.65*r(i,31));
  }
  // Paired blocks break left, one disappearing overhead. The third skips past the grass.
  double t=f-2499;
  if(t<=11)fx.add(409,{edge-t*132-t*t*6.4,415-81*t+2.88*t*t,210},41+t*t*1.04,t*.315,viaduct,.055,1.32,.91);
  if(t<=12)fx.add(343,{edge-t*114-t*t*5.7,364-12*t+2.66*t*t,208},18+7*t,-t*.24,viaduct,.045,.75,1.12);
  if(t<=14)fx.add(349,{edge-75*t-t*t*4.48,411-54*t+1.22*t*t,211},38+4*t,-t*.2,viaduct,.066,1.2,.96);
  if(t<=11)fx.add(387,{edge-51*t-t*t*2.32,376+9*t+2.67*t*t,205},22+t*5,t*.28,viaduct,.11,1.03,.73);
  // Two sharp foreground arcs frame the source rock, with tumbling little satellites.
  if(t>=6){
   double u=t-6;
   for(int i=500;i<541;i++){
    double z=(i%2?-1:1),v=u-.38*r(i,101);
    double px=819+z*((i%2?72.:59.)*v+1.8*v*v)*(r(i,98)*.76+.68)-11*v;
    double py=345+(r(i,95)-.69)*83*v+1.77*v*v+(r(i,99)-.5)*127;
    fx.add(i,{px,py,260},(2+4.6*r(i,89))*(.72+.15*v),v*(r(i,87)-.5)*.63,viaduct,.09,.36+.6*r(i,81));
   }
   // Crossing the field on the left, gently accelerates into the lens.
   fx.add(670,{851-33*u-3.8*u*u,389-21*u+2.53*u*u,252},14+.88*u*u,-.25*u,viaduct,.025,.8,.88);
   fx.add(608,{902+12*u+2.89*u*u,318-39*u+2.08*u*u,261},17+.83*u*u,.19*u,viaduct,.07,.82,1.21);
   fx.add(656,{859-15*u-3.8*u*u,375-51*u+.86*u*u,258},12+.64*u*u,.269*u,viaduct,.04,1.22,.8);
  }
 }
 if(f>=2525&&f<2535){
  // Reverse depth of field after the rock wipe. The shot is now looking toward town.
  for(int i=700;i<755;i++){
    double t=f-2524;
    double q=t+.1;
    double side=i%2?-1:1,dist=.65+r(i,123)*.96;
    double x=367+side*(2063/q)*dist;
    double y=360+(r(i,102)-.5)*2345/q+1.6*t;
    if(f<2530 && (x>256&&x<929))continue;
    double size=(7.+r(i,108)*35)/q;
    fx.add(i,{x,y,dist},size,side*.36*t,town,.16+.012*t,.48+r(i,147)*.6);
  }
  double t=f-2524;
  fx.add(815,{329+3120/t,389-879/t,12},337/t,.24*t,town,.03+.015*t,1.12,.98);
  fx.add(816,{315-1720/t,410+681/t,17},201/t,-.19*t,town,.02+.01*t,.67,1.04);
 }
 fx.render(d);
}
// Tile break. A moving pair of vanishing edges measured from the original tile seam.
struct Cleave {
 V a,b; double lx,ly,rx,ry;
 V at(double u,double v)const{
  return lerpV(a+V{lx*v,ly*v},b+V{rx*v,ry*v},u);
 }
};
inline Cleave findTile(int s){
 if(s<=2916)return {{475,638},{762,640},-331,278,318,280};
 if(s<=2918)return {{475,482},{779,478},-331,269,318,280};
 if(s<=2931)return {{471,458},{784,456},-344,266,314,268};
 static const Cleave q[]={
  {{475,437},{790,433},-384,283,347,287},
  {{478,414},{783,402},-401,283,353,270},
  {{482,393},{770,383},-443,299,407,268},
  {{489,360},{762,344},-468,312,431,244},
  {{495,333},{740,318},-481,295,474,218},
  {{501,313},{730,280},-479,285,500,220},
  {{505,283},{702,258},-495,301,536,182},
  {{491,265},{705,239},-476,314,565,150},
  {{477,243},{688,207},-451,335,598,105},
  {{482,212},{684,156},-440,398,607,85},
  {{476,177},{677,101},-457,431,633,43},
  {{437,123},{650,15},-460,434,669,19}
 };
 return q[std::clamp(s-2932,0,11)];
}
inline void jag(Paper& d,V x,V y,V z,int id,double width){
 V side=V{y.y-x.y,x.x-y.x}.unit();
 V p=lerpV(x,y,.46)+side*(6.+r(id,20)*6.);
 V q=lerpV(x,y,.52)-side*(2.+r(id,23)*2.);
 V ink=rgb(0x301e29),hi=rgb(0xf5b1a0);
 d.knife(x,p,width*2,ink,.78);d.knife(p,q,width*1.4,ink,.86);d.knife(q,y,width*1.3,ink,.82);
 d.knife(y,z,width,ink,.75);
 d.knife(p+V{1,2},x+V{1,2},width*.75,hi,.79);
 d.knife(q,p+(z-y)*.55,width*.75,ink,.8);
}
inline void splitFloor(Paper&d,int f,int s){
 Cleave tilem=findTile(s);
 double age=std::clamp((f-2915)*.44,0.,1.);
 double fade=std::clamp((2944-s)*.5,0.,1.);
 V dark=rgb(0x21141e),rim=rgb(0xefaa92);
 if(s>=2944)return;
 for(int j:{0,1}){
  double sign=j==0?-1.:1.;
  V corner=tilem.at(j,0);
  V h=tilem.at(j,1)-corner;
  double strength=std::min(1.,.1+(f-2916)*.083);
  double w=std::min(2.,.92+.19*(f-2915))*fade;
  double splitdepth=std::min(1.5,.45*(f-2915));
  V k=corner;
  for(int i=0;i<8;i++){
    int n=57*i+j*6+10;
    double t=(.11*i+.025+.05*r(n,49))*splitdepth;
    V p=corner+h*t;
    V out=V{sign*(2+r(n,51)*r(n,53)*33.)*strength,(2-r(n,40)*13.)*strength};
    V z=p+h*((.02+.047*r(n,52))*splitdepth);
    V e=p+h*(.08*splitdepth);
    d.shape({k,p,p+out,z,e,corner+h*(.10*splitdepth)},dark,.87);
    d.shape({p,p+out,z,z+h*.04},rgb(0x533339),.89);
    d.knife(k,p,w*1.71,dark);d.knife(p+out,z,w*1.1,dark);
    if(j==0)d.knife(z,e,w,rim,.66);else d.knife(p,p+out,w,rim,.6);
    k=e;
  }
  if(j==0){
    V nail=corner+h*(.12*age);
    jag(d,nail,nail+V{-138,2}*age,nail+V{-265,39}*age,111,w*.91);
    if(f>=2917){
     V spl=corner+h*.48;
     jag(d,spl,spl+V{-114,21},spl+V{-191,86},225,w*.92);
    }
  }else{
    V nail=corner+h*(.07*age);
    jag(d,nail,nail+V{87,16}*age,nail+V{177,76}*age,113,w*.9);
    if(f>=2918 && s<2938){
     V spl=corner+h*.53;
     jag(d,spl,spl+V{115,23},spl+V{289,13},521,w*.83);
    }
  }
 }
 if(f<=2918){
  // At contact the first two fault lines remain hairline, a little later they open.
  V a=tilem.a,b=tilem.b,hub=lerpV(a,b,.5);
  V m=tilem.at(.37,.3);
  jag(d,hub,m,tilem.at(.13,.9),457,1.55);
  jag(d,hub,tilem.at(.63,.25),tilem.at(.74,1.2),814,1.47);
  jag(d,hub,lerpV(hub,a,.42),a,562,1.6);
  jag(d,hub,lerpV(hub,b,.55),b,615,1.43);
 }
 if(f>=2919&&s<2941){
  // Stepped front of the buckle, with a dark lip, broken corners and a lit veneer.
  double m=std::min(.91,.08+(s-2926)*.080+.006*(f%2));
  auto uv=[&](double u,double v){return tilem.at(u,v*m);};
  d.shape({uv(.02,.02),uv(.24,.15),uv(.34,.12),uv(.61,.22),uv(.63,.10),uv(.98,.13),uv(.86,.48),uv(.54,.35),uv(.47,.57),uv(.23,.42),uv(.04,.61)},dark,.65);
  d.shape({uv(.56,.49),uv(.74,.288),uv(.88,.41),uv(.93,.83),uv(.68,.64),uv(.65,.67)},dark,.72);
  d.shape({uv(.19,.32),uv(.34,.39),uv(.27,.72),uv(.08,.71)},rgb(0x764947),.75);
  d.shape({uv(.08,.71),uv(.27,.72),uv(.28,1),uv(.15,.85)},rgb(0x36212b),.92);
  d.knife(uv(.19,.32),uv(.27,.72),.89,rim,.5);
  if(s<2936){
   V nose=uv(.41,.99);
   jag(d,nose,nose+V{63.,58.},nose+V{38.,141.},587,1.54);
   jag(d,nose+V{216.,-3.},nose+V{132.,86.},nose+V{169.,147.},589,1.32);
  }
 }
}
inline void floorThrow(Paper&d,int f,int s){
 splitFloor(d,f,s);
 Throw fx;
 // Recoil: accelerate the tips of the fracture before opening the large slabs.
 if(f<2937){
  for(int i=900;i<1007;i++){
   double t=f-2915-r(i,245)*3;
   if(t<=0)continue;
   double q=1.-1./(1.+t*.28);
   double side=i%2?-1.:1.;
   double x=612.+208.*(r(i,94)-.5)+side*(r(i,142)*611.+67.)*(q+.014*t*t);
   double floor=s<=2916?642.:459.;
   double y=floor+(r(i,102)-.57)*260*q+1.6*t*t-7.5*t+42*r(i,120);
   if(x>931&&y<474)continue;
   double size=(r(i,108)<.81?1.51+4.5*r(i,81):6.3+10.5*r(i,81))*(1.+.10*t);
   fx.add(i,{x,y,15.*r(i,69)},size,t*.366*side,tile,.085,.26+.68*r(i,47));
  }
 }
 if(f<=2917){
  V lower={613,631};
  d.knife(lower,{166,688},1.97,rgb(0xffaf93),.86);
  d.knife(lower,{1018,697},2.83,rgb(0xd49385),.73);
 }
 if(f>=2918&&s<2949){
  // Staggered release. The broken slab nearest the viewer rolls over the lens.
  double t=f-2918;
  auto tileArc=[&](int id,double offset,V a,V v,V acc,double r0,double gr,double wr,double ratio,double thickness){
    double q=t-offset;
    if(q<0)return;
    V pos=a+v*q+acc*(q*q);
    double rad=r0+gr*q*q;
    fx.add(id,pos,rad,q*wr,tile,.036,ratio,thickness);
  };
  tileArc(1033,.0,{462,496,51},{-64,-27},{-1.45,2.31},27,.21,.29,1.10,.86);
  tileArc(1045,.0,{781,512,47},{57,1},{2.52,1.86},21,.82,-.22,.78,.44);
  tileArc(1024,1.,{546,469,67},{-16,-21},{-2.82,3.18},15,.95,.21,.55,1.07);
  tileArc(1097,3.,{660,508,73},{17,-11},{3.14,2.28},14,.72,-.18,.95,1.12);
  tileArc(1054,4.,{506,484,71},{-28,-19},{-1.91,1.86},19,.62,.17,.47,1.22);
  tileArc(1031,7.,{743,491,79},{18,-4},{3.37,1.06},31,1.05,-.31,.65,.97);
  tileArc(1074,10.,{443,565,88},{-27,-17},{-2.41,4.15},35,1.81,.27,.80,1.02);
  tileArc(1103,12.,{681,489,121},{-9,-27},{-.25,4.41},47,1.29,-.20,1.25,.37);
  tileArc(1072,13.,{495,454,91},{-8,-19},{-3.12,1.88},29,.96,.27,.85,1.26);
  tileArc(1053,13.,{790,447,87},{25,-17},{1.93,2.54},35,1.65,-.17,.41,1.22);
  // Burst of the far, heavier structural layer.
  tileArc(1034,15.,{621,442,99},{8,-9},{-2.95,-3.76},13,1.21,-.171,.76,1.12);
  tileArc(1040,16.,{708,439,93},{5,-21},{6.68,.48},18,1.77,.19,1.15,.86);
  tileArc(1073,17.,{448,446,104},{-14,6},{-5.71,.44},43,2.76,.18,1.14,.82);
  tileArc(1018,17.,{681,469,151},{17,23},{2.19,4.83},45,4.52,.167,.95,1.61);
  tileArc(1108,18.,{573,419,139},{2,-3},{1.97,-10.67},19,2.02,-.194,.86,.62);
 }
 if(f>=2928&&s<=2948){
  // Stone spall, some paper-thin, some tumbling into the opening.
  for(int i=1136;i<1276;i++){
   double age=f-2928-r(i,99)*10;
   if(age<0.)continue;
   double side=i%2?-1.:1.;
   double v=(.5+r(i,147)*1.56)*age;
   double x=581+235*(r(i,123)-.5)+side*(26*v+.875*v*v);
   double y=497-8*age+50*(r(i,102)-.58)*v+(1.8-r(i,34)*3.5)*v*v;
   if(y<396 && x>805 && f<2937)continue;
   if(y<285 && x>672 && f<2941)continue;
   double w=(1.+r(i,81)*5.6+r(i,123)*3.)*(.58+.015*v*v);
   fx.add(i,{x,y,24.+10*v},w,age*(r(i,86)-.5)*.65,tile,.08,.4+r(i,47)*.55);
  }
 }
 // Little shadows cross the tile before the layers leave the floor.
 if(f>2917&&s<2939){
  for(auto&k:fx.layers){
   double h=std::max(0.,k.width*.65);
   V o=k.pos;
   if(o.x<0||o.x>1280||k.width<8)continue;
   V c={o.x+53+h,510+1.17*h+14*r(k.id,811)};
   if(s>2933)c.y+=9*(s-2933)+(o.x-640)*(-.017*(s-2933));
   if(c.y<o.y+h)continue;
   d.shape({c+V{-h*1.12,3},c+V{-.53*h,-h*.19},c+V{.64*h,-.11*h},c+V{h*1.04,h*.11},c+V{-.14*h,h*.21}},rgb(0x1d1423),.24);
  }
 }
 fx.render(d);
}
// The cut to the city looks straight up a cool wall, then catches up to the falling
// awning. The cloth is struck before the spray of water appears.
inline void street(Paper&d,int f,int s){
 Throw fx;
 double t=f-2982;
 double light=std::clamp((t-2)/8.,0.,1.);
 Light L=wall;
 L.key=lerpV(rgb(0x5f5370),wall.key,light);
 L.mid=lerpV(rgb(0x372c49),wall.mid,light);
 L.rim=lerpV(rgb(0xb48788),wall.rim,light);
 L.air=lerpV(rgb(0x37305b),wall.air,light);
 // Foreshortened leading mass. Time each bounce to the red awning and stones.
 auto masonryFall=[&](int id,double delay,double x0,double drift,double gain,double wh,double ph,double asp,double depth){
   double q=t-delay;
   if(q<0)return;
   double w=wh*std::min(1.,.48+.04*q);
   double x=x0+drift*q;
   double y=-38+q*(15+q*.461)+std::max(0.,q-8)*std::max(0.,q-8)*8.24+(q*.47-2.3)*gain;
   if(q>=13){
    double k=q-13;
    double bounce=std::max(0.,1.-k*.17);
    x=x0+drift*13+drift*(1.-bounce)*4.5;
    y=495.-1.7*gain-std::abs(sin(k*.79))*bounce*41;
   }
   w*=1+.03*std::min(0.,q-13);
   double spin=ph*std::min(q,13.)+.30*ph*std::min(6.,std::max(0.,q-13.));
   if(q>=13){
    d.knife({x-.91*w,y+w*.43},{x+.64*w,y+w*.41},w*.26,rgb(0x17111c),.46);
   }
   fx.add(id,{x,y,99+wh},w,spin,L,.085,asp,depth);
 };
 masonryFall(1304,0,478,6,-5,56,.28,.69,1.46);
 masonryFall(1306,0,439,-9,-14,43,-.21,1.14,.8);
 masonryFall(1312,1,369,-9,-9,29,.27,.73,.70);
 masonryFall(1321,1,577,8,-12,26,.18,.65,1.18);
 for(int i=1370;i<1413;i++){
  double q=t-r(i,55)*5.+1.;
  if(q<=0)continue;
  double x=461+205*(r(i,67)-.5)+(r(i,74)-.5)*q*31;
  double y=-25+q*(12.+r(i,20)*9.+.48*q)+std::max(0.,q-8)*std::max(0.,q-8)*9.;
  if(y>530)continue;
  double w=(2+15*r(i,27))*std::min(1.,.43+.042*q);
  fx.add(i,{x,y,40.},w,.25*(i%2?1:-1)*q,L,.09,.42+.57*r(i,42));
 }
 if(f>=2993){
  // A short low spray as the ledge strikes, leaving the fire, water and car readable.
  for(int i=1423;i<1497;i++){
   double q=f-2993-r(i,54)*2.7;
   if(q<=0)continue;
   double x=550+103*(r(i,22)-.5)+q*(r(i,42)-.74)*115;
   double y=452+55*r(i,111)-q*(25+r(i,49)*53)+q*q*7.;
   double w=(2.+14*r(i,12))*(.74+.188*q);
   if(y>722.+w||x< -w)continue;
   fx.add(i,{x,y,130+r(i,28)*100},w,(r(i,18)-.48)*.98*q,L,.07,.41+.71*r(i,15));
  }
 }
 if(t>=13){
   double q=t-13;
   fx.add(1511,{483-42*q,471-21*q+5.42*q*q,314},19+q*5,-.29*q,L,.03,1.13,.86);
   fx.add(1558,{559+22*q,477-23*q+6.75*q*q,332},22+q*5,.39*q,L,.03,.79,.86);
 }
 fx.render(d);
}
// Cel replacements for the boulder wipe. All contours are traced in the shot's
// own projection at each key, including the off-canvas corners in the close pass.
inline void wipeRock(Paper&d,int s){
 cairo_save(d.cr);cairo_scale(d.cr,3.2,3.2);
 V dark=rgb(0x301c26),glint=rgb(0xe69a78);
 auto face=[&](int co,std::initializer_list<V> q,double width=.63){
  d.start(*q.begin());for(V x:q)d.to(x);cairo_close_path(d.cr);d.paint(rgb(co));cairo_fill_preserve(d.cr);d.stroke(lerpV(dark,rgb(co),.32),width);
 };
 auto crack=[&](std::initializer_list<V> pts,double w=.76,double a=.72){
  V p=*pts.begin();
  for(auto q:pts){d.knife(p,q,w,dark,a);p=q;}
 };
 auto edge=[&](V p,V q,double w=.78){d.knife(p,q,w,glint,.54);};
 if(s<=2511){
   V p={224.,118.};
   face(0x724646,{{211,114},{228,112},{235,118},{235,131},{229,134},{216,133}},.55);
   face(0x975a4f,{{211,114},{228,112},{234,117},{217,122}},.5);
   d.shape({{228,133},{237,124},{237,132},{241,133}},rgb(0x4d3035));
   edge({212,114},{227,113},.46);
 }else if(s<=2513){
   face(0x784544,{{207,111},{210,101},{225,92},{232,92},{239,99},{244,119},{242,129},{228,138},{216,137},{210,130}},.6);
   face(0x8f574d,{{207,116},{210,101},{225,92},{230,92},{231,116},{211,122}},.54);
   face(0x93564d,{{230,92},{240,100},{244,122},{231,116}},.58);
   d.shape({{211,130},{221,131},{230,124},{239,130},{227,137},{217,137}},rgb(0x573539),.86);
   crack({{216,102},{214,109},{217,107},{217,111}},.5);
   edge({212,119},{228,116},.45);
 }else if(s==2514){
   face(0x7a4844,{{203,116},{205,101},{214,88},{222,86},{237,88},{244,104},{244,124},{237,137},{228,142},{217,141},{207,132}},.56);
   face(0x965c51,{{203,117},{206,98},{214,88},{222,86},{225,89},{228,113},{209,119}},.55);
   face(0x8d544b,{{225,87},{237,88},{243,99},{244,120},{228,113}},.6);
   face(0x583437,{{209,134},{225,131},{232,125},{242,129},{237,137},{228,141},{218,141}},.54);
   crack({{227,112},{222,117},{218,125}},.6);
   edge({240,98},{244,116},.64);
 }else if(s==2515){
   face(0x593338,{{195,110},{210,79},{223,78},{234,81},{242,95},{244,122},{240,131},{224,147},{211,143},{199,133}},.62);
   face(0x845049,{{195,110},{206,85},{210,79},{220,79},{224,111},{217,124},{201,133}},.56);
   face(0x90574d,{{220,79},{237,82},{242,97},{244,124},{236,130},{217,122},{223,108}},.55);
   face(0x71433e,{{196,110},{216,108},{219,122},{201,133}},.55);
   crack({{209,80},{211,89},{209,88},{212,95}},.64);
   d.shape({{235,131},{214,126},{200,133},{215,123}},dark,.7);
   edge({242,103},{243,120},.62);
 }else if(s==2516){
   face(0x513137,{{178,130},{183,111},{208,72},{215,69},{226,68},{239,75},{256,93},{258,102},{249,130},{237,151},{215,161},{202,157},{180,141}},.62);
   face(0x7c4944,{{178,132},{182,113},{192,96},{208,72},{217,69},{211,96},{202,115},{180,139}},.64);
   face(0x925850,{{217,69},{229,69},{243,77},{256,92},{258,104},{242,110},{214,90}},.63);
   face(0x885049,{{214,90},{242,110},{258,104},{250,130},{234,137},{202,115}},.61);
   face(0x76453f,{{233,137},{250,130},{239,150}},.49);
   d.shape({{182,139},{201,115},{235,137},{227,137},{202,120}},dark,.48);
   crack({{202,115},{213,125},{222,127},{235,137}},.7);
   crack({{243,77},{237,90},{243,89}},.66);
   edge({238,137},{255,118},.7);
 }else if(s==2517){
   face(0x553236,{{174,132},{181,105},{205,66},{215,60},{225,57},{243,74},{258,94},{258,108},{249,131},{236,152},{219,165},{201,161},{180,145}},.66);
   face(0x83504a,{{174,132},{181,106},{205,66},{215,60},{221,59},{201,114},{193,130},{178,141}},.69);
   face(0x8c534c,{{221,59},{227,59},{241,71},{256,91},{258,108},{247,132},{232,137},{200,114}},.67);
   face(0x764540,{{232,136},{247,132},{237,151}},.58);
   d.shape({{178,142},{200,114},{232,137},{223,135},{202,120}},dark,.46);
   d.shape({{179,135},{185,109},{199,91},{193,96},{194,103}},rgb(0x5e3839),.48);
   crack({{220,60},{218,81},{240,98},{257,94}},.8);
   crack({{214,89},{220,97},{226,97},{238,109}},.68);
   edge({256,106},{246,132},.68);
 }else if(s==2518){
  face(0x573638,{{149,150},{149,119},{155,97},{167,70},{179,51},{206,36},{227,33},{242,35},{277,62},{277,80},{261,148},{232,176},{203,181},{186,172}});
  face(0x432b30,{{153,150},{156,108},{204,132},{225,166},{210,178},{199,179},{182,169}});
  face(0x915954,{{154,103},{167,68},{177,49},{204,35},{231,33},{248,39},{277,61},{276,76},{234,94},{206,136},{163,111}});
  face(0x774540,{{154,103},{160,91},{184,106},{197,106},{220,115},{206,136}});
  d.shape({{177,49},{208,37},{239,35},{250,45},{217,39}},rgb(0xbc7560),.28);
  crack({{178,51},{213,74},{211,88},{218,86},{204,103}});
  crack({{211,82},{220,85},{239,89}},.64);
  crack({{203,136},{207,150},{199,161}},.72);
  edge({276,76},{233,94});
 }else if(s==2519||s==2520){
  double z=s==2519?1.:0.;
  V up={185-5*z,67+3*z},c={148+5*z,143+3*z};
  face(0x4a3136,{{90,93},{103,65},{135,18},{200,-4},{281,-8},{307,29},{306,70},{314,123},{311,161},{265,184},{247,192},{202,219},{152,201},{128,178},{104,132}},.94);
  face(0x543438,{{90,93},{111,105},c,{164,191},{188,209},{147,196},{106,137}},.88);
  face(0x7e4e48,{{135,19},{144,6},{184,6},{210,-7},{252,-7},{308,24},{307,34},up,{154,51}},.8);
  face(0x87534c,{{90,93},{97,76},{105,63},{128,30},{132,30},{135,19},{150,18},{184,50},up,c,{120,120},{94,105}},.85);
  d.shape({{139,23},{179,51},{164,78},{133,39}},rgb(0xab7362),.29);
  d.shape({up,{204,61},{222,92},{194,109},{184,126},{186,109},{163,134}},rgb(0x6c4340),.36);
  d.shape({{132,167},{177,188},{221,193},{305,146},{272,179},{202,216},{157,201}},rgb(0x281924),.16);
  d.shape({{93,95},{141,104},{117,105}},dark,.6);
  d.shape({{171,58},up,{186,58},{174,55}},dark,.74);
  d.shape({{294,147},{298,131},{301,157},{264,181}},rgb(0x321c27),.25);
  crack({{133,17},{164,31},{169,40},{192,53},up,{177,91}},1.22);
  crack({{304,37},{280,21},{258,24},{253,21},{225,17}},1.16);
  crack({{94,92},{143,98},{146,111},{148,95},{136,80}},1.15);
  crack({c,{158,186},{186,181},{224,196}},1.2);
  edge(up,{306,34},1.21);
  edge({101,71},{125,39},.93);
 }else if(s==2521){
  face(0x3c292f,{{72,-9},{325,-8},{347,66},{360,150},{355,175},{292,222},{262,244},{109,234},{64,189},{25,134},{22,116},{48,41}},1.21);
  face(0x463037,{{22,116},{83,117},{102,176},{137,234},{99,227},{53,172},{25,134}},.85);
  face(0x5c3a3a,{{83,116},{79,151},{72,138},{25,125},{23,102},{38,61},{69,1},{114,-7},{147,1}},1.);
  face(0x6b4540,{{28,90},{43,47},{77,-5},{146,-4},{125,43},{83,116},{38,99}},1.);
  d.shape({{138,-2},{179,6},{165,50},{122,117},{113,179},{103,130},{79,120}},rgb(0x57393a),.32);
  d.shape({{115,177},{162,190},{244,158},{230,161},{325,124},{355,166},{273,230},{155,240}},dark,.16);
  crack({{28,100},{69,73},{73,60},{89,55},{108,18}},1.34);
  crack({{83,116},{88,157},{128,170},{153,182}},1.68);
  edge({80,114},{125,43},1.37);
 }else if(s==2522){
  face(0x3a262b,{{-33,92},{24,-5},{361,-8},{399,105},{403,148},{378,185},{335,237},{104,234},{-25,127}},.94);
  face(0x442b30,{{-18,60},{49,73},{39,149},{69,212},{-21,130}},1.09);
  face(0x573536,{{-14,50},{19,-6},{106,-8},{85,15},{44,98},{6,119},{-16,104}},.95);
  d.shape({{49,96},{125,-9},{170,-8},{91,77},{53,146}},rgb(0x663f3b),.24);
  d.shape({{147,222},{332,126},{383,94},{396,140},{380,179},{318,227}},dark,.24);
  d.shape({{131,97},{203,88},{225,77},{210,88},{245,87},{170,107}},rgb(0x513335),.26);
  crack({{45,96},{37,133},{56,171},{56,189},{83,216}},1.93);
  crack({{63,68},{74,44},{62,24},{77,9}},2.18);
  edge({45,92},{82,20},1.6);
 }else if(s==2523){
  // Entire lens covered. One brush shape per plane, without the compression blotch.
  d.shape({{-5,-5},{410,-5},{410,231},{-5,231}},rgb(0x302024));
  d.shape({{90,-7},{375,-2},{340,77},{364,192},{293,232},{81,225},{34,163}},rgb(0x3c292c),.67);
  d.shape({{89,235},{300,179},{334,168},{342,139},{361,201},{311,232}},dark,.48);
  d.shape({{345,-3},{410,-3},{413,210},{366,203},{361,165},{355,171}},rgb(0x4f3130),.35);
  crack({{381,-8},{361,59},{379,125},{357,118},{360,195},{283,232}},2.21,.54);
 }else if(s==2524||s==2525){
  face(0x39262b,{{-9,171},{24,108},{31,46},{48,14},{69,1},{90,-8},{347,-9},{399,43},{433,123},{346,206},{322,244},{52,243}},1.26);
  face(0x452c30,{{6,155},{23,116},{40,54},{149,9},{91,95},{53,173},{112,222},{57,221}},1.12);
  face(0x63403c,{{311,-18},{366,-3},{411,63},{422,161},{391,137},{385,79},{367,45}},.98);
  d.shape({{59,178},{172,117},{230,100},{319,53},{298,105},{157,160}},rgb(0x472c2f),.36);
  d.shape({{59,168},{142,198},{296,182},{384,146},{320,237},{94,229}},dark,.24);
  double m=14*(s-2524);
  crack({{318-m,-3},{317-m,71},{278-m,110},{270-m,108},{238-m,144}},1.74);
  crack({{26,115},{68,103},{108,80}},1.86);
  crack({{384,82},{378,117},{344,135},{359,121},{331,126}},1.65);
  edge({321,-2},{382,70},2.21);
 }else if(s==2526||s==2527){
  double m=3.*(s-2526);
  V pivot={229-m,154+m},up={193-m,28};
  face(0x482d30,{{82,134},{99,49},{99,34},{110,24},{169,-9},{237,-9},{278,28},{310,103},{305,173},{273,236},{137,242},{98,204}},1.13);
  face(0x794a45,{up,{169,-4},{223,-9},{245,0},{273,18},{308,92},{312,132},{304,154},pivot,{217,88}},1.12);
  face(0x533437,{pivot,{270,150},{304,154},{296,175},{267,236},{198,241}},1.03);
  face(0x40292e,{{259,159},{307,159},{291,199},{266,240},{198,241},{240,167}},.83);
  d.shape({{221,80},{220,37},{244,29},{271,52},{289,138},{236,130}},rgb(0xa36355),.2);
  d.shape({{89,151},{122,194},{192,229},{120,229},{95,192}},dark,.24);
  d.shape({{190,24},{208,14},{198,30},{184,39}},dark,.68);
  crack({up,{166,78},{156,124}},1.31);
  crack({{303,149},{282,145},{289,135},{277,117}},1.18);
  crack({pivot,{216,199},{196,213}},1.65);
  edge({210,64},{225,126},1.01);
  edge({278,29},{309,103},1.67);
 }else if(s==2528||s==2529){
  double m=s==2528?0.:5.;
  face(0x41292f,{{115,134},{118,78},{125,54},{139,39},{173,39},{185,41},{207,38},{219,117},{213,187},{207,199},{131,204},{119,172}},.84);
  face(0x563537,{{140-m,42},{146-m,119},{148-m,162},{133,194},{118,169},{115,107},{123,57}},.82);
  face(0x87544e,{{139-m,39},{169,38},{178,42},{208,38},{220,116},{216,123},{145-m,119},{139-m,62}},.92);
  face(0x4c2e32,{{145-m,119},{215,121},{217,147},{209,158},{209,134},{145-m,128}},.61);
  d.shape({{141-m,41},{160,43},{153,97},{184,110},{145-m,106}},rgb(0xa2665a),.28);
  crack({{168,39},{157,52},{160,56},{152,69}},.83);
  crack({{199,39},{202,60},{198,57},{202,66}},.72);
  crack({{131,171},{161,184},{172,176},{199,179}},.84);
  edge({206,40},{218,117},.98);
  edge({162,119},{206,122},.74);
 }else if(s==2530){
  face(0x472b33,{{103,112},{114,92},{128,80},{145,74},{152,74},{160,82},{168,126},{163,146},{142,155},{118,148}},.88);
  face(0x87504a,{{104,112},{112,91},{125,81},{148,74},{152,74},{161,82},{166,113},{147,110}},.64);
  face(0x63403e,{{149,108},{158,80},{167,109},{168,131},{161,145},{147,150}});
  crack({{110,101},{127,94},{135,95},{145,88}},.78);
  edge({147,76},{157,79},.76);
 }else if(s==2531){
   face(0x4a2c32,{{101,118},{107,98},{126,87},{139,88},{149,107},{151,131},{142,143},{122,147},{115,143}},.61);
   face(0x82524a,{{101,116},{107,96},{129,87},{138,89},{127,111},{108,116}},.56);
   face(0x764640,{{128,110},{137,89},{146,98},{151,117},{151,130},{135,139}},.55);
   d.shape({{111,114},{127,111},{130,127},{120,119}},dark,.33);
   crack({{114,99},{128,99},{134,96}},.61);
   edge({140,94},{147,108},.76);
 }else if(s<=2533){
   face(0x553239,{{99,121},{108,107},{117,101},{128,105},{136,116},{135,127},{128,136},{118,138},{104,130}},.54);
   face(0x92574e,{{99,121},{108,107},{117,101},{111,118},{101,124}},.52);
   face(0x83514b,{{111,117},{117,101},{128,105},{136,116},{135,125},{128,132},{123,132}},.56);
   d.knife({118,104},{125,104},.55,glint,.8);
 }else if(s==2534){
  face(0x734746,{{93,123},{95,116},{101,112},{121,115},{124,121},{132,126},{121,127},{123,131},{98,131},{94,129}},.42);
  d.shape({{94,122},{106,126},{123,128},{118,131},{99,131}},rgb(0x432a31));
  d.shape({{96,116},{104,112},{121,115},{131,117},{110,118},{106,125},{93,121}},rgb(0x9d665a));
 }
 cairo_restore(d.cr);
}
// RENDERMARK
inline void rubble(cairo_t *cr,int f,int src){
 if(!((f>=2497&&f<=2534)||(f>=2916&&f<=2948)||(f>=2982&&f<=3012)))return;
 Paper d{cr};
 cairo_save(cr);cairo_set_line_join(cr,CAIRO_LINE_JOIN_ROUND);
 if(f>=2497&&f<2535){pier(d,f,src);if(src>=2510)wipeRock(d,src);}
 if(f>=2916&&f<=2948)floorThrow(d,f,src);
 if(f>=2982&&f<=3012){
  cairo_save(cr);
  if(src>=3010){
   double zoom=src==3010?1.094:src==3011?1.57:2.63;
   cairo_translate(cr,src==3012?728:src==3011?789:808,src==3012?230:src==3011?348:387);cairo_scale(cr,zoom,zoom);cairo_translate(cr,-812,-400);
  }
  street(d,f,src);
  cairo_restore(cr);
 }
 cairo_restore(cr);
}
}
