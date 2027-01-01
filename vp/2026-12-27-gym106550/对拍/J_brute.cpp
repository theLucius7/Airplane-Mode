// Gym 106550 J 暴力：搜索所有买牌顺序；每次买牌前要拿几回合筹码，用记忆化搜索算，不用任何公式。
// 只用于 n <= 10、每种筹码需求 <= 8 的小数据
#include <bits/stdc++.h>
using namespace std;
typedef long long ll;
int n, col[20];
int p[20][5];
map<array<int, 5>, int> memo;
// 凑齐需求 v 最少拿几回合
int take(array<int, 5> v) {
    sort(v.begin(), v.end());
    if (v[4] == 0) return 0;
    auto it = memo.find(v);
    if (it != memo.end()) return it->second;
    int best = INT_MAX;
    for (int c = 0; c < 5; c++) if (v[c] > 0) { // 拿 2 个同色的
        auto w = v;
        w[c] = max(0, w[c] - 2);
        best = min(best, 1 + take(w));
    }
    for (int m = 0; m < 32; m++) if (__builtin_popcount(m) == 3) { // 拿 3 个不同色的
        auto w = v;
        bool changed = false;
        for (int c = 0; c < 5; c++) if (m >> c & 1) if (w[c] > 0) w[c]--, changed = true;
        if (changed) best = min(best, 1 + take(w));
    }
    return memo[v] = best;
}
ll best = LLONG_MAX;
void dfs(vector<int> table, int next, array<int, 5> d, ll turns) {
    if (next > n) { best = min(best, turns); return; } // 牌堆空了
    for (size_t w = 0; w < table.size(); w++) {
        int x = table[w];
        array<int, 5> need;
        for (int c = 0; c < 5; c++) need[c] = max(0, p[x][c] - d[c]);
        auto t2 = table;
        t2.erase(t2.begin() + w);
        t2.push_back(next);
        auto d2 = d;
        d2[col[x]]++;
        dfs(t2, next + 1, d2, turns + take(need) + 1);
    }
}
int main(int argc, char **argv) {
    if (argc == 7 && string(argv[1]) == "take") { // 只算一个需求向量：./J_brute take 7 1 1 1 1
        array<int, 5> v;
        for (int c = 0; c < 5; c++) v[c] = atoi(argv[c + 2]);
        printf("%d\n", take(v));
        return 0;
    }
    if (scanf("%d", &n) != 1) return 0;
    for (int i = 1; i <= n; i++) {
        if (scanf("%d", &col[i]) != 1) return 0;
        col[i]--;
        for (int c = 0; c < 5; c++) if (scanf("%d", &p[i][c]) != 1) return 0;
    }
    dfs({1, 2, 3, 4}, 5, {0, 0, 0, 0, 0}, 0);
    printf("%lld\n", best);
    return 0;
}
