// 【剧透】B 随机栈 II    O(n^2)
// f[v][k] = 已取出的序列不降, 最后一个取出的是 v, 且 v 一共取过 k 个 的概率
#include <bits/stdc++.h>
using namespace std;
using ll = long long;
const ll P = 998244353;

int main() {
    vector<ll> inv(5005, 1);
    for (int i = 2; i < 5005; i++) inv[i] = (P - P / i) * inv[P % i] % P;

    int T;
    scanf("%d", &T);
    while (T--) {
        int n;
        scanf("%d", &n);
        vector<vector<ll>> f(n + 1, vector<ll>(1, 0));   // f[v] 开到 k = 放入过的 v 的个数
        vector<int> c(n + 1, 0);                         // c[v] = 一共放入过多少个 v
        ll none = 1;                                     // 还一个都没取过: 1, 否则 0
        int sz = 0;                                      // 集合里现在有多少个数
        for (int i = 0; i < n; i++) {
            int x;
            scanf("%d", &x);
            if (x >= 0) {
                c[x]++, sz++;
                f[x].push_back(0);
                continue;
            }
            ll pre = none;                               // sum_{u<v} f[u][*] 的旧值
            for (int v = 0; v <= n; v++) {
                if (!c[v]) continue;
                ll sum = 0;
                for (int k = 1; k <= c[v]; k++) sum += f[v][k];
                for (int k = c[v]; k >= 2; k--)          // 接着取 v: 还剩 c[v]-(k-1) 个
                    f[v][k] = f[v][k - 1] * (c[v] - k + 1) % P * inv[sz] % P;
                f[v][1] = pre * c[v] % P * inv[sz] % P;  // 第一次取 v: c[v] 个都还在
                pre = (pre + sum) % P;
            }
            none = 0, sz--;
        }
        ll ans = 0;
        for (auto &g : f)
            for (ll x : g) ans += x;
        printf("%lld\n", ans % P);
    }
}
