// GAMES101 作业 1 第 1 题：三维旋转矩阵。
// 补全 rotate_axis 函数；main 已把输入输出写好。判题按 1e-4 容差比较浮点数。
#include <cmath>
#include <cstdio>
#include <iostream>
#include <string>
using namespace std;

static const double PI = acos(-1.0);

// 把点 (px, py, pz) 绕 axis（"x"/"y"/"z"）旋转 deg 度（右手系、逆时针），返回旋转后的三元组。
// TODO: 用三个旋转矩阵实现（讲义第 3 讲）：
//   Rx = [1 0 0; 0 cos -sin; 0 sin cos]
//   Ry = [cos 0 sin; 0 1 0; -sin 0 cos]
//   Rz = [cos -sin 0; sin cos 0; 0 0 1]
void rotate_axis(const string& axis, double deg, double px, double py, double pz, double& ox, double& oy, double& oz) {
    (void)axis;
    (void)deg;
    (void)px;
    (void)py;
    (void)pz;
    ox = oy = oz = 0.0; // TODO: 替换成真正的旋转结果
}

int main() {
    int m;
    cin >> m;
    while (m--) {
        string axis;
        double deg, px, py, pz;
        cin >> axis >> deg >> px >> py >> pz;
        double ox, oy, oz;
        rotate_axis(axis, deg, px, py, pz, ox, oy, oz);
        printf("%.4f %.4f %.4f\n", ox, oy, oz);
    }
    return 0;
}
