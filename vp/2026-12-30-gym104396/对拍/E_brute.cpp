// 12-30 E 的暴力：从小到大选 k 个不同的数，边选边算最大公约数和最小公倍数。x 到几百、k 到 8 左右
#include <bits/stdc++.h>

#define int long long

using i64 = long long;
using u64 = unsigned long long;

void solve() {
    int x, k;
    std::cin >> x >> k;

    int ans = 0;
    auto dfs = [&](auto &&self, int last, int cnt, int g, int l) -> void {
        if (cnt == k) {
            ans += g + l == x;
            return;
        }
        for (int a = last + 1; a < x; a++) {
            int nl = std::lcm(l, a);
            if (nl < x) {
                self(self, a, cnt + 1, std::gcd(g, a), nl);
            }
        }
    };
    dfs(dfs, 0, 0, 0, 1);

    std::cout << ans % 1000000007 << "\n";
}

signed main() {
    std::ios::sync_with_stdio(false);
    std::cin.tie(nullptr);

    int t = 1;
    // std::cin >> t;
    while (t--) {
        solve();
    }

    return 0;
}
