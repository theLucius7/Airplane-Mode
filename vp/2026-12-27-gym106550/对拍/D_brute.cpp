// Gym 106550 D 暴力：按题面原样判断。枚举点的所有子集（n <= 12），看有没有合法的凸多边形。每组输出 YES 或 NO
#include <bits/stdc++.h>
using namespace std;
typedef long long ll;
struct Pt { ll x, y; int t; };
ll cross(const Pt &o, const Pt &a, const Pt &b) { return (a.x - o.x) * (b.y - o.y) - (a.y - o.y) * (b.x - o.x); }
bool valid(const string &s) {
    int bal = 0;
    for (char c : s) {
        bal += c == '(' ? 1 : -1;
        if (bal < 0) return false;
    }
    return bal == 0;
}
int main() {
    int T;
    if (scanf("%d", &T) != 1) return 0;
    while (T--) {
        int n;
        if (scanf("%d", &n) != 1) return 0;
        vector<Pt> p(n);
        for (auto &q : p) if (scanf("%lld %lld %d", &q.x, &q.y, &q.t) != 3) return 0;
        if (n > 12) { puts("TOO_BIG"); continue; }
        bool found = false;
        for (int mask = 1; mask < (1 << n) && !found; mask++) {
            int m = __builtin_popcount(mask);
            if (m < 3) continue;
            vector<Pt> q;
            for (int i = 0; i < n; i++) if (mask >> i & 1) q.push_back(p[i]);
            sort(q.begin(), q.end(), [](const Pt &a, const Pt &b) { return a.x != b.x ? a.x < b.x : a.y < b.y; });
            vector<Pt> h; // 这个子集的凸包
            for (int pass = 0; pass < 2; pass++) {
                size_t base = h.size();
                for (auto &r : q) {
                    while (h.size() >= base + 2 && cross(h[h.size() - 2], h.back(), r) <= 0) h.pop_back();
                    h.push_back(r);
                }
                h.pop_back();
                reverse(q.begin(), q.end());
            }
            if ((int)h.size() != m) continue; // 有点不在凸包上，不能围成凸多边形
            bool ok = true, hasLeft = false;
            for (int s = 0; s < m && ok; s++) if (h[s].t == 0) {
                hasLeft = true;
                for (int dir : {1, m - 1}) { // 两个方向
                    string str;
                    for (int k = 0, v = s; k < m; k++, v = (v + dir) % m) str += h[v].t == 0 ? '(' : ')';
                    if (!valid(str)) ok = false;
                }
            }
            if (ok && hasLeft) found = true;
        }
        puts(found ? "YES" : "NO");
    }
    return 0;
}
