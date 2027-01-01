// 【剧透】A Toxel 与独一无二的序列    约 O(n * 2^(n/2)) 个状态
// 被改过的格子等于万能牌, 所以只看每个位置"第一次被改"在哪次操作:
//   同一次操作里第一次被改的位置值两两不同, 它们之间的空隙要先改完.
// g[l][r] = 把 a[l..r] 全部改掉的最少次数.
// 链: 从左到右选一串值两两不同的位置, 代价 = 各空隙的 g 之和.
//   g[l][r] = min(拆成两段, 1 + 以 l 开头 r 结尾的链的最小代价)
//   答案     = 以两个哨兵为首尾的链的最小代价 (链 = 始终没被改过的位置)
// 压缩: 站在切点 p, 只需要记"左边出现过、右边还会出现"的值有没有用过, 至多 n/2 个.
#include <bits/stdc++.h>
using namespace std;

int n, a[45], g[45][45];

int chain(int l, bool last) {            // 以 l 为链首; last = true 时返回整题答案
    static vector<unsigned char> F[45];  // F[p][mask]: 链尾是 p 的最小代价
    static int id[45][45], cnt[45], to[20], A[1 << 10], B[1 << 10];
    for (int p = l; p <= n + 1; p++) {   // id[p][v]: 值 v 在切点 p 的掩码里是第几位
        fill(id[p], id[p] + n + 2, -1);
        cnt[p] = 0;
        for (int i = p + 1; i <= n + 1; i++) {
            int v = a[i];
            if (id[p][v] < 0 && find(a + l, a + p + 1, v) != a + p + 1) id[p][v] = cnt[p]++;
        }
        F[p].assign(1u << cnt[p], 255);
    }
    auto bit = [&](int p, int v) { return id[p][v] >= 0 ? 1 << id[p][v] : 0; };
    F[l][bit(l, a[l])] = 0;
    for (int p = l; p <= n + 1; p++) {
        int best = *min_element(F[p].begin(), F[p].end());
        if (p == n + 1) return best;
        if (!last) {
            g[l][p] = best + 1;
            for (int k = l; k < p; k++) g[l][p] = min(g[l][p], g[l][k] + g[k + 1][p]);
        }
        int lo = min(cnt[p], 10), hi = cnt[p] - lo;
        for (int q = p + 1; q <= n + last; q++) {        // 链的下一个位置是 q
            for (int v = 0; v <= n + 1; v++) if (id[p][v] >= 0) to[id[p][v]] = bit(q, v);
            for (int m = 1; m < (1 << lo); m++) A[m] = A[m & (m - 1)] | to[__builtin_ctz(m)];
            for (int m = 1; m < (1 << hi); m++) B[m] = B[m & (m - 1)] | to[lo + __builtin_ctz(m)];
            int ban = bit(p, a[q]), add = bit(q, a[q]), w = p + 1 <= q - 1 ? g[p + 1][q - 1] : 0;
            for (int m = 0; m < (1 << cnt[p]); m++) {
                if (F[p][m] == 255 || (m & ban)) continue;
                auto &y = F[q][A[m & ((1 << lo) - 1)] | B[m >> lo] | add];
                y = min<int>(y, F[p][m] + w);
            }
        }
    }
    return 0;
}

int main() {
    int T;
    scanf("%d", &T);
    while (T--) {
        scanf("%d", &n);
        for (int i = 1; i <= n; i++) scanf("%d", &a[i]);
        a[0] = 0, a[n + 1] = n + 1;      // 两个独一无二的哨兵
        for (int l = n; l >= 1; l--) chain(l, false);
        printf("%d\n", chain(0, true));
    }
}
