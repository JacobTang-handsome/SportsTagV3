#include <algorithm>
#include <cmath>
#include <vector>
#include <queue>
#include <iostream>
#include <map>
#include <string>
using namespace std;
constexpr int N=520,S=N*N,M=S*2;
struct Pad {string n; double x,y,w,h; int z; string ref,pin; int id(){return round(x*20)+260+N*(260+round(y*20))+z*S;}};
struct Obj {double x,y,w,h,r;int z;string n;};
vector<Obj> all;
int blocked[M],via[S],cost[M],parent_[M];
double X(int i){return (i%N-260)*.05;}
double Y(int i){return (i%S/N-260)*.05;}
void mark(Obj a,string n){
 double v=a.r+.225+(a.n==n?(a.r==0?.075:-.4):.165),t=a.r+.24;
 if(a.r==.225)v=.62;
 if(a.z==2&&a.r==0)v=.58;
 for(int y=max(0,int((a.y-a.h-1)*20+260));y<N&&Y(y*N)<a.y+a.h+1;y++)
 for(int i=y*N+max(0,int((a.x-a.w-1)*20+260));i<(y+1)*N&&X(i)<a.x+a.w+1;i++){
 double dx=max(0.,abs(a.x-X(i))-a.w),dy=max(0.,abs(a.y-Y(i))-a.h),d=dx*dx+dy*dy;
 if(v>0&&d<v*v)via[i]=1;
 if(n!=a.n&&d<t*t){if(a.z!=1)blocked[i]=1;if(a.z!=0)blocked[i+S]=1;}
 }
}
int main(){
 map<string,vector<Pad>> pads;Pad a;
 while(cin>>a.n>>a.x>>a.y>>a.w>>a.h>>a.z>>a.ref>>a.pin){
 all.push_back({a.x,a.y,a.w/2,a.h/2,0,a.z,a.n});
 if(a.n!="-"&&a.z!=2)pads[a.n].push_back(a);
 }
 for(string n:{"INT","MISO","MOSI","SCK","CS","SWDIO","SWCLK","RESET","FCLK","FMOSI","FMISO","FCS","PROG","CC1","CC2","USB","BAT","VDD","GND"}){
 auto pp=pads[n];bool plane=n=="GND"||n=="VDD";
 for(int i=0;i<S;i++){
 double x=X(i),y=Y(i),r=x*x+y*y;
 blocked[i]=blocked[i+S]=r>12.23*12.23||(y< -7.3&&abs(x)<6.1)||(x>-.6&&x<4&&y< -4&&y> -7.3);
 via[i]=r>12*12||(y< -6.9&&abs(x)<6.4)||(x>-.85&&x<4.2&&y< -3.8&&y> -7.4)||(x>6.4&&x<9.6&&abs(y)<1.35);
 }
 for(auto o:all)mark(o,n);
 vector<int> tree;
 if(!plane){tree.push_back(pp.front().id());pp.erase(pp.begin());}
 for(auto p:pp){
 int st=p.id(),end=-1;
 priority_queue<pair<int,int>> q;
 fill(cost,cost+M,100000000);
 if(plane){tree.push_back(st);}
 for(int i:tree){q.push({0,i});cost[i]=0;parent_[i]=-1;}
 while(!q.empty()){
 auto [neg,u]=q.top();q.pop();if(cost[u]!=-neg)continue;
 if(plane?!via[u%S]:u==st){end=u;break;}
 for(int d:{1,-1,N,-N,N+1,N-1,-N+1,-N-1,S}){
 int i=d==S?(u+S)%M:u+d;
 if(blocked[i]||(d==S&&(via[u%S]||plane)))continue;
 int c=-neg+(d==S?1000:((abs(d)==1||abs(d)==N)?10:14))+(parent_[u]!=-1&&u-parent_[u]!=d?32:0);
 if(c<cost[i]){cost[i]=c;parent_[i]=u;q.push({-c,i});}
 }
 }
 if(end<0){cerr<<"FAIL "<<n<<" "<<p.ref<<" "<<p.pin<<" "<<blocked[st]<<endl;continue;}
 if(plane){int v=(end+S)%M;parent_[v]=end;end=v;tree.clear();}
 for(int i=end;parent_[i]!=-1;){
 int j=parent_[i],d=i-j;while(parent_[j]!=-1&&j-parent_[j]==d&&abs(d)!=S)j=parent_[j];
 cout<<n<<" "<<X(i)<<" "<<Y(i)<<" "<<i/S<<" "<<X(j)<<" "<<Y(j)<<" "<<j/S<<endl;
 for(int u=i;;u-=d){
 if(!plane)tree.push_back(u);
 bool v=abs(d)==S;Obj o{X(u),Y(u),0,0,v?.225:.075,v?2:u/S,n};all.push_back(o);
 if(v)mark(o,n);if(u==j)break;
 }
 i=j;
 }
 }
 }
}
