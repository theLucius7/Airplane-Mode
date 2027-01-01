// 【剧透】Gym 106550 D 括号凸包 · 参考实现（和暴力对拍过，没有在 Codeforces 上交过）
//
// 合法的环上括号必须严格交替，所以有解就有四个点的解：凸四边形，顶点依次是 ( ) ( )。
// 这等价于：一条连两个左括号的线段，和一条连两个右括号的线段相交。
// 按 x 排序，枚举四个点里最靠右的 P。P 左边的异色点求凸包，P 在凸包外。
// 对 P 左边的每个同色点 Q：线段 PQ 和某条异色线段相交，当且仅当 PQ 穿过凸包朝着 P 的那一段边界。
// 那一段的顶点绕 P 按角度单调，二分找到射线 PQ 穿过的那条边，再判断一次相交。O(n^2 log n)。
#include <bits/stdc++.h>
using namespace std;
typedef long long ll;

struct Pt { ll x, y; int t, id; };
// 坐标到 1e9，叉积到 2e18，long long 够用
ll cross(const Pt &o, const Pt &a, const Pt &b) { return (a.x - o.x) * (b.y - o.y) - (a.y - o.y) * (b.x - o.x); }
// 线段 ab 和 cd 是否相交。没有三点共线，所以只有“穿过”和“不碰”两种
bool inter(const Pt &a, const Pt &b, const Pt &c, const Pt &d) {
    return (cross(a, b, c) > 0) != (cross(a, b, d) > 0) && (cross(c, d, a) > 0) != (cross(c, d, b) > 0);
}

int main() {
    int T;
    if (scanf("%d", &T) != 1) return 0;
    while (T--) {
        int n;
        if (scanf("%d", &n) != 1) return 0;
        vector<Pt> p(n);
        for (int i = 0; i < n; i++) {
            if (scanf("%lld %lld %d", &p[i].x, &p[i].y, &p[i].t) != 3) return 0;
            p[i].id = i + 1;
        }
        sort(p.begin(), p.end(), [](const Pt &a, const Pt &b) { return a.x != b.x ? a.x < b.x : a.y < b.y; });
        array<int, 4> ans = {0, 0, 0, 0};
        for (int i = 0; i < n && !ans[0]; i++) {
            const Pt &P = p[i];
            vector<Pt> opp, same; // P 左边的异色点、同色点，已经按 x 排好
            for (int j = 0; j < i; j++) (p[j].t != P.t ? opp : same).push_back(p[j]);
            if (opp.size() < 2 || same.empty()) continue;
            vector<Pt> h; // 异色点的凸包，逆时针
            for (int pass = 0; pass < 2; pass++) {
                size_t base = h.size();
                for (auto &q : opp) {
                    while (h.size() >= base + 2 && cross(h[h.size() - 2], h.back(), q) <= 0) h.pop_back();
                    h.push_back(q);
                }
                h.pop_back();
                reverse(opp.begin(), opp.end());
            }
            int m = h.size();
            vector<Pt> w; // 朝着 P 的那一段边界：P 在这些边的外侧
            if (m == 2) w = {h[0], h[1]};
            else {
                auto vis = [&](int e) { return cross(h[e], h[(e + 1) % m], P) < 0; };
                int s = 0;
                while (!(vis(s) && !vis((s + m - 1) % m))) s++;
                w.push_back(h[s]);
                for (int e = s; vis(e); e = (e + 1) % m) w.push_back(h[(e + 1) % m]);
            }
            if (cross(P, w[0], w.back()) > 0) reverse(w.begin(), w.end()); // 让 w 绕 P 顺时针排列
            int r = w.size() - 1;
            for (auto &Q : same) {
                if (cross(P, w[0], Q) >= 0 || cross(P, Q, w[r]) >= 0) continue; // 射线 PQ 不在 w[0] 和 w[r] 之间
                int lo = 0, hi = r - 1; // 最后一个在 Q 逆时针一侧的 w[lo]
                while (lo < hi) {
                    int mid = (lo + hi + 1) / 2;
                    if (cross(P, w[mid], Q) < 0) lo = mid;
                    else hi = mid - 1;
                }
                if (inter(P, Q, w[lo], w[lo + 1])) {
                    ans = {P.id, w[lo].id, Q.id, w[lo + 1].id}; // 两条对角线是 P-Q 和 w[lo]-w[lo+1]
                    break;
                }
            }
        }
        if (!ans[0]) puts("-1");
        else printf("4\n%d %d %d %d\n", ans[0], ans[1], ans[2], ans[3]);
    }
    return 0;
}
