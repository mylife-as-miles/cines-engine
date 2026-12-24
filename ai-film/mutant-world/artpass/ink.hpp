#pragma once
#include "thefall.hpp"
namespace ink {
using namespace fall;
inline V operator*(double k,V a){return a*k;}
void arms(C c, V a,V j,V e,V t,double size){
 const int edge=0x100f20;
 limb(c,a,j,7.2*size,4.8*size,0x25142c,edge);
 limb(c,j,e,5.5*size,3.4*size,0x2e1a39,edge);
 V q=(t-e).unit().perp()*(3.5*size);
 V bend=(e+t)*.5+q*1.45;
 path(c,{e+q,bend+q*.63,t,bend-q*.52,e-q},outline,edge,.96);
 shard(c,a+V{0,-3.6*size},j+V{0,-3.1*size},1.65*size,0x755790);
 shard(c,j+V{-1.,-3.2*size},e+V{1.,-2.*size},1.37*size,0x946fa6);
}
void setup(C c,int f,int s){
 if(f>=2542&&f<=2555){
  const double xs[]={665,661,657,649,641,637,636,633,632,631,623,616,610},ys[]={256,263,274,279,284,288,289,293,304,310,316,325,328};
  const double sz[]={1.39,1.27,1.12,1.02,.97,.89,.81,.81,.81,.82,.79,.73,.68};
  int z=s-2543;
  const V root={xs[z],ys[z]};double k=sz[z];
  for(int i:{-1,1}) {
   double b=i<0?-1.0:1.0;
   V a=root+V{b*16,-6};
   double t=(f-2542)*.079,ground=std::min(1.,(f-2542)*.12);
   double j=sin(.64*f+i)*10;
   V mid=a+V{b*(55-21*t),-34-22*b-t*35+j}*k;
   V knee=a+V{b*(109-42*t),-72-9*b-9*t+20*sin(i+t*4)}*k;
   V end=knee+V{b*(40-27*t),-24+109*ground}*k;
   arms(c,a,mid,knee,end,k);
   mid=a+V{b*(43+10*sin(t*4.3+b)),9+8*b+j}*k;
   knee=mid+V{b*(56-32*t),13+45*t+j}*k;
   end=knee+V{b*(15-31*t),52}*k;
   arms(c,a,mid,knee,end,k);
  }
  path(c,{root+V{-22,-3}*k,root+V{-30,25}*k,root+V{-6,8}*k,root+V{19,7}*k,root+V{24,-3}*k,root+V{7,-12}*k},0x701b26);
  V head=root+V{2.+sin(z*.9)*3,-23}*k;
  bead(c,head,15*k,outline);
  for(int i=0;i<10;++i)bead(c,head+polar(.628*i,13*k),5*k,0x221523);
  shard(c,head+V{5.,-14}*k,head+V{15.,-6}*k,2.8*k,0xe9cebf);
 }
 if(f>=2568&&f<=2578){
   // Inside the car the foreground oil hook passes close to the camera. Frame it with a tight specular edge.
   int i=s-2568;
   V root[]={{508,213},{467,208},{462,207},{453,207},{462,203},{479,197},{478,200},{481,194},{483,201},{490,204},{505,201}};
   V turn[]={{620,322},{696,361},{658,408},{647,387},{691,393},{720,432},{690,408},{705,460},{656,362},{677,442},{653,443}};
   V edge[]={{945,764},{1310,437},{1302,452},{1350,509},{1340,663},{1110,740},{1021,740},{1017,748},{951,760},{982,740},{934,752}};
   auto a=root[i],b=turn[i],d=edge[i];V h=(b-a).unit().perp(),g=(d-b).unit().perp();
   path(c,{a-5*h,b-15*h,d-26*g,d+32*g,b+15*h,a+9*h},0x201634,0x160f25,2.2);
   path(c,{a-4*h,b-h*14,d-g*24,d-g*13,b-h*5},0x3b2352);
   shard(c,a-3*h,b-8*h,2.7,0x77418f);shard(c,b-h*12,d-g*19,5,0x995ac0);
   shard(c,b*.6+d*.4-g*15,d-g*23,2.5,0xeab2ed);
   // Re-ink the dark lock and the angular collar against the window light.
   V h2=a+V{20,-33};
   bead(c,h2,16,0x211427);for(int j=0;j<10;++j)bead(c,h2+polar(j*.628,12),5,0x201527);
   path(c,{a+V{-17,-7},a+V{3,-22},a+V{30,-16},a+V{22,6},a+V{7,15}},0x812333,0x341322,1.22);
   shard(c,a+V{4,-18},a+V{30,-10},2.1,0xd77264);
 }
}
void air(C c,int f){
 // Moving holds, original actor frames. Foreground awns move before the second row.
 if(f>=804&&f<=1080||f>=2033&&f<2162||f>=1081&&f<=1128||f>=80&&f<144){
  bool late=f>=2033;int v=f>=1081;double t=2*(f/2);
  std::mt19937 gen(7264+v*1735+late*119);
  for(int i=0;i<70;i++){
   double x=gen()%1300,y=723+gen()%28;double m=gen()%89+26;
   if(f>=804&&f<=1080&&x>450&&x<1130) m*=.44;
   if(f<144)m*=.57;
   if(late)m*=1.26;
   double a=(int(gen()%92)-47.)*.02;
   double w=.22*sin(x*.009+t*.047)+.085*sin(t*.09+x*.022)+.058*sin(t*.071+i*.19);
   V p={x,y},end={x+m*(a+w),y-m*(1-abs(a)*.24)};
   V mid={x+(end.x-x)*.29,y-(y-end.y)*.58};
   int key=late?0x362027:0x221922;double radius=1.4+gen()%32*.08;
   arc(c,p,mid,end,radius,key,.94);
   if(i%3)arc(c,mid+V{1.8,0},(mid+end)*.5+V{-2,-10},end+V{1.2,-1},.94,late?0xd69254:0xb57155,.83);
   if(i%7==1) {
    V peg=(end-mid).unit();
    for(int h=0;h<7;++h)shard(c,end+peg*(h*2.7),end+peg*(h*2.7+12)+V{h%2?5.:-5.,1},1.31,h%3?0x996345:0xe69e69,.9);
   }
  }
  for(int i=0;i<12;i++){
   int z=gen()%1320;double speed=.37+(gen()%145)*.011;
   V p={fmod(z+speed*t,1420)-70,430.+gen()%197+13*sin(.036*t+i*1.54)};
   if(!late&&p.x>450&&p.y>441)continue;
   shard(c,p,p+V{5.,sin(t*.045+i)*5},.95,0xffd599,.44+.39*sin(.058*t+i*.56));
  }
 }
 if(f>=2033&&f<2162){
   double t=(f-2033)/2;
   double phase=fmod(t,25.)/25.;
   if(phase<.65){
     double r=phase/.65;
     arc(c,{731,483},{731+2*r,482+3*r},{731+1.5*r,485+9*r},1.35,oil);
     bead(c,{731+1.5*r,485+8*r},2.8,oil);
   }else{
     double d=phase-.65;
     bead(c,{731+2+d*5,494+348*d*d},2.6,oil);
   }
 }
}
void mark(C c,int f){
 if(f>=2257&&f<=2259){
   // Three brief shears on the outgoing doubled key.
   double t=f-2257;
   for(int i=0;i<3;i++){
    V root={515.+(i-1)*(26+30*t),550.-20*i};
    shard(c,root+V{-87,176}, root+V{23,-131}, 4.7-t*1.65,0x371427);
    shard(c,root+V{-80,181}, root+V{23,-121}, 1.6-.6*t,0xf6b486);
   }
 }
 if(f>=3161&&f<=3178) {
  int t=f-3161;
  // Metal roof buckles on contact. Loose flakes of painted enamel and a separate shock line skate across the dent.
  V b={638,435};
  mt19937 rng(854);
  for(int i=0;i<35;i++){
   double a=(rng()%623)*.01;double speed=6+rng()%34;
   int n=t-rng()%4;if(n<0||n>10)continue;
   V d=polar(a,speed);
   V p=b+V{d.x*n,(-15+.5*d.y)*n+.66*n*n}+polar(a,91+int(rng()%104));
   double r=(1.-(n/11.))*(3+rng()%5);
   V m=polar(.8*n+a,r);
   path(c,{p+m*1.4,p+m.perp()*.48,p-m,p-m.perp()*.44},i%2?0x542e38:0xf3c2a5);
  }
  if(t<5){
   for(int i=0;i<10;i++){
     V n=polar(i*.63+.25,1);
     V v={n.x,n.y*.61};
     V a=b+v*(122+t*47);
     shard(c,a,a+v*(102+t*30),3.8-.69*t,i%2?0xffc996:0x412334);
   }
  }
 }
}
void draw(C c,int f,int s){
 cairo_set_line_join(c,CAIRO_LINE_JOIN_ROUND);air(c,f);mark(c,f);
 if(f>=2542&&f<=2578)setup(c,f,s);
}
}
