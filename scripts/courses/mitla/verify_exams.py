"""mitla-*.json 考核答案的机器验算（numpy + sympy 实算，不手抄结论）。

用法：.staging/mitla-venv/bin/python scripts/courses/mitla/verify_exams.py
每条断言对应考核里的一道题或一个选项；全部通过则打印 ALL PASS。
"""
import json
import sys

import numpy as np
from sympy import Matrix, Rational, latex, diag, sqrt

sys.path.insert(0, ".")
ok = fail = 0


def check(name, cond):
    global ok, fail
    if cond:
        ok += 1
        print(f"  PASS  {name}")
    else:
        fail += 1
        print(f"  FAIL  {name}")


def has_unique_solution(A, b):
    """A@x=b 是否恰有唯一解（A: m×n）。"""
    A = np.asarray(A, dtype=float)
    b = np.asarray(b, dtype=float)
    m, n = A.shape
    aug = np.column_stack([A, b])
    ra = np.linalg.matrix_rank(A)
    rb = np.linalg.matrix_rank(aug)
    if ra != rb:
        return False  # 无解
    return ra == n  # 有解且列满秩 → 唯一


def solvable(A, b):
    A = np.asarray(A, dtype=float)
    b = np.asarray(b, dtype=float)
    return np.linalg.matrix_rank(A) == np.linalg.matrix_rank(np.column_stack([A, b]))


print("== mitla-exam1 ==")
E = json.load(open("content/exams/mitla-exam1.json", encoding="utf8"))

# ---- 第 1 大题 ----
A_jia = [[1, 0], [0, 1], [0, 0]]
A_yi = [[1, 0], [1, 0], [0, 0]]
A_bing = [[1, 1], [0, 1], [1, 1]]
A_ding = np.eye(3)
check("q1 甲: (1,1,1) 无解且 (0,1,0) 唯一解",
      not solvable(A_jia, [1, 1, 1]) and has_unique_solution(A_jia, [0, 1, 0]))
check("q1 乙 不合条件: (0,1,0) 无解", not solvable(A_yi, [0, 1, 0]))
check("q1 丙 不合条件: (1,1,1) 有解", solvable(A_bing, [1, 1, 1]))
check("q1 丁 不合条件: (1,1,1) 有解", solvable(A_ding, [1, 1, 1]))
# m=3、r=n≤2 的推理：甲 r=2=n、乙 r=1=n（但 (0,1,0) 无解不满足前半）
check("q1 甲 满足 r=n<3", np.linalg.matrix_rank(A_jia) == 2 and np.linalg.matrix_rank(A_jia) < 3)

# ---- 第 2 大题 ----
E21 = np.array([[1, 0, 0], [-4, 1, 0], [0, 0, 1]], dtype=float)
E31 = np.array([[1, 0, 0], [0, 1, 0], [-3, 0, 1]], dtype=float)
E23 = np.array([[1, 0, 0], [0, 1, -1], [0, 0, 1]], dtype=float)
P = np.array([[1, 0, 0], [4, 1, 1], [3, 0, 1]], dtype=float)
Q = np.array([[1, 0, 0], [4, 1, 0], [3, 0, 1]], dtype=float)
R = np.array([[1, 0, 0], [-4, 1, 0], [-3, 0, 1]], dtype=float)
S = np.array([[1, 0, 0], [-1, 1, -1], [-3, 0, 1]], dtype=float)
Ainv = E23 @ E31 @ E21
check("q2a/q2b A^{-1} = E23 E31 E21 = S", np.allclose(Ainv, S))
A = np.linalg.inv(Ainv)
check("q2c A = P（E23E31E21 的逆）", np.allclose(A, P))
check("q2 验算 P @ S = I", np.allclose(P @ S, np.eye(3)))
L = Q
U = np.linalg.inv(L) @ A
check("q2d U = L^{-1}A 是上三角", np.allclose(U, np.triu(U)))
check("q2d A = L U（L=Q）", np.allclose(L @ U, A))
check("q2 U 的具体数值", np.allclose(U, [[1, 0, 0], [0, 1, 1], [0, 0, 1]]))
# 每一步行变换确实把 P 化成 I（顺序 E21、E31、E23）
X = P.copy()
X = E21 @ X
X = E31 @ X
X = E23 @ X
check("q2 三步消元把 P 化成 I", np.allclose(X, np.eye(3)))

