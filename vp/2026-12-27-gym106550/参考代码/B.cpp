// 【剧透】Gym 106550 B 梦中星河 · 参考实现（和暴力对拍过，没有在 Codeforces 上交过）
//
// 设 a <= b。三个数都落在一个宽度为 D 的窗口里时，b <= a + D，c <= a + D，
// 所以 x = ab + c <= (a + 1)(a + D)：a 不能比 sqrt(x) 小太多。
// 固定 a 以后，c = x - ab 每次减少 a：c >= b 时极差是 c - a，b 越大越好；之后 b 越大越差。
// 所以只用试转折点两侧的两个 b。a 从 floor(sqrt(x)) 往下枚举，用上面的不等式停下。
// x <= 1e9 时每组最多枚举 178 个 a。
#include <bits/stdc++.h>
using namespace std;
typedef long long ll;

ll solve(ll x) {
    if (x == 0) return 0;
    ll s = (ll)sqrtl((long double)x);
    while (s * s > x) s--;
    while ((s + 1) * (s + 1) <= x) s++;
    ll best = x; // a = b = 0, c = x
    for (ll a = s; a >= 1; a--) {
        if ((a + 1) * (a + best - 1) < x) break; // 这个 a 和更小的 a 都不可能做到比 best 更好
        ll b0 = max(a, x / (a + 1));             // 满足 c >= b 的最大的 b
        for (ll b = b0; b <= b0 + 1; b++) {
            ll c = x - a * b;
            if (c < 0) break;
            best = min(best, max(b, c) - min(a, c));
        }
    }
    return best;
}

int main() {
    int T;
    if (scanf("%d", &T) != 1) return 0;
    while (T--) {
        ll x;
        if (scanf("%lld", &x) != 1) return 0;
        printf("%lld\n", solve(x));
    }
    return 0;
}
