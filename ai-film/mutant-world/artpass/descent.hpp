#pragma once
#include "cai.hpp"
namespace descent {
static constexpr int d[]={1010,752,603,513,437,366,296,234,183,132,89,51,22,0,-26};
inline void fix(unsigned char* yuv,int f,int src) {
 if(f<3146||f>3159)return;
 int dist=d[f-3146];
 for(int y=0;y<H;y+=2)for(int x=402;x<960;x+=2){
    int h=y-dist;
    int m=std::clamp(std::min(x-403,958-x),0,38);
    struct Samp{int w,id, val,u,v,dx,dy;};
    Samp cand[15];int n=0;
    for(int i=0;i<15;i++){
      int yy=h+d[i],xx=x;if(yy<0||yy>=H-1)continue;
      int c=(yy/2)*(W/2)+xx/2;
      B *a=readf(3146+i);
      int u=a[P+c],v=a[P+P/4+c],q=a[yy*W+xx];
      int w=q+2*(v-u);
      if(i>=3&&i<14&&xx>552&&xx<855&&yy<188)w-=400;
      if(i==14&&xx>573&&xx<754&&yy>=189)w-=330;
      if(q>145&&h<86)w-=290;
      if((v>159&&q<110)||(v-u)<10||q<38)w-=225;
      if(h>-470&&h<175&&i>=13) w+=16;
      cand[n++]={w,i,q,u,v,xx,yy};
    }
    if(n==0) continue;
    std::sort(cand,cand+n,[](auto&a,auto&b){return a.w>b.w;});
    int nearest=0,vals[6]={0};int weight=0;
    for(int j=0;j<min(4,n);j++){
      auto [w,i,q,u,v,xx,yy]=cand[j];
      if(j>0&&cand[0].w>w+40)continue;
      int g=4-j;
      for(int k=0;k<4;k++)vals[k]+=g*readf(i+3146)[(yy+k/2)*W+xx+k%2];
      vals[4]+=g*u;vals[5]+=g*v;weight+=g;
    }
    for(int k=0;k<6;k++){
      int ofs=k<4?(y+k/2)*W+x+k%2:P+(k-4)*P/4+(y/2)*W/2+x/2;
      int q=(vals[k]+weight/2)/weight;
      if(h< -220){
        int mt=std::clamp(std::min({x-436,862-x, -h-220}),0,57);
        if(mt>0){
         int du=(k<4)?1:2;
         int le=(readf(f)[ofs-202/du]+readf(f)[ofs-224/du])/2;
         int re=(readf(f)[ofs+240/du]+readf(f)[ofs+250/du])/2;
         int z=std::clamp(x-569,0,192);
         q=(q*(57-mt)+((192-z)*le+z*re)/192*mt)/57;
        }
      }
      yuv[ofs]=(m*q+(38-m)*yuv[ofs]+19)/38;
    }
 }
 // Suppress remaining narrow vertical traces on the tram's painted roof.
 std::vector<unsigned char> plate(yuv,yuv+S);
 for(int k=0;k<3;k++){
   int div=k?2:1,w=W/div,b=k==0?0:k==1?P:P*5/4;
   for(int y=0;y<H/div;y++)for(int x=431/div;x<901/div;x++){
      int u=x*div,v=y*div-dist,z=b+y*w+x;
      auto sample=[&](int dx,int dy){
         int yy=std::clamp(y+dy/div,0,H/div-1);
         return int(plate[b+yy*w+x+dx/div]);};
      int vl=plate[z];
      if((abs(u-491)<30||abs(u-587)<28)&&v>314-(u-490)*.35 &&v<610){
        int off=u<535?491:587;
        int a=off-u-32,j=off-u+32;
        int left=sample(a,round(-a*.35)),right=sample(j,round(-j*.35));
        int wt=clamp(31-abs(u-off),0,14);
        int fill=(j*left-a*right)/64;
        yuv[z]=(fill*wt+(14-wt)*vl+7)/14;
      }
      if(v>-320&&v<244&&u>540&&u<840){
        int vals[]={sample(-12,4),sample(-8,3),sample(-6,2),sample(-4,1),vl,sample(4,-1),sample(6,-2),sample(8,-3),sample(12,-4)};
        std::sort(vals,vals+9);
        int delta=std::abs(vl-vals[4]);
        if(delta>11)yuv[z]=vals[4];
        if(v<139&&abs(u-601)<24){
          int off=601;
          int a=off-u-23,j=off-u+23;
          int left=sample(a,round(-a*.34)),right=sample(j,round(-j*.34));
          int wt=clamp(24-abs(u-off),0,16);
          int fill=(j*left-a*right)/46;
          yuv[z]=(fill*wt+(16-wt)*vl+8)/16;
        }
      }
   }
 }
}
struct Pen{
 cairo_t *c;
 void start(double x,double y,double a=0,double sx=1,double sy=1){cairo_save(c);cairo_translate(c,x,y);cairo_rotate(c,a);cairo_scale(c,sx,sy);}
 void end(){cairo_restore(c);}
 void col(int cl,double alpha=1){cairo_set_source_rgba(c,(cl>>16&255)/255.,(cl>>8&255)/255.,(cl&255)/255.,alpha);}
 void m(double x,double y){cairo_move_to(c,x,y);}
 void l(double x,double y){cairo_line_to(c,x,y);}
 void b(double x,double y,double a,double d,double r,double s){cairo_curve_to(c,x,y,a,d,r,s);}
 void st(int h,double w=1.4){col(h);cairo_set_line_width(c,w);cairo_stroke(c);}
 void p(int h,int edge=-1,double w=1.7){cairo_close_path(c);col(h);if(edge<0)cairo_fill(c);else{cairo_fill_preserve(c);st(edge,w);}}
 void elliptical(double x,double y,double w,double h,int color,int o=-1){start(x,y,0,1,h/w);cairo_arc(c,0,0,w,0,M_PI*2);p(color,o,1.4);end();}
 static constexpr int ink=0x331725,oil=0x190f22,ole=0x281632,ori=0x4d2d56,lav=0xac78be,skin=0x75372f,shade=0x441c25,mid=0x9e5042,red=0xa42529,ver=0xc33c30,rd=0x6b1926,blu=0x212138,bl2=0x363147,bl3=0x19162a,hair=0x21111c;
 void segment(double x,double y,double ex,double ey,double w,int j,int side){
   double a=atan2(ey-y,ex-x),r=hypot(ey-y,ex-x);
   start(x,y,a,r/100.,side);
   m(0,-w*.88);l(10,-w);l(18,-w*.85);b(35,-w*.65,60,-w*.75,77,-w*.70);
   if(j==2){b(96,-w*.7,102,w*.6,104,w*2.0);l(98,w*.45);b(91,w*.1,62,w*.5,30,w*.7);l(11,w*1.05);}
   else {l(91,-w*.83);l(97,-w*1.07);l(104,-w*.55);l(104,w*.7);l(98,w*1.27);l(91,w*.93);l(78,w*.7);b(44,w*.5,30,w*.46,16,w*.94);}
   l(2,w*1.02);p(ole,oil,1.3);
   m(2,w*.4);l(19,0);l(36,w*.3);l(89,w*.1);l(74,w*.52);l(21,w*.69);l(8,w*.96);p(oil);
   m(2,-w*.55);l(8,-w*.75);l(32,-w*.55);l(49,-w*.56);l(53,-w*.22);l(23,-w*.27);l(13,-w*.18);p(ori);
   m(6,-w*.72);l(12,-w*.69);l(23,-w*.57);l(10,-w*.53);p(lav);
   if(j<2){
     m(66,-w*.46);l(89,-w*.61);l(97,-w*.9);l(101,-w*.5);l(92,-w*.4);l(88,-w*.08);p(ori);
     m(91,-w*.70);l(97,-w*.87);l(99,-w*.56);p(lav);
   }
   end();
 }
 void darkleg(double x,double y,int t,int n){
   int s=n<2?-1:1; bool front=n==1||n==3;
   double sx=x+12*s,sy=y+(front?45:27)-54*clamp((t-11.)/2.,0.,1.);
   // Delayed buckling at each planted point. Endpoints are anchored in tram space.
   double u=min(1.,max(0.,(t-7.5)/5.5)),v=u*u*(3-2*u);
   double tipX[]={448,485,771,890},tipY[]={409,565,326,392};
   double tx=tipX[n],ty=tipY[n]+d[t];
   double wa=(s<0?1.8:3.4)+n;
   double ax=x+s*((front?119:79)+14*sin(wa+t*.35)),ay=sy+(front?50:80)+24*cos(wa+t*.2);
   double bx=x+s*((front?202:130)+14*sin(wa+t*.41)),by=sy+201+28*sin(wa+t*.27);
   double ex=x+s*((front?221:140)+25*cos(t*.36+wa)),ey=sy+(front?399:355)+19*cos(wa+t*.55);
   double targetAX[]={550,536,711,741},targetAY[]={304,366,258,279};
   double targetBX[]={463,492,749,834},targetBY[]={301,387,213,300};
   auto mix=[](double a,double b,double z){return a+(b-a)*z;};
   double plant=clamp((t-5.5)/4.,0.,1.);
   ex=mix(ex,tx,plant*plant*(3-2*plant));
   ey=min(ey,ty);
   ax=mix(ax,targetAX[n],v);ay=mix(ay,targetAY[n]+d[t],v);
   by=std::min(by,ey-(front?104.:84.));ay=std::min(ay,by-6.);if(!front){ax-=s*16.*sin(M_PI*v);ay-=51.*sin(M_PI*v);bx-=s*27.*sin(M_PI*v);}
   bx=mix(bx,targetBX[n],v);by=mix(by,targetBY[n]+d[t],v);
   if(t>=8){
     col(0x461e2e,.37*plant);
     m(ex,ey+2);l(ex-10,ey+3);l(ex-34,ey+18);l(ex-52,ey+23);l(ex-25,ey+18);l(ex-5,ey+7);cairo_fill(c);
   }
   segment(sx,sy,ax,ay,11-t*.12,0,s);
   segment(ax,ay,bx,by,8.2-t*.12,1,s);
   segment(bx,by,ex,ey,6.5-t*.12,2,s);
 }
 void sneaker(double x,double y,double a,double side) {
   start(x,y,a,side,1);
   m(-12,4);l(-12,-25);b(-13,-38,-7,-51,-2,-57);b(3,-63,13,-57,15,-54);l(17,-37);l(14,-17);l(15,5);l(-1,11);p(0xd9ad90,ink);
   m(-12,3);l(-10,-21);l(2,-24);l(3,6);l(-3,10);p(0x945d59);
   m(14,-51);l(8,-33);l(9,-22);l(13,-4);l(15,-17);p(0xf4d6ae);
   m(-3,-49);l(-7,-32);l(-6,-19);l(4,-7);m(-6,-32);l(8,-37);m(-6,-28);l(7,-32);m(-5,-23);l(4,-26);st(0x865151,1.3);
   m(-4,-55);l(4,-57);l(8,-50);l(4,-38);l(0,-45);p(0xf0c6a8);
   m(11,-51);l(4,-41);l(5,-26);l(8,-17);st(0x75424b,1.0);
   end();
 }
 void trouser(double x,double y,double kx,double ky,double ex,double ey,double side,double twist){
   double a=atan2(kx-x,-ky+y),len=hypot(kx-x,ky-y);
   start(x,y,a,side,len/112.);
   m(-19,12);b(-30,-18,-19,-56,-17,-99);l(-20,-108);l(-10,-121);l(10,-123);l(16,-116);b(20,-79,24,-44,21,-8);l(15,12);p(blu,ink);
   m(-18,5);l(-18,-43);l(-13,-80);l(-6,-109);l(1,-48);l(-6,-10);p(bl3);
   m(12,-107);l(8,-47);l(14,-6);l(20,-17);l(14,-82);p(bl2);
   m(-16,-90);l(4,-72);l(-13,-84);m(-10,-103);l(11,-94);st(0x191325);
   m(15,-101);l(17,-68);l(20,-22);st(0x775260,1.4);
   end();
   a=atan2(ex-kx,-ey+ky);len=hypot(ex-kx,ey-ky);
   start(kx,ky,a,side,len/110.);
   m(-16,0);l(-18,-10);b(-13,-26,-19,-38,-14,-62);l(-12,-83);l(-16,-94);l(-12,-110);l(14,-111);l(15,-102);l(12,-89);l(16,-75);l(14,-52);l(17,-24);l(15,-1);l(8,8);p(blu,ink);
   m(-15,3);l(-11,-40);l(-13,-71);l(-5,-91);l(-3,-18);l(11,2);p(bl3);
   m(11,-15);l(9,-75);l(12,-93);l(14,-69);l(13,-38);p(bl2);
   m(11,-10);l(13,-80);l(12,-101);st(0xaf7d7e,1.5);
   m(-14,-91);l(3,-85);m(-12,-10);l(11,4);st(0x171222);
   end();sneaker(ex,ey,twist,side);
 }
 void hand(double x,double y,double a,bool broken){
   start(x,y,a,broken?-1:1,1);
   m(-7,11);l(-11,-6);l(-11,-23);l(-7,-27);l(-5,-13);l(-5,-32);l(-2,-35);l(2,-14);
   if(broken){l(5,-23);l(15,-31);l(16,-27);l(8,-18);l(6,-10);}
   else{l(3,-30);l(7,-30);l(8,-11);}
   l(11,-24);l(14,-22);l(11,-2);l(18,-9);l(20,-7);l(14,4);l(8,11);p(skin,ink,1.3);
   m(-9,1);l(11,5);l(7,18);l(-10,16);p(0xc49787,ink,1.2);
   m(-6,5);l(6,8);m(-6,10);l(6,14);st(0x8c3840,2.7);end();
 }
 void arm(double x,double y,double kx,double ky,double ex,double ey,int side){
   double a=atan2(kx-x,y-ky);
   start(x,y,a,side,hypot(kx-x,y-ky)/73.);
   m(-16,6);l(-17,-22);l(-14,-41);l(-17,-62);l(-14,-74);l(7,-78);l(15,-70);l(15,-31);l(18,-4);l(13,9);p(red,ink);
   m(-16,6);l(-12,-58);l(5,-56);l(-2,-51);l(-4,-15);l(8,6);p(rd);
   m(6,-5);l(8,-46);l(6,-66);st(0xe1aa92,3.4);end();
   a=atan2(ex-kx,ky-ey);
   start(kx,ky,a,side,hypot(kx-ex,ky-ey)/72.);
   m(-12,5);l(-13,-11);l(-9,-55);l(-12,-64);l(-9,-74);l(10,-74);l(12,-57);l(16,-21);l(11,3);p(red,ink);
   m(-13,-4);l(0,-29);l(-3,-48);l(-8,-68);l(-10,-21);p(rd);
   m(6,-5);l(7,-24);l(4,-62);st(0xeab697,3.2);
   m(-8,-9);l(8,-2);m(-9,-66);l(10,-65);st(0x671425,2);
   end();hand(ex,ey,a,side<0);
 }
 void body(int t){
   double z=sin(t*.29);
   double foresh=1.-clamp((t-9.)/4.,0.,1.)*.55;
   start(0,-45*clamp((t-11.)/2.,0.,1.),.11*sin(.55*t),1.,foresh);
   m(-39,-5);b(-37,34,-49,49,-46,77);l(-25,100);l(16,103);l(36,93);l(43,80);b(45,56,32,31,36,12);l(41,2);l(39,-6);p(red,ink);
   m(-36,-4);l(-31,37);l(-40,81);l(-15,82);l(-24,63);l(-7,56);l(-19,26);l(19,13);p(rd);
   m(13,15);l(30,7);l(27,20);l(40,72);l(29,61);l(24,36);p(ver);
   m(-39,-4);b(-13,2,22,2,37,-8);l(40,7);b(1,13,-16,12,-39,4);p(0x84212b,ink);
   m(-28,13);l(-12,27);l(5,34);l(-4,24);l(-18,17);m(33,26);l(-8,40);m(29,36);l(-4,51);st(0x551624,1.7);
   m(3,27);l(-5,71);l(1,89);st(0x621721,2.4);
   m(-14,75);l(-10,105);l(13,105);l(11,80);p(shade,ink);
   m(-41,84);l(-13,104);l(-5,87);l(-20,64);p(red,ink);
   m(11,83);l(27,104);l(34,95);l(29,69);p(0xc2362b,ink);
   m(-32,23);l(-16,39);l(-27,40);l(-20,63);l(-30,52);p(0x481729);
   end();
   start(-6-7*z,105*foresh+15-44*clamp((t-11.)/2.,0.,1.),t<10?.23*sin(t*.6):-.25);
   for(int i=0;i<19;i++){
     double a=2*M_PI*i/19.;
     elliptical(cos(a)*24.,sin(a)*23.+3,6+i%3,7+i%2,hair,ink);
   }
   elliptical(0,3,25,25,hair);
   m(-18,-7);l(-8,-20);l(4,-21);l(19,-5);l(18,15);b(14,28,-9,18,-15,15);p(skin,ink);
   m(-17,-3);l(-8,-17);l(8,-18);l(-7,-10);l(-5,13);l(-16,8);p(shade);
   m(3,1);l(8,2);l(17,6);l(14,0);p(0x140e13);
   m(-2,1);l(-9,1);l(-14,5);l(-12,0);p(0x140e13);
   m(-2,-3);l(2,-7);l(3,-4);m(-8,-11);l(6,-12);st(ink,1.6);
   m(7,18);l(12,10);l(15,20);l(18,13);l(19,23);l(11,26);p(0xdabb9b);
   m(-2,-5);l(-4,4);l(-8,9);st(0xa5242b,1.75);end();
 }
 void lucy(int t){
    int cy[]={172,213,227,244,254,264,272,279,289,302,319,346,381,421};
    double x=617+2.1*t+9*sin(.23*t),y=cy[t];
    double scale=1.05-.021*t;
    if(t>8){start(x-24,459+d[t],-.22);col(0x461c2d,(t-8)*.038);m(-104,1);l(-49,-8);l(-24,-24);l(-11,-36);l(43,-27);l(76,-41);l(59,-20);l(104,-8);l(47,-5);l(35,15);b(18,33,-36,33,-39,7);l(-71,14);cairo_fill(c);end();}
    for(int i:{0,2,1,3})darkleg(x,y,t,i);
    start(x,y,0,scale,scale);
    double drag=sin(.38*t),tilt=cos(.39*t);
    double fold=clamp((t-10.)/3.,0.,1.);arm(-33,78-74*fold,-57-14*drag,13-64*fold,-63-16*drag,-52+3*tilt-37*fold,-1);
    arm(30,80-74*fold,74+18*drag,28-48*fold,102+13*drag,-31+12*tilt-51*fold,1);
    body(t);
    double w=clamp((t-9.)/4.,0.,1.);
    trouser(18,0,75+12*drag-31*w,-82-8*drag,104+21*drag-43*w,-173+15*tilt+35*w,.96,.34-.4*w);
    trouser(-17,0,-19-14*tilt,-103,-22-22*tilt,-210+35*w,-1.,-.2*tilt);
    end();
 }
};
inline void draw(cairo_t *cr,int f,int src){
 if(f<3146||f>3159)return;
 cairo_save(cr);cairo_set_line_join(cr,CAIRO_LINE_JOIN_ROUND);
 Pen a{cr};a.lucy(f-3146);cairo_restore(cr);
}
}
