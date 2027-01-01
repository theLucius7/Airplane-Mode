// 【剧透】Gym 106550 E 高维几何 · 参考实现（用本地交互器验过，没有在 Codeforces 上交过）
//
// 一个集合和它的补集各问一次，两次回答加起来 = m + 被这个划分切开的边数。
// 点编号 0 .. N - 1。对每个非零掩码 mask，按 popcount(v & mask) 的奇偶把点分成两半。
// 两个不同的点恰好被 N / 2 个掩码分到两边，所以全部回答的和是 (N - 1) m + (N / 2) m。
// 一共 2N - 2 次询问。
#include <bits/stdc++.h>
using namespace std;
typedef long long ll;

int main() {
    int n;
    if (scanf("%d", &n) != 1) return 0;
    int N = 1 << n;
    ll total = 0;
    for (int mask = 1; mask < N; mask++)
        for (int side = 0; side < 2; side++) {
            string s(N, '0');
            for (int v = 0; v < N; v++)
                if (__builtin_parity(v & mask) == side) s[v] = '1';
            printf("? %s\n", s.c_str());
            fflush(stdout);
            ll d;
            if (scanf("%lld", &d) != 1) return 0;
            total += d;
        }
    printf("! %lld\n", 2 * total / (3LL * N - 2));
    fflush(stdout);
    return 0;
}
