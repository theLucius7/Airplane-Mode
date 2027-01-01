// 【剧透】C Toxel 与宝可梦图鉴    O((n+m) log n)
// 用 map 维护"连续递增段": 左端点 l -> 首元素的值, 段内 a[i] = 首值 + (i - l)
// 用线段树维护每个编号的出现次数: 区间加, 全局最大值, 最靠左的最大值位置
#include <bits/stdc++.h>
using namespace std;

struct SegTree {
    int n;
    vector<int> mx, tg;
    SegTree(int n) : n(n), mx(4 * n + 4), tg(4 * n + 4) {}
    void add(int p, int l, int r, int x, int y, int v) {
        if (x <= l && r <= y) { mx[p] += v, tg[p] += v; return; }
        int m = (l + r) / 2;
        if (x <= m) add(2 * p, l, m, x, y, v);
        if (y > m) add(2 * p + 1, m + 1, r, x, y, v);
        mx[p] = max(mx[2 * p], mx[2 * p + 1]) + tg[p];   // 标记永久化, 不用下传
    }
    void add(int l, int r, int v) { add(1, 1, n, l, r, v); }
    pair<int, int> best() {                              // {编号, 次数}, 并列取最小编号
        int p = 1, l = 1, r = n;
        while (l < r) {
            int m = (l + r) / 2;
            if (mx[2 * p] >= mx[2 * p + 1]) p = 2 * p, r = m;
            else p = 2 * p + 1, l = m + 1;
        }
        return {l, mx[1]};
    }
};

int main() {
    int T;
    scanf("%d", &T);
    while (T--) {
        int n, m;
        scanf("%d %d", &n, &m);
        SegTree t(2 * n);                                // 编号最大到 d + r - l < 2n
        map<int, int> s;
        for (int i = 1, x; i <= n; i++) scanf("%d", &x), s[i] = x, t.add(x, x, 1);
        s[n + 1] = 0;                                    // 哨兵

        auto split = [&](int p) {                        // 让 p 成为某一段的左端点
            auto it = s.lower_bound(p);
            if (it != s.end() && it->first == p) return it;
            --it;
            return s.emplace(p, it->second + (p - it->first)).first;
        };
        auto print = [&] { auto [v, c] = t.best(); printf("%d %d\n", v, c); };

        print();
        while (m--) {
            int l, r, d;
            scanf("%d %d %d", &l, &r, &d);
            auto R = split(r + 1), L = split(l);
            for (auto it = L; it != R; ++it) {           // 删掉旧段: 每段只会被删一次
                int len = next(it)->first - it->first;
                t.add(it->second, it->second + len - 1, -1);
            }
            s.erase(L, R);
            s[l] = d;                                    // 换成一整段 d, d+1, ...
            t.add(d, d + r - l, 1);
            print();
        }
    }
}
