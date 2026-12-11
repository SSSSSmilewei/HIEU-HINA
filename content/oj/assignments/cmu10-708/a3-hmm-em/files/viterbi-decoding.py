#!/usr/bin/env python3
"""作业 3 第 2 题：Viterbi 解码。

补全 viterbi_decode；main 已把输入解析、输出格式写好。
判题按 1e-4 容差比较浮点数（状态路径为整数、概率为 4 位小数）。
"""
import math
import sys


def viterbi_decode(pi, A, B, obs):
    """输入同 hmm_forward_backward。返回 (最优状态路径, ln(该路径的概率))。

    delta_1(s) = pi_s B_s(x_1)；delta_t(s) = B_s(x_t) * max_r delta_{t-1}(r) A[r][s]。
    并列规则（题面）：回溯指针取达到最大值的状态编号最小者；
    终点状态取 delta_T 最大者中编号最小者；路径由回溯指针唯一确定。
    """
    # TODO: 你的实现
    return [], 0.0


def main():
    data = sys.stdin.read().strip("\n").split("\n")
    S, O, T = map(int, data[0].split())
    pi = [float(x) for x in data[1].split()]
    A = [[float(x) for x in data[2 + i].split()] for i in range(S)]
    B = [[float(x) for x in data[2 + S + i].split()] for i in range(S)]
    obs = [int(x) for x in data[2 + 2 * S].split()]
    assert len(obs) == T
    path, logprob = viterbi_decode(pi, A, B, obs)
    print(" ".join(str(x) for x in path))
    print("%.4f" % logprob)


if __name__ == "__main__":
    main()