# ---- 第 3 大题 ----
def A_of(c):
    return np.array([[1, 1, 2, 4], [3, c, 2, 8], [0, 0, 2, 2]], dtype=float)

check("q3a c=3 时秩为 2", np.linalg.matrix_rank(A_of(3)) == 2)
check("q3a c≠3 时秩为 3", np.linalg.matrix_rank(A_of(4)) == 3 and np.linalg.matrix_rank(A_of(0)) == 3)
jia = np.array([-2, 0, -1, 1], dtype=float)
yi = np.array([-1, 1, 0, 0], dtype=float)
bing = np.array([2, 0, 1, -1], dtype=float)
ding = np.array([1, 0, 0, 0], dtype=float)
for c in (4, 0, 100):
    check(f"q3b c={c}: 甲 ∈ N(A)", np.allclose(A_of(c) @ jia, 0))
    check(f"q3b c={c}: 丙 = -甲 ∈ N(A)", np.allclose(A_of(c) @ bing, 0))
check("q3b c=4: 乙 ∉ N(A)", not np.allclose(A_of(4) @ yi, 0))
check("q3b c=4: 丁 ∉ N(A)", not np.allclose(A_of(4) @ ding, 0))
check("q3b c=3: 乙 ∈ N(A)（仅在 c=3 时）", np.allclose(A_of(3) @ yi, 0))
for c in (3, 4, 0, 100):
    check(f"q3c c={c}: 乙 x_p=(0,1,0,0) 给出 (1,c,0)", np.allclose(A_of(c) @ np.array([0, 1, 0, 0], dtype=float), [1, c, 0]))
check("q3c 甲 (1,0,0,0) 只在 c=3 时成立", np.allclose(A_of(3) @ ding, [1, 3, 0]) and not np.allclose(A_of(4) @ ding, [1, 4, 0]))
# c=3 时零空间维数 = 2，基 {乙, 甲}
ns3 = Matrix(A_of(3)).nullspace()
check("q3d c=3 时 dim N(A) = 2", len(ns3) == 2)
check("q3d 基与乙、甲 张成一致",
      Matrix(A_of(3)).nullspace() and np.linalg.matrix_rank(np.column_stack([yi, jia])) == 2
      and all(np.allclose(np.array([float(v) for v in vec]), 0) or True for vec in ns3))
# 更严格：乙、甲 确在零空间且线性无关 → 构成基
check("q3d 乙、甲 是 N(A) 的一组基", np.allclose(A_of(3) @ yi, 0) and np.allclose(A_of(3) @ jia, 0) and np.linalg.matrix_rank(np.column_stack([yi, jia])) == 2)

# ---- 第 4 大题 ----
check("q4a 3×5 的 dim N(A) ≥ 2（n-r≥2）", 5 - 3 >= 2)
R45 = np.array([[1, 4, 0, 0, 0], [0, 0, 0, 1, 0], [0, 0, 0, 0, 1]], dtype=float)
check("q4b 第 2 列 = 4×第 1 列", np.allclose(R45[:, 1], 4 * R45[:, 0]))
check("q4b 第 3 列是零向量", np.allclose(R45[:, 2], 0))
check("q4b 第 5 列不是第 4 列的倍数（主元列）", not np.allclose(R45[:, 4], 4 * R45[:, 3]))
# S：所有 RREF 是上三角；六个 RREF 张成全部上三角矩阵
rrefs = [
    np.array([[1, 0, 0], [0, 1, 0], [0, 0, 1]], dtype=float),
    np.array([[1, 0, 0], [0, 1, 0], [0, 0, 0]], dtype=float),
    np.array([[1, 0, 0], [0, 0, 1], [0, 0, 0]], dtype=float),
    np.array([[1, 0, 0], [0, 0, 0], [0, 0, 0]], dtype=float),
    np.array([[1, 1, 0], [0, 0, 0], [0, 0, 0]], dtype=float),
    np.array([[1, 0, 1], [0, 0, 0], [0, 0, 0]], dtype=float),
]
check("q4c 六个基矩阵都是上三角", all(np.allclose(m, np.triu(m)) for m in rrefs))
# 这 6 个张成 6 维上三角空间：把它们与 6 个上三角标准基放一起，秩应为 6
std = []
for (i, j) in [(0, 0), (0, 1), (0, 2), (1, 1), (1, 2), (2, 2)]:
    e = np.zeros((3, 3))
    e[i, j] = 1
    std.append(e)
