// Gym 106550 K 暴力：每个询问按题意模拟一遍，O(nm)
#include <bits/stdc++.h>
using namespace std;
typedef long long ll;
int main() {
    int T;
    if (scanf("%d", &T) != 1) return 0;
    while (T--) {
        int n, m;
        ll a;
        if (scanf("%d %lld", &n, &a) != 2) return 0;
        vector<ll> v(n);
        for (auto &x : v) if (scanf("%lld", &x) != 1) return 0;
        if (scanf("%d", &m) != 1) return 0;
        for (int q = 0; q < m; q++) {
            ll b;
            if (scanf("%lld", &b) != 1) return 0;
            ll hold = 0, profit = 0;
            for (int i = 0; i < n; i++) {
                if (v[i] <= a) hold++, profit -= v[i];
                else if (v[i] >= b && hold > 0) hold--, profit += v[i];
            }
            profit += hold * v[n - 1];
            printf("%lld%c", profit, q + 1 == m ? '\n' : ' ');
        }
    }
    return 0;
}
