// 【剧透】K Ring Trick II    O(m log m)
// ans = max_k sum_v cnt[v] * h((v + k) mod m): 反转 cnt, 倍长 h, 做一次卷积.
// 结果不超过 2e5 * 10 < 998244353, 所以用一个模数的 NTT 就是精确值.
#include <bits/stdc++.h>
using namespace std;
using ll = long long;
const ll P = 998244353;

ll pw(ll a, ll b) {
    ll r = 1;
    for (; b; b >>= 1, a = a * a % P) if (b & 1) r = r * a % P;
    return r;
}
void ntt(vector<ll> &a, bool inv) {
    int n = a.size();
    for (int i = 1, j = 0; i < n; i++) {
        int bit = n >> 1;
        for (; j & bit; bit >>= 1) j ^= bit;
        j ^= bit;
        if (i < j) swap(a[i], a[j]);
    }
    for (int len = 2; len <= n; len <<= 1) {
        ll g = pw(3, (P - 1) / len);
        if (inv) g = pw(g, P - 2);
        vector<ll> w(len / 2, 1);
        for (int i = 1; i < len / 2; i++) w[i] = w[i - 1] * g % P;
        for (int i = 0; i < n; i += len)
            for (int j = 0; j < len / 2; j++) {
                ll x = a[i + j], y = a[i + j + len / 2] * w[j] % P;
                a[i + j] = (x + y) % P;
                a[i + j + len / 2] = (x - y + P) % P;
            }
    }
    if (inv) {
        ll q = pw(n, P - 2);
        for (auto &x : a) x = x * q % P;
    }
}

int main() {
    const int hole[10] = {1, 0, 0, 0, 1, 0, 1, 0, 2, 1};
    auto h = [&](int x) { int s = 0; do s += hole[x % 10], x /= 10; while (x); return s; };
    int n, m;
    scanf("%d %d", &n, &m);
    int N = 1;
    while (N < 3 * m) N <<= 1;
    vector<ll> f(N), g(N);
    for (int i = 0, x; i < n; i++) scanf("%d", &x), f[m - 1 - x]++;
    for (int i = 0; i < 2 * m; i++) g[i] = h(i % m);
    ntt(f, false), ntt(g, false);
    for (int i = 0; i < N; i++) f[i] = f[i] * g[i] % P;
    ntt(f, true);
    ll ans = 0;
    for (int k = 0; k < m; k++) ans = max(ans, f[m - 1 + k]);
    printf("%lld\n", ans);
}
