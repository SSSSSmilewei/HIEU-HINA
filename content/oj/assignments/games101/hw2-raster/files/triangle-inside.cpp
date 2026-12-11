// GAMES101 作业 2 第 1 题：三角形内外测试（叉积）。
// 补全 inside_triangle；main 已把输入输出写好。
#include <iostream>
using namespace std;

// 点 (px, py) 是否在三角形内（含边界）。判定：三条边的叉积 z 分量同号
//（全部 >= -1e-9 或全部 <= 1e-9 都算内部；顶点顺时针、逆时针都能判）。
bool inside_triangle(double ax, double ay, double bx, double by, double cx, double cy, double px, double py) {
    (void)ax; (void)ay; (void)bx; (void)by; (void)cx; (void)cy; (void)px; (void)py;
    return false; // TODO: 替换成真正的判定
}

int main() {
    int m;
    cin >> m;
    while (m--) {
        double ax, ay, bx, by, cx, cy;
        cin >> ax >> ay >> bx >> by >> cx >> cy;
        int q;
        cin >> q;
        while (q--) {
            double px, py;
            cin >> px >> py;
            cout << (inside_triangle(ax, ay, bx, by, cx, cy, px, py) ? 1 : 0) << "\n";
        }
    }
    return 0;
}
