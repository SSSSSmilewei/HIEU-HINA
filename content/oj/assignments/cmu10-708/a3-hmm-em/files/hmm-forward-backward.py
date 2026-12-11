#!/usr/bin/env python3
"""作业 3 第 1 题：HMM 前向-后向。

补全 hmm_forward_backward；main 已把输入解析、输出格式写好。
判题按 1e-4 容差比较浮点数（参考输出为 4 位小数）。
"""
import math
import sys


def hmm_forward_backward(pi, A, B, obs):
    """pi: 初始分布；A: 转移矩阵 A[r][s] = P(z_t=s | z_{t-1}=r)；
    B: 发射矩阵 B[s][o] = P(x_t=o | z_t=s)；obs: 观测序列。

    返回 (ln P(obs), gammas)，gammas[t][s] = P(z_t = s | obs)。
    定义：alpha_1(s) = pi_s B_s(x_1)；
    alpha_t(s) = B_s(x_t) * sum_r alpha_{t-1}(r) A[r][s]；
    beta_T(s) = 1，beta_t(s) = sum_r A[s][r] B_r(x_{t+1}) beta_{t+1}(r)；
    P(obs) = sum_s alpha_T(s)；gamma_t(s) = alpha_t(s) beta_t(s) / P(obs)。
    """
    # TODO: 你的实现
    return 0.0, []


def main():
    data = sys.stdin.read().strip("\n").split("\n")
    S, O, T = map(int, data[0].split())
    pi = [float(x) for x in data[1].split()]
    A = [[float(x) for x in data[2 + i].split()] for i in range(S)]
    B = [[float(x) for x in data[2 + S + i].split()] for i in range(S)]
    obs = [int(x) for x in data[2 + 2 * S].split()]
    assert len(obs) == T
    loglik, gammas = hmm_forward_backward(pi, A, B, obs)
    out = ["%.4f" % loglik]
    for row in gammas:
        out.append(" ".join("%.4f" % g for g in row))
    print("\n".join(out))


if __name__ == "__main__":
    main()
