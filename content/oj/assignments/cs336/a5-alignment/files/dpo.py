#!/usr/bin/env python3
import math
import sys

def dpo_loss(pol_c, ref_c, pol_r, ref_r, beta):
    """DPO：-log sigmoid(beta * ((pol_c - ref_c) - (pol_r - ref_r)))。"""
    # TODO
    return 0.0


def main():
    toks = sys.stdin.read().split()
    it = iter(toks)
    n = int(next(it)); beta = float(next(it))
    losses = []
    for _ in range(n):
        pc, rc, pr, rr = (float(next(it)) for _ in range(4))
        losses.append(dpo_loss(pc, rc, pr, rr, beta))
    for v in losses:
        print(f"{v:.6f}")
    print(f"{sum(losses) / len(losses):.6f}")


if __name__ == "__main__":
    main()