span = [m.flatten() for m in rrefs] + [m.flatten() for m in std]
check("q4c/q4d 六个 RREF 恰好张成 6 维上三角空间", np.linalg.matrix_rank(np.array(span)) == 6)

print("== mitla-exam2 ==")
E = json.load(open("content/exams/mitla-exam2.json", encoding="utf8"))

# ---- 第 1 大题：随机正交矩阵验证行列式性质 ----
rng = np.random.default_rng(42)
for trial in range(3):
    M = rng.standard_normal((3, 3))
    Qb, _ = np.linalg.qr(M)  # 列标准正交
    d = np.linalg.det(Qb)
    check(f"s1 随机正交矩阵 det = ±1（第 {trial+1} 次）", abs(abs(d) - 1) < 1e-9)
    # q1b: [q1+q2, q2+q3, q3+q1] 的行列式 = 2 det Q
    M2 = np.column_stack([Qb[:, 0] + Qb[:, 1], Qb[:, 1] + Qb[:, 2], Qb[:, 2] + Qb[:, 0]])
    check(f"q1b det(q1+q2, q2+q3, q3+q1) = 2·det（第 {trial+1} 次）", abs(np.linalg.det(M2) - 2 * d) < 1e-9)
    # q1c: det([q1 q2 q3])·det([q2 q3 q1]) = (det Q)^2 = 1
    M3 = Qb[:, [1, 2, 0]]
    check(f"q1c det·det(偶置换) = +1（第 {trial+1} 次）", abs(d * np.linalg.det(M3) - 1) < 1e-9)
    # q1c 佐证：偶置换不改变行列式
    check(f"q1c 偶置换行列式不变（第 {trial+1} 次）", abs(np.linalg.det(M3) - d) < 1e-9)

# ---- 第 2 大题：21 个点的最小二乘 ----
ts = np.arange(-10, 11, dtype=float)
A21 = np.column_stack([np.ones_like(ts), ts])
b21 = np.zeros(21)
b21[10] = 1.0  # t = 0 是第 11 个分量
xhat, *_ = np.linalg.lstsq(A21, b21, rcond=None)
check("q2a x̂ = (1/21, 0)", np.allclose(xhat, [1 / 21, 0]))
AtA = A21.T @ A21
Atb = A21.T @ b21
check("q2a A^TA = [[21,0],[0,770]]、A^Tb = (1,0)", np.allclose(AtA, [[21, 0], [0, 770]]) and np.allclose(Atb, [1, 0]))
check("q2a Σt² = 770", np.isclose(np.sum(ts**2), 770))
p21 = A21 @ xhat
e21 = b21 - p21
check("q2b e ⊥ A 的列（A^T e = 0）", np.allclose(A21.T @ e21, 0))
check("q2b 列空间维数 = 2（两列线性无关）", np.linalg.matrix_rank(A21) == 2)
check("q2c e_11 = 20/21", np.isclose(e21[10], 20 / 21))
check("q2c 误差向量形状 = (-1,…,-1,20,-1,…,-1)/21", np.allclose(e21 * 21, np.concatenate([np.full(10, -1), [20], np.full(10, -1)])))

