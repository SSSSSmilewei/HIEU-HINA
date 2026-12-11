// GAMES101 作业 2 第 2 题：光栅化、重心坐标插值与 Z-Buffer。
// 补全标注 TODO 的三处；main 已把输入输出写好。判题按 1e-4 容差比较浮点数。
#include <cmath>
#include <cstdio>
#include <iostream>
#include <vector>
using namespace std;

struct Vert {
    double x, y, z, r, g, b;
};

static double cross2(double x1, double y1, double x2, double y2) {
    return x1 * y2 - y1 * x2;
}

// 点 (qx, qy) 是否在三角形内（含边界，容差 1e-9，同侧法）
static bool inside(const Vert& A, const Vert& B, const Vert& C, double qx, double qy) {
    (void)A; (void)B; (void)C; (void)qx; (void)qy;
    return false; // TODO: 三条边叉积同号判定
}

// 重心坐标 (alpha, beta, gamma)：P = alpha*A + beta*B + gamma*C，alpha+beta+gamma = 1
static void barycentric(const Vert& A, const Vert& B, const Vert& C, double qx, double qy,
                         double& alpha, double& beta, double& gamma) {
    (void)A; (void)B; (void)C; (void)qx; (void)qy;
    alpha = beta = gamma = 0.0; // TODO: 用面积比/行列式公式
}

int main() {
    int W, H, T;
    cin >> W >> H >> T;
    vector<Vert> tris;
    tris.reserve(T * 3);
    for (int i = 0; i < T * 3; i++) {
        Vert v;
        cin >> v.x >> v.y >> v.z >> v.r >> v.g >> v.b;
        tris.push_back(v);
    }
    vector<double> depth(W * H, -1e30);
    vector<double> cr(W * H, 0), cg(W * H, 0), cb(W * H, 0);
    for (int t = 0; t < T; t++) {
        const Vert& A = tris[t * 3];
        const Vert& B = tris[t * 3 + 1];
        const Vert& C = tris[t * 3 + 2];
        for (int py = 0; py < H; py++) {
            for (int px = 0; px < W; px++) {
                double qx = px + 0.5, qy = py + 0.5;
                if (!inside(A, B, C, qx, qy)) continue;
                double alpha, beta, gamma;
                barycentric(A, B, C, qx, qy, alpha, beta, gamma);
                // TODO: 用重心坐标插值深度 z 与颜色 (r, g, b)；
                //   仅当 z 严格大于当前深度时更新颜色与深度（初始深度 -1e30）。
            }
        }
    }
    // 输出颜色缓冲（四舍五入取整、截断到 [0,255]），再输出深度缓冲；
    // 从未覆盖的像素颜色为 0 0 0、深度输出 -9999。
    for (int py = 0; py < H; py++) {
        for (int px = 0; px < W; px++) {
            long r = lround(cr[py * W + px]);
            long g = lround(cg[py * W + px]);
            long b = lround(cb[py * W + px]);
            if (r < 0) r = 0;
            if (r > 255) r = 255;
            if (g < 0) g = 0;
            if (g > 255) g = 255;
            if (b < 0) b = 0;
            if (b > 255) b = 255;
            cout << r << " " << g << " " << b << (px + 1 == W ? "\n" : " ");
        }
    }
    for (int py = 0; py < H; py++) {
        for (int px = 0; px < W; px++) {
            double z = depth[py * W + px];
            if (z <= -1e29) printf("-9999%s", px + 1 == W ? "\n" : " ");
            else printf("%.4f%s", z, px + 1 == W ? "\n" : " ");
        }
    }
    return 0;
}
