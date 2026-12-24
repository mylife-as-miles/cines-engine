#pragma once
#include "thefall.hpp"
namespace printcel{
using namespace fall;
void draw(C c,int f,int s){
 if(f!=2917)return;
 cairo_save(c);cairo_scale(c,1280./832.,1280./832.);
 int paper=0xffffff,black=0;col(c,black);cairo_paint(c);
 std::mt19937 rng(241178);
 auto rand=[&](double a,double b){return a+(b-a)*(rng()%10000)*.0001;};
 V focus={479,404};
 // Ink explosion at the ribs, perspective made from real floor seams.
 for(int i=0;i<112;i++){
   V v=polar(rand(3.26,6.18),1);
   shard(c,focus+v*rand(112,390),focus+v*rand(488,1030),rand(.36,2.9),paper);
 }
 path(c,{{-13,344},{94,326},{151,293},{167,224},{192,170},{203,143},{221,148},{251,120},{268,108},{351,112},{379,124},{432,127},{482,119},{507,133},{538,134},{599,153},{625,174},{650,200},{681,197},{734,229},{786,335},{781,400},{754,397},{727,390},{702,406},{688,397},{632,391},{597,381},{568,384},{498,423},{429,401},{386,412},{280,401},{161,412},{-17,401}},paper);
 path(c,{{-1,233},{181,208},{165,270},{121,292},{-4,311}},paper);
 shard(c,{0,261},{183,218},5,black);
 for(int i=0;i<4;i++){
    V p[]={V{330,158},V{363,169},V{473,167},V{521,134}};
    V top[]={V{146,-79},V{410,-60},V{455,-51},V{571,-126}};
    V v=(top[i]-p[i]).unit().perp();
    path(c,{p[i]+v*31,top[i]+v*24,top[i]-v*10,p[i]-v*18},paper);
    shard(c,top[i]+v*12,p[i]+v*21,7,black);shard(c,p[i],top[i]-v*22,3,paper);
 }
 // Face and hair are a single connected negative shape. Keep bruise and eye legible for the isolated frame.
 for(int i=0;i<44;i++){double a=i*6.283/44;V v=polar(a,1);V p=V{778,229}+v*91;bead(c,p,rand(13,24),paper);shard(c,p,p+v*rand(22,49)+V{6,-9},6,paper);}
 bead(c,{765,244},100,paper);
 path(c,{{649,217},{682,214},{698,237},{733,223},{715,262},{763,273},{802,312},{764,290},{717,272},{687,268},{681,258},{650,266},{611,376}},black);
 path(c,{{742,323},{751,343},{750,370},{742,358},{726,366},{736,341}},black);
 path(c,{{763,320},{765,357},{750,381},{759,350}},black);
 path(c,{{688,385},{666,366},{654,359},{665,389},{673,398}},black);
 path(c,{{674,390},{665,372},{674,379}},paper);
 path(c,{{421,417},{463,389},{465,315},{475,280},{524,294},{532,314},{516,298},{486,312},{476,373},{492,407}},black);
 path(c,{{32,387},{172,401},{327,376},{406,352},{487,341},{433,365},{450,381},{356,371},{251,399},{131,409}},black);
 shard(c,{194,286},{247,159},7,black);shard(c,{182,298},{266,319},5,black);
 arc(c,{540,342},{601,285},{585,212},7,black);shard(c,{626,227},{580,396},10,black);
 for(int i=0;i<40;i++){
  double x=rand(-50,611);V p={x,rand(62,265)};shard(c,p,p+V{(426-x)*.18,rand(74,174)},rand(.3,2.44),black);
 }
 for(int i=0;i<37;i++){
  V v=polar(rand(.015,3.1),1);shard(c,focus-v*rand(1,65),focus+v*rand(63,830),rand(1,10),paper);
 }
 for(int i=0;i<17;i++){
  V v=polar(rand(-3.13,-.05),1);shard(c,focus-v*8,focus+v*rand(13,106),rand(.6,6),black);
 }
 shard(c,{-22,430},{890,391},4,paper);shard(c,{-54,397},{827,426},2,paper);
 for(int i=0;i<70;i++){
   V p={rand(0,832),rand(345,456)};V v=polar(rand(0,3.14),rand(1,8));V n=v.perp()*.95;
   path(c,{p-v-n,p-v+n,p+v*.64+n*.84,p+v-n},p.y>406?paper:black);
 }
 col(c,paper);cairo_restore(c);
}
}