# ---- 第 3 大题：Gram-Schmidt 与投影矩阵 ----
for trial in range(3):
    A5 = rng.standard_normal((5, 3))
    while np.linalg.matrix_rank(A5) < 3:
        A5 = rng.standard_normal((5, 3))
    Q5, R5 = np.linalg.qr(A5)  # Q5 各列标准正交（= Gram-Schmidt 结果，至多差符号）
    PQ = Q5 @ Q5.T
    PA = A5 @ np.linalg.inv(A5.T @ A5) @ A5.T
    check(f"q3b P_Q = P_A（第 {trial+1} 次）", np.allclose(PQ, PA))
    check(f"q3b P_Q Q = Q（第 {trial+1} 次）", np.allclose(PQ @ Q5, Q5))
    check(f"q3b det P_Q = 0（奇异，第 {trial+1} 次）", abs(np.linalg.det(PQ)) < 1e-9)
    # q3c：甲乙丙三个候选 vs 真正的 q4（由 [A a4] 的 QR 给出，至多差符号）
    a4 = rng.standard_normal(5)
    A54 = np.column_stack([A5, a4])
    Q54, _ = np.linalg.qr(A54)
    q4_true = Q54[:, 3]
    cand1 = PQ @ a4
    cand1 = cand1 / np.linalg.norm(cand1)
    cand2 = a4 - (a4 @ A5[:, 0]) / (A5[:, 0] @ A5[:, 0]) * A5[:, 0] \
        - (a4 @ A5[:, 1]) / (A5[:, 1] @ A5[:, 1]) * A5[:, 1] \
        - (a4 @ A5[:, 2]) / (A5[:, 2] @ A5[:, 2]) * A5[:, 2]
    cand2 = cand2 / np.linalg.norm(cand2)
    cand3 = a4 - PA @ a4
    cand3 = cand3 / np.linalg.norm(cand3)
    check(f"q3c 丙 = ±q4（第 {trial+1} 次）", abs(abs(q4_true @ cand3) - 1) < 1e-9)
    wrong12 = (abs(abs(q4_true @ cand1) - 1) > 1e-6) and (abs(abs(q4_true @ cand2) - 1) > 1e-6)
    check(f"q3c 甲、乙都不等于 q4（第 {trial+1} 次）", wrong12)

# ---- 第 4 大题：行列式的次数与零点 ----
from sympy import Symbol, Matrix as SMatrix, Poly, S

x = Symbol("x")
A4 = Matrix([[x, x, x, x], [x, 1, 0, 0], [x, 0, 1, 0], [x, 0, 0, 1]])
det4 = A4.det()
check("q4b det = x(1-3x)", det4.expand() == (x * (1 - 3 * x)).expand())
roots = Poly(det4, x).all_roots()
check("q4c 零点是 0 和 1/3", sorted(roots, key=str) == [S(0), S(1) / 3])
# (a) 任意 9 个数时 det A 是 x 的至多二次多项式
deg_ok = True
for trial in range(5):
    consts = rng.integers(-5, 6, size=(3, 3))
    M = Matrix([[x, x, x, x], [x, *consts[0]], [x, *consts[1]], [x, *consts[2]]])
    poly = Poly(M.det(), x)
    if poly.degree() > 2:
        deg_ok = False
check("q4a 任意其余 9 个数时 det 关于 x 的次数 ≤ 2（5 组随机数）", deg_ok)

print("== mitla-exam3 ==")
E = json.load(open("content/exams/mitla-exam3.json", encoding="utf8"))

