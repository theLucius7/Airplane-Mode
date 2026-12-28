#include <bits/stdc++.h>

#define int long long

using i64 = long long;
using u64 = unsigned long long;

void solve() {
    int n;
    if (!(std::cin >> n)) {
        std::exit(1);
    }

    int sum = 0;
    for (int i = 0; i < n; i++) {
        int x;
        if (!(std::cin >> x)) {
            std::exit(1);
        }
        sum += x;
    }

    std::cout << sum << "\n";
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
