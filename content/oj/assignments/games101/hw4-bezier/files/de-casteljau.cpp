// GAMES101 作业 4：de Casteljau 递归求贝塞尔曲线上的点。
// 补全 bezier_point；main 已把输入输出写好。判题按 1e-4 容差比较浮点数。
#include <cstdio>
#include <iostream>
#include <vector>
using namespace std;

// n 个控制点 (xs[i], ys[i])、参数 t：反复「相邻两点按 t 插值」直到剩一个点。
void bezier_point(const vector<double>& xs, const vector<double>& ys, double t, double& ox, double& oy) {
    (void)xs; (void)ys; (void)t;
    ox = oy = 0.0; // TODO: 替换成 de Casteljau 递归的结果
}

int main() {
    int n, m;
    cin >> n >> m;
    vector<double> xs(n), ys(n);
    for (int i = 0; i < n; i++) cin >> xs[i] >> ys[i];
    while (m--) {
        double t;
        cin >> t;
        double ox, oy;
        bezier_point(xs, ys, t, ox, oy);
        printf("%.4f %.4f\n", ox, oy);
    }
    return 0;
}
