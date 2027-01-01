// 【剧透】F 幻形之路    O(nm)
// S = 起点不吃药能到的空地, T = 终点不吃药能到的空地.
// 吃药后什么格子都能走, 所以答案 = S 到 T 的最短步数 - 1 (最后一步落在空地上, 不需要药效).
#include <bits/stdc++.h>
using namespace std;

void solve() {
    int n, m;
    cin >> n >> m;
    vector<string> g(n);
    for (auto &r : g) cin >> r;
    const int d[5] = {1, 0, -1, 0, 1};
    auto flood = [&](int s) {                            // 只走空地, 返回到过的格子
        vector<int> q{s};
        vector<char> vis(n * m, 0);
        vis[s] = 1;
        for (size_t i = 0; i < q.size(); i++)
            for (int k = 0; k < 4; k++) {
                int x = q[i] / m + d[k], y = q[i] % m + d[k + 1];
                if (x < 0 || y < 0 || x >= n || y >= m) continue;
                if (g[x][y] == '#' || vis[x * m + y]) continue;
                vis[x * m + y] = 1;                      // 入队时就标记
                q.push_back(x * m + y);
            }
        return q;
    };
    vector<int> dis(n * m, -1), q = flood(0);
    vector<char> inT(n * m, 0);
    for (int v : flood(n * m - 1)) inT[v] = 1;
    if (inT[0]) { cout << 0 << '\n'; return; }
    for (int v : q) dis[v] = 0;                          // 多源 BFS: S 里的格子一起出发
    for (size_t i = 0; i < q.size(); i++)
        for (int k = 0; k < 4; k++) {
            int x = q[i] / m + d[k], y = q[i] % m + d[k + 1];
            if (x < 0 || y < 0 || x >= n || y >= m) continue;
            int v = x * m + y;
            if (dis[v] != -1) continue;
            dis[v] = dis[q[i]] + 1;
            if (inT[v]) { cout << dis[v] - 1 << '\n'; return; }
            q.push_back(v);
        }
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int T;
    cin >> T;
    while (T--) solve();
}
