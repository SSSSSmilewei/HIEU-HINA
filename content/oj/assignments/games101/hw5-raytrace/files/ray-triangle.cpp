// GAMES101 作业 5 第 1 题：Möller–Trumbore 光线-三角形求交。
// 补全 intersect；main 已把输入输出写好。判题按 1e-4 容差比较浮点数。
#include <cmath>
#include <cstdio>
#include <iostream>
using namespace std;

struct V3 {
    double x, y, z;
};
static V3 cross(const V3& a, const V3& b) { return {a.y * b.z - a.z * b.y, a.z * b.x - a.x * b.z, a.x * b.y - a.y * b.x}; }
static double dot(const V3& a, const V3& b) { return a.x * b.x + a.y * b.y + a.z * b.z; }

// 命中时返回 true 并写出 (t, u, v)；否则返回 false。判定与容差见题面。
bool intersect(V3 o, V3 d, V3 v0, V3 v1, V3 v2, double& t, double& u, double& v) {
    (void)o; (void)d; (void)v0; (void)v1; (void)v2;
    t = u = v = 0.0; // TODO: Möller–Trumbore
    return false;
}

int main() {
    int m;
    cin >> m;
    while (m--) {
        V3 o, d, v0, v1, v2;
        cin >> o.x >> o.y >> o.z >> d.x >> d.y >> d.z >> v0.x >> v0.y >> v0.z >> v1.x >> v1.y >> v1.z >> v2.x >> v2.y >> v2.z;
        double t, u, v;
        if (intersect(o, d, v0, v1, v2, t, u, v)) printf("hit %.4f %.4f %.4f\n", t, u, v);
        else cout << "miss\n";
    }
    return 0;
}
