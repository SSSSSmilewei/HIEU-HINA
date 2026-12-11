#!/usr/bin/env python3
import math
import sys

def assign_clusters(points, centroids):
    """返回每个点的簇下标（0 基；到多个质心等距时取下标最小的）。"""
    # TODO
    return []


def update_centroids(points, assign, k):
    """返回新的质心列表（每簇的点均值；若某簇为空则在该位置返回 None，由调用方保留旧质心）。"""
    # TODO
    return []


def main():
    toks = sys.stdin.read().split()
    it = iter(toks)
    k = int(next(it)); d = int(next(it)); m = int(next(it)); iters = int(next(it))
    points = []
    for _ in range(m):
        points.append([float(next(it)) for _ in range(d)])
    centroids = []
    for _ in range(k):
        centroids.append([float(next(it)) for _ in range(d)])
    for _ in range(iters):
        assign = assign_clusters(points, centroids)
        new_c = update_centroids(points, assign, k)
        centroids = [new_c[ci] if new_c[ci] is not None else centroids[ci] for ci in range(k)]
    assign = assign_clusters(points, centroids)
    for c in centroids:
        print(" ".join(f"{t:.6f}" for t in c))
    print(" ".join(str(a) for a in assign))
    inertia = 0.0
    for p, a in zip(points, assign):
        inertia += sum((pj - centroids[a][j]) ** 2 for j, pj in enumerate(p))
    print(f"{inertia:.6f}")


if __name__ == "__main__":
    main()
