#include "base.h"
#include "cai.hpp"
#include "finish.hpp"
#include "character.hpp"
#include "early.hpp"
#include "rubble.hpp"
#include "atmosphere.hpp"
#include "tram.hpp"
#include "thefall.hpp"
#include "ink.hpp"
#include "contact.hpp"
#include "twist.hpp"
#include "descent.hpp"
#include "apex.hpp"
int frames[N];
B *result;
struct Note{int pen=0,changed=0,lens=0,traced=0,delta=0;};
Note notes[N];
void film(int f,finish::Sheet& sheet){
 int src=frames[f];
 auto &note=notes[f];
 B* frame=sheet.raw.data();
 memcpy(frame,readf(src),S);
 character::sky(frame,src);
 tram::fix(frame,f,src);
 descent::fix(frame,f,src);
 apex::fix(frame,f,src);
 finish::retrace(sheet,src);
 auto *pix=sheet.cleared.data();
 int n=0;
 #pragma omp simd reduction(+:n)
 for(int i=0;i<P;i++)n+=(frame[i]!=pix[i]);
 note.traced=n;
 auto &buf=sheet.pen;
 fill(buf.begin(),buf.end(),0u);
 cairo_surface_t* surf=cairo_image_surface_create_for_data((B*)buf.data(),CAIRO_FORMAT_ARGB32,W,H,W*4);
 cairo_t* cr=cairo_create(surf);
 auto draw=[&](void (*func)(cairo_t*,int,int)){
  cairo_save(cr);cairo_new_path(cr);func(cr,f,src);cairo_restore(cr);
 };
 if(f<2162)draw(early::draw);
 else {
   draw(twist::draw);
   draw(character::draw);
   draw(atmosphere::draw);
   draw(masonry::rubble);
   draw(tram::draw);
   draw(descent::draw);
   draw(apex::draw);
   draw(fall::draw);
 }
 draw(ink::draw);
 draw(printcel::draw);
 cairo_destroy(cr);cairo_surface_flush(surf);cairo_surface_destroy(surf);
 note.pen=finish::composite(sheet);
 if(f==1156){for(int i=0;i<P;i++){float v=(pix[i]-17)*1.21f;pix[i]=max(16.f,min(235.f,v));}memset(pix+P,128,S-P);}
 B* dst=result+1LL*f*S;
 finish::photograph(pix,dst,f);
 note.lens=finish::getLens(f).live();
 int changed=0,delta=0;auto *raw=readf(f);
 #pragma omp simd reduction(+:changed,delta)
 for(int j=0;j<P;j++){changed+=(dst[j]!=raw[j]);delta+=abs(dst[j]-raw[j]);}
 note.changed=changed;note.delta=delta;
}
int main(int argc,char **argv){
 init();finish::prepare();
 ifstream inf("work/order.txt");for(int n=0;n<N;n++){inf>>frames[n];assert(inf&&frames[n]>=0&&frames[n]<N);}
 int fd=open("work/out.yuv",O_RDWR|O_CREAT,0644);assert(fd>=0);int r=ftruncate(fd,1LL*N*S);assert(r==0);
 result=(B*)mmap(nullptr,1LL*N*S,PROT_READ|PROT_WRITE,MAP_SHARED,fd,0);assert(result!=MAP_FAILED);close(fd);
 int lo=argc>1?atoi(argv[1]):0,hi=argc>2?min(N,atoi(argv[2])+1):N;
 double start=omp_get_wtime();
 #pragma omp parallel num_threads(7)
 {
  finish::Sheet sheet;
  #pragma omp for schedule(dynamic,4)
  for(int f=lo;f<hi;f++)film(f,sheet);
 }
 ofstream qc("work/n"+to_string(lo)+".csv");
 for(int f=lo;f<hi;f++){
 auto a=notes[f];
 qc<<f<<","<<frames[f]<<","<<a.traced<<","<<a.pen<<","<<a.lens<<","<<a.changed<<","<<a.delta<<"\n";
 }
 cerr<<"Completed "<<lo<<" through "<<hi-1<<" in "<<omp_get_wtime()-start<<"s\n";
}
