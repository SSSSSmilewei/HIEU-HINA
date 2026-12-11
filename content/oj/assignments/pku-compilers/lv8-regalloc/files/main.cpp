#include <iostream>
#include <vector>
struct Iv { int id, start, end; };
int main() {
    int k, n;
    if (!(std::cin >> k >> n)) return 0;
    std::vector<Iv> a(n);
    for (auto& x : a) std::cin >> x.id >> x.start >> x.end;
    // TODO: 线性扫描：到期释放、最小空闲寄存器、踢结束最晚者或自己 spill。
    for (auto& x : a) std::cout << x.id << " -> TODO\n";
    return 0;
}
