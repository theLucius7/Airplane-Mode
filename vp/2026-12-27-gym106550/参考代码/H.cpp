// 【剧透】Gym 106550 H 金银岛 · 参考实现（和暴力对拍过，没有在 Codeforces 上交过）
//
// 硬币先都留着，怪兽来了再从之前出现、还没用的硬币里挑，最后剩下的全部换钱。
// 浪费只来自溢出（用金币时伤害超过血量）。不溢出时先用金币，银币更灵活，留着。
// 金币再用一枚就溢出时，默认用银币补零头 r，并记一次反悔机会 (r, 时间)：
// 以后可以拿一枚比这个时间更早出现、现在还没用的金币，把那 r 枚银币换回来。
// 银币不够时才反悔：选 r 最大的、前面还有金币的机会，配上比它早的金币里最晚的一枚。
// 平时用金币也从最晚的用起，早的金币能配的机会更多。
#include <bits/stdc++.h>
using namespace std;
typedef long long ll;

int main() {
    int T;
    if (scanf("%d", &T) != 1) return 0;
    while (T--) {
        int n;
        ll k;
        if (scanf("%d %lld", &n, &k) != 2) return 0;
        map<int, ll> gold;                 // 出现时间 -> 这一批还没用的金币数
        ll G = 0, S = 0;                   // 没用的金币总数、银币数
        priority_queue<pair<ll, int>> opp; // 反悔机会 (零头, 时间)
        bool dead = false;
        for (int t = 0; t < n; t++) {
            int o;
            ll x;
            if (scanf("%d %lld", &o, &x) != 2) return 0;
            if (dead) continue;
            if (o == 1) { gold[t] += x; G += x; continue; }
            if (o == 2) { S += x; continue; }
            if (G * k <= x) { // 金币全用上也不溢出：全用，剩下的用银币补，不够就活不了
                S -= x - G * k;
                gold.clear();
                G = 0;
                if (S < 0) dead = true;
                continue;
            }
            ll g = x / k, r = x - g * k; // 用 g 枚最晚的金币，还差 r
            G -= g;
            while (g > 0) {
                auto it = prev(gold.end());
                ll use = min(g, it->second);
                it->second -= use;
                g -= use;
                if (it->second == 0) gold.erase(it);
            }
            if (r == 0) continue;
            S -= r;
            opp.push({r, t});
            if (S >= 0) continue;
            while (true) { // 银币不够，反悔一次。刚放进去的这次机会前面一定有金币，所以不会取空
                auto [val, when] = opp.top();
                opp.pop();
                auto it = gold.lower_bound(when);
                if (it == gold.begin()) continue; // 它前面已经没有金币了，以后也不会有
                --it;
                if (--it->second == 0) gold.erase(it);
                G--;
                S += val; // val >= r，所以补回来以后银币不再是负的
                break;
            }
        }
        if (dead) puts("-1");
        else printf("%lld\n", G * k + S);
    }
    return 0;
}
