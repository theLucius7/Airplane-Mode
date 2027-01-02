// 会剧透：12-30（Gym 104396）L Architect 的参考解。先看 hints.md，做不出来再打开。
// 一个长方体的 8 个角按取左取右的奇偶标 +1 和 -1，就是它的三维差分。
// 所有小长方体的差分加起来等于大长方体的差分，等价于每个格子恰好盖一次。
#include <bits/stdc++.h>

#define int long long

using i64 = long long;
using u64 = unsigned long long;

void solve() {
    int W, H, L;
    std::cin >> W >> H >> L;

    int n;
    std::cin >> n;

    std::vector<std::array<int, 4>> p;
    p.reserve(8 * n + 8);
    auto add = [&](const std::array<int, 3> &l, const std::array<int, 3> &r, int w) {
        for (int s = 0; s < 8; s++) {
            int x = s & 1 ? r[0] : l[0];
            int y = s & 2 ? r[1] : l[1];
            int z = s & 4 ? r[2] : l[2];
            p.push_back({x, y, z, std::popcount((u64)s) % 2 ? -w : w});
        }
    };

    for (int i = 0; i < n; i++) {
        std::array<int, 3> l, r;
        std::cin >> l[0] >> l[1] >> l[2] >> r[0] >> r[1] >> r[2];
        add(l, r, 1);
    }
    add({0, 0, 0}, {W, H, L}, -1);

    std::sort(p.begin(), p.end());
    for (int i = 0, j = 0; i < (int)p.size(); i = j) {
        int sum = 0;
        while (j < (int)p.size() && p[j][0] == p[i][0] && p[j][1] == p[i][1] && p[j][2] == p[i][2]) {
            sum += p[j][3];
            j++;
        }
        if (sum) {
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
