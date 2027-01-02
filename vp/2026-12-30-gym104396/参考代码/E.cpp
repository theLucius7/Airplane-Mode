// 会剧透：12-30（Gym 104396）E LCM Plus GCD 的参考解。先看 hints.md，做不出来再打开。
// 设最大公约数是 g，最小公倍数是 A * g，则 (A + 1) * g = x。
// 每个数除以 g 以后都是 A 的约数。A 的每个质因子有两条要求：有人的指数是 0，有人的指数是 b。
// 对“违反了哪几条”容斥：还能用的约数有 B 个时，从里面任选 k 个，是 C(B, k) 种。
#include <bits/stdc++.h>

#define int long long

using i64 = long long;
using u64 = unsigned long long;

constexpr int mod = 1E9 + 7;
constexpr int N = 1344;  // 10^9 以内的数最多有 1344 个约数

int power(int a, int b) {
    int res = 1;
    for (a %= mod; b; b /= 2, a = a * a % mod) {
        if (b % 2) {
            res = res * a % mod;
        }
    }
    return res;
}

void solve() {
    int x, k;
    std::cin >> x >> k;

    if (k > N) {
        std::cout << 0 << "\n";
        return;
    }

    std::vector<int> fac(N + 1, 1), ifac(N + 1, 1);
    for (int i = 1; i <= N; i++) {
        fac[i] = fac[i - 1] * i % mod;
        ifac[i] = power(fac[i], mod - 2);
    }

    auto comb = [&](int n, int m) -> int {
        if (m < 0 || m > n) {
            return 0;
        }
        return fac[n] * ifac[m] % mod * ifac[n - m] % mod;
    };

    std::vector<int> d;
    for (int i = 1; i * i <= x; i++) {
        if (x % i == 0) {
            d.push_back(i);
            if (i != x / i) {
                d.push_back(x / i);
            }
        }
    }

    int ans = 0;
    for (auto v : d) {
        int A = v - 1;
        if (A == 0) {
            continue;
        }

        std::vector<int> e;
        for (int p = 2; p * p <= A; p++) {
            if (A % p == 0) {
                e.push_back(0);
                while (A % p == 0) {
                    A /= p;
                    e.back()++;
                }
            }
        }
        if (A > 1) {
            e.push_back(1);
        }

        // 两条都不违反：指数有 b + 1 种；违反其中一条：b 种，有两条可选；两条都违反：b - 1 种
        auto dfs = [&](this auto &&self, int i, int B, int f) -> void {
            if (B == 0) {
                return;
            }
            if (i == (int)e.size()) {
                ans = (ans + f % mod * comb(B, k)) % mod;
                return;
            }
            self(i + 1, B * (e[i] + 1), f);
            self(i + 1, B * e[i], f * -2);
            self(i + 1, B * (e[i] - 1), f);
        };
        dfs(0, 1, 1);
    }

    std::cout << (ans % mod + mod) % mod << "\n";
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
