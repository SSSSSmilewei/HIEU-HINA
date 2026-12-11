// GAMES101 作业 1 第 3 题：视图变换与透视投影（MVP）。
// 补全 view_matrix 和 projection_matrix；main 已把输入输出写好。
// 判题按 1e-4 容差比较浮点数。建议定义 4x4 矩阵结构体和乘法。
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

struct M4 {
    double a[4][4] = {{0}};
};

static M4 mul(const M4& A, const M4& B) {
    M4 C;
    for (int i = 0; i < 4; i++)
        for (int j = 0; j < 4; j++)
            for (int k = 0; k < 4; k++) C.a[i][j] += A.a[i][k] * B.a[k][j];
    return C;
}

static double normalize(V3& v) {
    double l = sqrt(dot(v, v));
    v.x /= l;
    v.y /= l;
    v.z /= l;
    return l;
}

// 视图变换（讲义第 4 讲）：把相机放到原点、看 -z、up 朝 +y。
M4 view_matrix(V3 eye, V3 gaze, V3 up) {
    (void)eye;
    (void)gaze;
    (void)up;
    M4 m;
    m.a[0][0] = m.a[1][1] = m.a[2][2] = m.a[3][3] = 1; // TODO: 替换成真正的视图矩阵
    return m;
}

// 透视投影（讲义第 4 讲）：M_persp = M_ortho * M_persp2ortho，N=-zNear、F=-zFar。
M4 projection_matrix(double fovYdeg, double aspect, double zNear, double zFar) {
    (void)fovYdeg;
    (void)aspect;
    (void)zNear;
    (void)zFar;
    M4 m;
    m.a[0][0] = m.a[1][1] = m.a[2][2] = m.a[3][3] = 1; // TODO: 替换成真正的投影矩阵
    return m;
}

int main() {
    int m;
    cin >> m;
    while (m--) {
        V3 e, g, t, p;
        double fovY, aspect, zNear, zFar;
        cin >> e.x >> e.y >> e.z >> g.x >> g.y >> g.z >> t.x >> t.y >> t.z >> fovY >> aspect >> zNear >> zFar >> p.x >> p.y >> p.z;
        M4 M = mul(projection_matrix(fovY, aspect, zNear, zFar), view_matrix(e, g, t));
        double q[4] = {p.x, p.y, p.z, 1};
        double o[4] = {0, 0, 0, 0};
        for (int i = 0; i < 4; i++)
            for (int j = 0; j < 4; j++) o[i] += M.a[i][j] * q[j];
        printf("%.4f %.4f %.4f\n", o[0] / o[3], o[1] / o[3], o[2] / o[3]);
    }
    return 0;
}