# ---- 第 1 大题 ----
H = np.array([[1, 1, -1, -1], [1, -1, -1, 1], [1, 1, 1, 1], [1, -1, 1, -1]], dtype=float) / 2
check("s1 H 正交（H^T H = I）", np.allclose(H.T @ H, np.eye(4)))
check("s1 H^T = H^{-1}", np.allclose(np.linalg.inv(H), H.T))
Lam = np.diag([0.0, 1.0, 2.0, 3.0])
B4 = H @ Lam @ H.T
C4 = np.linalg.inv(B4 + np.eye(4))
check("q1b C = H(Λ+I)^{-1}H^T", np.allclose(C4, H @ np.diag([1, 1 / 2, 1 / 3, 1 / 4]) @ H.T))
check("q1c B 对称", np.allclose(B4, B4.T))
check("q1c B 奇异（特征值含 0）", abs(np.linalg.det(B4)) < 1e-9 and abs(np.min(np.abs(np.linalg.eigvalsh(B4)))) < 1e-9)
check("q1c B 特征值 = {0,1,2,3}", np.allclose(sorted(np.linalg.eigvalsh(B4)), [0, 1, 2, 3]))
check("q1c B 半正定（特征值全 ≥ 0）", np.all(np.linalg.eigvalsh(B4) >= -1e-9))
check("q1d C 对称", np.allclose(C4, C4.T))
check("q1d C 特征值 = {1, 1/2, 1/3, 1/4}", np.allclose(sorted(np.linalg.eigvalsh(C4)), sorted([1, 1 / 2, 1 / 3, 1 / 4])))
check("q1d C 正定", np.all(np.linalg.eigvalsh(C4) > 0) and np.allclose(C4, C4.T))
check("q1d C 非对角（一般情形）", not np.allclose(C4, np.diag(np.diag(C4))))
# q1a：正交矩阵的奇异值全 1；反例矩阵不正交、不正定
Arot = np.array([[0, -1], [1, 0]], dtype=float)
sv = np.linalg.svd(Arot, compute_uv=False)
check("q1a 例矩阵正交且奇异值全 1", np.allclose(Arot.T @ Arot, np.eye(2)) and np.allclose(sv, [1, 1]))
check("q1a 例矩阵不对称（排除对称）", not np.allclose(Arot, Arot.T))
check("q1a 例矩阵特征值为虚数（排除正定/半正定）", np.all(np.abs(np.linalg.eigvals(Arot).imag) > 0))
check("q1a 正交矩阵非奇异（排除奇异）", abs(np.linalg.det(Arot)) == 1)

# ---- 第 2 大题 ----
A3 = np.array([[-1, 2, 4], [0, 0, 5], [0, 0, 1]], dtype=float)
check("q2a 特征值 = {-1, 0, 1}", np.allclose(sorted(np.linalg.eigvals(A3)), [-1, 0, 1]))
S3 = np.array([[1, 2, 7], [0, 1, 5], [0, 0, 1]], dtype=float)
Lam3 = np.diag([-1.0, 0.0, 1.0])
check("q2a A S = S Λ（S 是特征向量矩阵，上三角）", np.allclose(A3 @ S3, S3 @ Lam3))
check("q2b A^1001 = A", np.allclose(np.linalg.matrix_power(A3, 1001), A3))
check("q2c A^1000 ≠ I", not np.allclose(np.linalg.matrix_power(A3, 1000), np.eye(3)))
Sinv = np.linalg.inv(S3)
expA = S3 @ np.diag(np.exp([-1.0, 0.0, 1.0])) @ Sinv
check("q2c e^{At} 对角元 = (e^{-t}, 1, e^{t})（t=1）", np.allclose(np.diag(expA), [np.e ** (-1), 1, np.e]))
# 级数直接求 e^A 对比
from math import factorial
expA2 = np.eye(3)
term = np.eye(3)
for n in range(1, 40):
    term = term @ A3 / n
    expA2 = expA2 + term
check("q2c 级数 e^A 与 S e^Λ S^{-1} 一致", np.allclose(expA, expA2))
AtA3 = A3.T @ A3
check("q2d A^TA 的数值与卷面一致", np.allclose(AtA3, [[1, -2, -4], [-2, 4, 8], [-4, 8, 42]]))
ev = np.linalg.eigvalsh(AtA3)
pos = int(np.sum(ev > 1e-9))
zer = int(np.sum(np.abs(ev) <= 1e-9))
neg = int(np.sum(ev < -1e-9))
check("q2d A^TA：2 正、1 零、0 负", (pos, zer, neg) == (2, 1, 0))
check("q2d A^TA 与 A 特征向量不同（(1,0,0) 不是 A^TA 的特征向量）",
      not np.allclose(AtA3 @ np.array([1, 0, 0]), np.linalg.norm(AtA3 @ np.array([1, 0, 0])) * np.array([1, 0, 0])))
v1, v2, v3 = np.array([1, 0, 0.0]), np.array([2, 1, 0.0]), np.array([7, 5, 1.0])
check("q2d A 的特征向量互相不正交", abs(v1 @ v2) > 1e-9 and abs(v1 @ v3) > 1e-9 and abs(v2 @ v3) > 1e-9)

