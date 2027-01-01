// 【剧透】Gym 106550 D · 用四点判据写的 O(n^4) 暴力：每组输出 YES 或 NO
// 判据：有解，当且仅当有一条连两个左括号的线段和一条连两个右括号的线段相交。
// 这份文件用了 D 的关键结论，所以放在参考代码里。不想被剧透时用 对拍/D_brute.cpp，它按题面原样枚举。
#include <bits/stdc++.h>
using namespace std;
typedef long long ll;
struct Pt { ll x, y; int t; };
ll cross(const Pt &o, const Pt &a, const Pt &b) { return (a.x - o.x) * (b.y - o.y) - (a.y - o.y) * (b.x - o.x); }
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
        for (auto &q : p) if (scanf("%lld %lld %d", &q.x, &q.y, &q.t) != 3) return 0;
        bool found = false;
        for (int a = 0; a < n && !found; a++) for (int b = a + 1; b < n && !found; b++) if (p[a].t == 0 && p[b].t == 0)
            for (int c = 0; c < n && !found; c++) for (int d = c + 1; d < n && !found; d++) if (p[c].t == 1 && p[d].t == 1)
                if (inter(p[a], p[b], p[c], p[d])) found = true;
        puts(found ? "YES" : "NO");
    }
    return 0;
}
