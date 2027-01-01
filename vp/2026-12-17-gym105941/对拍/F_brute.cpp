// F 的暴力: 从小到大枚举 k, 搜状态 (x, y, 药效还剩几步). 慢, 但照着题面直译, 不容易错.
#include <bits/stdc++.h>
using namespace std;
int n, m;
vector<string> g;

bool ok(int k) {                          // r = k+1 表示还没喝药, 0..k 表示药效剩余步数
    set<array<int, 3>> vis;
    queue<array<int, 3>> q;
    auto push = [&](int x, int y, int r) { if (vis.insert({x, y, r}).second) q.push({x, y, r}); };
    push(0, 0, k + 1);
    const int d[5] = {1, 0, -1, 0, 1};
    while (!q.empty()) {
        auto [x, y, r] = q.front();
        q.pop();
        if (x == n - 1 && y == m - 1) return true;
        if (r == k + 1) push(x, y, k);    // 在这里喝药
        for (int i = 0; i < 4; i++) {
            int a = x + d[i], b = y + d[i + 1];
            if (a < 0 || b < 0 || a >= n || b >= m) continue;
            bool drunk = r >= 1 && r <= k;
            if (drunk) push(a, b, r - 1);
            else if (g[a][b] == '.') push(a, b, r);
        }
    }
    return false;
}

int main() {
    int T;
    cin >> T;
    while (T--) {
        cin >> n >> m;
        g.assign(n, "");
        for (auto &s : g) cin >> s;
        int k = 0;
        while (!ok(k)) k++;
        cout << k << '\n';
    }
}
