#!/usr/bin/env python3
import math
import sys

def group_advantages(rewards):
    """组内归一化优势：(r - mean) / std；std < 1e-8 时全为 0。"""
    # TODO
    return []


def policy_gradient_loss(advantages, logprobs):
    """REINFORCE 损失：-mean(advantage * logprob)。"""
    # TODO
    return 0.0


def main():
    toks = sys.stdin.read().split()
    it = iter(toks)
    G = int(next(it)); K = int(next(it))
    rewards = []
    for _ in range(G):
        rewards.append([float(next(it)) for _ in range(K)])
    logprobs = []
    for _ in range(G):
        logprobs.append([float(next(it)) for _ in range(K)])
    advs = []
    for r in rewards:
        advs.extend(group_advantages(r))
    lps = []
    for lp in logprobs:
        lps.extend(lp)
    for i in range(G):
        print(" ".join(f"{v:.6f}" for v in advs[i * K:(i + 1) * K]))
    print(f"{policy_gradient_loss(advs, lps):.6f}")


if __name__ == "__main__":
    main()
