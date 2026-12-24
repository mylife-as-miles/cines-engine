#pragma once
#include "cai.hpp"
namespace fall{
using C=cairo_t*;
struct V{
 double x,y;
 V operator+(V b)const{return {x+b.x,y+b.y};}
 V operator-(V b)const{return {x-b.x,y-b.y};}
 V operator*(double s)const{return {x*s,y*s};}
 V unit()const{double l=hypot(x,y)+1e-5;return {x/l,y/l};}
 V perp()const{return {-y,x};}
};
void col(C c,int h,double a=1){cairo_set_source_rgba(c,(h>>16&255)/255.,(h>>8&255)/255.,(h&255)/255.,a);}
void path(C c,initializer_list<V> pts,int h,int line=-1,double w=1){
 cairo_new_path(c);bool init=false;for(auto a:pts){if(!init)cairo_move_to(c,a.x,a.y);else cairo_line_to(c,a.x,a.y);init=true;}
 cairo_close_path(c);col(c,h);
 if(line>=0){cairo_fill_preserve(c);col(c,line);cairo_set_line_width(c,w);cairo_stroke(c);}else cairo_fill(c);
}
void bead(C c,V p,double r,int h){cairo_new_path(c);cairo_arc(c,p.x,p.y,r,0,6.284);col(c,h);cairo_fill(c);}
void shard(C c,V p,V q,double w,int h,double a=1){
 V v=(q-p).unit().perp()*w;V m=p+(q-p)*.29;
 cairo_new_path(c);cairo_move_to(c,p.x,p.y);cairo_line_to(c,m.x+v.x,m.y+v.y);cairo_line_to(c,q.x,q.y);cairo_line_to(c,m.x-v.x,m.y-v.y);cairo_close_path(c);col(c,h,a);cairo_fill(c);
}
void arc(C c,V p,V q,V r,double w,int h,double a=1){
 V d=(q-p).unit().perp()*w,e=(r-q).unit().perp()*w;
 cairo_new_path(c);cairo_move_to(c,p.x,p.y);cairo_curve_to(c,q.x+d.x,q.y+d.y,q.x+e.x,q.y+e.y,r.x,r.y);cairo_curve_to(c,q.x-e.x,q.y-e.y,q.x-d.x,q.y-d.y,p.x,p.y);cairo_close_path(c);col(c,h,a);cairo_fill(c);
}
const int outline=0x201527,oil=0x1d162c,vio=0x865f97,flame=0xa6272b,red=0x752134;
void limb(C c,V a,V b,double l,double r,int h,int out=outline){
 V n=(b-a).unit().perp();
 path(c,{a+n*l,b+n*r,b-n*r,a-n*l},h,out,1.4);
 bead(c,b,r+.35,out);bead(c,b,max(0.,r-.5),h);
}
V polar(double t,double m){return {cos(t)*m,sin(t)*m};}
void distance(C c,int f){
 if(f<3095||f>=3129)return;
 // Receding upward arc. No pasted sprite. Shoulder, shoe, four hooked knees and their tips articulate at different rates.
 double t=f-3095;
 double x=540+6.5*t+.042*t*t,y=753-66.0*t+1.99*t*t-.0239*t*t*t;
 // Accelerate through dial, then coast past the spire.
 double k=1.09/(1.+.101*t);
 if(t>24)y-=pow(t-24,1.45)*1.63;
 auto oilbead=[&](double d,double h,double r){
  double u=t-d; V p={540+6.5*u+.042*u*u+h,753-66*u+1.99*u*u-.0239*u*u*u};
  if(u>24)p.y-=pow(u-24,1.45)*1.63;
  if(u<0)return;
  bead(c,p,r*k,oil);bead(c,p+V{-r*k*.28,-r*k*.41},r*k*.29,0xc8a1d3);
 };
 oilbead(3,-43,6.8);oilbead(5,18,4.9);oilbead(7,-19,3.4);
 double rot=.095*t-.23+.22*sin(t*.25);
 auto w=[&](V p){return V{cos(rot)*p.x-sin(rot)*p.y,sin(rot)*p.x+cos(rot)*p.y};};
 cairo_save(c);cairo_translate(c,x,y);cairo_scale(c,k,k);
 V root=w({-3,-25});
 for(int i=0;i<4;i++){
  double d=i<2?-1:1,b=i%2,s=t*.22+i*1.51;
  V j=root+V{d*(34+19*b+8*cos(s)),(b?38.: -10.)+12*sin(s)};
  V l=j+V{d*(39-25*b+14*sin(s-.5)),55-8*b+14*cos(s-.63)};
  V tip=l+V{d*(17-54*b+18*sin(s-1.4)),54+13*sin(s-1.15)};
  limb(c,root,j,6.5-1*b,4,oil);limb(c,j,l,4.7,3.65,oil);
  V hook=l+(tip-l)*.64+V{d*10,-4};
  V np=(tip-l).unit().perp()*3.3;
  path(c,{l-np,hook-np*.7,tip,hook+np*.4,l+np},oil,outline,1.1);
  shard(c,root+V{-2,-3},j+V{0,-2},1.3,vio);shard(c,j+V{1,0},l+V{1,0},1.45,vio);
 }
 cairo_rotate(c,rot);
 for(int i:{-1,1}){
  double q=i*(.52+.24*cos(.23*t+i*.94));
  V hip={6.*i,8},knee=hip+polar(1.57+q,30.5),ankle=knee+polar(1.62+q*.28+.53*sin(t*.19+i*.63),32);
  limb(c,hip,knee,9,7.2,0x24213b);limb(c,knee,ankle,7.2,5.5,0x282740);
  V foot=ankle+V{-9.*i,10};
  limb(c,ankle,foot,6.2,5.8,0xe7d2c3);shard(c,foot+V{0,5},ankle+V{5.*i,3},1.5,0x82788a);
 }
 path(c,{{-14,15},{-11,-3},{-20,-29},{-10,-38},{15,-37},{20,-28},{13,-1},{17,12},{6,11},{-4,16}},red,outline,2);
 path(c,{{-16,-29},{-11,-36},{12,-35},{7,-8},{11,7},{-10,11},{-7,-6}},flame);
 for(int i:{1,-1}){
  double q=i*(.75+.48*sin(t*.17+i));
  V sh={14.*i,-31};V elbow=sh+polar(1.57-q,26.2);V hand=elbow+polar(1.52-q*.79+.41*i,24.8);
  limb(c,sh,elbow,7.9,6.4,red);limb(c,elbow,hand,7,4.8,flame);
  shard(c,sh+V{4.*i,0},elbow+V{4.*i,-1},1.45,0xf9bc96);
  bead(c,hand,5.3,outline);bead(c,hand,4.3,0xd6bfb7);
 }
 limb(c,{0,-34},{-1,-43},9.,7.,0x623636);
 V head={-1,-52};
 bead(c,head,14.6,0x241729);
 for(int i=0;i<12;i++)bead(c,head+polar(.52*i,12+2*sin(t*.56+.94*i)),4.3,0x211426);
 path(c,{{-11,-57},{-8,-65},{-4,-62},{-6,-59},{-4,-56},{-9,-53}},0xf1d8bd);
 cairo_restore(c);
}
void lift(C c,int f){
 if(f==3080){
  shard(c,{586,461},{547,735},6,0x50272b);shard(c,{731,463},{793,730},5,0x53232a);
 }
 if(f==3082||f==3083){
  for(int i=0;i<10;++i){
   double t=f-3081;V p={632,226},d=polar(i*.65+.05,1);
   double r=110+48*t+18*sin(i*6);
   if(abs(d.x)<.36)continue;
   shard(c,p+d*r,p+d*(r+45+35*sin(.93*i))+V{0,-8*t},2.8,0x87202a);
   bead(c,p+d*(r+57+11*cos(i))+V{0,-19*t},2.4,0xa72129);
  }
 }
 // Hard taper running in the direction of the launch. Replace the blended knuckles with a single inky drawing.
 if(f==3086||f==3087||f==3088||f==3089){
  double v=f-3086;
  for(int i=0;i<12;i++){
   double xp=50+106*i+18*sin(i*7+v*4);if(abs(xp-640)<131)continue;
   double yy=24+fmod(139*i+137*v,370.);
   double slope=(xp-640)*.048;
   shard(c,{xp,yy-150},{xp+slope,yy+140+137*sin(i+v)},2.3+1.55*cos(i*3+v),i%3?0x29182f:0xf4cfb4,.86);
  }
  if(f>=3087&&f<=3088){
   arc(c,{564,-95},{568,180},{491,466},12,0x431f2a);
   arc(c,{727,-15},{704,262},{772,649},10,0x77362f);
   path(c,{{594,8},{575,272},{545,411},{561,247},{578,78}},0xf6b48b);
   path(c,{{684,-8},{714,230},{741,401},{725,235},{700,-13}},0xb05a49);
   path(c,{{549,506},{600,440},{623,263},{609,463},{572,536}},0x914934);
   path(c,{{630,281},{642,469},{697,564},{651,498},{627,479}},0x7f4034);
   shard(c,{457,-60},{414,733},12,0x20172b);shard(c,{798,-100},{825,710},12,0x18132b);
   shard(c,{415,-80},{399,369},2,0xae76aa);shard(c,{822,-80},{842,395},3,0xae76aa);
  }
  if(f==3089){
   path(c,{{450,-2},{461,75},{476,203},{498,311},{476,108},{477,-14}},oil);
   path(c,{{899,-15},{889,61},{900,144},{963,368},{921,153},{928,34},{928,-18}},oil);
   path(c,{{1032,-12},{1056,202},{1075,307},{1063,126},{1059,-8}},oil);
   path(c,{{128,-18},{155,160},{139,25},{160,-6}},oil);
   shard(c,{419,-17},{357,436},5,oil);shard(c,{910,-10},{951,170},4,vio);
   path(c,{{491,-18},{495,100},{508,160},{544,238},{571,242},{593,219},{646,246},{700,227},{726,202},{743,128},{739,-16}},0xc67754,0x522628,4);
   path(c,{{513,-3},{508,60},{530,94},{572,65},{624,87},{654,82},{714,93},{738,54},{734,-5}},0xe29b70);
   path(c,{{515,25},{522,94},{551,146},{601,119},{630,139},{698,125},{721,100},{692,156},{631,189},{563,168},{530,189},{510,127}},0xe5a278);
   for(int i=0;i<4;i++){int x=540+47*i;shard(c,{x*1.,-10.},{x-10.,79.+i*4},3,0x79392d);}
   shard(c,{557,210},{518,704},6,0x773830);shard(c,{707,211},{731,730},6,0x713328);
  }
 }
}
void glass(C c,int f){
 if(f<2553||f>2563)return;
 double t=f-2553;
 if(f<=2558) {
  V center={571.+(t>3?24:0),361.+(t>4?27:0)};
  double size=std::min(1.,.3+.19*t);
  for(int j=0;j<10;++j){
   double theta=j*.628+.112*sin(j*6.7);V v=polar(theta,size);
   V a=center+v*(21+t*5),b=center+v*(64+t*5)+v.perp()*(8*cos(j)),d=center+v*(105+t*9+24*cos(j*4));
   shard(c,a,b,1.6,0xffebd8,.88);
   shard(c,b,d,1.25,0xf9e5cd,.85);shard(c,b,b+polar(theta+.56*sin(j*4),52*size),.85,0xb7bbd6);
  }
 }
 if(f>=2556){
  std::mt19937 mt(243);
  for(int j=0;j<22;++j){
   double a=mt()%628*.01,d=t-3-(mt()%3);if(d<0)continue;V n=polar(a,1);
   double v=18+mt()%63;V ctr=V{600,370}+n*(68+v*d)+V{-2*d,2*d*d};
   double h=(3+mt()%10)*(d*.26+.72);
   V x=polar(a+.64*d,h), y=x.perp()*(.22+.2*sin(d*.67+a));
   auto p=ctr-x,q=ctr-y,r=ctr+x,s=ctr+y;
   col(c,0xdeeafa,.5);cairo_move_to(c,p.x,p.y);cairo_line_to(c,q.x,q.y);cairo_line_to(c,r.x,r.y);cairo_line_to(c,s.x,s.y);cairo_close_path(c);cairo_fill(c);
   shard(c,p,q,1.35,0xfff5de);
  }
 }
}
void draw(C c,int f,int src){
 cairo_set_line_join(c,CAIRO_LINE_JOIN_ROUND);
 if(f>=2553&&f<=2563)glass(c,f);
 if(f>=3080&&f<=3089)lift(c,f);
 if(f>=3095&&f<=3128)distance(c,f);
}
}
