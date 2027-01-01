// 【剧透】I. 378QAQ 和字符串 —— 枚举 p，用 LCP 跳失配（最多 2k+1 次），再按余数类统计众数
#include <bits/stdc++.h>
using namespace std;
struct SA{ // 后缀数组 + height + ST 表，O(1) LCP
    int n; vector<int> sa,rk,h; vector<vector<int>> st;
    SA(const string&s):n(s.size()),sa(n),rk(n),h(n){
        int m=128; vector<int> x(n),y(n),c(max(n,m)+1);
        for(int i=0;i<n;i++)c[x[i]=s[i]]++;
        for(int i=1;i<m;i++)c[i]+=c[i-1];
        for(int i=n-1;i>=0;i--)sa[--c[x[i]]]=i;
        for(int k=1;k<n;k<<=1){
            int p=0; for(int i=n-k;i<n;i++)y[p++]=i;
            for(int i=0;i<n;i++)if(sa[i]>=k)y[p++]=sa[i]-k;
            fill(c.begin(),c.begin()+m,0);
            for(int i=0;i<n;i++)c[x[i]]++;
            for(int i=1;i<m;i++)c[i]+=c[i-1];
            for(int i=n-1;i>=0;i--)sa[--c[x[y[i]]]]=y[i];
            swap(x,y); p=1; x[sa[0]]=0;
            for(int i=1;i<n;i++){
                int a=sa[i-1],b=sa[i];
                bool same=y[a]==y[b]&&(a+k<n?y[a+k]:-1)==(b+k<n?y[b+k]:-1);
                x[b]=same?p-1:p++;
            }
            if(p>=n)break; m=p;
        }
        for(int i=0;i<n;i++)rk[sa[i]]=i;
        for(int i=0,k=0;i<n;i++){
            if(!rk[i]){k=0;continue;}
            if(k)k--; int j=sa[rk[i]-1];
            while(i+k<n&&j+k<n&&s[i+k]==s[j+k])k++;
            h[rk[i]]=k;
        }
        st.push_back(h);
        for(int j=1;(1<<j)<=n;j++){
            st.emplace_back(n);
            for(int i=0;i+(1<<j)<=n;i++)st[j][i]=min(st[j-1][i],st[j-1][i+(1<<(j-1))]);
        }
    }
    int lcp(int a,int b)const{ a=rk[a];b=rk[b]; if(a>b)swap(a,b); a++; int k=__lg(b-a+1); return min(st[k][a],st[k][b-(1<<k)+1]); }
};
bool solve(int n,int k,const string&s){
    SA A(s); vector<pair<int,int>> d;
    for(int p=n/4+1;p<=n/2;p++){                      // p<=n/4 时 2p 也合法，只看 (n/4,n/2]
        d.clear();
        for(int i=0;i<n-p;i++){
            i+=A.lcp(i,i+p); if(i>=n-p)break;
            d.push_back({i%p,i});
            if((int)d.size()>2*k)break;            // 改一个字符最多消掉 2 处失配
        }
        if((int)d.size()>2*k)continue;
        sort(d.begin(),d.end()); int cost=0;
        for(size_t l=0,r;l<d.size()&&cost<=k;l=r){  // 同一余数类里按失配切成若干同字符段
            int c[26]={},tot=(n-1-d[l].first)/p+1,pre=d[l].first;
            for(r=l;r<d.size()&&d[r].first==d[l].first;r++){ c[s[d[r].second]-'a']+=(d[r].second-pre)/p+1; pre=d[r].second+p; }
            c[s[pre]-'a']+=(n-1-pre)/p+1;
            cost+=tot-*max_element(c,c+26);
        }
        if(cost<=k)return true;
    }
    return false;
}
int main(){ios::sync_with_stdio(false);cin.tie(nullptr);int t;cin>>t;while(t--){int n,k;string s;cin>>n>>k>>s;cout<<(solve(n,k,s)?"Yes\n":"No\n");}}
