// 12-30 L 的暴力：把大长方体拆成 1×1×1 的格子，数每个格子被盖了几次。三条边都要很小
#include <bits/stdc++.h>

#define int long long

using i64 = long long;
using u64 = unsigned long long;

void solve() {
    int W, H, L;
    std::cin >> W >> H >> L;

    int n;
    std::cin >> n;

    std::vector<int> cnt(W * H * L);
    for (int i = 0; i < n; i++) {
        int xl, yl, zl, xr, yr, zr;
        std::cin >> xl >> yl >> zl >> xr >> yr >> zr;
        for (int x = xl; x < xr; x++) {
            for (int y = yl; y < yr; y++) {
                for (int z = zl; z < zr; z++) {
                    cnt[(x * H + y) * L + z]++;
                }
            }
        }
    }

    for (auto c : cnt) {
        if (c != 1) {
            std::cout << "No\n";
            return;
        }
    }
    std::cout << "Yes\n";
}

signed main() {
    std::ios::sync_with_stdio(false);
    std::cin.tie(nullptr);

    int t = 1;
    std::cin >> t;
    while (t--) {
        solve();
    }

    return 0;
}
