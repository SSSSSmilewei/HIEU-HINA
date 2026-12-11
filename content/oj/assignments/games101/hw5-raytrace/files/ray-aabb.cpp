// GAMES101 作业 5 第 2 题：光线与轴对齐包围盒（AABB）求交。
// 补全 intersect_aabb；main 已把输入输出写好。判题按 1e-4 容差比较浮点数。
#include <cmath>
#include <cstdio>
#include <iostream>
using namespace std;

// slab 法：逐轴算进出的 t 区间，取交集。命中条件与容差见题面。
bool intersect_aabb(double ox, double oy, double oz, double dx, double dy, double dz,
                    double ax, double ay, double az, double bx, double by, double bz,
                    double& tEnter, double& tExit) {
    (void)ox; (void)oy; (void)oz; (void)dx; (void)dy; (void)dz;
    (void)ax; (void)ay; (void)az; (void)bx; (void)by; (void)bz;
    tEnter = 0.0;
    tExit = 0.0; // TODO: 替换成 slab 法的真正结果
    return false;
}

int main() {
    int m;
    cin >> m;
    while (m--) {
        double ox, oy, oz, dx, dy, dz, ax, ay, az, bx, by, bz;
        cin >> ox >> oy >> oz >> dx >> dy >> dz >> ax >> ay >> az >> bx >> by >> bz;
        double tEnter, tExit;
        if (intersect_aabb(ox, oy, oz, dx, dy, dz, ax, ay, az, bx, by, bz, tEnter, tExit))
            printf("hit %.4f %.4f\n", tEnter, tExit);
        else
            cout << "miss\n";
    }
    return 0;
}
