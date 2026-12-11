#!/usr/bin/env python3
"""作业 3 第 3 题：一维 GMM 的 EM。

补全 gmm_em；main 已把输入解析、输出格式写好。
判题按 1e-4 容差比较浮点数（参考输出为 4 位小数）。
"""
import math
import sys


def gmm_em(K, xs, params, R):
    """K: 分量数；xs: 数据点列表；params: 每个分量的 [pi, mu, var]；
    R: 固定迭代轮数。执行恰好 R 轮 EM，返回最终 [pi, mu, var] 列表。

    E 步：r_nk = pi_k N(x_n; mu_k, var_k) / sum_j pi_j N(x_n; mu_j, var_j)，
    N(x; mu, var) = (2*pi*var)^{-1/2} exp(-(x-mu)^2/(2*var))；
    M 步（按 k = 1..K 依次更新，用同一批 r）：N_k = sum_n r_nk；
    pi_k = N_k/N；mu_k = sum_n r_nk x_n / N_k；
    var_k = sum_n r_nk (x_n - mu_k)^2 / N_k（用更新后的 mu_k）。
    """
    # TODO: 你的实现
    return [[0.0, 0.0, 0.0] for _ in range(K)]


def main():
    data = sys.stdin.read().strip("\n").split("\n")
    K, N, R = map(int, data[0].split())
    xs = [float(x) for x in data[1].split()]
    assert len(xs) == N
    params = []
    for k in range(K):
        a, b, c = map(float, data[2 + k].split())
        params.append([a, b, c])
    params = gmm_em(K, xs, params, R)
    print("\n".join("%.4f %.4f %.4f" % (p[0], p[1], p[2]) for p in params))


if __name__ == "__main__":
    main()
