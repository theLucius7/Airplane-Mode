// A 题暴力：对每组数据做一次广搜，枚举从初始状态能到达的全部状态。
// 只适用于 n <= 20 左右的小数据，用来和正式代码对拍。
#include <bits/stdc++.h>

int main() {
    std::ios::sync_with_stdio(false);
    std::cin.tie(nullptr);

    int t;
    std::cin >> t;
    while (t--) {
        int n;
        std::string s, a, b;
        std::cin >> n >> s >> a >> b;

        auto enc = [&](const std::string &x) {
            int m = 0;
            for (int i = 0; i < n; i++) {
                m |= (x[i] - '0') << i;
            }
            return m;
        };
        int src = enc(a), dst = enc(b);

        std::vector<char> vis(1 << n);
        std::queue<int> q;
        q.push(src);
        vis[src] = 1;
        while (!q.empty()) {
            int u = q.front();
            q.pop();
            for (int i = 0; i + 1 < n; i++) {
                bool same = ((u >> i) & 1) == ((u >> (i + 1)) & 1);
                if (same == (s[i] == 'S')) {          // 这个开关现在能按
                    int v = u ^ (3 << i);             // 翻转第 i、i+1 盏灯
                    if (!vis[v]) {
                        vis[v] = 1;
                        q.push(v);
                    }
                }
            }
        }
        std::cout << (vis[dst] ? "YES" : "NO") << "\n";
    }

    return 0;
}
