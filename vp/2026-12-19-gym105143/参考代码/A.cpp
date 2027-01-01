// 【剧透】A. 摇啊摇 (Shaking Trees)
// 第一问: 答案是树的深度 d (根的深度为 1)。
// 第二问: 一步操作“不浪费” <=> 被选的点是它当前所在的树中该深度上唯一的点,
//         于是只会选某条最长链上的点; 在这条链上做区间 DP。
// 复杂度: O(n + d^4), 实际状态数 C(d+2,3)、转移数 C(d+3,4) (d = 100 时约 442 万)。
#include <bits/stdc++.h>
using namespace std;

const int MOD = 1'000'000'007;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    int n;
    cin >> n;
    vector<vector<int>> adj(n + 1);
    for (int i = 1; i < n; i++) {
        int u, v;
        cin >> u >> v;
        adj[u].push_back(v);
        adj[v].push_back(u);
    }

    // BFS 定父亲, 再按 BFS 序倒推每个点的高度 h[v] (叶子为 1)
    vector<int> par(n + 1, 0), order = {1}, h(n + 1, 1);
    for (int k = 0; k < (int)order.size(); k++) {
        int u = order[k];
        for (int v : adj[u])
            if (v != par[u]) {
                par[v] = u;
                order.push_back(v);
            }
    }
    for (int k = n - 1; k >= 1; k--) {
        int v = order[k];
        h[par[v]] = max(h[par[v]], h[v] + 1);
    }
    int d = h[1];

    // 任取一条最长链 c_1 (根), c_2, ..., c_d。
    // s_j = c_j 的“旁枝” (不在链上的儿子的子树) 的最大高度, 没有旁枝则为 0;
    // reach[j] = j + s_j: 初始时 c_j 的旁枝最深伸到第 reach[j] 层。
    vector<int> reach(d + 1, 0);
    for (int j = 1, u = 1; j <= d; j++) {
        int nxt = 0, s = 0;
        for (int v : adj[u]) {
            if (v == par[u]) continue;
            if (nxt == 0 && h[v] == h[u] - 1) nxt = v;   // 链的下一个点
            else s = max(s, h[v]);                       // 其余儿子都是旁枝
        }
        reach[j] = j + s;
        u = nxt;
    }

    vector<vector<int>> C(d + 1, vector<int>(d + 1, 0));
    for (int i = 0; i <= d; i++) {
        C[i][0] = 1;
        for (int j = 1; j <= i; j++) C[i][j] = (C[i - 1][j - 1] + C[i - 1][j]) % MOD;
    }

    // 最优方案进行到任意时刻, 森林里的每棵树都形如 T(a, b, t):
    //   根是 c_a, 含链上的 c_a..c_b, 树高恰为 b-a+1 (c_b 是叶子);
    //   其中每个 c_j 的旁枝都恰好被删了 t 轮叶子, 高度变为 max(s_j - t, 0)。
    //   t = 到目前为止, 对 c_a 自己以及当时还连着它的链上祖先操作过的总次数。
    // f[t][a][b] = 只用不浪费的操作把 T(a, b, t) 删光的序列数 (长度必为 b-a+1);
    // 空区间 f[t][a][a-1] = 1, 只需要 b + t <= d 的状态, 答案是 f[0][1][d]。
    // (数组里也会算到一些实际不会出现的 (a, b, t), 它们不会被真正出现的状态用到。)
    //
    // 枚举第一步选 c_i (a <= i <= b)。它可选 <=> 上方的旁枝都够不到它那一层:
    //   对所有 a <= j < i 有 s_j - t < i - j   <=>   max_{a<=j<i} reach[j] - t < i。
    // 选完后分成互不影响的两棵树:
    //   上半 T(a, i-1, t),   还要 i-a 步;
    //   下半 T(i, b-1, t+1), 还要 b-i 步 (叶子 c_b 被删, 旁枝又少一轮)。
    // 两边剩下的 b-a 步可以任意穿插, 乘 C(b-a, i-a)。
    int D = d + 2;
    vector<int> f((size_t)D * D * D, 0);
    auto at = [&](int t, int a, int b) -> int& { return f[((size_t)t * D + a) * D + b]; };
    for (int t = 0; t <= d; t++)
        for (int a = 1; a <= d + 1; a++) at(t, a, a - 1) = 1;
    for (int len = 1; len <= d; len++)
        for (int t = 0; t + len <= d; t++)
            for (int a = 1, b = len; b + t <= d; a++, b++) {
                long long sum = 0;
                int mx = 0;                              // max reach[j], a <= j < i
                for (int i = a; i <= b; i++) {
                    if (i > a) mx = max(mx, reach[i - 1]);
                    if (mx - t >= i) continue;           // c_i 那一层还有旁枝上的点
                    long long ways = (long long)at(t, a, i - 1) * at(t + 1, i, b - 1) % MOD;
                    sum += ways * C[len - 1][i - a] % MOD;
                }
                at(t, a, b) = sum % MOD;
            }

    cout << d << ' ' << at(0, 1, d) << '\n';
    return 0;
}
