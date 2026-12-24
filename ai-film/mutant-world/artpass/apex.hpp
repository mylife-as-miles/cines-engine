#pragma once
#include "descent.hpp"
namespace apex {
inline void fix(B *yuv,int f,int src){
 if(f<3138||f>3145)return;
 int t=f-3138;
 for(int k=0;k<3;k++){
   int d=k?2:1,w=W/d,h=H/d,o=k==0?0:k==1?P:P+P/4;
   auto *bg=readf(3129)+o;
   for(int y=0;y<h;y++){
    int Y=y*d;int a=abs(Y-t*t*6);
    a=min(a,673)/d;
    double u=Y/720.;
    double mix=min(.87,(.15+u*.69)*t*t/41.);
    for(int x=0;x<w;x++){
     int X=x*d,pos=o+y*w+x;
     int xx=(X+t*7-14);if(xx<0)xx=-xx;if(xx>=1280)xx=2559-xx;
     double level=bg[a*w+xx/d];
     double warm=(k==0?165+58*u:k==1?147-22*u:142+6*u);
     int z=clamp(int(level+(warm-level)*mix+.5),0,255);
     if(t>=6){
       int dx=t==6?0:22,dy=t==6?0:90;
       int ax=X+dx, ay=Y+dy; int roof=ax<958?411-(ax-936):ax<=1149?int(390-(ax-958)*.397):int(316+(ax-1149)*.31); int m=clamp(min(ax-(ay>494?931:924),ay-roof),0,14)*18/14;
       if(m>0)z=(m*readf(3144)[o+min(y+dy/d,h-1)*w+min(x+dx/d,w-1)]+(18-m)*z)/18;
     }
     yuv[pos]=z;
    }
   }
 }
}
void draw(cairo_t *c,int f,int src){
 if(f<3138||f>3145)return;
 int i=f-3138;
 if(i>=1 && i<=5){double xx=98+12*i,yy=806-i*i*33;fall::V p={xx,yy};fall::bead(c,p,25,0x24142e);fall::bead(c,p+fall::V{-8,-9},7,0x986da9);fall::shard(c,p+fall::V{8,1},p+fall::V{18,80},5,0x261733);}
 double z=i/7.;
 double xx[]={549,562,575,584,596,608,618,620}, yy[]={301,310,322,331,342,356,355,296};
 double spin[]={.37,.285,.19,.09,.06,.026,.015,-.02};
 double S=.925+z*.1;
 double u=1.-z;
 cairo_save(c);cairo_set_line_join(c,CAIRO_LINE_JOIN_ROUND);
 descent::Pen a{c};
 a.start(xx[i],yy[i],spin[i],S,S);
 for(int j:{0,2,1,3}){
  int s=j<2?-1:1;bool near=j%2;double d=near?1:-1;
  double x=s*17,y=49+j*4;
  double lag=s>0?.34*u:.74*u;
  double len=1.+.16*sin(j*6+i*.41);
  double kx=s*(near?130:78)+(j==3?44:11)*u, ky=30+65*z-130*u+52*sin(1.14*j+i*.47)*u;
  double bx=s*((near?231:134)+110*u)+cos(.46*i+j)*14;
  double by=(near?216:229)*(1-lag)-132*u+(near?94:-103)*u;
  double ex=s*(near?233:128)*len+s*127*u,ey=436-203*u-(j==0?479:j==1?41:j==2?140:15)*u;
  if(j==0){bx+=221*u;ex+=234*u;}
  if(j==2){ky-=51*u;ex+=63*u;}
  a.segment(x,y,kx,ky,10.4,0,s);a.segment(kx,ky,bx,by,8.,1,s);
  a.segment(bx,by,ex,ey,6.,2,s);
 }
 a.arm(-33,78,-73-18*u,51.+59*u,-88.-11*u,-44.+208*u,-1);
 a.arm(30,80,91.-3*u,35.+66*u,110+49*u,-11.+145*u,1);
 a.body(0);
 a.trouser(18,0,61+55*u,-69+29*u,96+46*u,-157+67*u,1,.28+.54*u);
 a.trouser(-17,0,-23-42*u,-103,-44-48*u,-208+12*u,-1.,-.28-.45*u);
 a.end();cairo_restore(c);
}
}
