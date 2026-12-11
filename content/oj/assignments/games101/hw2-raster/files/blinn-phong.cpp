// GAMES101 作业 2 第 3 题：Blinn-Phong 着色。
// 补全 blinn_phong；main 已把输入输出写好。判题按 1e-4 容差比较浮点数。
#include <cmath>
#include <cstdio>
#include <iostream>
using namespace std;

// 输入都是单位向量与标量参数；输出三个通道的亮度：
//   L_c = ka_c * ia + kd_c * I * max(0, n·l) + ks_c * I * max(0, n·h)^p
//   h 为半程向量 = (l + v) / |l + v|；不考虑距离衰减。
void blinn_phong(double nx, double ny, double nz,
                 double lx, double ly, double lz,
                 double vx, double vy, double vz,
                 double p, double I, double ia,
                 double kdr, double kdg, double kdb,
                 double ksr, double ksg, double ksb,
                 double kar, double kag, double kab,
                 double& r, double& g, double& b) {
    (void)nx; (void)ny; (void)nz; (void)lx; (void)ly; (void)lz; (void)vx; (void)vy; (void)vz;
    (void)p; (void)I; (void)ia; (void)kdr; (void)kdg; (void)kdb; (void)ksr; (void)ksg; (void)ksb; (void)kar; (void)kag; (void)kab;
    r = g = b = 0.0; // TODO: 替换成真正的着色结果
}

int main() {
    int m;
    cin >> m;
    while (m--) {
        double nx, ny, nz, lx, ly, lz, vx, vy, vz, p, I, ia;
        double kdr, kdg, kdb, ksr, ksg, ksb, kar, kag, kab;
        cin >> nx >> ny >> nz >> lx >> ly >> lz >> vx >> vy >> vz >> p >> I >> ia;
        cin >> kdr >> kdg >> kdb >> ksr >> ksg >> ksb >> kar >> kag >> kab;
        double r, g, b;
        blinn_phong(nx, ny, nz, lx, ly, lz, vx, vy, vz, p, I, ia, kdr, kdg, kdb, ksr, ksg, ksb, kar, kag, kab, r, g, b);
        printf("%.4f %.4f %.4f\n", r, g, b);
    }
    return 0;
}
