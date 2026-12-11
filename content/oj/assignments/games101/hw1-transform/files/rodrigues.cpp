// GAMES101 作业 1 第 2 题：罗德里格斯旋转公式。
// 补全 rodrigues 函数；main 已把输入输出写好。判题按 1e-4 容差比较浮点数。
#include <cmath>
#include <cstdio>
#include <iostream>
using namespace std;

static const double PI = acos(-1.0);

struct V3 {
    double x, y, z;
};

static V3 cross(const V3& a, const V3& b) { return {a.y * b.z - a.z * b.y, a.z * b.x - a.x * b.z, a.x * b.y - a.y * b.x}; }
static double dot(const V3& a, const V3& b) { return a.x * b.x + a.y * b.y + a.z * b.z; }
static double len(const V3& a) { return sqrt(dot(a, a)); }

// 把点 p 绕过原点、方向为 ax 的轴旋转 deg 度。公式（讲义第 3 讲）：
//   R(n, a) p = p cos a + (n × p) sin a + n (n · p)(1 - cos a)，n 为单位化的轴向量
V3 rodrigues(V3 ax, double deg, V3 p) {
    (void)ax;
    (void)deg;
    (void)p;
    return {0.0, 0.0, 0.0}; // TODO: 替换成真正的旋转结果
}

int main() {
    int m;
    cin >> m;
    while (m--) {
        V3 ax, p;
        double deg;
        cin >> ax.x >> ax.y >> ax.z >> deg >> p.x >> p.y >> p.z;
        V3 r = rodrigues(ax, deg, p);
        printf("%.4f %.4f %.4f\n", r.x, r.y, r.z);
    }
    return 0;
}
