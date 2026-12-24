#pragma once
#include "cai.hpp"
namespace atmosphere {
// All positions refer to the film's 1280x720 registration. Output ticks govern
// the movement of small suspended elements even where the base exposure repeats.
struct Pen {
    cairo_t* c;
    void move(double x,double y){cairo_move_to(c,x,y);}
    void line(double x,double y){cairo_line_to(c,x,y);}
    void bez(double a,double b,double d,double e,double x,double y){cairo_curve_to(c,a,b,d,e,x,y);}
    void wash(int rgb,double strength=1) {
        cairo_set_source_rgba(c,(rgb>>16)/255.,((rgb>>8)&255)/255.,(rgb&255)/255.,strength);
        cairo_fill(c);
    }
    void tr(double x,double y,double a=0,double w=1,double h=1){
        cairo_save(c);cairo_translate(c,x,y);if(a!=0)cairo_rotate(c,a);
        cairo_scale(c,w,h);
    }
    void end(){cairo_restore(c);}
};
inline double unit(double x){return max(0.,min(1.,x));}
inline double rand01(unsigned int seed){unsigned int z=seed*1664525u+1013904223u;z^=z>>16;z*=0x21f0aaad;z^=z>>15;z*=0x735a2d97;z^=z>>15;return z/4294967296.;}
inline void arc(Pen &p,double x,double y,double angle,double len,double h,double v,int rgb,double a){
   if(!a||x<-len||x>1280+len||h<.12||len<.12)return;
   p.tr(x,y,angle);
   p.move(0,0);
   p.bez(len*.24,v-h*.47,len*.59,v-h*.66,len,0);
   p.bez(len*.53,v+h*.3,len*.37,v+h*.55,0,0);
   p.wash(rgb,a);p.end();
}
struct Tone {int dark,mid,lit,edge;};
const Tone dust={0x704637,0x996b53,0xbd8a64,0xf3b786};
const Tone haze={0x744a42,0xa27159,0xbd8d72,0xf0b692};
const Tone grit={0x553b41,0x8f6363,0xb87f71,0xeeb99d};
const Tone shade={0x2a1b29,0x5c3e49,0x89555a,0xc0837a};
// A rolled lobe of dust. Two travelling whorls, broken trailing edge,
// alternately tucked and flared undercut. Light enters from above.
inline void billow(Pen &p,double x,double y,double w,double h,double rot,double ph,const Tone& k,double a) {
   if(a<.02||fabs(w)<1||fabs(h)<1||x<-fabs(w)*1.4||x>1280+fabs(w)*1.4||y>720+fabs(h)*1.2)return;
   double u=sin(ph),v=cos(ph),d=.13*v;
   p.tr(x,y,rot,w*.01,h*.01);
   p.move(-128,14);
   p.bez(-82,13,-75,-1,-51,-8);
   p.bez(-62,-9,-77,-5,-85,-6);
   p.bez(-59,-11,-53,-23,-28,-25+u*4);
   p.bez(-24,-48+u*7,-5,-49,5,-51);
   p.bez(20+9*d,-79+6*v,48+6*v,-74+u*7,58,-54+u*5);
   p.bez(78,-61,96,-41+u*14,92,-28);
   p.bez(122,-13+u*20,95,23+u*14,74,21);
   p.bez(71,30,64,39+v*3,44,36);
   p.bez(39,57-u*8,9,57-v*3,-2,40);
   p.bez(-13,38,-33,44,-46,38);
   p.bez(-12,35,-55,18,-92,25+u*4);
   p.bez(-86,20,-56,25+u*4,-47,13);
   p.bez(-76,8,-102,15,-128,14);
   p.wash(k.mid,a*.87);
   p.move(-90,16);
   p.bez(-47,13,-12,7,-9,-6);
   p.bez(-18,11,10,20,22,6);
   p.bez(18,27,45,34+u*6,56,15);
   p.bez(60,29,84,10,84,-5+14*u);
   p.bez(94,6,88,13,71,22);
   p.bez(65,32,56,35,39,33);
   p.bez(26,59-v*4,4,42,-6,33);
   p.bez(-25,32,1,17,-64,21);
   p.line(-32,15);p.wash(k.dark,a*.55);
   p.move(-49,-15);
   p.bez(-37,-25,-8,-14,-15,-24);
   p.bez(-27,-35,-1,-46,11,-45);
   p.bez(17,-72+v*3,50,-76+u*8,57,-51+u*5);
   p.bez(79,-58,94,-40+u*10,88,-24);
   p.bez(82,-48,55+v*5,-43,54,-21+u*7);
   p.bez(50,-34,63,-40,48,-45);
   p.bez(16,-57+u*9,18,-24,20,-28);
   p.bez(3,-37,0,-23,-2,-15);
   p.bez(-21,-23,-23,-18,-49,-15);
   p.wash(k.lit,a*.85);
   p.move(7,-42);
   p.bez(10,-72+7*v,51,-73+u*8,56,-51+5*u);
   p.bez(41,-69+u*7,18+v*6,-62,7,-42);
   p.wash(k.edge,a*.85);
   p.move(73,-13);
   p.bez(72,-27,92,-24+u*8,91,-7);
   p.bez(82,-19,76,-19,73,-13);
   p.wash(k.lit,a*.74);
   p.end();
}
// Smoke peels away from the core. Rotation is shadowed, not a transparent stroke.
inline void curl(Pen&p,double x,double y,double w,double h,double a,double angle,const Tone& k){
    if(a<=0||fabs(w)<1||fabs(h)<1)return;
    p.tr(x,y,angle,w/100,h/100);
    p.move(-130,71);p.bez(-28,50,25,72,69,25);
    p.bez(117,-28,52,-87,21,-56);p.bez(-4,-35,25,-4,40,-20);
    p.bez(34,-8,17,-9,8,-21);p.bez(-27,-79,69,-87,85,-36);
    p.bez(120,16,38,57,15,62);
    p.bez(-20,70,-93,62,-130,71);p.wash(k.lit,a*.75);
    p.move(8,-51);p.bez(28,-81,67,-67,79,-52);
    p.bez(63,-61,40,-72,8,-51);p.wash(k.edge,a*.82);
    p.move(-40,59);p.bez(48,48,60,21,68,15);p.bez(43,61,-4,51,-40,59);p.wash(k.dark,a*.4);
    p.end();
}
inline void pier(Pen&p,int f,int src){
   if(f<2497||f>2517)return;
   if(f<2502){
      int t=f-2497; double x[]={542,720,844,1033,1190};
      cairo_save(p.c);cairo_rectangle(p.c,x[t]-9,0,1280,720);cairo_clip(p.c);
      for(int i=0;i<5;i++){
          double a=i*.204-.476;
          double trace=x[t]+(133+43*t+rand01(i+59)*84)*cos(a);
          double y=352+(181+t*41)*sin(a);
          double speed=rand01(i+119);
          billow(p,trace,y,66+64*speed+t*9,40+t*12+(i%2)*14,a+sin(i+t*.68)*.126,.82*t+i,dust,.81-.06*i);
          if(i%2==0)arc(p,trace-96,y-12,a,163-i*9+t*9,5+2*i,5,0xe8a677,.56);
       }
       billow(p,x[t]+87,454,105+15*t,80+5*t,.18,t*.9,dust,.84);
       curl(p,x[t]+124,338,94,94,.66,-.36-.09*t,dust);
       cairo_restore(p.c);
   }
   if(f>=2500) {
       // Track camera's left pan; the opposite side of the pier is a hard matte.
       int t=f-2500;
       double gate[]={223,384,575,748,939,1095,1276};
       cairo_save(p.c);
       if(t<=6){cairo_rectangle(p.c,0,0,gate[t]-2,720);cairo_clip(p.c);}
       // The nearest block passes in front of the cloud.
       if(src>=2510&&src<=2517){
           static constexpr int block[][24]={
             {339,181,353,182,367,181,377,189,378,206,384,207,384,213,347,214,339,197,0},
             {333,189,335,164,350,152,365,147,378,153,386,169,389,201,383,210,367,219,349,219,338,210,0},
             {326,181,331,155,347,138,362,137,381,143,389,159,391,196,383,216,368,225,349,225,330,209,0},
             {313,176,336,126,350,125,370,128,380,138,389,176,390,202,368,228,354,233,322,209,0},
             {285,206,295,173,328,122,342,110,369,110,393,125,412,154,408,175,380,238,347,254,316,244,0},
             {279,203,295,159,335,99,359,91,390,118,413,152,403,183,380,235,351,260,320,251,282,224,0}
           };
           int idx=src-2510;
           const int *points=block[idx<4?idx/2:idx-2];
           cairo_rectangle(p.c,0,0,1280,720);
           p.move(points[0]*2,points[1]*2);
           for(int k=2;k<24&&points[k];k+=2)p.line(points[k]*2,points[k+1]*2);
           cairo_close_path(p.c);
           cairo_set_fill_rule(p.c,CAIRO_FILL_RULE_EVEN_ODD);
           cairo_clip(p.c);
           cairo_set_fill_rule(p.c,CAIRO_FILL_RULE_WINDING);
       }
       double path[]={-51,103,228,312,387,458,529,590,631,656,715,749,813,857,870,932,979,1000,1045,1105,1208,1235};
       double x=path[t];
       double a=unit((18.-t)/7.);
       // Sharp outward taper at fracture, then curl against the hot air.
       for(int i=0;i<5;i++){
           double h=rand01(i+1),z=t+i*1.69;
           double xx=x-43+i*96+15*cos(z*.45)+14*sin(.34*t+i*2.01);
           double yy=469-i*39-5*min(7,t)+11*sin(z*.48)+ (i==4?12:-4);
           double r=unit((t+3-i)*.5);
           double w=(82+51*h+29*cos(.23*z))*r,ht=(48+39*h+min(t,6)*6)*r;
           double a1=a*(.74+.2*sin(i*2.33+.17*t));
           billow(p,xx,yy,-w,ht,.24*h+.21*cos(.46*z),.55*z,dust,.84*a1);
           if(i%3==1)curl(p,xx-34,yy-12,-w*.73,ht*.85,a1*.74,.32+t*.076,dust);
           if(i%2==0)billow(p,xx+34,yy+51,-w*.65,ht*.7,-.12,.38*z+1.9,dust,a1*.63);
       }
       for(int i=0;i<4;i++){
          double k=unit((t-i*1.3)*.29)*a*unit((13.-t)/4.);if(k<=0)continue;
          double xx=x-232-i*113+14*t;
          double yy=501-4*t+i*9;
          billow(p,xx,yy,-(111+23*i),38+.7*t,-.01,.69*t+i,haze,.69*k);
          if(i==1)arc(p,xx-220,yy+6,.009,218,7,4,0xdeb48e,.52*k);
       }
       for(int i=0;i<13;i++){
          double k=t-i*.2;if(k<=0)continue;
          double xx=x+181-19*k+rand01(i*99)*271;
          double yy=420-i*17-(rand01(i+3)*10+13)*k+.83*k*k;
          double amp=unit((12.-k)*.2)*unit(k*.41);
          if(i%3==0)billow(p,xx,yy,-(22+1.8*k),12+.62*k,.16,.62*k,haze,.91*amp);
          else arc(p,xx,yy,.51-.06*k,37+18*rand01(i),2+2*i*.3,3,0xc58e69,amp*.93);
       }
       cairo_restore(p.c);
   }
}
// The first, flat puffs are displaced air. The secondary puffs are forced
// through the two seams on the fronts of successive slabs, at their true pitch.
inline void office(Pen&p,int f,int s){
   if(f<2916||f>2947)return;
   int t=f-2916;
   if(t<10){
      for(int j=0;j<8;j++){
          double sg=j%2?1.:-1.;
          double tt=t-(j/2)*.46;
          if(tt<0)continue;
          double y= (s<=2916?628:s<2926?604:564)+j*6-5*tt+4*sin(j*1.7+.3*tt);
          double x=586+sg*(56+rand01(j+46)*152+(88+j*11)*tt);
          double b=unit((9-tt)*.17);
          double width=128+49*rand01(j+19);
          if(x<-width*1.6||x>1280+width*1.6)continue;
          if(t>1&&x>887&&y<589)continue;
          billow(p,x,y,sg*width,13+tt*4+j*1.2,-sg*(.015+.011*tt),.82*tt+j,grit,.67*b);
          arc(p,x-sg*185,y-9,sg<0?M_PI+.04:-.04,307,6,sg*(4-.82*j),0xeab9a6,.86*b);
          if(j%3==0)arc(p,x-sg*115,y+15,sg<0?M_PI+.03:-.03,182,3.5,1,0x552b31,.81*b);
      }
   }
   if(s<2926||s>2946)return;
   int u=s-2926;
   // Leading edge and visible counter-rotation, hand registered to source.
   static constexpr double x0[]={479,479,417,417,381,381,258,225,208,166,94,49,0,-12,-42,-54,-42,-35,-68,-105,-140};
   static constexpr double x1[]={789,789,839,839,862,862,961,946,944,963,1035,1031,1158,1058,1183,1156,1018,983,928,851,792};
   static constexpr double y[]={477,477,523,523,548,548,590,544,551,523,504,484,497,464,454,432,384,317,236,141,38};
   static constexpr double a[]={0,0,0,0,0,0,-.002,-.04,-.055,-.059,-.106,-.132,-.154,-.216,-.268,-.319,-.38,-.49,-.562,-.722,-.92};
   double right=x1[u],left=x0[u],cy=y[u],rot=a[u];
   double zoom=unit((u-6)*.09);
   double life=unit((21.-u)/3.);
   double mid=(left+right)*.5;
   for(int side:{-1,1}){
      // Back layer flecks peeling away into the higher pressure.
      for(int j=0;j<7;j++){
         double phase=f-2919-j*1.54;
         if(phase<0)continue;
         double w=unit((8.-phase)*.33)*unit((1.+phase)*.5);
         double drift=phase*(13.+2.2*j)+2*j;
         double x=(side==1?right:left)+side*drift;
         double yy=cy+tan(rot)*(x-mid)-phase*(5.+rand01(j+6)*6)+.5*phase*phase+3*j;
         if(side==1&&x>880&&yy<538&&s<2936)continue;
         if(side==1&&yy<263&&s>=2936&&x<925)continue;
         double length=(25.+j*8)*(.7+zoom*1.15);
         if(phase>3)billow(p,x,yy,side*length,length*.4+phase*1.72,rot+(.025*phase-.04)*side,phase*.58+j,side>0?shade:grit,life*.76*w);
         arc(p,x-side*18,yy+12,(side<0?M_PI:0)+rot+(.015*phase-.03)*side,length*1.5,1+j*1.24,side*2,side>0?0xad7776:0xe2a78a,w*life*.86);
      }
      // Two offset waves. Rise out of the crack, then luff back along the ground.
      for(int j=0;j<3;j++){
         double phase=f-2919-j*1.6-(side<0?.25:0);
         if(phase<0)continue;
         double x=(side==1?right:left)+side*(20+14*j+4*sin(phase*.71+j));
         double yy=cy+tan(rot)*(x-mid)+16*j-3*sin(j*.53+.47*phase)+1.6*phase;
         double amt=unit((phase+1)*.33)*unit((23-phase)*.25);
         double r=(.63+zoom*1.62)*(1-.19*j);
         if(side==1&&x>915&&yy<450&&s<2936)continue;
         double len=(83+cos(phase*.59+j*2)*14)*r;
         double ht=(38+16*rand01(j+24)+sin(phase*.52+j*2)*8)*r;
         double roll=rot-.05*side;
         auto col=side>0?shade:grit;
         billow(p,x,yy,side*len,ht,roll,.74*phase+j,col,life*.89*amt);
         if(j==1)curl(p,x+side*12,yy,side*len*.7,ht*1.07,amt*life,.16*side*sin(phase*.45)+rot,col);
         if(j==0)arc(p,x-side*len,yy+ht*.3,roll+(side<0?M_PI:0),len*1.78,r*3.5,side*6,col.edge,life*.6*amt);
      }
   }
   // Intermittent gusts which ride across the slab edges as the camera rolls away.
   p.tr(mid,cy,rot);
   for(int j=0;j<5;j++){
       double ph=f-2921-j*4.5;
       if(ph<0||ph>8)continue;
       double width=right-left;
       double ax=(rand01(j+443)-.5)*width*.84;
       double strength=unit(ph*.65)*unit((8-ph)*.22)*life;
       double zz=.52+zoom*1.35;
       double sign=j%2?1.:-1.;
       billow(p,ax+ph*7*sign,8-13*ph,sign*(44+10*ph)*zz,zz*(15+5*ph),.04+.07*sign*ph,.66*ph,shade,.83*strength);
       if(j%2==0)curl(p,ax-12+ph*7*sign,10-12*ph,sign*32*zz,zz*25,.57*strength,-.12+sign*.05*ph,grit);
       arc(p,ax-87,19-9*ph,-.01,188*zz,3.4*zz,4.1,0xc48a80,.73*strength);
   }
   p.end();
}
inline void bead(Pen&p,double x,double y,double angle,double len,double w,double a,int lit=0xffede1){
   if(a<=.01||len<.3||w<.5||x<-len||x>1280+len||y<-len||y>720+len)return;
   p.tr(x,y,angle,len*.01,w*.01);
   p.move(-93,2);
   p.bez(-27,-11,-21,-59,17,-52);
   p.bez(52,-50,54,10,33,34);
   p.bez(13,65,-6,44,-23,27);
   p.bez(-40,9,-67,7,-93,2);
   p.wash(0xc4b7d9,a*.52);
   p.move(-32,-24);p.bez(-13,-75,36,-63,35,-15);
   p.bez(18,-44,5,-46,-32,-24);
   p.wash(lit,a);p.end();
}
inline void pipe(Pen&p,int f) {
    if(f<2963||f>2978)return;
    double t=f-2963;
    for(int i=0;i<42;i++){
        double u=t-rand01(3*i)*3.2;
        if(u<0)continue;
        double a=i%2?1:-1;
        double vx=(36+rand01(i*9+20)*74)*a;
        double vy=-(38+rand01(i*9+3)*70);
        double sz=rand01(i*12+55);
        double x=651+vx*(u+1)+4*cos(.42*u+i);
        double y=508+vy*(u+1)+6.5*u*u-t*7;
        double yaw=atan2(vy+13*u-7,vx);
        double opacity=unit((15-u)*.22)*unit((16.-t)*.34);
        if(u<2.35&&i%2==0)arc(p,x,y,yaw+M_PI,128*(1-u*.4),3+5*sz,-a*17,0xf9e6f1,.67*opacity);
        bead(p,x,y,yaw,8+22*sz+max(0.,5-u)*2.4,4+13*sz,.85*opacity);
    }
}
inline void flame(Pen&p,int f,int s) {
    if(s<2989||s>3011)return;
    double cx=429,cy=516,mag=1;
    if(s==2989){cy=632;}
    if(s==2990){cy=560;}
    if(s==2991){cy=493;}
    if(s==2992){cy=533;}
    if(s==2993){cy=500;}
    if(s==2994){cy=523;}
    if(s==3010){cx=386;cy=506;mag=1.13;}
    if(s==3011){cx=262;cy=493;mag=1.33;}
    double t=f-2989;
    double lift=(s>=2997?.64:1.)*(s==2995||s==2996?1.18:1.);
    p.tr(cx,cy,0,mag,mag);
    // Local two-colour fire hooks. The tips are blown to the left by the blast.
    for(int j:{0,2,1}){
       double q=.87*t+j*1.821;
       double dx=-(22+sin(q*.39)*15)*lift;
       double ht=(j==1?112:63+5*j)*lift*(1.+.22*cos(q));
       p.tr(-16+j*18+5*sin(q*.45),-2-2*j,0,j==1?1.15:.82,1);
       p.move(-17,0);
       p.bez(-7,-ht*.22,dx-5,-ht*.41,dx+5,-ht*.6);
       p.bez(dx+12,-ht*.74,dx-7,-ht*.76,dx+16*cos(q),-ht);
       p.bez(dx+2,-ht*.81,dx+29,-ht*.75,dx+12,-ht*.53);
       p.bez(dx+9,-ht*.42,26,-ht*.31,13,-2);
       p.line(-17,0);
       p.wash(j==0?0xff9423:0xffc342,.7);
       p.move(-9,-3);p.bez(-4,-ht*.2,dx+3,-ht*.31,dx+10,-ht*.51);
       p.bez(dx+4,-ht*.36,19,-ht*.27,6,-3);
       p.wash(j==0?0xffba25:0xffec83,.78);
       p.end();
    }
    for(int i=0;i<25;i++){
       double life=8+rand01(i+641)*13;
       double u=fmod(t+rand01(i+310)*life,life);
       double vx=-2.-rand01(i*13+99)*5.3;
       double vy=-(9.+rand01(i*17+80)*9.5);
       double x=-36+84*rand01(i*11+26)+vx*u+8*cos(u*.51+i);
       double y=-8+vy*u+u*u*.25;
       double amp=unit((life-u)*.3)*unit((u+.2)*.63);
       arc(p,x,y,atan2(vy+.36*u,vx-4*sin(u*.51+i)),5+rand01(i)*11,1.7+1.7*rand01(i+10),1.8*cos(i+.6*u),i%2==0?0xffc154:0xff7425,amp*.93);
    }
    p.end();
}
inline void water(Pen&p,int f,int s){
    if(f<2994||f>3011)return;
    double t=f-2994;
    double extent=s==2994?.09:s==2995?.15:s==2996?.39:s<=2998?.74:1.;
    if(s<=3006){
       double start=s<=3002?.0:s<=3004?.1:.65;
       // Only the sunlit lip catches light. Follow the actual parabolic jet.
       for(int j=0;j<17;j++){
          double u=fmod(t*.142+rand01(27+j*17),1.);
          if(u<start||u>extent)continue;
          double xx=253+504*u;
          double yy=297+448*(u-.359)*(u-.359)+212*pow(u-.359,3);
          double dy=(896*(u-.359)+636*pow(u-.359,2))/504.;
          double offset=(rand01(3*j+61)-.5)*29+3.3*sin(t+j*.9);
          double a=unit((u-start)*16)*unit((extent-u)*17);
          yy+=offset;
          arc(p,xx,yy,atan(dy),11+32*rand01(j*11+85),2+2*rand01(j*7),-1.6,0xffeee6,.85*a);
          if(j%3==0)bead(p,xx-6,yy-8,atan(dy),11,5,a);
       }
    }
    if(s>=2999){
       double cx=s<=3009?757:s==3010?729:704;
       double cy=s<=3009?572:s==3010?579:584;
       for(int j=0;j<31;j++){
          double life=t-5.-(j%7);
          if(life<0||life>7)continue;
          double vx=(rand01(j+79)-.34)*42;
          double vy=-15.-rand01(j+13)*19;
          double dx=life*vx,dy=life*vy+3.7*life*life;
          double strength=unit((7-life)*.5);
          bead(p,cx+dx,cy+dy,atan2(vy+7.4*life,vx),8+6*rand01(j*17),3.5+4*rand01(j*20),strength);
          if(life<2&&j%3==0)arc(p,cx+dx,cy+dy,atan2(vy,vx),32,5,vx*.22,0xefe0e6,.57);
       }
       for(int j=0;j<6;j++){
          double amp=unit(1.-(t-5-j)*.12)*unit((t-5-j)*.66);
          if(!amp)continue;
          double w=(t-j-3)*19;
          arc(p,cx-w*.5-20,cy+2*j,0,w,3.8,6,0xe2d5df,amp*.88);
       }
    }
}
inline void draw(cairo_t *cr,int f,int src) {
   if(f<2497||f>3011)return;
   Pen p{cr};
   cairo_save(cr);
   pier(p,f,src); office(p,f,src);pipe(p,f);flame(p,f,src);water(p,f,src);
   cairo_restore(cr);
}
}
