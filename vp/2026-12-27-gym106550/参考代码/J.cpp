// 【剧透】Gym 106550 J 宝石商人 · 参考实现（和暴力对拍过，没有在 Codeforces 上交过）
//
// 兑换后筹码清空，所以每次兑换是独立的一段：凑齐这张牌要的筹码的最少回合数，再加兑换的 1 回合。
// 凑齐需求向量的最少回合数：设总和 S，最大 m1，第二大 m2，
//   max(ceil(S / 3), ceil((m1 + m2) / 2), ceil((S + m1) / 4))。
// 一共要买 n - 4 张。桌上永远是刚翻开的第 i 张和更早的三张 j > k > l，
// 已经买走的就是前 i 张里不在桌上的，折扣用颜色前缀和算。
// f[i][j][k][l]：状态数 C(n, 4)，约 390 万，每个状态 4 个转移。
#include <bits/stdc++.h>
using namespace std;
typedef long long ll;
const ll INF = LLONG_MAX / 4;

int n, col[105];
ll p[105][5];
int cnt[105][5]; // 前 i 张牌里各颜色的张数

// 已买的各颜色张数是 d，买第 x 张牌要几回合（含兑换那一回合）
ll cost(int x, const int *d) {
    ll S = 0, m1 = 0, m2 = 0;
    for (int c = 0; c < 5; c++) {
        ll v = max(0LL, p[x][c] - d[c]);
        S += v;
        if (v > m1) m2 = m1, m1 = v;
        else if (v > m2) m2 = v;
    }
    return max({(S + 2) / 3, (m1 + m2 + 1) / 2, (S + m1 + 3) / 4}) + 1;
}

int main() {
    if (scanf("%d", &n) != 1) return 0;
    for (int i = 1; i <= n; i++) {
        if (scanf("%d", &col[i]) != 1) return 0;
        col[i]--;
        for (int c = 0; c < 5; c++) if (scanf("%lld", &p[i][c]) != 1) return 0;
        for (int c = 0; c < 5; c++) cnt[i][c] = cnt[i - 1][c] + (col[i] == c);
    }
    // cur[j][k][l]：已翻开前 i 张、桌上是 i, j, k, l 时的最少回合数
    vector<vector<vector<ll>>> cur(n + 1, vector<vector<ll>>(n + 1, vector<ll>(n + 1, INF))), nxt = cur;
    cur[3][2][1] = 0;
    for (int i = 4; i < n; i++) {
        for (int j = 1; j <= i; j++) for (int k = 1; k < j; k++) for (int l = 1; l < k; l++) nxt[j][k][l] = INF;
        for (int j = 3; j < i; j++) for (int k = 2; k < j; k++) for (int l = 1; l < k; l++) {
            ll f = cur[j][k][l];
            if (f >= INF) continue;
            int d[5];
            for (int c = 0; c < 5; c++) d[c] = cnt[i][c];
            d[col[i]]--; d[col[j]]--; d[col[k]]--; d[col[l]]--;
            // 买掉一张，第 i + 1 张补上来
            nxt[j][k][l] = min(nxt[j][k][l], f + cost(i, d));
            nxt[i][k][l] = min(nxt[i][k][l], f + cost(j, d));
            nxt[i][j][l] = min(nxt[i][j][l], f + cost(k, d));
            nxt[i][j][k] = min(nxt[i][j][k], f + cost(l, d));
        }
        swap(cur, nxt);
    }
    ll ans = INF;
    for (int j = 1; j < n; j++) for (int k = 1; k < j; k++) for (int l = 1; l < k; l++) ans = min(ans, cur[j][k][l]);
    printf("%lld\n", ans);
    return 0;
}
