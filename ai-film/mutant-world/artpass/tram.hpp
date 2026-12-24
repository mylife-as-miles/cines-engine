#pragma once
#include "cai.hpp"
namespace tram {
inline void fix(unsigned char* yuv,int f,int src) {
 if(f==2673||f==2677||f==2678) {
    bool a=f==2673;
    for(int k=0;k<3;k++){
      int d=k?2:1,w=W/d,b=k==0?0:k==1?P:P*5/4;
      for(int y=0;y<337/d;y++)for(int x=640/d;x<1100/d;x++){
        int u=x*d,v=y*d;
        int wt=a?min({u-717,1090-u,v-39,344-v,31}):min({u-643,973-u,257-v,31});
        if(wt<1)continue;
        int dst=b+y*w+x;
        int a1=readf(a?2681:2677)[dst+(a?94:-584)/d];
        yuv[dst]=(yuv[dst]*(31-wt)+a1*wt+15)/31;
      }
      // Re-expose the clean bent-arm pose under the spinning silhouette.
      for(int y=245/d;y<648/d;y++)for(int x=432/d;x<812/d;x++){
        int u=x*d,v=y*d;
        int wt=a?min({u-498,803-u,v-245,633-v,28}):min({u-432,795-u,v-245,637-v,28});
        if(wt<1)continue;
        int dst=b+y*w+x;
        int a1=readf(2675)[dst+(a?-32:18)/d];
        yuv[dst]=(yuv[dst]*(28-wt)+a1*wt+14)/28;
      }
    }
    return;
 }
 if(f<2646||f>2651)return;
 // Registered clean plate built from multiple views on the same travelling shot.
 int t=f-2646;
 const int disp[]={108,162,216,272,330,388};
 const int shift=disp[t];
 for(int k=0;k<3;k++){
   int fac=k?2:1,w=W/fac,h=H/fac,b=k==0?0:k==1?P:P*5/4;
   for(int y=0;y<h;y++)for(int x=0;x<w;x++){
     int u=x*fac,v=y*fac,z=u+shift;
     auto samp=[&](int frame,int off)->int{return readf(frame)[b+y*w+std::clamp((u+off)/fac,0,w-1)];};
     auto blend=[](int a,int b,int c,int s,int e){int m=std::clamp(c-s,0,e-s);return (a*(e-s-m)+b*m+(e-s)/2)/(e-s);};
     int a=samp(2644,shift);
     if(v>222&&v<600){
       int c=blend(samp(2652,shift-446),samp(2655,shift-650),z,715,755);
       c=blend(c,samp(2658,shift-870),z,945,988);
       c=blend(c,a,z,1040,1068);
       a=blend(a,c,z,500,535);
     }
     if(z>1198){
       int g=blend(samp(2666,-680+14*t),samp(2652,0),u,1180,1238);
       int seam = v>517&&v<571 ? 1228:1200;
       a=blend(a,g,z,seam,seam+22);
     }
     if(v>=603) a=samp(2644,0);
     yuv[b+y*w+x]=a;
   }
 }
}
struct Artist {
 void twist(int f) {
   int t=f==2673?0:f==2677?1:2;
   // One crisp scissor silhouette in a somersault; the tether keeps the original anchor.
   int x=t==0?870:t==1?749:734,y=t==0?207:176;
   start(x,y);
   start(0,0,t==0?.12:-.16);
   thread(-3,-6,43,-70,111,-85,163,-74,6);
   thread(-5,-9,23,-85,64,-111,113,-109,4.8);
   thread(6,1,72,-34,125,-12,145,22,5.8);
   end();
   if(t==0)thread(-4,-5,-7,46,-13,89,-19,134,4.8);
   else thread(-4,-5,19,42,t==1?35:50,68,t==1?55:70,106,4.2);
   start(0,0,t==0?.09:t==1?-.14:-.24);
   m(-16,2);l(10,-10);l(48,1);l(66,25);l(53,30);l(34,18);l(2,20);p(ind,out);
   shoe(63,27,t==0?.4:-.45);
   m(-18,-2);l(12,-9);l(54,-6);l(98,10);l(95,23);l(48,13);l(10,16);p(ind,out);
   wedge(14,-1,87,13,6,0x504056);
   shoe(98,17,.23);
   m(-1,-13);l(4,-17);l(14,12);l(6,19);l(-35,23);l(-55,12);l(-51,-10);l(-41,-21);p(0x842236,out);
   m(-34,10);l(0,6);l(-10,13);l(6,14);l(-36,21);p(0x5b1730);
   m(-53,-5);l(-52,-27);l(-46,-46);l(-35,-45);l(-36,-24);l(-28,-5);l(-38,9);p(0x832536,out);
   m(-48,-38);l(-46,-21);l(-41,-8);s(0xcf967e,2.5);
   ellipse(-39,-48,7.6,8.2,0xc09483,0x49222c);
   m(-38,14);l(-28,36);l(-33,54);l(-20,55);l(-10,30);l(-16,10);p(0x772339,out);
   ellipse(-27,55,7,6,0xd6a096,0x49222c);
   m(-56,8);l(-40,16);l(-47,25);l(-61,24);p(0x673334,out);
   for(int i=0;i<11;i++) {double a=i*2*M_PI/11;ellipse(-60+10*cos(a),15+10*sin(a),5.8,5.8,0x301928);}
   ellipse(-60,15,10,10,0x301928);m(-69,21);l(-72,13);l(-66,19);l(-66,13);l(-63,18);p(0xe1b392);end();end();
 }
 cairo_t *c;
 void start(double x,double y,double a=0.,double sx=1.,double sy=1.){cairo_save(c);cairo_translate(c,x,y);cairo_rotate(c,a);cairo_scale(c,sx,sy);}
 void end(){cairo_restore(c);}
 void col(int h){cairo_set_source_rgb(c,(h>>16)/255.,(h>>8&255)/255.,(h&255)/255.);}
 void m(double x,double y){cairo_move_to(c,x,y);}
 void l(double x,double y){cairo_line_to(c,x,y);}
 void b(double x,double y,double a,double d,double r,double s){cairo_curve_to(c,x,y,a,d,r,s);}
 void p(int h,int edge=-1,double w=1.3){cairo_close_path(c);col(h);if(edge==-1)cairo_fill(c);else{cairo_fill_preserve(c);s(edge,w);}}
 void s(int h,double w=1.3){col(h);cairo_set_line_width(c,w);cairo_stroke(c);}
 void ellipse(double x,double y,double r,double ry,int co,int edge=-1){start(x,y,0,1,ry/r);cairo_arc(c,0,0,r,0,2*M_PI);p(co,edge);end();}
 void wedge(double x,double y,double a,double b,double w,int co){m(x,y);l(a,b);l(x-w*.1,y+w);p(co);}
 static constexpr int sk=0xd58a63,hi=0xeba774,sh=0xa15c48,mi=0xc17455,il=0x602f2c,ind=0x302c43,nd=0x42374a,ds=0x242037,out=0x241823,oi=0x251327,oh=0x864f9f;
 void gLeg(int dx,int dy,int ax,int ay,int kx,int ky,int side) {
   // Folded shin then broad thigh, foot drags behind the turn
   double a=atan2(ay-ky,ax-kx),r=hypot(ax-kx,ay-ky);
   start(ax,ay,a);
   m(-8,-12);l(12,-13);b(20,-10,29,-14,32,-8);l(36,2);l(35,5);l(29,6);l(12,5);l(5,9);l(-8,10);p(mi,il);
   m(6,7);l(25,3);l(32,-5);l(34,2);l(29,5);l(12,4);p(sh);m(26,-10);l(31,-5);m(24,-9);l(28,-5);s(il,1.0);end();
   start(kx,ky,a,r/63.,1);
   m(-10,-27);b(18,-37,32,-30,52,-19);l(58,-23);l(60,-13);l(66,-9);l(65,16);l(53,17);l(48,22);b(19,26,1,34,-11,19);p(ind,out);
   m(0,-11);b(20,-26,34,-24,49,-14);l(43,-11);l(55,-4);b(34,-10,31,2,0,-1);p(nd);
   m(54,15);l(35,7);l(58,10);p(ds);end();
   a=atan2(ky-dy,kx-dx);r=hypot(kx-dx,ky-dy);
   start(dx,dy,a,r/81.,1);
   m(-9,-32);b(14,-40,52,-40,72,-27);l(71,-31);b(98,-25,114,4,98,18);b(76,38,42,35,16,36);l(-7,29);p(ind,out);
   m(1,-30);b(26,-35,57,-36,70,-25);l(57,-21);l(79,-19);b(86,-11,91,-4,87,-2);l(66,-11);l(38,-4);l(12,8);p(nd);
   m(20,22);b(47,27,76,27,97,10);b(92,32,62,32,32,34);p(ds);
   m(9,-18);l(42,-10);l(8,-11);p(ds);m(28,-9);l(66,-4);l(26,-5);p(ds);
   end();
 }
 void arm(double x,double y,double px,double py,double hx,double hy,bool front) {
   // Write the silhouettes in the current pose, including muscular folds.
   double ang=atan2(py-y,px-x),r=hypot(px-x,py-y);
   start(x,y,ang,r/83.,1);
   m(-18,-15);b(-7,-38,19,-38,34,-25);b(48,-25,73,-18,85,-13);l(88,15);b(64,18,50,24,35,22);b(11,34,-16,28,-18,15);p(front?sk:mi,il);
   m(1,-27);b(14,-36,27,-26,34,-22);l(27,-20);l(54,-17);b(23,-12,29,-22,1,-21);p(front?hi:sk);
   m(-15,7);b(8,20,11,18,26,15);l(12,21);b(31,22,52,8,70,10);l(84,4);l(82,16);b(64,22,48,18,36,22);b(16,30,-7,25,-15,17);p(sh);
   m(0,20);b(15,23,32,15,38,6);s(il,1.2);m(34,-25);l(48,-15);l(41,-23);p(sh);end();
   ang=atan2(hy-py,hx-px);r=hypot(hx-px,hy-py);
   start(px,py,ang,r/74.,1);
   m(-9,-12);b(9,-26,16,-20,44,-15);l(67,-13);l(68,11);b(48,10,31,19,18,17);b(-11,17,-10,15,-14,9);p(front?sk:mi,il);
   m(2,11);b(17,10,33,6,52,8);l(34,13);l(12,16);l(-12,12);p(sh);
   m(0,-16);b(9,-20,18,-19,44,-12);l(27,-12);l(46,-9);l(12,-9);p(front?hi:sk);
   m(1,2);l(37,-7);l(6,6);p(front?mi:sh);end();
   start(hx,hy,ang);
   m(-15,-12);l(1,-19);l(14,-17);l(20,-7);l(18,9);l(11,14);l(-7,14);l(-14,9);p(front?sk:mi,il);
   m(18,3);l(15,10);l(-2,12);l(-9,6);l(9,2);p(sh);
   m(-10,-10);l(2,-18);l(13,-15);l(14,-10);p(front?hi:sk);
   m(18,-7);l(7,-5);m(17,-2);l(9,0);m(17,5);l(12,6);m(2,-8);l(-1,2);l(-11,5);s(il,1.2);end();
 }
 void gaku(int t) {
   const int pivot[][2]={{685,427},{661,438},{630,438},{610,439},{570,440},{537,443}};
   int x=pivot[t][0],y=pivot[t][1];
   int k=t;
   // Knees briefly lag the hips as they reverse.
   gLeg(x+20,y+10,x+12+6*k,y+98+3*k,x+53-5*k,y+42+6*k,1);
   gLeg(x-22,y+6,x-105+k*3,y+93-5*k,x-44-k*2,y+65-2*k,-1);
   start(x,y,0.14+.20*sin(t*.77));
   const int el[]={-102,-111,-122,-134,-107,-85},ep[]={-110,-128,-120,-99,-94,-78};
   arm(-45,-94,el[t],ep[t],-139+t*8,-66-8*sin(t*1.1),false);
   m(-53,-4);l(-61,-68);b(-76,-116,-55,-128,-12,-126);b(24,-124,58,-132,65,-98);l(58,-64);b(69,-28,60,-4,46,2);l(27,16);l(-33,17);p(sk,il);
   m(-59,-91);b(-47,-36,-41,-13,24,8);l(-14,15);l(-52,1);p(sh);
   m(-54,-95);b(-48,-70,-30,-31,-20,-23);l(-29,-32);l(-10,-13);b(-30,-23,-51,-40,-54,-95);p(mi);
   m(-45,-119);b(-32,-130,8,-127,24,-123);l(-32,-111);l(-40,-100);p(hi);
   if(t<2){
     m(-45,-91);b(-26,-72,-10,-71,2,-82);b(-21,-56,-35,-69,-45,-91);p(mi);
     m(0,-118);l(6,-90);l(2,-54);l(-2,-96);p(sh);
     m(11,-62);b(19,-84,46,-82,50,-110);l(48,-83);p(mi);
   }else{
     m(-44,-93);b(-48,-72,-23,-60,11,-74);b(15,-62,45,-66,60,-80);b(43,-60,20,-53,10,-64);b(-18,-50,-53,-71,-44,-93);p(mi);
     m(-45,-94);b(-37,-68,-29,-68,10,-74);b(20,-64,39,-65,52,-72);s(il);
     m(-37,-107);l(9,-84);l(30,-99);l(10,-93);p(sh);
     m(5,-12);l(9,-15);l(13,-13);p(il);
   }
   m(-54,-6);b(-30,5,24,12,48,-3);l(47,5);b(32,24,-26,19,-54,4);p(ind,out);
   m(-53,-1);b(-11,16,20,13,45,2);s(0xb27d3d,3.7);
   m(14,10);b(8,25,-10,34,-21,32);m(16,10);b(9,24,22,26,35,27);s(0xac6d33,2.5);
   start(t<2?3.+14*t:29.-2*(t-2),-145+3*sin(t)+1.1*t,.30+.09*sin(t));
   m(-17,2);l(-9,28);l(16,21);l(15,2);p(mi);m(-21,-6);b(-17,-31,17,-32,20,-9);l(19,-1);l(24,5);l(20,8);l(16,19);l(7,24);l(-12,17);l(-20,9);p(sk,il);
   m(-21,-5);b(-17,-22,-9,-25,4,-22);l(-5,-17);l(-6,2);l(5,19);l(-10,16);l(-19,6);p(sh);
   m(-7,-22);b(8,-28,16,-20,17,-12);l(12,-15);l(1,-16);p(hi);
   if(t){
     m(-6,1);b(-16,-10,-21,7,-5,9);p(mi,il);
     m(3,-5);l(18,-1);l(19,2);l(8,0);p(il);m(11,2);l(16,3);l(15,1);p(0xffdbb5);
     m(17,1);l(18,7);l(13,6);m(8,13);l(17,11);m(-11,1);l(-7,4);s(il,1.3);
   }
   end();end();
   const int shoulder[][2]={{655,345},{647,351},{645,356},{697,355},{635,345},{605,343}};
   const int elbow[][2]={{717,305},{709,314},{718,336},{781,347},{704,349},{651,369}};
   const int fist[][2]={{765,349},{734,352},{779,353},{866,355},{792,367},{704,368}};
   arm(shoulder[t][0],shoulder[t][1],elbow[t][0],elbow[t][1],fist[t][0],fist[t][1],true);
 }
 void thread(double x,double y,double mx,double my,double a,double b,double u,double v,double w) {
   // Three hard oil segments, lavender reflected rim, pointed hook.
   double pts[4][2]={{x,y},{mx,my},{a,b},{u,v}};
   for(int i=0;i<3;i++) {
     double dx=pts[i+1][0]-pts[i][0],dy=pts[i+1][1]-pts[i][1],r=hypot(dx,dy),a=atan2(dy,dx);
     double z=w*(i==1?.7:i==2?.55:1.);
     start(pts[i][0],pts[i][1],a,r/100.,z);
     m(-4,-.8);l(40,-.72);l(89,-.60);l(99,-.82);
     if(i==2){l(100,0);l(89,.3);l(66,.3);l(20,1);}
     else {l(105,-.1);l(99,.95);l(62,.62);l(31,.87);}
     l(5,.92);p(oi);
     m(2,-.68);l(21,-.54);l(38,-.55);l(65,-.54);l(36,-.23);l(19,-.31);p(oh);
     m(78,-.39);l(96,-.58);l(92,-.24);p(0xb077af);
     end();
   }
 }
 void shoe(double x,double y,double a) {
    start(x,y,a);
    m(-3,-8);l(8,-7);l(9,-1);l(19,7);l(19,11);l(15,14);l(-10,9);l(-9,0);p(0xc39788,0x432b38);
    m(-9,5);l(3,8);l(18,10);l(15,13);l(-10,9);p(0xead0ae);
    m(-5,-4);l(6,-1);m(-4,0);l(7,2);s(0x82595c,1.1);end();
 }
 void lucy(int t){
   const int hip[][2]={{938,389},{939,390},{939,391},{950,389},{964,392},{962,392}};
   const double roll[]={-.37,-.48,-.52,-.35,-.30,-.58};
   int x=hip[t][0],y=hip[t][1];
   start(x,y);
   double k=t*.84;
   thread(2,-37,-31+6*t,-121-8*sin(k),-74+14*t,-101-14*cos(k),-116+18*t,-45+10*sin(k),6.9);
   thread(6,-33,46+3*t,-92-11*cos(k),84+10*t,-56-11*cos(k),77+9*t,12-11*cos(k),7.8);
   thread(7,-35,54+4*t,-66,76+4*t,4-11*sin(k),60+3*t,77-12*cos(k),5.8);
   thread(3,-18,46,-34-6*sin(k),35+t*3,28-9*cos(k),-3+4*t,73+8*sin(k),7.3);
   start(0,0,roll[t],1.,1.);
   // Lower leg tucks then whips out.
   double h=t<4?.18+.11*t:-.40*(t-3.);
   start(-7,-2,h*.78);
   m(6,-8);l(-28,-10);l(-51,-8);l(-57,0);l(-54,18);l(-41,48);l(-28,49);l(-38,12);l(2,17);l(14,8);p(ds,out);
   shoe(-35,50,1.90);end();
   m(-21,-36);l(-16,-18);l(-3,-23);l(-6,-2);l(14,1);l(17,-27);l(13,-43);l(2,-52);l(-18,-50);p(0x942735,out);
   m(1,-33);l(9,-25);l(10,-8);l(-6,-2);l(-7,-14);l(-12,-20);p(0x63172b);
   m(2,-45);l(-21,-47);l(-32,-36);l(-56,-34);l(-56,-26);l(-26,-22);l(-1,-35);l(8,-41);p(0x912232,out);
   m(5,-28);l(11,-21);l(6,-19);l(12,-10);l(6,-13);l(-4,-10);p(0xa3343a);m(2,-43);l(-19,-43);l(-32,-33);l(-55,-32);s(0xc79381,2.2);
   ellipse(-56,-30,7.7,4.9,0xd5a695,0x49222c);m(-60,-33);l(-58,-27);m(-57,-34);l(-55,-27);s(0x724951,.85);
   m(-19,-56);l(-17,-49);l(-10,-44);l(-5,-41);l(1,-54);l(-4,-62);p(0x673334,out);
   for(int q=0;q<12;q++){double a=q*2*M_PI/12;ellipse(-10+11*cos(a),-57+10*sin(a),5,5,0x301928);}
   ellipse(-10,-57,11,11,0x301928);
   m(-14,-49);l(-9,-52);l(-10,-50);p(0x120d15);m(-24,-56);l(-20,-63);l(-21,-59);l(-16,-61);l(-21,-54);p(0xd19c95);
   start(0,0,-.3+.08*t);
   m(-10,-7);l(14,-3);b(15,13,-11,18,-25,18);l(-39,51);l(-52,52);l(-45,11);l(-45,4);b(-43,-1,-11,-4,-10,-7);p(ind,out);
   m(-12,-6);l(-39,5);l(-16,1);l(-3,-1);p(0x5c4a64);
   shoe(-43,55,1.18);end();
   end();end();
 }
 void surge(int t) {
   if(t<1)return;
   // Orb swells into a short left-facing shield. Its rim shatters under his fist.
   static const int q[][2]={{0,0},{868,359},{866,357},{886,357},{864,360},{842,358}};
   start(q[t][0],q[t][1],0);
   if(t<4){
     double a=t==1?.5:t==2?.84:1.;
     start(0,0,.03,a,a);
     m(7,-45);b(12,-37,-28,-29,-17,3);b(-9,12,-14,27,13,42);b(5,31,14,22,16,13);l(12,6);l(31,-8);l(18,-6);b(6,-22,9,-29,7,-45);p(oi,0x45203b);
     m(-13,0);b(-18,-25,-1,-28,0,-30);l(-7,-20);p(oh);
     m(-4,19);l(1,27);l(10,32);l(6,24);p(oh);end();
   }
   if(t>=3){
     int u=t-3;
     for(int i=0;i<21;i++){
       double angle=1.56+.17*i,dr=11+u*24+(i*37%19),r=dr+(i*53%36)*(1+.38*u);
       if(i==5||i==9||i==10||i==11||i==13)continue;
       start(0,0,angle);
       double w=(i%3+1)*1.7-u*.9;
       m(dr,-w);l(dr+(r-dr)*.48,-.44*w);l(r,0);l(dr+.19*(r-dr),.67*w);p(oi);
       if(i%4==0)ellipse(r+10,1,3,1.2,oh);
       end();
     }
     if(u){
       start(0,0,-.25);
       m(4,-29);l(-9,-7);l(-24,-16);l(-13,-2);l(-38,8);l(-7,5);l(18,22);l(0,4);l(37,2);l(18,-4);p(oi);
       m(4,0);b(17,6,42,3,55,2);l(66,1);b(51,-8,36,-1,29,-11);l(18,-7);p(oi);m(2,3);b(-17,4,-23,17,-42,25);l(-21,17);l(-7,9);p(oi);m(1,4);b(14,9,25,4,35,13);s(0x4e2d53,2);ellipse(-7,-22,3,6,oi);ellipse(-19,32,4,2,oi);ellipse(39,13,4,2,oi);end();
     }else{
       m(-8,-7);l(-41,-24);l(-15,-9);l(-3,-36);l(-1,-12);l(20,-23);l(0,0);l(6,26);l(-9,5);l(-27,14);p(0xffdcba);
     }
   }
   end();
 }
 void accent(int t) {
   const double orb[][2]={{964,253},{956,248},{948,235},{950,223},{963,218},{975,217}};
   double x=orb[t][0],y=orb[t][1];
   ellipse(x,y,9,9,0x281129,0x8b569c);ellipse(x-3,y-5,3,1.65,0x9254a6);
   if(t==2||t==3){
      start(58*(t-3),0);
      wedge(783,328,659,356,7,0x8c4141);
      wedge(761,375,623,378,4,0x662f2e);
      wedge(830,344,710,342,2,0xf8b981);
      wedge(741,357,666,367,3,0xf0ac76);
      wedge(800,359,699,361,3,0x9e5643);
      end();
   }
 }
 void lunge(int x,int y,double a,double r,bool hot) {
    // Brush through the soft forearm. Keep the two held contact cels legible.
    start(x,y,a,r/130.,1);
    m(-127,-18);b(-96,-20,-82,-22,-67,-16);l(-19,-12);l(-2,-18);l(11,-16);l(17,-8);l(15,8);l(8,15);l(-13,12);b(-46,16,-52,21,-72,18);l(-113,20);l(-91,11);l(-175,13);l(-136,7);l(-151,-2);p(sk);
    m(-121,16);l(-75,9);l(-66,6);l(-79,12);l(-40,8);l(-6,9);l(13,2);l(12,10);l(-4,13);l(-18,10);l(-73,17);p(sh);
    m(-119,-18);l(-93,-18);l(-68,-12);l(-34,-11);l(-14,-13);l(-26,-7);l(-72,-7);p(hi);
    m(-108,-20);b(-79,-18,-64,-17,-20,-13);l(-3,-18);l(11,-16);l(17,-8);l(15,8);l(8,15);l(-11,12);m(14,-8);l(4,-6);m(15,-2);l(6,0);m(15,4);l(8,6);m(-7,-7);l(-3,1);l(-11,6);s(il,1.35);
    m(-115,21);l(-78,16);l(-58,13);l(-15,12);s(il,1.3);
    wedge(-57,1,-167,-2,2,0x96483a);wedge(-65,-26,-235,-28,3,0x69293a);wedge(-68,22,-159,24,2,0x651729);
    if(hot){
      m(-3,-10);l(-29,-49);l(0,-18);l(-3,-70);l(6,-25);l(31,-53);l(17,-17);l(33,-24);l(20,-5);l(60,-1);l(18,3);l(38,16);l(12,12);l(18,33);l(4,15);l(-9,51);l(-5,13);l(-57,37);l(-19,10);l(-37,9);l(-12,0);l(-70,-9);p(0xffdbc7);
      m(6,-19);l(14,-42);l(11,-11);l(26,-4);l(12,0);l(1,22);l(6,8);l(-12,1);l(0,-6);p(0xfff4dc);
    }
    end();
 }
 void shards(int x,int y,int phase){
    for(int i=0;i<12;i++){
      double a=-1.34+i*.255,d=8+(i*181)%43,r=5+d*phase+(i*23)%13;
      start(x+r*cos(a)-18*phase,y+r*sin(a)+4*phase*phase,a+.47*phase+.25*i);
      double w=(i*5)%9+6;
      m(-w*.5,-2);l(w*.8,-1);l(w*.44,w*.31);l(-w*.11,2);p(0xe1b9b3,0x885b68,.68);
      m(-w*.5,-2);l(w*.8,-1);l(w*.28,w*.1);p(0xffead7);end();
    }
 }
 void sweep(int f){
   if(f>=2623&&f<=2627) {
     int x[]={739,779,785,790,795},y[]={356,348,346,345,345};
     int u=f-2623;
     lunge(x[u],y[u],u==0?.02:-.043,u==0?105:121,u==1);
     if(u>=1)shards(784,344,u-1);
   }
   if(f==2630||f==2631)lunge(f==2630?796:816,343,-.08,123,f==2631);
   if(f==2638||f==2639){
     int t=f-2638;
     start(742-86*t,295+42*t,-.3);
     m(-47,0);b(-26,-16,18,-19,82,-12);l(202,-9);l(146,-4);l(184,-1);l(31,6);l(69,9);l(13,8);p(oi);
     m(-34,0);l(-5,-10);l(61,-11);l(11,-5);p(oh);
     m(9,7);l(106,-2);l(4,4);p(0xca85f9);
     end();
   }
   if(f==2661||f==2662){
     lunge(876+(f-2661)*25,326,-.039,112,false);
     wedge(878,300,715,312,1,0x402138);wedge(835,350,707,378,2,0x41212f);
   }
   if(f==2665)lunge(923,384,.05,117,false);
   if(f==2669||f==2670){
     // Arced snap down, following the bent elbow
     int i=f-2669;start(872-8*i,383,.2+i*.25);
     m(-77,-10);b(-17,-32,9,-20,48,-10);l(65,-8);l(67,7);b(12,3,-19,1,-48,17);l(-33,4);p(sk);
     m(-10,-19);b(11,-18,32,-14,53,-9);l(62,-16);l(75,-11);l(77,-1);l(72,7);l(54,10);l(45,5);b(19,-2,2,4,-26,4);p(mi);m(-4,-19);b(11,-18,32,-14,53,-9);l(62,-16);l(75,-11);l(77,-1);l(72,7);l(54,10);l(45,5);b(19,-2,2,4,-26,4);s(il,1.25);
     wedge(60,-10,-77,-16,5,hi);
     m(74,-9);l(64,-5);m(75,-3);l(66,0);m(75,3);l(69,4);s(il,1.1);
     end();
   }
 }
};
inline void draw(cairo_t *cr,int f,int src) {
 if(f<2623||f>2678)return;
 cairo_save(cr);cairo_set_line_join(cr,CAIRO_LINE_JOIN_ROUND);
 int t=f-2646; Artist a{cr};
 if(t>=0&&t<=5){a.lucy(t);a.gaku(t);a.surge(t);a.accent(t);}
 else if(f==2673||f==2677||f==2678) a.twist(f); else a.sweep(f);
 cairo_restore(cr);
}
}
