// 【剧透】L Astral Decay    O(n log n + n * 凸包点数)
// 固定 A 后, AB·AC 对 B、对 C 都是线性的, 所以 B、C 取凸包顶点就够.
// B 沿凸包转一圈时, 最优的 C 也只朝一个方向走: 双指针.
#include <bits/stdc++.h>
using namespace std;
using ll = long long;
struct P {
    ll x, y;
    bool operator<(const P &o) const { return x != o.x ? x < o.x : y < o.y; }
    bool operator==(const P &o) const { return x == o.x && y == o.y; }
};
P operator-(P a, P b) { return {a.x - b.x, a.y - b.y}; }
ll dot(P a, P b) { return a.x * b.x + a.y * b.y; }       // 最大 8e18, long long 刚好放下
ll cross(P a, P b) { return a.x * b.y - a.y * b.x; }

int main() {
    int n;
    scanf("%d", &n);
    vector<P> p(n), h;
    for (auto &q : p) scanf("%lld %lld", &q.x, &q.y);
    sort(p.begin(), p.end());
    if (n == 1) h = p;
    else {                                               // 逆时针凸包, 去掉共线点
        h.resize(2 * n);
        int k = 0;
        for (int i = 0; i < n; i++) {
            while (k >= 2 && cross(h[k - 1] - h[k - 2], p[i] - h[k - 2]) <= 0) k--;
            h[k++] = p[i];
        }
        for (int i = n - 2, t = k + 1; i >= 0; i--) {
            while (k >= t && cross(h[k - 1] - h[k - 2], p[i] - h[k - 2]) <= 0) k--;
            h[k++] = p[i];
        }
        h.resize(k - 1);
    }
    int H = h.size();
    ll ans = 0;                                          // 取 B = A 就能得到 0
    for (auto &A : p) {
        int s = 0, j = -1;
        for (int i = 0; i < H; i++) if (h[i] == A) s = i + 1;   // A 在凸包上: 从下一个点开始转
        for (int t = 0; t < H; t++) {
            P B = h[(s + t) % H];
            if (B == A) continue;
            P u = B - A;
            if (j < 0) {                                 // 第一个 B: 直接扫一遍找最优 C
                j = 0;
                for (int i = 1; i < H; i++) if (dot(u, h[i] - h[j]) < 0) j = i;
            } else {                                     // 之后只往前走
                for (int c = 0; c < H && dot(u, h[(j + 1) % H] - h[j]) <= 0; c++) j = (j + 1) % H;
            }
            ans = min(ans, dot(u, h[j] - A));
        }
    }
    printf("%lld\n", ans);
}
