#!/usr/bin/env python3
import math
import sys

def masked_ce_loss(logits, targets, prompt_len):
    """logits: T×V；targets: 长度 T 的 token 序号。只对 t >= prompt_len 的位置求交叉熵，
    返回平均值。用数值稳定的 log-softmax。"""
    # TODO
    return 0.0


def main():
    toks = sys.stdin.read().split()
    it = iter(toks)
    T = int(next(it)); P = int(next(it)); V = int(next(it))
    logits = []
    for _ in range(T):
        logits.append([float(next(it)) for _ in range(V)])
    targets = [int(next(it)) for _ in range(T)]
    print(f"{masked_ce_loss(logits, targets, P):.6f}")


if __name__ == "__main__":
    main()