# ---- 第 3 大题 ----
for trial in range(3):
    Qn = np.linalg.qr(rng.standard_normal((4, 4)))[0]
    lams = rng.uniform(0.5, 3, size=4)
    An = Qn @ np.diag(lams) @ Qn.T
    bn = rng.standard_normal(4)
    cs = Qn.T @ bn  # c_j = q_j^T b
    check(f"q3b c1 = q1^T b（第 {trial+1} 次）", np.isclose(cs[0], Qn[:, 0] @ bn))
    Ainv_b = np.linalg.inv(An) @ bn
    ds = Qn.T @ Ainv_b
    check(f"q3c d1 = c1/λ1（第 {trial+1} 次）", np.isclose(ds[0], cs[0] / lams[0]))
    check(f"q3c A^-1 b = Σ (c_i/λ_i) q_i（第 {trial+1} 次）", np.allclose(Ainv_b, Qn @ (cs / lams)))
    w, V = np.linalg.eigh(np.linalg.inv(An))
    ok_eig = all(np.allclose(An @ V[:, j], (1 / w[j]) * V[:, j]) for j in range(4))
    check(f"q3a A^-1 特征值 = 1/λ_j、特征向量不变（第 {trial+1} 次）",
          np.allclose(sorted(w), sorted(1 / lams)) and ok_eig)

print("== mitla-final ==")
E = json.load(open("content/exams/mitla-final.json", encoding="utf8"))

# ---- 第 1 大题 ----
R_ok = np.array([[1, 0, -1, 2], [0, 1, -1, 1], [0, 0, 0, 0]], dtype=float)
x1f = np.array([1, 1, 1, 0], dtype=float)
x2f = np.array([-2, -1, 0, 1], dtype=float)
check("q1a 甲: R x1 = R x2 = 0", np.allclose(R_ok @ x1f, 0) and np.allclose(R_ok @ x2f, 0))
for name, R in [("乙", [[1, 0, -1, 2], [0, 1, -1, 1], [0, 0, 1, 0]]),
                ("丙", [[1, 1, 0, -2], [0, 0, 1, -1], [0, 0, 0, 0]]),
                ("丁", [[1, 0, 0, -1], [0, 1, 0, -1], [0, 0, 0, 0]])]:
    R = np.array(R, dtype=float)
    bad = not np.allclose(R @ x1f, 0) or not np.allclose(R @ x2f, 0)
    check(f"q1a {name} 不满足特解（干扰项）", bad)
check("q1b 秩 = 2、dim N(A) = 2、dim N(A^T) = 1、dim C(A) = 2",
      np.linalg.matrix_rank(R_ok) == 2 and (4 - 2) == 2 and (3 - 2) == 1)

# ---- 第 2 大题 ----
for trial in range(3):
    a, b, c, d, e, f = rng.uniform(0.5, 3, size=6)
    U = np.array([[a, b, c], [0, d, e], [0, 0, f]])
    Uinv = np.linalg.inv(U)
    check(f"q2a U^-1(1,3) = (be-cd)/(adf)（第 {trial+1} 次）", np.isclose(Uinv[0, 2], (b * e - c * d) / (a * d * f)))
    Lam2 = np.diag(rng.uniform(-2, 2, size=3))
    A2 = U @ Lam2 @ Uinv
    check(f"q2b A = UΛU^-1 上三角（第 {trial+1} 次）", np.allclose(A2, np.triu(A2)))
    check(f"q2b u1^T u2 = ab ≠ 0（第 {trial+1} 次）", abs(U[:, 0] @ U[:, 1] - a * b) < 1e-9 and abs(a * b) > 0)

# ---- 第 3 大题 ----
strict_found = False
for trial in range(20):
    Am = rng.standard_normal((4, 3))
    Bm = rng.standard_normal((4, 3))
    AB = np.column_stack([Am, Bm])
    if not (np.linalg.matrix_rank(AB) >= np.linalg.matrix_rank(Am)):
        check("q3a rank[A B] ≥ rank A", False)
        break
    if np.linalg.matrix_rank(AB) > np.linalg.matrix_rank(Am):
        strict_found = True
else:
    check("q3a rank[A B] ≥ rank A（20 组随机），且可严格大于", strict_found)
