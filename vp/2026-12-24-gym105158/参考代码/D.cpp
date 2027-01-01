// 【剧透】D. 距离之比 —— 按 x+y 和 x-y 各排一次序，只检查排序后相邻的点对
#include <bits/stdc++.h>
using namespace std;
int main(){
    int T; scanf("%d",&T);
    while(T--){
        int n; scanf("%d",&n);
        vector<array<long long,2>> p(n);
        for(auto&q:p) scanf("%lld %lld",&q[0],&q[1]);
        long double best=0;
        auto run=[&](int s){
            sort(p.begin(),p.end(),[&](const auto&a,const auto&b){return a[0]+s*a[1]<b[0]+s*b[1];});
            for(int i=0;i+1<n;i++){
                long double dx=llabs(p[i][0]-p[i+1][0]),dy=llabs(p[i][1]-p[i+1][1]);
                best=max(best,(dx+dy)/sqrtl(dx*dx+dy*dy));
            }
        };
        run(1);run(-1);
        printf("%.12Lf\n",best);
    }
}
