// 【剧透】I 有的兄弟，有的    O(n log n), 操作数约 1.5n
// 无解: b 里出现了 a 没有的值; 或者 a != b 但 b 的值两两不同.
#include <bits/stdc++.h>
using namespace std;

int main() {
    int T;
    scanf("%d", &T);
    while (T--) {
        int n;
        scanf("%d", &n);
        vector<int> a(n), b(n);
        for (auto &x : a) scanf("%d", &x);
        for (auto &x : b) scanf("%d", &x);
        vector<pair<int, int>> op;
        if (a != b) {
            map<int, int> first, hold;                   // hold[v] = 现在由哪个位置提供值 v
            int p = -1, q = -1;                          // b[p] == b[q] 的一对位置
            for (int i = 0; i < n; i++) {
                if (first.count(b[i])) p = first[b[i]], q = i;
                else first[b[i]] = i;
            }
            for (int i = 0; i < n; i++)                  // 优先选本来就不用动的位置
                if (first.count(a[i]) && (!hold.count(a[i]) || a[i] == b[i])) hold[a[i]] = i;
            if (q < 0 || hold.size() != first.size()) { puts("Kai!"); continue; }

            vector<char> done(n, 0), need(n, 0);
            for (auto &[v, i] : hold) need[i] = 1;
            auto copy = [&](int x, int y) {              // x 同化 y; 同阵营不用打
                if (a[x] != a[y]) op.push_back({x + 1, y + 1}), a[y] = a[x];
            };
            queue<int> Q;                                // 自己的值已经没人需要的位置
            auto work = [&] {
                while (!Q.empty()) {
                    int y = Q.front(); Q.pop();
                    int x = hold[b[y]];
                    copy(x, y);
                    done[y] = 1, hold[b[y]] = y;         // 以后由 y 提供这个值, x 就解放了
                    if (x != y && !done[x]) Q.push(x);
                }
            };
            for (int i = 0; i < n; i++) {
                if (!need[i]) Q.push(i);
                else if (a[i] == b[i]) done[i] = 1;
            }
            work();
            bool used = false;
            for (int i = 0; i < n; i++) if (!done[i]) {  // 剩下的都是纯环: 借 q 当临时变量
                copy(i, q), hold[a[i]] = q, used = true;
                Q.push(i), work();
            }
            if (used) copy(p, q);                        // 用 p 把 q 恢复回来
        }
        printf("Possible\n%d\n", (int)op.size());
        for (auto &[x, y] : op) printf("%d %d\n", x, y);
    }
}
