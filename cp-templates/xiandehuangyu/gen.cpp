#include <bits/stdc++.h>
using namespace std;

using ll = long long;
mt19937_64 rng(chrono::steady_clock::now().time_since_epoch().count());

ll rnd(ll l, ll r) {
    return uniform_int_distribution<ll>(l, r)(rng);
}

struct Edge {
    int u, v;
    ll w;
};

// 1. 生成树（mode: 0 随机, 1 链, 2 菊花, 3 偏二叉树）
vector<Edge> gen_tree(int n, ll w_min = 1, ll w_max = 100, int mode = 0) {
    vector<int> p(n + 1);
    iota(p.begin(), p.end(), 0);
    shuffle(p.begin() + 1, p.end(), rng);

    vector<Edge> edges;
    for (int i = 2; i <= n; i++) {
        int fa = 1;
        if (mode == 0) fa = rnd(1, i - 1);          // 随机树
        else if (mode == 1) fa = i - 1;              // 链
        else if (mode == 2) fa = 1;                  // 菊花
        else if (mode == 3) fa = rnd(max(1, i / 2), i - 1); // 偏深/类二叉树

        int u = p[fa], v = p[i];
        if (rnd(0, 1)) swap(u, v);
        edges.push_back({u, v, rnd(w_min, w_max)});
    }
    shuffle(edges.begin(), edges.end(), rng);
    return edges;
}

// 2. 生成图（无向/有向、可设连通、去重边、禁自环）
vector<Edge> gen_graph(
    int n, int m,
    bool directed = false,
    bool connected = true,
    bool allow_self_loop = false,
    bool allow_multi_edge = false,
    bool dag = false,
    ll w_min = 1, ll w_max = 100
) {
    vector<Edge> edges;
    set<pair<int, int>> used;

    auto norm = [&](int u, int v) -> pair<int, int> {
        if (!directed && u > v) swap(u, v);
        return {u, v};
    };

    auto add_edge = [&](int u, int v) -> bool {
        if (!allow_self_loop && u == v) return false;
        if (directed && dag && u > v) swap(u, v);
        auto key = norm(u, v);
        if (!allow_multi_edge && used.count(key)) return false;
        if (!allow_multi_edge) used.insert(key);
        edges.push_back({u, v, rnd(w_min, w_max)});
        return true;
    };

    vector<int> id(n + 1);
    iota(id.begin(), id.end(), 0);
    if (!dag) shuffle(id.begin() + 1, id.end(), rng);

    // 先用生成树保证连通（注意 m >= n - 1 时才有效）
    if (connected && n > 1) {
        int limit = min(m, n - 1);
        for (int i = 2; i <= limit + 1; i++) {
            int fa = rnd(1, i - 1);
            int u = id[fa], v = id[i];
            if (!directed && rnd(0, 1)) swap(u, v);
            add_edge(u, v);
        }
    }

    // 补齐剩余边；若去重下已达上限则提前停止
    int guard = 0;
    while ((int)edges.size() < m && guard < m * 20 + 1000) {
        guard++;
        int u = (int)rnd(1, n);
        int v = (int)rnd(1, n);
        if (directed && dag) {
            u = (int)rnd(1, n - 1);
            v = (int)rnd(u + 1, n);
        }
        add_edge(u, v);
    }

    shuffle(edges.begin(), edges.end(), rng);
    return edges;
}

void solve() {
    int n = (int)rnd(2, 10);
    int max_m = n * (n - 1) / 2;
    int m = (int)rnd(n - 1, min(max_m, n * 2)); // 简单连通无向图建议控制 m 上限

    // 切模式：0=树, 1=连通简单无向图, 2=DAG
    int type = (int)rnd(0, 2);
    vector<Edge> edges;
    if (type == 0) {
        edges = gen_tree(n, 1, 100, (int)rnd(0, 3));
        m = (int)edges.size();
    } else if (type == 1) {
        edges = gen_graph(n, m, false, true, false, false, false, 1, 100);
        m = (int)edges.size();
    } else {
        edges = gen_graph(n, m, true, false, false, false, true, 1, 100);
        m = (int)edges.size();
    }

    cout << n << ' ' << m << '\n';
    for (auto &e : edges) {
        cout << e.u << ' ' << e.v << ' ' << e.w << '\n';
    }
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    solve();
    return 0;
}

