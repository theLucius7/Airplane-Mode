# 仓库里的代码怎么写

这个仓库里由 AI 写的代码，全部按 Lucius7 的写法来：复盘里的暴力、数据生成器、参考解，还有 `tools/` 里的脚本。读的人是 Lucius7，写成 Lucius7 自己会写的样子，才看得快、改得动。

两位队友的写法不要模仿，那是用来认人的，见 [attribution.md](attribution.md)。

## C++

Lucius7 的板子在 [cp-templates/Lucius7/](../cp-templates/Lucius7/)，起手文件是 [cph.cpp](../cp-templates/Lucius7/cph.cpp)。新文件从它开始，写出来是这样：

```cpp
#include <bits/stdc++.h>

#define int long long

using i64 = long long;
using u64 = unsigned long long;

void solve() {
    int n;
    std::cin >> n;

    std::vector<int> a(n);
    for (int i = 0; i < n; i++) {
        std::cin >> a[i];
    }

    std::cout << std::accumulate(a.begin(), a.end(), 0LL) << "\n";
}

signed main() {
    std::ios::sync_with_stdio(false);
    std::cin.tie(nullptr);

    int t = 1;
    std::cin >> t;
    while (t--) {
        solve();
    }

    return 0;
}
```

- 不写 `using namespace std`，全程 `std::`。
- `#define int long long` 配 `signed main()`。逻辑写在 `solve()` 里；单组数据时把 `std::cin >> t;` 注释掉，不删。
- 4 个空格缩进。大括号不换行，单行的分支和循环也加大括号。关键字后面和运算符两边留空格。
- 下标从 0 开始，循环写 `for (int i = 0; i < n; i++)`。
- 换行用 `"\n"`。只有交互题用 `std::endl`。
- 二分用 `lo`、`hi`：`while (lo < hi) { int m = (lo + hi) >> 1; ... }`。
- 局部函数写 lambda：`auto ask = [&](int i, int j) { ... };`。递归的写 `auto dfs = [&](this auto &&self, int x, int fa) -> void { ... };`，里面用 `self(y, x)` 往下走。
- 用到数据结构和常见算法，先拿板子里现成的（`DSU`、`Fenwick`、`LazySegmentTree`、`HLD`、`SCC`、`Comb` 这些），不另写一套。板子是原样收录的，有的是要补上下文的片段，没有逐个验证过：拿来用先编译，参考解照样要和暴力对拍。
- 板子里没有的自己写，写法照板子：结构体名大写开头、带 `init(n)`，模板写 `template<class T>`，科学计数法的 `E` 大写（`1E12`、`1E-7`）。
- 变量声明时就初始化。乘法每乘一次取一次模。无穷大取 `1E18` 那一档，别取 `1E9`。这三条是前几场被拒换来的。
- 语言标准是 C++23（提交时选的是 GCC 14）。重编和对拍用 `g++ -std=gnu++23 -O2 -Wall -Wextra`，警告要看。CPH 的编译参数也要换成这一套：12-15 查到的是 `-O0`、没开警告，换没换还没确认。

参考解和暴力放进仓库时，文件名写清题号和用途，比如 `B_brute.cpp`、`B_gen.py`；会剧透的在文件开头注明。

## Python

`tools/` 里的脚本只用标准库，Python 3.9 起能跑。格式跟现有脚本一样，是 black 排出来的，行宽 100：改完跑一遍 `black -l 100 tools/`。面向队伍的输出和报错写中文，说清下一步该做什么。不回显密钥、签名链接和异常里的请求参数。

## 文字

写给三个人看的东西：中文，短句，先结论后证据。人名只写账号。更细的要求在 [playbook/report.md](../playbook/report.md) 的“写法”。
