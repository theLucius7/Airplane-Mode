// 【剧透】E. 保卫城邦 —— 动态树（LCT）维护树形 DP。f(v)∈{0,1,2}，f(v)=0 的点要求邻居之和 >=2，求 sum f 最小
#include <bits/stdc++.h>
using namespace std;
const int K=1400;                                  // 归一化后的表不超过 1255 种，两两合并的结果可以存成二维表
// 状态 j=-2..2：j>=0 表示本点至少能给外侧邻居 j；j<0 表示还需要外侧邻居至少给 |j|。对 j 取后缀最小值，
// 于是 T[-2]<=T[-1]<=T[0]<=T[1]<=T[2]，相邻差值只有 0/1/2，表的种类非常少
typedef array<array<signed char,5>,5> Tab;
vector<Tab> tabs; int tr_[K]; short mid[K][K]; signed char moff[K][K];
struct Sum{int d0,d1,m1,m2;}; Sum sm[K]; int bas[K]; // bas: T[-2] 相对归一化零点的值
map<Tab,int> idx;
pair<int,int> intern(const array<array<int,5>,5>&w){ // 减去最小值再编号，返回 (编号, 偏移)
    int mn=w[0][0]; Tab t; for(int i=0;i<5;i++)for(int j=0;j<5;j++)t[i][j]=w[i][j]-mn;
    auto it=idx.find(t); if(it!=idx.end())return {it->second,mn};
    int id=tabs.size(); assert(id<K); idx[t]=id; tabs.push_back(t);
    int v[5]; for(int i=0;i<5;i++)v[i]=t[i][2];     // 另一端是链尾（外侧什么都没有），取 j=0
    sm[id]={v[2],v[1],v[3]-v[2],v[4]-v[2]}; bas[id]=v[0];
    array<array<int,5>,5> r; for(int i=0;i<5;i++)for(int j=0;j<5;j++)r[i][j]=t[j][i];
    int rid=intern(r).first; tr_[id]=rid; tr_[rid]=id; return {id,mn};
}
inline pair<int,int> mergeT(int a,int b){            // 上段 a 接下段 b：一侧给 j，另一侧就允许缺 j
    if(mid[a][b]<0){
        array<array<int,5>,5> R; for(int i=0;i<5;i++)for(int j=0;j<5;j++){int v=1e9;for(int k=0;k<5;k++)v=min(v,tabs[a][i][k]+tabs[b][4-k][j]);R[i][j]=v;}
        auto p=intern(R); mid[a][b]=p.first; moff[a][b]=p.second;
    }
    return {mid[a][b],moff[a][b]};
}
const int N=200005;
int n,m,ch[N][2],fa[N],id_[N],off[N],sid[N],soff[N],S0[N],S1[N],S2[N],c1[N][3],c2[N][3]; bool rv[N];
#define L(x) ch[x][0]
#define R(x) ch[x][1]
bool nrt(int x){return L(fa[x])==x||R(fa[x])==x;}

void self_(int x){                                 // 由虚儿子的汇总得到单点表
    int cnt=c1[x][0]+c1[x][1];
    int q1=cnt?(c1[x][0]?0:1):2, q2=2;             // 至少收到 1 / 2 的额外代价；2 封顶（不如直接在本点驻 2 支）
    if(cnt>=2)q2=min(q2,c1[x][0]>=2?0:c1[x][0]==1?1:2);
    for(int v=0;v<2;v++)if(c2[x][v]){q2=min(q2,v);break;}
    q2=max(q1,q2); int p=S0[x]-S1[x],r=S0[x]-S2[x]; // p,r>=0：本点驻军后子树能省下多少
    array<array<int,5>,5> t; int V[3]={0,q1,q2};
    auto build=[&](int P,int Q){for(int i=-2;i<=2;i++)for(int j=-2;j<=2;j++){int v=2-Q;if(i<=1&&j<=1)v=min(v,1-P);
        if(i<=0&&j<=0)v=min(v,V[max(0,2+i+j)]);t[i+2][j+2]=v;}};
    build(p,r); auto o=intern(t); sid[x]=o.first; soff[x]=o.second+S0[x];
}
void up(int x){
    int i=sid[x],o=soff[x];
    if(L(x)){auto p=mergeT(id_[L(x)],i);i=p.first;o+=p.second+off[L(x)];}
    if(R(x)){auto p=mergeT(i,id_[R(x)]);i=p.first;o+=p.second+off[R(x)];}
    id_[x]=i;off[x]=o;
}
void flip(int x){if(!x)return;swap(L(x),R(x));rv[x]^=1;id_[x]=tr_[id_[x]];}
void down(int x){if(rv[x]){flip(L(x));flip(R(x));rv[x]=0;}}
void rot(int x){int y=fa[x],z=fa[y],k=R(y)==x,w=ch[x][!k];if(nrt(y))ch[z][R(z)==y]=x;ch[x][!k]=y;ch[y][k]=w;if(w)fa[w]=y;fa[y]=x;fa[x]=z;up(y);}
void splay(int x){static int st[N];int t=0,y=x;st[t++]=y;while(nrt(y))st[t++]=y=fa[y];while(t)down(st[--t]);
    while(nrt(x)){int y=fa[x],z=fa[y];if(nrt(y))rot((L(y)==x)^(L(z)==y)?x:y);rot(x);}up(x);}
void virt(int x,int c,int s){if(!c)return;int i=id_[c];const Sum&q=sm[i];S0[x]+=s*(off[c]+q.d0);S1[x]+=s*(off[c]+q.d1);S2[x]+=s*(off[c]+bas[i]);c1[x][q.m1]+=s;c2[x][q.m2]+=s;}
void access(int x){for(int y=0,z=x;z;y=z,z=fa[z]){splay(z);virt(z,R(z),1);virt(z,y,-1);R(z)=y;self_(z);up(z);}splay(x);}
void mkroot(int x){access(x);flip(x);}
void link(int a,int b){mkroot(a);access(b);fa[a]=b;virt(b,a,1);self_(b);up(b);}
void cut(int a,int b){mkroot(a);access(b);down(b);fa[L(b)]=0;L(b)=0;up(b);}
int main(){
    memset(mid,-1,sizeof mid);
    if(scanf("%d %d",&n,&m)!=2)return 0; vector<vector<int>> g(n+1);
    for(int i=1,u,v;i<n;i++){if(scanf("%d %d",&u,&v)!=2)return 0;g[u].push_back(v);g[v].push_back(u);}
    vector<int> q={1}; for(int i=0;i<(int)q.size();i++)for(int v:g[q[i]])if(v!=fa[q[i]]){fa[v]=q[i];q.push_back(v);}
    for(int i=n-1;i>=0;i--){int x=q[i];self_(x);up(x);if(fa[x])virt(fa[x],x,1);}
    string o; while(m--){int u,v,a,b;if(scanf("%d %d %d %d",&u,&v,&a,&b)!=4)return 0;cut(u,v);link(a,b);o+=to_string(off[b]+sm[id_[b]].d0)+"\n";}
    fputs(o.c_str(),stdout); fprintf(stderr,"tables=%zu\n",tabs.size());
}
