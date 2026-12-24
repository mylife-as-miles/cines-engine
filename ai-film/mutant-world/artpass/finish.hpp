#pragma once
#include "cai.hpp"
namespace finish {
// Edge-guided reconstruction of cels from limited-range 4:2:0. Integral low band, edge matte, asymmetric ink line.
struct Sheet {
 vector<int> sum;
 vector<B> raw,cleared;
 vector<uint32_t> pen;
 Sheet():sum((W+1)*(H+1)),raw(S),cleared(S),pen(P){}
};
inline float sat(float t){return max(0.f,min(1.f,t));}
inline float smooth(float t){t=sat(t);return t*t*(3-2*t);}
inline int bytec(float x) {return int(min(255.f,max(0.f,x+.5f)));}
void retrace(Sheet& sh,int n){
 auto *a=sh.raw.data(), *b=sh.cleared.data(); auto *integ=sh.sum.data();
 const int D=W+1;
 for(int y=0;y<H;y++){
  int t=0;for(int x=0;x<W;x++){int i=y*W+x,k=y*D+x;t+=a[i];integ[k+D+1]=t+integ[k+1];}
 }
 memcpy(b,a,S);
 // Increase narrow-line recovery in the last section. Preserve the delicate broken detail in the first field.
 const float k = n<2162?.83:1.14;
 for(int y=5;y<H-5;y++){
  #pragma omp simd
  for(int x=5;x<W-5;x++){
   const B* p=a+y*W+x;
   const int* t=integ+y*D+x;
   float v=*p, c0=p[-1],c1=p[1],c2=p[-W],c3=p[W];
   float g3=(4*v+2*(c0+c1+c2+c3)+p[-W-1]+p[-W+1]+p[W-1]+p[W+1])*(1.f/16);
   float g5=(t[3*D+3]+t[-2*D-2]-t[-2*D+3]-t[3*D-2])*.04f;
   float g9=(t[5*D+5]+t[-4*D-4]-t[-4*D+5]-t[5*D-4])*(1.f/81);
   // Reconstruct the darker spine from the two flanks along its normal, including both diagonals.
   int peak=max({min(p[-2],p[2]),min(p[-2*W],p[2*W]),min(p[-2*W-2],p[2*W+2]),min(p[2*W-2],p[-2*W+2])});
   int edge=max({abs(p[2]-p[-2]),abs(p[2*W]-p[-2*W]),abs(p[-W-1]-p[W+1]),abs(p[W-1]-p[-W+1]),peak-int(*p)});
   float key=sat((edge-4)*.056f);
   float cmin=min({v,c0,c1,c2,c3,(float)p[2],(float)p[-2],(float)p[2*W],(float)p[-2*W]});
   float cmax=max({v,c0,c1,c2,c3,(float)p[2],(float)p[-2],(float)p[2*W],(float)p[-2*W]});
   // Suppress very fine mosquito noise over quiet paint. Taper linework into the unfiltered flat tone.
   float flat=v+(1-key)*(g3-v)*.50f;
   float slope=(v-g3)*.91f+(g3-g5)*.62f+(g5-g9)*.237f;
   float reband = clamp(v+clamp(slope*k,-15.f,14.f),cmin-1.65f,cmax+1.75f);
   float ink=sat((peak-v-3)*.041f)*sat((g5-v)*.083f);
   float nib=min(10.5f,max(0.f,(peak-v)*.105f+(g5-v)*.12f))*ink;
   float result=(1-key)*flat+key*reband-nib*k;
   b[y*W+x]=bytec(result);
  }
 }
 for(int z=0;z<2;z++){
  int m=P+z*P/4;
  for(int j=m+W/2;j<m+P/4-W/2;j+=W/2){
   #pragma omp simd
   for(int i=j+1;i<j+W/2-1;i++){
    float c=a[i],avg=(a[i+1]+a[i-1]+a[i+W/2]+a[i-W/2])*.25f;
    b[i]=bytec(c+clamp((c-avg)*.31f,-3.4f,3.4f));
   }
  }
 }
}
struct Lens{
 float x=0,y=0,z=0,bend=0,roll=0,rad=0,ground=0,px=640,py=360;
 bool live(){return abs(x)+abs(y)+abs(z)+abs(bend)+abs(roll)+abs(rad)+abs(ground)>0.001;}
};
Lens getLens(int f){
 Lens l;
 auto kick=[&](int a,int length,float z,float dx,float dy,float ax=640,float ay=360){
  if(f<a||f>=a+length)return;float t=(f-a)*1.f/length,e=(1-t)*(1-t);
  float sh=sin((f-a)*2.4+.9f)*e;
  l.z+=z*e;l.x+=dx*sh+(640-ax)*z*e;l.y+=dy*sh+(360-ay)*z*e;
 };
 auto arc=[&](int a,int b,int c,float bnd,float roll,float radial,float zoom,float grd=0){
  if(f<=a||f>=c)return;
  float u=smooth(f<=b?float(f-a)/(b-a):float(c-f)/(c-b));l.z+=u*zoom;l.rad+=u*radial;l.roll+=u*roll;l.bend+=u*bnd;l.ground+=u*grd;
 };
 kick(329,12,.041,5,-7,632,278);kick(361,13,.052,-6,9,731,314);
 kick(743,14,.052,2,10,620,380);arc(730,740,747,-24,-1,.042,.015);
 arc(1157,1164,1178,10,.5,.018,.022);kick(1160,12,.047,-9,9);kick(1670,10,.044,9,-6);
 kick(1695,17,.054,8,9);arc(1688,1695,1707,-18,1.2,.03,.01);
 arc(2258,2274,2290,17,-1.15,.045,.023);kick(2299,8,.035,5,-4);
 // Ground-grid bows into the near sole, straightens at the heel. Match the second approach, stop the bank at the catch.
 arc(2319,2345,2352,-35,3.6,.09,.04);kick(2352,10,.055,-4,7,620,236);
 arc(2391,2424,2438,-38,3.35,.085,.025);kick(2440,11,.046,-5,6,674,374);
 arc(2454,2460,2469,28,-2.3,.065,.016);
 arc(2477,2486,2488,-30,1.45,.075,.022);kick(2489,9,.055,10,-8);
 arc(2490,2496,2506,-42,-1.4,.09,.015);
 kick(2497,11,.03,-4,7);
 arc(2511,2522,2533,20,.85,.079,.013);
 arc(2535,2546,2556,-24,-1.5,.06,.012);kick(2557,8,.042,6,5,628,420);
 arc(2559,2577,2596,18,-1.8,.086,.01);
 arc(2640,2648,2657,-21,0,.044,.025);kick(2649,9,.035,5,-5,829,310);
 arc(2691,2717,2724,-35,3.6,.09,.04);kick(2724,10,.042,4,-4,800,340);
 arc(2742,2754,2769,14,-2.5,.054,.027);
 arc(2863,2870,2885,-24,1.4,.084,.012);kick(2866,9,.029,5,-5);
 arc(2894,2907,2913,-32,-2.35,.059,.025);kick(2916,12,.042,4,11,710,470);
 // First deformation after contact, then reversal as slabs lift.
 arc(2915,2918,2927,12,.8,.038,.018,-19);arc(2921,2933,2946,-23,-2.3,.056,.012,28);
 arc(2946,2953,2965,-25,1.8,.06,.02);
 kick(2996,9,.021,-2,5);
 kick(3082,8,.046,4,-6);
 arc(3144,3156,3161,-28,2.95,.074,.027);
 kick(3162,12,.063,6,10,655,430);arc(3161,3163,3172,-13,-.9,.044,.011,-13);
 return l;
}
float co[256][4];
inline void prepare(){for(int a=0;a<256;a++){
 float t=a/256.f,b=t*t,c=b*t;co[a][0]=-.5*t+b-.5*c;co[a][1]=1-2.5*b+1.5*c;co[a][2]=.5*t+2*b-1.5*c;co[a][3]=-.5*b+.5*c;
}}
inline float cubic(const B* v,const float* a){return a[0]*v[-1]+a[1]*v[0]+a[2]*v[1]+a[3]*v[2];}
inline B pick(const B* p,int w,int h,float x,float y){
 x=clamp(x,1.f,w-2.01f);y=clamp(y,1.f,h-2.01f); int i=x,j=y;
 const float *a=co[int((x-i)*256)],*b=co[int((y-j)*256)];p+=j*w+i;
 float v=cubic(p-w,a)*b[0]+cubic(p,a)*b[1]+cubic(p+w,a)*b[2]+cubic(p+2*w,a)*b[3];
 return bytec(v);
}
void photograph(const B* plate,B*out,int f){
 Lens l=getLens(f);if(!l.live()){memcpy(out,plate,S);return;}
 float sh=sin(l.roll*M_PI/180),ch=cos(l.roll*M_PI/180);
 float snug=max(0.f,(abs(sh)*640+abs(l.bend)*.65f+abs(l.y))*.00284f-l.rad*.85f-l.z);
 float sc=1/(1+l.z+snug);
 // Map in normalized perspective. A signed quadratic curves a straight line while keeping its middle point anchored.
 for(int k=0;k<2;k++){
  int w=W>>k,h=H>>k,off=k*P;float hsc=k?.5:1;
  for(int j=0;j<h;j++){
   float v=(j+.5f)/hsc-360;
   float lg=l.ground*sat((v+105)*.005f)*sat((360-v)*.0085f);
   for(int i=0;i<w;i++){
    float u=(i+.5f)/hsc-640;
    float uu=u*u/(640*640),vv=v*v/(360*360);
    float q=sc*(1-l.rad*(uu+.64f*vv)*.63f);
    float xx=(u*ch+v*sh)*q-l.x;
    float yy=(v*ch-u*sh)*q-l.y+l.bend*(uu-.19f)+lg*(1-uu*1.27f);
    // Avoid edge replication on hard turns by feathering any extreme edge displacement.
    if(abs(xx)>612.f&&abs(xx)>abs(u))xx+=sat((abs(u)-570.f)/68.f)*(u-xx);
    if(abs(yy)>327.f&&abs(yy)>abs(v))yy+=sat((abs(v)-282.f)/76.f)*(v-yy);
    xx=(xx+640)*hsc-.5;yy=(yy+360)*hsc-.5;
    out[off+j*w+i]=pick(plate+off,w,h,xx,yy);
    if(k)out[off+P/4+j*w+i]=pick(plate+off+P/4,w,h,xx,yy);
   }
  }
 }
}
int composite(Sheet& sh){
 B*yuv=sh.cleared.data();int count=0;
 for(int h=0;h<H;h+=2)for(int w=0;w<W;w+=2){
  int u=0,v=0,a=0;
  int t=h*W+w;auto *p0=&sh.pen[t]; if(!(p0[0]|p0[1]|p0[W]|p0[W+1]))continue;
  for(int j:{0,1,W,W+1}){
   int i=t+j;unsigned p=sh.pen[i];if(!p)continue;++count;
   int A=p>>24,r=p>>16&255,g=p>>8&255,b=p&255;
   yuv[i]=bytec((255-A)*yuv[i]/255.f+(65.738f*r+129.057f*g+25.064f*b+16.063f*A)/256.f);
   u+=-38*r-74*g+112*b;v+=112*r-94*g-18*b;a+=A;
  }
  for(int k=0;k<2;k++){int i=P+k*P/4+h/2*W/2+w/2;yuv[i]=bytec((1020-a)*(yuv[i]-128)/1020.f+128+(k?v:u)/1024.f);}
 }
 return count;
}
}
