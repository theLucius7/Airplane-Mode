// Gym 106550 B 暴力：枚举 a <= b，a * b <= x。每个 x 约 x ln x / 2 次，只用于小数据（x 到几万）
#include <bits/stdc++.h>
using namespace std;
int main() {
    int T;
    if (scanf("%d", &T) != 1) return 0;
    while (T--) {
        long long x;
        if (scanf("%lld", &x) != 1) return 0;
        long long best = x; // a = b = 0, c = x
        for (long long a = 1; a * a <= x; a++)
            for (long long b = a; a * b <= x; b++) {
                long long c = x - a * b;
                best = min(best, max({a, b, c}) - min({a, b, c}));
            }
        printf("%lld\n", best);
    }
    return 0;
}
