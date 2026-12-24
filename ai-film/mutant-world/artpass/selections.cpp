#include "base.h"
int main(){init();int fd=open("work/out.yuv",O_RDONLY);B *retouched=(B*)mmap(nullptr,1LL*S*N,PROT_READ,MAP_SHARED,fd,0);assert(retouched!=MAP_FAILED);int f;
 vector<B> buf(S*2);
 while(cin>>f){B *q=buf.data();for(int k=0;k<3;++k){
 int w=k?W/2:W,h=k?H/2:H,offset=k==0?0:k==1?P:P+P/4;
 for(int row=0;row<h;row++){
 int index=row*w+offset;memcpy(q,readf(f)+index,w);q+=w;memcpy(q,retouched+1LL*f*S+index,w);q+=w;}
 }fwrite(buf.data(),1,buf.size(),stdout);
 }}
