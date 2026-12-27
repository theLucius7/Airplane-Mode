#include <bits/stdc++.h>

int main() {
    int n;
    if (!(std::cin >> n)) return 1;
    long long sum = 0, x;
    for (int i = 0; i < n; ++i) {
        if (!(std::cin >> x)) return 1;
        sum += x;
    }
    std::cout << sum << '\n';
}
