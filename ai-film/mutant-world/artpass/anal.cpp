#include "base.h"
int main(){init();omp_set_num_threads(8);
constexpr int X=320,Y=180;
vector<array<double,12>> log(N);vector<B> low(1LL*X*Y*N);
#pragma omp parallel for
for(int i=0;i<N;i++){
B* q=readf(i),*p=&low[i*X*Y];long long grad=0,hf=0,med=0,high=0,bright=0,dark=0,sat=0;
for(int y=0;y<Y;y++)for(int x=0;x<X;x++){int t=0;for(int j=0;j<4;j++){B* a=q+(4*y+j)*W+x*4;t+=a[0]+a[1]+a[2]+a[3];} p[y*X+x]=(t+8)/16;}
for(int j=W*2;j<P-W*2;j+=2){
int g=max(abs(q[j+1]-q[j-1]),abs(q[j+W]-q[j-W])),v=abs(4*q[j]-q[j+1]-q[j-1]-q[j-W]-q[j+W]);
grad+=g;hf+=v;med+=(g>16);high+=(g>50);bright+=q[j]>221;dark+=q[j]<29;}
for(int j=P;j<S;j+=2)sat+=abs(q[j]-128);
auto &l=log[i];l[5]=grad*2./P;l[6]=hf*1./grad;l[7]=100.*high/max(1LL,med);l[8]=bright*200./P;l[9]=dark*200./P;l[10]=sat*4./P;l[11]=200.*med/P;
}
#pragma omp parallel for
for(int i=1;i<N;i++){
B *a=&low[i*X*Y], *b=a-X*Y;
int mad=0,fc=0;for(int j=0;j<X*Y;j++){int d=abs(a[j]-b[j]);mad+=d;fc+=d>11;}
vector<int> vs;double cost=0,ct=0,dvx=0,dvy=0;
for(int y=14;y<Y-15;y+=13)for(int x=14;x<X-15;x+=16){B* u=a+y*X+x,*v=b+y*X+x;
int best=1e9,xx=0,yy=0;
auto eval=[&](int dx,int dy){int z=(abs(dx)+abs(dy))*16;B*h=v+dx+dy*X;
for(int k=-4*X;k<4*X;k+=X){for(int t=-4;t<4;t++)z+=abs(u[k+t]-h[k+t]);if(z>=best)return;}if(z<best){best=z;xx=dx;yy=dy;}};
eval(0,0);
if(best>100){for(int dy=-8;dy<=8;dy+=4)for(int dx=-8;dx<=8;dx+=4)eval(dx,dy);for(int st:{2,1}){int cx=xx,cy=yy;for(int dx=-st;dx<=st;dx+=st)for(int dy=-st;dy<=st;dy+=st)if(abs(dx+cx)<=10&&abs(dy+cy)<=10)eval(dx+cx,dy+cy);}}
cost+=best;ct++;dvx+=xx;dvy+=yy;vs.push_back(xx*xx+yy*yy);
}
sort(vs.begin(),vs.end());auto &l=log[i];l[0]=mad*1./X/Y;l[1]=fc*100./X/Y;l[2]=cost/ct/64;l[3]=sqrt(vs[int(ct*.85)])*4;l[4]=hypot(dvx,dvy)*4/ct;
}
puts("f,mad,area,cost,v85,drift,grad,hf,edg,bright,dark,sat,ink");
for(int i=0;i<N;i++){printf("%d",i);for(auto n:log[i])printf(",%.3f",n);puts("");}
}