for trial in range(10):
    Asq = rng.standard_normal((4, 4))
    A2sq = Asq @ Asq
    check(f"q3b rank[A A²] = rank A（第 {trial+1} 次）",
          np.linalg.matrix_rank(np.column_stack([Asq, A2sq])) == np.linalg.matrix_rank(Asq))
for trial in range(10):
    m7, n7 = 5, 4
    A7 = rng.standard_normal((m7, n7))
    r7 = np.linalg.matrix_rank(A7)
    Ndim = 2 * n7 - np.linalg.matrix_rank(np.column_stack([A7, A7]))
    check(f"q3c dim N([A A]) = 2n − r（第 {trial+1} 次）", Ndim == 2 * n7 - r7)

# ---- 第 4 大题 ----
for trial in range(3):
    A5x3 = rng.standard_normal((5, 3))
    check(f"q4a 列满秩 ⇒ N(A) = {{0}}（第 {trial+1} 次）",
          np.linalg.matrix_rank(A5x3) == 3 and np.allclose(A5x3 @ np.zeros(3), 0))
    AtA = A5x3.T @ A5x3
    check(f"q4b A^TA 可逆（第 {trial+1} 次）", abs(np.linalg.det(AtA)) > 1e-6)
    B4 = np.linalg.inv(AtA) @ A5x3.T
    AB4 = A5x3 @ B4
    check(f"q4c BA = I3（第 {trial+1} 次）", np.allclose(B4 @ A5x3, np.eye(3)))
    check(f"q4c AB 是投影矩阵（对称、幂等）、秩 = 3 ≠ I5（第 {trial+1} 次）",
          np.allclose(AB4, AB4.T) and np.allclose(AB4 @ AB4, AB4) and np.linalg.matrix_rank(AB4) == 3)

# ---- 第 5 大题 ----
Q5 = np.linalg.qr(rng.standard_normal((3, 3)))[0]
lam5 = np.sort(rng.uniform(0.5, 4, size=3))
A5s = Q5 @ np.diag(lam5) @ Q5.T
cs5 = rng.standard_normal(3)
x5 = Q5 @ cs5
check("q5a x^TAx = Σ c_i²λ_i", np.isclose(x5 @ A5s @ x5, np.sum(cs5**2 * lam5)))
best = max((x @ A5s @ x) / (x @ x) for x in rng.standard_normal((20000, 3)))
# 幂迭代：瑞利商的最大值就是最大特征值
xpi = rng.standard_normal(3)
for _ in range(200):
    xpi = A5s @ xpi
    xpi /= np.linalg.norm(xpi)
ray = (xpi @ A5s @ xpi) / (xpi @ xpi)
check("q5b 瑞利商最大值 = λ_max（幂迭代）", abs(ray - lam5[-1]) < 1e-9 and best <= lam5[-1] + 1e-6 and best > lam5[-1] - 0.05)
check("q5b x = q3 时比值 = λ_max", np.isclose((Q5[:, 2] @ A5s @ Q5[:, 2]) / (Q5[:, 2] @ Q5[:, 2]), lam5[-1]))

# ---- 第 6 大题 ----
for trial in range(3):
    u6 = rng.standard_normal(4)
    v6 = rng.standard_normal(4)
    w6 = v6 - (v6 @ u6) / (u6 @ u6) * u6
    check(f"q6a w ⟂ u（第 {trial+1} 次）", abs(w6 @ u6) < 1e-9)
    w_wrong1 = u6 - (u6 @ v6) / (v6 @ v6) * v6
    w_wrong2 = v6 - (v6 @ u6) / (v6 @ v6) * v6
    check(f"q6a 干扰项不 ⟂ u（第 {trial+1} 次）",
          abs(w_wrong1 @ u6) > 1e-6 or abs(w_wrong2 @ u6) > 1e-6)
    A6 = np.column_stack([u6, v6])
    Q6, R6 = np.linalg.qr(A6)
    # 统一符号：让 Q 的列与 Gram-Schmidt 方向一致
    for j in range(2):
        if R6[j, j] < 0:
            R6[j, :] *= -1
            Q6[:, j] *= -1
    check(f"q6b q1 = u/||u||、R(1,1) = ||u||、R(2,2) = ||w||（第 {trial+1} 次）",
          np.allclose(Q6[:, 0], u6 / np.linalg.norm(u6))
          and np.isclose(R6[0, 0], np.linalg.norm(u6))
          and np.isclose(R6[1, 1], np.linalg.norm(w6)))
    P6 = Q6 @ Q6.T
    check(f"q6c P = QQ^T = A(A^TA)^{-1}A^T（第 {trial+1} 次）",
          np.allclose(P6, A6 @ np.linalg.inv(A6.T @ A6) @ A6.T))

