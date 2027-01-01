// M 暴力：搜索所有能到达的多重集，取降序排列后字典序最大的（只用于小数据对拍）
#include <bits/stdc++.h>
using namespace std;
set<vector<long long>> seen;
vector<long long> best;
void go(vector<long long> v) {                 // v 始终保持降序
    if (!seen.insert(v).second) return;
    if (v > best) best = v;
    int m = v.size();
    for (int i = 0; i < m; i++) for (int j = i + 1; j < m; j++) if (v[i] - v[j] == 1) {
        vector<long long> u;
        for (int t = 0; t < m; t++) if (t != i && t != j) u.push_back(v[t]);
        u.push_back(v[i] + v[j]);
        sort(u.begin(), u.end(), greater<long long>());
        go(u);
    }
}
int main() {
    int n;
    cin >> n;
    vector<long long> a(n);
    for (auto &x : a) cin >> x;
    sort(a.begin(), a.end(), greater<long long>());
    best = a;
    go(a);
    cout << best.size() << "\n";
    for (auto x : best) cout << x << " ";
    cout << "\n";
}
