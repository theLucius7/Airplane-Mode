// 【剧透】Gym 106550 K 股票交易 · 参考实现（和暴力对拍过，没有在 Codeforces 上交过）
//
// 买入和 b 无关。把询问按 b 从小到大处理，价格低于 b 的卖点一个个删掉，每个卖点只删一次。
// 卖点分两种：成交了的，和因为空仓被跳过的。
// 删掉被跳过的卖点，什么都不变。
// 删掉成交的卖点 i：那一股继续拿着，后面成交的卖点照旧，
// 变化只在 i 之后第一个被跳过的卖点 j，它现在有货可卖了；没有这样的 j，这一股留到最后按 v[n] 平仓。
// 被跳过的卖点放在 set 里。O((n + m) log n)。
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
        vector<ll> b(m);
        for (auto &x : b) if (scanf("%lld", &x) != 1) return 0;

        // b = a + 1 时的状态：所有 v[i] > a 的时间点都是卖点
        ll hold = 0, profit = 0;
        vector<char> sold(n, 0); // 这个卖点成交了
        set<int> skipped;        // 因为空仓被跳过的卖点
        vector<int> cand;        // 全部卖点，之后按价格从低到高删
        for (int i = 0; i < n; i++) {
            if (v[i] <= a) hold++, profit -= v[i];
            else {
                cand.push_back(i);
                if (hold > 0) hold--, profit += v[i], sold[i] = 1;
                else skipped.insert(i);
            }
        }
        profit += hold * v[n - 1];

        sort(cand.begin(), cand.end(), [&](int x, int y) { return v[x] < v[y]; });
        vector<int> order(m);
        iota(order.begin(), order.end(), 0);
        sort(order.begin(), order.end(), [&](int x, int y) { return b[x] < b[y]; });
        vector<ll> ans(m);
        size_t p = 0;
        for (int q : order) {
            while (p < cand.size() && v[cand[p]] < b[q]) {
                int i = cand[p++];
                if (!sold[i]) { skipped.erase(i); continue; }
                auto it = skipped.upper_bound(i);
                if (it == skipped.end()) profit += v[n - 1] - v[i];
                else {
                    profit += v[*it] - v[i];
                    sold[*it] = 1;
                    skipped.erase(it);
                }
            }
            ans[q] = profit;
        }
        for (int q = 0; q < m; q++) printf("%lld%c", ans[q], q + 1 == m ? '\n' : ' ');
    }
    return 0;
}
