#include<bits/stdc++.h>
#include<sys/mman.h>
#include<fcntl.h>
#include<unistd.h>
#include<omp.h>
using namespace std;
using B=unsigned char;
constexpr int W=1280,H=720,P=W*H,S=P*3/2,N=3226;
B* base;
B* readf(int i){return base+1LL*i*S;}
void init(const char* path="work/src.yuv"){int fd=open(path,O_RDONLY);assert(fd>=0);base=(B*)mmap(nullptr,1LL*S*N,PROT_READ,MAP_SHARED,fd,0);assert(base!=MAP_FAILED);close(fd);}
