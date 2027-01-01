// Gym 106550 H 暴力：记下所有可能的（没用的金币数，没用的银币数），每只怪兽枚举用几枚金币。只用于小数据
#include <bits/stdc++.h>
using namespace std;
typedef long long ll;
int main() {
    int T;
    if (scanf("%d", &T) != 1) return 0;
    while (T--) {
        int n;
        ll k;
        if (scanf("%d %lld", &n, &k) != 2) return 0;
        set<pair<ll, ll>> st = {{0, 0}};
        for (int i = 0; i < n; i++) {
            int o;
            ll x;
            if (scanf("%d %lld", &o, &x) != 2) return 0;
            set<pair<ll, ll>> nx;
            for (auto [G, S] : st) {
                if (o == 1) nx.insert({G + x, S});
                else if (o == 2) nx.insert({G, S + x});
                else
                    for (ll g = 0; g <= G; g++) {
                        ll need = max(0LL, x - g * k); // 用 g 枚金币以后还要几枚银币
                        if (need <= S) nx.insert({G - g, S - need});
                        if (g * k >= x) break;         // 再多用金币只会更浪费
                    }
            }
            st.swap(nx);
        }
        ll best = -1;
        for (auto [G, S] : st) best = max(best, G * k + S);
        printf("%lld\n", best);
    }
    return 0;
}