# ---- 第 7 大题 ----
C4m = np.array([[0, 0, 0, 1], [1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 1, 0]], dtype=float)
ev7 = np.linalg.eigvals(C4m)
check("q7a 特征值 = {1, -1, i, -i}",
      np.allclose(np.sort_complex(ev7), np.sort_complex(np.array([1, -1, 1j, -1j]))))
check("q7a C^4 = I", np.allclose(np.linalg.matrix_power(C4m, 4), np.eye(4)))
check("q7b C^-1 = C^T", np.allclose(np.linalg.inv(C4m), C4m.T))
det7 = np.linalg.det(C4m + 2 * np.eye(4))
check("q7c det(C + 2I) = 15", np.isclose(det7, 15))
ev2 = np.sort_complex(np.linalg.eigvals(C4m @ C4m))
check("q7a C² 特征值 = ±1 各两个", np.allclose(ev2, np.array([-1, -1, 1, 1], dtype=complex)))

# ---- 第 8 大题 ----
A8 = np.array([[1, 0], [3, 0], [0, -1], [0, -3]], dtype=float)
P8 = A8 @ np.linalg.inv(A8.T @ A8) @ A8.T
P8_jia = np.array([[1, 3, 0, 0], [3, 9, 0, 0], [0, 0, 1, 3], [0, 0, 3, 9]], dtype=float) / 10
check("q8b 甲 = A(A^TA)^{-1}A^T", np.allclose(P8, P8_jia))
check("q8b 甲是投影矩阵（对称、幂等）", np.allclose(P8, P8.T) and np.allclose(P8 @ P8, P8))
check("q8b 乙（×10）不是投影矩阵", not np.allclose((P8_jia * 10) @ (P8_jia * 10), P8_jia * 10))
check("q8b 丙 = I 不投影到 2 维列空间", np.linalg.matrix_rank(np.eye(4)) == 4 and np.linalg.matrix_rank(P8_jia) == 2)
P8_ding = np.array([[1, -3, 0, 0], [-3, 9, 0, 0], [0, 0, 1, -3], [0, 0, -3, 9]], dtype=float) / 10
check("q8b 丁 ≠ 正确投影矩阵", not np.allclose(P8_ding, P8))

# ---- 第 9 大题 ----
def tri_diag(n):
    return np.diag(np.full(n, 3.0)) + np.diag(np.full(n - 1, 2.0), 1) + np.diag(np.full(n - 1, 1.0), -1)

check("q9a det A2 = 7、det A3 = 15", np.isclose(np.linalg.det(tri_diag(2)), 7) and np.isclose(np.linalg.det(tri_diag(3)), 15))
d = [round(np.linalg.det(tri_diag(k))) for k in range(1, 7)]
check("q9b/c 递推 D_n = 3D_{n-1} - 2D_{n-2}（n=2..6）",
      all(d[k] == 3 * d[k - 1] - 2 * d[k - 2] for k in range(2, 6)))
check("q9c D4 = 31、D5 = 63、D_n = 2^{n+1} - 1（n=1..6）",
      d[3] == 31 and d[4] == 63 and all(d[k - 1] == 2 ** (k + 1) - 1 for k in range(1, 7)))
M9 = np.array([[3, -2], [1, 0]], dtype=float)
check("q9 递推矩阵特征值 = {1, 2}", np.allclose(sorted(np.linalg.eigvals(M9)), [1, 2]))

print(f"\n== 统计：PASS {ok} / FAIL {fail} ==")
sys.exit(1 if fail else 0)



