#!/usr/bin/env python3
import math
import sys

def adamw_step(w, m, v, grad, t, lr, beta1, beta2, eps, lam):
    """PyTorch 式解耦权重衰减 AdamW 的一步更新，返回 (w, m, v)。

    m = beta1*m + (1-beta1)*grad          v = beta2*v + (1-beta2)*grad^2
    mhat = m / (1 - beta1^t)              vhat = v / (1 - beta2^t)
    w = w - lr * (lam * w + mhat / (sqrt(vhat) + eps))
    """
    # TODO
    return w, m, v


def main():
    toks = sys.stdin.read().split()
    it = iter(toks)
    n = int(next(it)); steps = int(next(it))
    w = [float(next(it)) for _ in range(n)]
    lr = float(next(it)); beta1 = float(next(it)); beta2 = float(next(it))
    eps = float(next(it)); lam = float(next(it))
    m = [0.0] * n
    v = [0.0] * n
    for t in range(1, steps + 1):
        grad = [float(next(it)) for _ in range(n)]
        w, m, v = adamw_step(w, m, v, grad, t, lr, beta1, beta2, eps, lam)
    print(" ".join(f"{t:.6f}" for t in w))


if __name__ == "__main__":
    main()
