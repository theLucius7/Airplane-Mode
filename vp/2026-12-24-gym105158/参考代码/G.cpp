// 【剧透】G. 扫雷 2 —— n>=5 时恒有解。0 表示空地，1 表示雷；要求没有空地周围恰有 2 个雷
#include <bits/stdc++.h>
using namespace std;
static mt19937 rng(20240512);
struct Board{
    int n; vector<vector<char>> g;
    Board(int n):n(n),g(n+2,vector<char>(n+2,0)){}
    int cnt(int x,int y)const{int s=0;for(int a=-1;a<=1;a++)for(int b=-1;b<=1;b++)s+=g[x+a][y+b];return s-g[x][y];}
    bool bad(int x,int y)const{return !g[x][y]&&cnt(x,y)==2;}
};
// 情形 1：m>=4n-4。先铺最外一圈，再从上到下逐行铺内部；一行没铺满时，隔一行补一个雷修好断口
void ring(Board&B,int m){
    int n=B.n; auto&g=B.g;
    for(int i=1;i<=n;i++)g[1][i]=g[n][i]=g[i][1]=g[i][n]=1;
    int t=m-(4*n-4),N=n-2;
    if(n==5){ if(t){g[3][3]=1;t--;} for(int i=2;i<=4;i++)for(int j=2;j<=4;j++)if(t&&!g[i][j])g[i][j]=1,t--; return; }
    int r=2; for(;t>=N;r++,t-=N)for(int j=2;j<=n-1;j++)g[r][j]=1;
    if(!t)return;
    if(r+1>=n-1){for(int j=2;t;j++,t--)g[r][j]=1;return;}   // 下一行紧挨着底边那圈，天然安全
    if(t==1){g[r][2]=1;return;}
    if(t==2){g[r][2]=g[r][n-1]=1;return;}
    for(int j=2;j<=t;j++)g[r][j]=1;                          // 连续 t-1 个
    g[r+2][t-1]=1;                                           // 断口 (r+1,t) 从 2 个变 3 个
}
// 情形 2：m<4n-4。q 行铺满 + 下一行两个角 + 其余全部孤立放置（行、列都隔 3）
bool sparse(Board&B,int m){
    int n=B.n;
    for(int q=0;q<=3;q++){
        int rest=m-q*n-(q?2:0); if(rest<0)break;
        vector<pair<int,int>> pos;
        if(q==0){for(int i=1;i<=n;i+=3)for(int j=1;j<=n;j+=3)pos.push_back({i,j});}
        else{
            for(int j=4;j<=n-3;j+=3)pos.push_back({q+1,j});
            for(int i=q+4;i<=n;i+=3)for(int j=1;j<=n;j+=3)pos.push_back({i,j});
        }
        if((int)pos.size()<rest)continue;
        for(int i=1;i<=q;i++)for(int j=1;j<=n;j++)B.g[i][j]=1;
        if(q)B.g[q+1][1]=B.g[q+1][n]=1;
        for(int i=0;i<rest;i++)B.g[pos[i].first][pos[i].second]=1;
        return true;
    }
    return false;
}
// 情形 3：只剩 n<=9 的少数 m，棋盘不超过 81 格，随机交换爬山即可
void climb(Board&B,int m){
    int n=B.n,N=n*n; auto&g=B.g;
    while(true){
        for(auto&r:g)fill(r.begin(),r.end(),0);
        vector<int> id(N); iota(id.begin(),id.end(),0); shuffle(id.begin(),id.end(),rng);
        for(int i=0;i<m;i++)g[id[i]/n+1][id[i]%n+1]=1;
        auto total=[&]{int s=0;for(int i=1;i<=n;i++)for(int j=1;j<=n;j++)s+=B.bad(i,j);return s;};
        int cur=total(); double T=1.0;
        for(int it=0;it<6000&&cur;it++,T*=0.999){
            int a=rng()%m,b=m+rng()%(N-m);
            auto flip=[&]{g[id[a]/n+1][id[a]%n+1]^=1;g[id[b]/n+1][id[b]%n+1]^=1;};
            flip(); int nx=total();
            if(nx<=cur||exp((cur-nx)/T)*4294967296.0>rng()){cur=nx;swap(id[a],id[b]);} else flip();
        }
        if(!cur)return;
    }
}
Board solve(int n,int m,int*which=nullptr){
    Board B(n);
    if(m>=4*n-4){ring(B,m);if(which)*which=1;}
    else if(sparse(B,m)){if(which)*which=2;}
    else {climb(B,m);if(which)*which=3;}
    return B;
}
#ifndef CHECK
int main(){
    int T; if(scanf("%d",&T)!=1)return 0;
    while(T--){
        int n,m; if(scanf("%d %d",&n,&m)!=2)return 0;
        Board B=solve(n,m); string o="Yes\n";
        for(int i=1;i<=n;i++){for(int j=1;j<=n;j++)o+=char('0'+B.g[i][j]);o+='\n';}
        fputs(o.c_str(),stdout);
    }
}
#else
int main(){
    auto ok=[&](int n,int m,int&w){Board B=solve(n,m,&w);int c=0;for(int i=1;i<=n;i++)for(int j=1;j<=n;j++){c+=B.g[i][j];if(B.bad(i,j))return false;}return c==m;};
    long long tot=0,fail=0; map<int,set<int>> third; double worst=0;
    for(int n=5;n<=70;n++)for(int m=1;m<=n*n;m++){
        int w; auto t0=chrono::steady_clock::now(); bool r=ok(n,m,w);
        worst=max(worst,chrono::duration<double>(chrono::steady_clock::now()-t0).count());
        tot++; if(!r){fail++; if(fail<10)printf("FAIL n=%d m=%d regime=%d\n",n,m,w);} if(w==3)third[n].insert(m);
    }
    for(int it=0;it<300;it++){int n=100+rng()%901,m=1+rng()%(n*n);if(it%3==0)m=1+rng()%(5*n);int w;tot++;if(!ok(n,m,w)){fail++;printf("FAIL n=%d m=%d regime=%d\n",n,m,w);}}
    printf("checked=%lld fail=%lld worst_single=%.4fs\n",tot,fail,worst);
    for(auto&[n,s]:third){printf("climb n=%d:",n);for(int m:s)printf(" %d",m);puts("");}
}
#endif
