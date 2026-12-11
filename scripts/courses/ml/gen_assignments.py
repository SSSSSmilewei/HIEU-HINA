#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""吴恩达机器学习专项 站内 OJ 作业包生成脚本（改编自官方三门课编程练习，纯 Python、沙箱秒判）。

产物（全部由本脚本生成，不手改）：
  content/oj/assignments/ml/<pack>/assignment.json     公开作业包（隐藏用例留空占位）
  content/oj/assignments/ml/<pack>/files/*.py          学员起始代码（骨架）
  （读入）.staging/ml-refs/<pack>/*.py                 参考解：只在本机私有目录，本脚本只读、不内嵌、不写出
  .local/judge-data/ml__<pack>__<题>.json               完整测试数据（隐藏用例全文，判题用，不进仓库）

期望输出由参考解在宿主机实跑得出；生成器逐题自检：参考解连跑 3 遍逐字节一致；
骨架在第一个公开用例上必然报错/输出不同（保证骨架 WA）；题面中英小节结构一致。

用法：python3 scripts/courses/ml/gen_assignments.py [pack-id ...]
"""
import json
import math
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
PUB = ROOT / "content" / "oj" / "assignments" / "ml"
REFS = ROOT / ".staging" / "ml-refs"
JDATA = ROOT / ".local" / "judge-data"

PY = sys.executable if "python" in sys.executable else "python3"
HEADER = "#!/usr/bin/env python3\nimport math\nimport sys\n\n"


def run_py(code: str, stdin_text: str, tries: int = 3) -> str:
    outs = []
    with tempfile.NamedTemporaryFile("w", suffix=".py", delete=False) as f:
        f.write(code)
        path = f.name
    try:
        for _ in range(tries):
            r = subprocess.run([PY, path], input=stdin_text, capture_output=True, text=True, timeout=60)
            if r.returncode != 0:
                raise RuntimeError(f"参考解退出码 {r.returncode}：\n{r.stderr[:2000]}")
            outs.append(r.stdout)
        if len(set(outs)) != 1:
            raise RuntimeError("参考解输出不确定（三次运行不一致）")
        return outs[0]
    finally:
        Path(path).unlink(missing_ok=True)


PROBLEMS = []


def skeleton(todo, main):
    return HEADER + todo + "\n\n" + main + '\n\nif __name__ == "__main__":\n    main()\n'


def load_ref(pack: str, file: str) -> str:
    """参考解不进公开仓库：从 .staging/ml-refs/<pack>/<file> 读入（缺了就报错，绝不拿骨架顶替）。"""
    path = REFS / pack / file
    if not path.is_file():
        raise SystemExit(f"参考解缺失：{path}（出题材料只放本机 .staging，不进公开仓库）")
    return path.read_text(encoding="utf-8")


def prob(pack, pid, file, title, titleEn, difficulty, stmt, stmt_en, hints, tags, know,
         todo, main, cases, checker=("float", 1e-6), time_ms=2000):
    PROBLEMS.append({
        "pack": pack, "id": pid, "file": file, "title": title, "titleEn": titleEn,
        "difficulty": difficulty, "stmt": stmt, "stmt_en": stmt_en, "hints": hints,
        "tags": tags, "know": know, "skeleton": skeleton(todo, main),
        "solution": load_ref(pack, file), "cases": cases, "checker": checker, "time_ms": time_ms,
    })


# ================================================================ 作业 1：a1-regression

PACK_A1 = {
    "id": "a1-regression", "item": "c1-a1", "repo": "assignment/a1", "n": 1,
    "title": "作业 1：线性回归与多项式回归（梯度下降）",
    "intro": (
        "对应官方子课 1《监督学习之回归与分类》第二周的编程练习（`compute_cost`、`compute_gradient`、"
        "`gradient_descent`、`zscore_normalize_features` 与多项式特征），见[讲义 2：线性回归](/courses/ml/learn/linear-regression)。\n\n"
        "**判题环境说明**：站内沙箱是纯 Python 3.11（没有 NumPy）。官方 lab 用 NumPy 向量化一行搞定；"
        "站内题把数据规模缩小，要求你用**原生列表与循环**实现同样的数学。浮点结果按 $10^{-4}$ 容差判题（输出 6 位小数）。"
    ),
}

# ---------- A1-1 linear-regression-gd ----------
lr_todo = '''\
def compute_cost(x, y, w, b):
    """官方代价函数 J = (1/2m) * sum((w*x_i + b - y_i)^2)。"""
    # TODO
    return 0.0


def compute_gradient(x, y, w, b):
    """返回 (dJ/dw, dJ/db)：(1/m) * sum((w*x_i + b - y_i) * x_i) 与 (1/m) * sum(w*x_i + b - y_i)。"""
    # TODO
    return 0.0, 0.0
'''

lr_main = '''\
def main():
    toks = sys.stdin.read().split()
    it = iter(toks)
    m = int(next(it))
    x = [float(next(it)) for _ in range(m)]
    y = [float(next(it)) for _ in range(m)]
    w = float(next(it)); b = float(next(it))
    alpha = float(next(it)); iters = int(next(it))
    costs = []
    for t in range(iters):
        costs.append(compute_cost(x, y, w, b))
        gw, gb = compute_gradient(x, y, w, b)
        w -= alpha * gw
        b -= alpha * gb
    costs.append(compute_cost(x, y, w, b))
    for c in costs[:min(iters, 10)]:
        print(f"{c:.6f}")
    print(f"{w:.6f} {b:.6f}")
'''

prob(
    "a1-regression", "linear-regression-gd", "linreg.py",
    "第 1 题：单变量线性回归与梯度下降",
    "Task 1: Univariate Linear Regression and Gradient Descent",
    "easy",
    "实现单变量线性回归的代价函数与梯度下降（官方子课 1 第二周 lab 的 `compute_cost` / `compute_gradient`，见[讲义 2](/courses/ml/learn/linear-regression)）。\n\n"
    "**输入**（全部空白分隔）：\n\n"
    "- 第 1 行：`m` —— 训练样本数；\n"
    "- 第 2 行：`m` 个浮点数，特征 $x$；第 3 行：`m` 个浮点数，标签 $y$；\n"
    "- 第 4 行：`w b alpha iters` —— 初始参数、学习率与迭代次数（$\\text{iters} \\le 10$）。\n\n"
    "**输出**（保留 6 位小数）：\n\n"
    "- 前 `iters` 行：第 $t$ 步更新**之前**的代价 $J$（$t$ 从 0 计）；\n"
    "- 最后一行：`iters` 步之后的 $w$ 与 $b$（空格分隔）。\n\n"
    "**公式**：$J = \\dfrac{1}{2m}\\sum (wx_i + b - y_i)^2$；梯度 $\\dfrac{\\partial J}{\\partial w} = \\dfrac{1}{m}\\sum (wx_i + b - y_i)x_i$、$\\dfrac{\\partial J}{\\partial b} = \\dfrac{1}{m}\\sum (wx_i + b - y_i)$；更新 $w \\leftarrow w - \\alpha \\dfrac{\\partial J}{\\partial w}$、$b$ 同理。",
    "Implement the cost function and gradient descent for univariate linear regression (the `compute_cost` / `compute_gradient` lab of Course 1, Week 2; see [Lecture 2](/courses/ml/learn/linear-regression)).\n\n"
    "**Input** (whitespace-separated):\n\n"
    "- Line 1: `m` — number of training samples;\n"
    "- Line 2: `m` floats, the feature $x$; line 3: `m` floats, the targets $y$;\n"
    "- Line 4: `w b alpha iters` — initial parameters, learning rate, and iteration count ($\\text{iters} \\le 10$).\n\n"
    "**Output** (6 decimal places):\n\n"
    "- First `iters` lines: the cost $J$ **before** each update (counting $t$ from 0);\n"
    "- Last line: $w$ and $b$ after `iters` steps (space-separated).\n\n"
    "**Formulas**: $J = \\dfrac{1}{2m}\\sum (wx_i + b - y_i)^2$; gradients $\\dfrac{\\partial J}{\\partial w} = \\dfrac{1}{m}\\sum (wx_i + b - y_i)x_i$ and $\\dfrac{\\partial J}{\\partial b} = \\dfrac{1}{m}\\sum (wx_i + b - y_i)$; updates $w \\leftarrow w - \\alpha \\dfrac{\\partial J}{\\partial w}$, same for $b$.",
    [
        "两个函数都是先算误差 e_i = w*x_i + b - y_i，再分别乘 x_i 求均值（dw）或直接求均值（db）。",
        "代价里的 1/2 与梯度里的 1/m 求导后正好对上，别把 1/2 漏掉或多乘。",
        "先算代价再更新——输出的第 t 行是更新前的 J。",
    ],
    ["线性回归", "梯度下降", "代价函数"],
    [{"label": "讲义 2：线性回归与梯度下降", "href": "/courses/ml/learn/linear-regression"}],
    lr_todo, lr_main,
    [
        ("4\n1.0 2.0 3.0 4.0\n2.0 4.1 5.9 8.1\n0.0 0.0 0.01 5\n", False),
        ("3\n1.0 2.0 3.0\n3.0 5.0 7.0\n0.5 0.0 0.1 6\n", False),
        ("5\n0.5 1.5 2.5 3.5 4.5\n1.2 2.8 3.9 5.2 6.7\n1.0 0.5 0.02 8\n", True),
        ("2\n1.0 2.0\n1.0 2.0\n0.0 0.0 0.1 10\n", True),
    ],
)

# ---------- A1-2 multivariate-regression ----------
mv_todo = '''\
def zscore(X):
    """按列做 z-score 标准化：返回 (标准化后的新矩阵, 每列均值 mu, 每列标准差 sigma)。
    sigma 用总体标准差（除以 m）；某列 sigma == 0 时按 1 处理。"""
    # TODO
    return [], [], []


def compute_cost(X, y, w, b):
    """J = (1/2m) * sum((w·x_i + b - y_i)^2)，w 是长度 n 的向量。"""
    # TODO
    return 0.0


def compute_gradients(X, y, w, b):
    """返回 (gw 长度 n 的列表, gb)。gw_j = (1/m) * sum(err_i * x_ij)，gb = (1/m) * sum(err_i)。"""
    # TODO
    return [], 0.0
'''

mv_main = '''\
def main():
    toks = sys.stdin.read().split()
    it = iter(toks)
    m = int(next(it)); n = int(next(it))
    X = []
    for _ in range(m):
        X.append([float(next(it)) for _ in range(n)])
    y = [float(next(it)) for _ in range(m)]
    w = [float(next(it)) for _ in range(n)]
    b = float(next(it)); alpha = float(next(it)); iters = int(next(it))
    X, mu, sigma = zscore(X)
    for _ in range(iters):
        gw, gb = compute_gradients(X, y, w, b)
        for j in range(n):
            w[j] -= alpha * gw[j]
        b -= alpha * gb
    print(" ".join(f"{t:.6f}" for t in w))
    print(f"{b:.6f}")
    print(f"{compute_cost(X, y, w, b):.6f}")
'''

prob(
    "a1-regression", "multivariate-regression", "multivar.py",
    "第 2 题：多元线性回归（特征缩放 + 梯度下降）",
    "Task 2: Multivariate Linear Regression (Feature Scaling + Gradient Descent)",
    "medium",
    "实现多元线性回归：先 z-score 特征缩放，再梯度下降（官方子课 1 第二周 `zscore_normalize_features` lab，见[讲义 2](/courses/ml/learn/linear-regression)）。\n\n"
    "**输入**（全部空白分隔）：\n\n"
    "- 第 1 行：`m n` —— 样本数与特征数；\n"
    "- `m` 行：每行 `n` 个浮点数（特征）；再 `m` 个浮点数：标签 $y$；\n"
    "- 最后一行：`w_1 … w_n b alpha iters` —— 初始参数、学习率、迭代次数（$\\text{iters} \\le 200$）。\n\n"
    "**输出**（保留 6 位小数）：\n\n"
    "- 第 1 行：在**缩放后特征**上学到的 $w$（`n` 个数，空格分隔）；\n"
    "- 第 2 行：$b$；\n"
    "- 第 3 行：最终代价 $J$。\n\n"
    "**流程**：先对 $X$ 的每一列做 z-score（减均值、除总体标准差；标准差为 0 的列按 1 处理），再在缩放后的数据上跑梯度下降（公式与第 1 题相同，只是 $w$ 变成向量、点积代替乘标量）。学习率由题目数据保证收敛。",
    "Implement multivariate linear regression: z-score feature scaling first, then gradient descent (the `zscore_normalize_features` lab of Course 1, Week 2; see [Lecture 2](/courses/ml/learn/linear-regression)).\n\n"
    "**Input** (whitespace-separated):\n\n"
    "- Line 1: `m n` — samples and features;\n"
    "- `m` rows of `n` floats (features); then `m` floats: targets $y$;\n"
    "- Last line: `w_1 … w_n b alpha iters` — initial parameters, learning rate, iteration count ($\\text{iters} \\le 200$).\n\n"
    "**Output** (6 decimal places):\n\n"
    "- Line 1: the learned $w$ on the **scaled features** (`n` numbers, space-separated);\n"
    "- Line 2: $b$;\n"
    "- Line 3: the final cost $J$.\n\n"
    "**Procedure**: z-score each column of $X$ first (subtract the mean, divide by the population standard deviation; treat a zero standard deviation as 1), then run gradient descent on the scaled data (same formulas as Task 1, but $w$ is a vector and products become dot products). The data guarantees convergence at the given learning rate.",
    [
        "z-score 的 sigma 是「方差的平方根」，方差分母是 m（总体），不是 m−1。",
        "缩放只对 X 做，y 不缩放。",
        "梯度对每个参数分别更新：gw_j 是误差乘上第 j 个特征再取均值。",
    ],
    ["多元回归", "特征缩放", "梯度下降"],
    [{"label": "讲义 2：线性回归与梯度下降", "href": "/courses/ml/learn/linear-regression"}],
    mv_todo, mv_main,
    [
        ("4 2\n2104 3\n1416 2\n1534 3\n852 2\n400 232 315 178\n0.0 0.0 0.0 0.01 100\n", False),
        ("3 1\n1.0 2.0 3.0\n2.0 4.1 5.9\n0.0 0.0 0.05 50\n", False),
        ("5 3\n1.0 10.0 100.0\n2.0 20.0 200.0\n3.0 30.0 300.0\n4.0 40.0 400.0\n5.0 50.0 500.0\n5.5 12.3 88.1 155.4 231.7\n0.0 0.0 0.0 0.0 0.001 200\n", True),
        ("3 2\n1.0 1.0\n2.0 2.0\n3.0 3.0\n1.0 2.0 3.0\n0.5 0.5 0.0 0.1 20\n", True),
    ],
    time_ms=3000,
)

# ---------- A1-3 polynomial-features ----------
poly_todo = '''\
def poly_features(x, k):
    """把每个标量 x_i 变成 [x_i, x_i^2, ..., x_i^k]。"""
    # TODO
    return []


def zscore(X):
    """按列 z-score（总体标准差；sigma==0 按 1 处理），返回新矩阵。"""
    # TODO
    return []
'''

poly_main = '''\
def main():
    toks = sys.stdin.read().split()
    it = iter(toks)
    m = int(next(it)); k = int(next(it))
    x = [float(next(it)) for _ in range(m)]
    y = [float(next(it)) for _ in range(m)]
    alpha = float(next(it)); iters = int(next(it))
    X = zscore(poly_features(x, k))
    n = k
    w = [0.0] * n
    b = 0.0
    for _ in range(iters):
        gw = [0.0] * n
        gb = 0.0
        for xi, yi in zip(X, y):
            pred = sum(wj * xij for wj, xij in zip(w, xi)) + b
            err = pred - yi
            for j in range(n):
                gw[j] += err * xi[j]
            gb += err
        for j in range(n):
            w[j] -= alpha * gw[j] / m
        b -= alpha * gb / m
    total = sum((sum(wj * xij for wj, xij in zip(w, xi)) + b - yi) ** 2 for xi, yi in zip(X, y)) / (2 * m)
    print(" ".join(f"{t:.6f}" for t in w))
    print(f"{b:.6f}")
    print(f"{total:.6f}")
'''

prob(
    "a1-regression", "polynomial-features", "poly.py",
    "第 3 题：多项式回归（特征工程）",
    "Task 3: Polynomial Regression (Feature Engineering)",
    "medium",
    "实现多项式回归：先把 $x$ 扩成 $[x, x^2, \\dots, x^k]$，再缩放、梯度下降（官方「特征工程与多项式回归」小节，见[讲义 2](/courses/ml/learn/linear-regression)）。\n\n"
    "**输入**（全部空白分隔）：\n\n"
    "- 第 1 行：`m k` —— 样本数与多项式次数；\n"
    "- `m` 个浮点数：$x$；再 `m` 个浮点数：$y$；\n"
    "- 最后：`alpha iters` —— 学习率与迭代数（$\\text{iters} \\le 500$）。\n\n"
    "**输出**（保留 6 位小数）：第 1 行 $w$（`k` 个数），第 2 行 $b$，第 3 行最终代价 $J$（在缩放特征上）。\n\n"
    "**流程**：$X = \\mathrm{zscore}([x, x^2, \\dots, x^k])$，$w$、$b$ 从 0 开始做普通批量梯度下降（与第 2 题同样的公式）。",
    "Implement polynomial regression: expand $x$ into $[x, x^2, \\dots, x^k]$, then scale and run gradient descent (the feature-engineering section of the official course; see [Lecture 2](/courses/ml/learn/linear-regression)).\n\n"
    "**Input** (whitespace-separated):\n\n"
    "- Line 1: `m k` — samples and polynomial degree;\n"
    "- `m` floats: $x$; then `m` floats: $y$;\n"
    "- Finally: `alpha iters` — learning rate and iterations ($\\text{iters} \\le 500$).\n\n"
    "**Output** (6 decimal places): line 1 $w$ (`k` numbers), line 2 $b$, line 3 the final cost $J$ (on the scaled features).\n\n"
    "**Procedure**: $X = \\mathrm{zscore}([x, x^2, \\dots, x^k])$; start $w$, $b$ at zero and run plain batch gradient descent (same formulas as Task 2).",
    [
        "多项式特征是 x 的一次到 k 次幂——注意从 1 开始不是 0。",
        "x 的量级差异巨大（x 与 x³），不缩放根本收敛不了，所以必须先 z-score。",
        "梯度下降的公式和上一题完全一样，只是特征矩阵换成了多项式。",
    ],
    ["多项式回归", "特征工程", "梯度下降"],
    [{"label": "讲义 2：线性回归与梯度下降", "href": "/courses/ml/learn/linear-regression"}],
    poly_todo, poly_main,
    [
        ("6 2\n1.0 2.0 3.0 4.0 5.0 6.0\n2.1 4.3 9.4 16.2 24.9 37.1\n0.03 400\n", False),
        ("5 3\n0.5 1.0 1.5 2.0 2.5\n0.3 1.1 3.2 7.8 14.9\n0.01 500\n", False),
        ("7 2\n1.0 1.5 2.0 2.5 3.0 3.5 4.0\n1.2 2.0 4.3 7.9 14.8 24.0 37.5\n0.02 450\n", True),
        ("4 1\n1.0 2.0 3.0 4.0\n1.9 4.2 5.8 8.3\n0.1 300\n", True),
    ],
    time_ms=3000,
)

# ================================================================ 作业 2：a2-classification

PACK_A2 = {
    "id": "a2-classification", "item": "c1-a2", "repo": "assignment/a2", "n": 2,
    "title": "作业 2：逻辑回归与正则化",
    "intro": (
        "对应官方子课 1 第三周编程练习：sigmoid 与决策边界、逻辑回归的交叉熵损失与梯度下降、"
        "L2 正则化逻辑回归（官方的微芯片合格率判定数据集），见[讲义 3：逻辑回归](/courses/ml/learn/logistic-regression)。"
        "浮点结果按 $10^{-4}$ 容差判题（输出 6 位小数）。"
    ),
}

# ---------- A2-1 sigmoid-decision-boundary ----------
sig_todo = '''\
def sigmoid(z):
    """sigmoid(z) = 1 / (1 + e^{-z})。"""
    # TODO
    return 0.0
'''

sig_main = '''\
def main():
    toks = sys.stdin.read().split()
    it = iter(toks)
    n = int(next(it))
    w = [float(next(it)) for _ in range(n)]
    b = float(next(it))
    q = int(next(it))
    for _ in range(q):
        x = [float(next(it)) for _ in range(n)]
        z = sum(wi * xi for wi, xi in zip(w, x)) + b
        p = sigmoid(z)
        print(f"{z:.4f} {p:.4f} {1 if p >= 0.5 else 0}")
'''

prob(
    "a2-classification", "sigmoid-decision-boundary", "sigmoid.py",
    "第 1 题：Sigmoid、决策边界与类别预测",
    "Task 1: Sigmoid, Decision Boundary and Class Prediction",
    "easy",
    "实现 sigmoid 与逻辑回归的预测规则（官方子课 1 第三周，见[讲义 3：逻辑回归](/courses/ml/learn/logistic-regression)）。\n\n"
    "**输入**（全部空白分隔）：\n\n"
    "- 第 1 行：`n` —— 特征数；\n"
    "- 第 2 行：`n` 个浮点数（权重 $w$）+ 1 个浮点数（偏置 $b$）；\n"
    "- 第 3 行：`Q` —— 查询数；接下来 `Q` 行：每行 `n` 个浮点数（特征向量）。\n\n"
    "**输出**（每个查询一行，空格分隔三个数）：\n\n"
    "1. 线性得分 $z = w \\cdot x + b$（4 位小数）；\n"
    "2. $\\mathrm{sigmoid}(z)$（4 位小数）；\n"
    "3. 预测类别：$\\mathrm{sigmoid}(z) \\ge 0.5$ 输出 1，否则 0。\n\n"
    "**注意**：$\\mathrm{sigmoid}(z) \\ge 0.5 \\Leftrightarrow z \\ge 0$，所以决策边界就是 $w\\cdot x + b = 0$。",
    "Implement the sigmoid and the logistic-regression prediction rule (Course 1, Week 3; see [Lecture 3: Logistic Regression](/courses/ml/learn/logistic-regression)).\n\n"
    "**Input** (whitespace-separated):\n\n"
    "- Line 1: `n` — number of features;\n"
    "- Line 2: `n` floats (weights $w$) + one float (bias $b$);\n"
    "- Line 3: `Q` — number of queries; then `Q` rows of `n` floats each (feature vectors).\n\n"
    "**Output** (one line per query, three space-separated numbers):\n\n"
    "1. the linear score $z = w \\cdot x + b$ (4 decimal places);\n"
    "2. $\\mathrm{sigmoid}(z)$ (4 decimal places);\n"
    "3. the predicted class: 1 if $\\mathrm{sigmoid}(z) \\ge 0.5$, else 0.\n\n"
    "**Note**: $\\mathrm{sigmoid}(z) \\ge 0.5 \\Leftrightarrow z \\ge 0$, so the decision boundary is exactly $w\\cdot x + b = 0$.",
    [
        "math.exp(-z) 对正负 z 都安全，不用特殊处理。",
        "预测规则是 p >= 0.5 取 1——边界上的点算正类。",
        "三个输出用一行、空格分隔，顺序 z、p、类别。",
    ],
    ["sigmoid", "逻辑回归", "决策边界"],
    [{"label": "讲义 3：逻辑回归与正则化", "href": "/courses/ml/learn/logistic-regression"}],
    sig_todo, sig_main,
    [
        ("2\n1.0 -1.0 0.0\n3\n1.0 1.0\n2.0 0.0\n0.5 0.5\n", False),
        ("3\n0.5 0.5 0.5 -1.0\n4\n2.0 0.0 0.0\n0.0 2.0 0.0\n0.0 0.0 2.0\n1.0 1.0 1.0\n", False),
        ("1\n2.0 -3.0\n5\n0.0 1.0 1.5 2.0 3.0\n", True),
        ("2\n0.3 -0.7 0.1\n4\n1.0 1.0\n-1.0 -1.0\n3.0 -3.0\n-2.0 2.0\n", True),
    ],
)

# ---------- A2-2 logistic-regression-gd ----------
log_todo = '''\
def sigmoid(z):
    # TODO
    return 0.0


def compute_cost(X, y, w, b):
    """交叉熵损失：J = -(1/m) * sum(y_i*log(f_i) + (1-y_i)*log(1-f_i))，f_i = sigmoid(w·x_i + b)。"""
    # TODO
    return 0.0


def compute_gradients(X, y, w, b):
    """gw_j = (1/m) * sum((f_i - y_i) * x_ij)，gb = (1/m) * sum(f_i - y_i)。"""
    # TODO
    return [], 0.0
'''

log_main = '''\
def main():
    toks = sys.stdin.read().split()
    it = iter(toks)
    m = int(next(it)); n = int(next(it))
    X = []
    for _ in range(m):
        X.append([float(next(it)) for _ in range(n)])
    y = [float(next(it)) for _ in range(m)]
    w = [float(next(it)) for _ in range(n)]
    b = float(next(it)); alpha = float(next(it)); iters = int(next(it))
    for _ in range(iters):
        gw, gb = compute_gradients(X, y, w, b)
        for j in range(n):
            w[j] -= alpha * gw[j]
        b -= alpha * gb
    print(" ".join(f"{t:.6f}" for t in w))
    print(f"{b:.6f}")
    print(f"{compute_cost(X, y, w, b):.6f}")
'''

prob(
    "a2-classification", "logistic-regression-gd", "logreg.py",
    "第 2 题：逻辑回归的交叉熵与梯度下降",
    "Task 2: Logistic Regression Cross-Entropy and Gradient Descent",
    "medium",
    "实现逻辑回归：交叉熵损失与梯度下降（官方子课 1 第三周 `compute_cost` / `compute_gradient` lab，见[讲义 3](/courses/ml/learn/logistic-regression)）。\n\n"
    "**输入**（全部空白分隔）：\n\n"
    "- 第 1 行：`m n`；`m` 行特征（`n` 个数）；再 `m` 个 0/1 标签 $y$；\n"
    "- 最后：`w_1 … w_n b alpha iters`（$\\text{iters} \\le 500$）。\n\n"
    "**输出**（保留 6 位小数）：第 1 行 $w$；第 2 行 $b$；第 3 行最终交叉熵 $J$。\n\n"
    "**公式**：$J = -\\dfrac{1}{m}\\sum \\left[y_i\\log f_i + (1-y_i)\\log(1-f_i)\\right]$，$f_i = \\mathrm{sigmoid}(w\\cdot x_i+b)$；梯度 $\\dfrac{\\partial J}{\\partial w_j} = \\dfrac{1}{m}\\sum (f_i-y_i)x_{ij}$、$\\dfrac{\\partial J}{\\partial b} = \\dfrac{1}{m}\\sum (f_i-y_i)$。",
    "Implement logistic regression: cross-entropy loss and gradient descent (the `compute_cost` / `compute_gradient` lab of Course 1, Week 3; see [Lecture 3](/courses/ml/learn/logistic-regression)).\n\n"
    "**Input** (whitespace-separated):\n\n"
    "- Line 1: `m n`; then `m` feature rows (`n` numbers); then `m` 0/1 labels $y$;\n"
    "- Finally: `w_1 … w_n b alpha iters` ($\\text{iters} \\le 500$).\n\n"
    "**Output** (6 decimal places): line 1 $w$; line 2 $b$; line 3 the final cross-entropy $J$.\n\n"
    "**Formulas**: $J = -\\dfrac{1}{m}\\sum \\left[y_i\\log f_i + (1-y_i)\\log(1-f_i)\\right]$ with $f_i = \\mathrm{sigmoid}(w\\cdot x_i+b)$; gradients $\\dfrac{\\partial J}{\\partial w_j} = \\dfrac{1}{m}\\sum (f_i-y_i)x_{ij}$ and $\\dfrac{\\partial J}{\\partial b} = \\dfrac{1}{m}\\sum (f_i-y_i)$.",
    [
        "交叉熵的梯度形式和线性回归几乎一样，只是误差换成 (f − y)。",
        "log 里的 f 是 sigmoid 输出（0 到 1），数据保证不会取到 0 或 1 的边界。",
        "损失别忘了最前面的负号和 1/m。",
    ],
    ["逻辑回归", "交叉熵", "梯度下降"],
    [{"label": "讲义 3：逻辑回归与正则化", "href": "/courses/ml/learn/logistic-regression"}],
    log_todo, log_main,
    [
        ("4 2\n1.0 1.0\n2.0 1.0\n1.0 2.0\n2.0 2.0\n0 0 1 1\n0.0 0.0 0.0 0.5 100\n", False),
        ("3 1\n1.0 2.0 3.0\n0 0 1\n0.0 0.0 0.3 200\n", False),
        ("6 2\n0.5 0.5\n1.0 0.8\n1.5 1.2\n2.0 1.8\n2.5 2.2\n3.0 2.8\n0 0 0 1 1 1\n0.0 0.0 0.0 0.1 400\n", True),
        ("5 3\n1.0 2.0 3.0\n4.0 5.0 6.0\n7.0 8.0 9.0\n2.0 0.5 1.0\n0.0 1.0 0.5\n0 1 1 0 1\n0.1 -0.1 0.2 0.0 0.05 300\n", True),
    ],
    time_ms=3000,
)

# ---------- A2-3 regularized-logistic ----------
reg_todo = '''\
def sigmoid(z):
    # TODO
    return 0.0


def compute_cost_reg(X, y, w, b, lam):
    """交叉熵 + L2 正则：J = CE + (lam / 2m) * sum(w_j^2)。b 不正则化。"""
    # TODO
    return 0.0


def compute_gradients_reg(X, y, w, b, lam):
    """gw_j = (1/m) * sum((f_i - y_i) * x_ij) + (lam/m) * w_j；gb 同无正则版本。"""
    # TODO
    return [], 0.0
'''

reg_main = '''\
def main():
    toks = sys.stdin.read().split()
    it = iter(toks)
    m = int(next(it)); n = int(next(it))
    lam = float(next(it))
    X = []
    for _ in range(m):
        X.append([float(next(it)) for _ in range(n)])
    y = [float(next(it)) for _ in range(m)]
    w = [float(next(it)) for _ in range(n)]
    b = float(next(it)); alpha = float(next(it)); iters = int(next(it))
    for _ in range(iters):
        gw, gb = compute_gradients_reg(X, y, w, b, lam)
        for j in range(n):
            w[j] -= alpha * gw[j]
        b -= alpha * gb
    print(" ".join(f"{t:.6f}" for t in w))
    print(f"{b:.6f}")
    print(f"{compute_cost_reg(X, y, w, b, lam):.6f}")
'''

prob(
    "a2-classification", "regularized-logistic", "reglog.py",
    "第 3 题：L2 正则化逻辑回归",
    "Task 3: L2-Regularized Logistic Regression",
    "medium",
    "实现带 L2 正则化的逻辑回归（官方第三周的正则化 lab——微芯片合格率数据集的正则化版本，见[讲义 3](/courses/ml/learn/logistic-regression)）。\n\n"
    "**输入**（全部空白分隔）：\n\n"
    "- 第 1 行：`m n lam` —— 样本数、特征数、正则强度 $\\lambda$；\n"
    "- `m` 行特征；再 `m` 个 0/1 标签；\n"
    "- 最后：`w_1 … w_n b alpha iters`（$\\text{iters} \\le 500$）。\n\n"
    "**输出**（保留 6 位小数）：第 1 行 $w$；第 2 行 $b$；第 3 行最终正则化损失。\n\n"
    "**公式**：在上一题基础上加正则项——损失 $J = J_{\\text{CE}} + \\dfrac{\\lambda}{2m}\\sum w_j^2$；梯度 $\\dfrac{\\partial J}{\\partial w_j} = \\dfrac{1}{m}\\sum (f_i-y_i)x_{ij} + \\dfrac{\\lambda}{m}w_j$；**偏置 $b$ 不参与正则化**。",
    "Implement L2-regularized logistic regression (the regularized lab of Course 1, Week 3 — the regularized version of the microchip-quality dataset; see [Lecture 3](/courses/ml/learn/logistic-regression)).\n\n"
    "**Input** (whitespace-separated):\n\n"
    "- Line 1: `m n lam` — samples, features, regularization strength $\\lambda$;\n"
    "- `m` feature rows; then `m` 0/1 labels;\n"
    "- Finally: `w_1 … w_n b alpha iters` ($\\text{iters} \\le 500$).\n\n"
    "**Output** (6 decimal places): line 1 $w$; line 2 $b$; line 3 the final regularized loss.\n\n"
    "**Formulas**: on top of Task 2, add the regularization term — loss $J = J_{\\text{CE}} + \\dfrac{\\lambda}{2m}\\sum w_j^2$; gradient $\\dfrac{\\partial J}{\\partial w_j} = \\dfrac{1}{m}\\sum (f_i-y_i)x_{ij} + \\dfrac{\\lambda}{m}w_j$; **the bias $b$ is never regularized**.",
    [
        "正则项只加在 w 上，b 的梯度与上一题完全一样。",
        "损失里的正则项系数是 λ/(2m)，梯度里是 λ/m——求导后 2 和 1/2 约掉了。",
        "λ=0 时应退化为上一题的答案（自检用）。",
    ],
    ["正则化", "逻辑回归", "过拟合"],
    [{"label": "讲义 3：逻辑回归与正则化", "href": "/courses/ml/learn/logistic-regression"}],
    reg_todo, reg_main,
    [
        ("4 2 1.0\n1.0 1.0\n2.0 1.0\n1.0 2.0\n2.0 2.0\n0 0 1 1\n0.0 0.0 0.0 0.5 100\n", False),
        ("3 1 0.5\n1.0 2.0 3.0\n0 0 1\n0.5 0.0 0.3 150\n", False),
        ("6 2 10.0\n0.5 0.5\n1.0 0.8\n1.5 1.2\n2.0 1.8\n2.5 2.2\n3.0 2.8\n0 0 0 1 1 1\n1.0 1.0 0.0 0.1 400\n", True),
        ("5 2 0.0\n1.0 2.0\n2.0 1.0\n3.0 3.0\n4.0 2.0\n5.0 4.0\n0 0 1 1 1\n0.2 -0.2 0.0 0.05 250\n", True),
    ],
    time_ms=3000,
)

# ================================================================ 作业 3：a3-neural-networks

PACK_A3 = {
    "id": "a3-neural-networks", "item": "c2-a3", "repo": "assignment/a3", "n": 3,
    "title": "作业 3：前向传播、反向传播与 Softmax",
    "intro": (
        "对应官方子课 2《高级学习算法》的神经网络编程练习：咖啡豆烘焙温度/时长的需求预测前向传播、"
        "两层网络的反向传播梯度、多分类 Softmax 与交叉熵（含数值稳定写法），见[讲义 4：神经网络](/courses/ml/learn/neural-networks)"
        "与[讲义 5：训练神经网络](/courses/ml/learn/nn-training)。浮点结果按 $10^{-4}$ 容差判题（输出 6 位小数）。"
    ),
}

# ---------- A3-1 forward-propagation ----------
fw_todo = '''\
def dense(a_in, W, b):
    """一层前向传播：z_j = sum(W[i][j]*a_in[i]) + b[j]，再过 sigmoid，返回激活向量。
    注意：z 可能非常负（如 -1500），朴素写法 1/(1+e^{-z}) 会溢出；
    z < 0 时用等价形式 e^z / (1 + e^z)。"""
    # TODO
    return []
'''

fw_main = '''\
def main():
    toks = sys.stdin.read().split()
    it = iter(toks)
    n0 = int(next(it)); n1 = int(next(it)); n2 = int(next(it))
    W1 = [[float(next(it)) for _ in range(n1)] for _ in range(n0)]
    b1 = [float(next(it)) for _ in range(n1)]
    W2 = [[float(next(it)) for _ in range(n2)] for _ in range(n1)]
    b2 = [float(next(it)) for _ in range(n2)]
    x = [float(next(it)) for _ in range(n0)]
    a1 = dense(x, W1, b1)
    a2 = dense(a1, W2, b2)
    print(" ".join(f"{t:.6f}" for t in a1))
    print(" ".join(f"{t:.6f}" for t in a2))
'''

prob(
    "a3-neural-networks", "forward-propagation", "forward.py",
    "第 1 题：两层网络的前向传播",
    "Task 1: Forward Propagation Through Two Layers",
    "easy",
    "实现两层全连接网络的前向传播（官方子课 2 第一周「需求预测」lab 的 `dense` / `sequential` 函数，见[讲义 4：神经网络](/courses/ml/learn/neural-networks)）。\n\n"
    "**输入**（全部空白分隔）：\n\n"
    "- 第 1 行：`n0 n1 n2` —— 输入维、隐藏层单元数、输出单元数；\n"
    "- `W1`：`n0` 行、每行 `n1` 个数（注意是 $n_0\\times n_1$）；再 `n1` 个数：$b_1$；\n"
    "- `W2`：`n1` 行、每行 `n2` 个数；再 `n2` 个数：$b_2$；\n"
    "- 最后 `n0` 个数：输入向量 $x$。\n\n"
    "**输出**（保留 6 位小数）：第 1 行：隐藏层激活 $a^{[1]}$（`n1` 个数）；第 2 行：输出层激活 $a^{[2]}$（`n2` 个数）。\n\n"
    "**公式**：$a^{[1]} = \\mathrm{sigmoid}(W_1^{\\top} x + b_1)$，$a^{[2]} = \\mathrm{sigmoid}(W_2^{\\top} a^{[1]} + b_2)$，$\\mathrm{sigmoid}(z) = 1/(1+e^{-z})$。",
    "Implement forward propagation through a two-layer fully-connected network (the `dense` / `sequential` functions of the demand-prediction lab, Course 2, Week 1; see [Lecture 4: Neural Networks](/courses/ml/learn/neural-networks)).\n\n"
    "**Input** (whitespace-separated):\n\n"
    "- Line 1: `n0 n1 n2` — input dimension, hidden units, output units;\n"
    "- `W1`: `n0` rows of `n1` numbers each (note the $n_0\\times n_1$ shape); then `n1` numbers: $b_1$;\n"
    "- `W2`: `n1` rows of `n2` numbers; then `n2` numbers: $b_2$;\n"
    "- finally `n0` numbers: the input vector $x$.\n\n"
    "**Output** (6 decimal places): line 1 — hidden activations $a^{[1]}$ (`n1` numbers); line 2 — output activations $a^{[2]}$ (`n2` numbers).\n\n"
    "**Formulas**: $a^{[1]} = \\mathrm{sigmoid}(W_1^{\\top} x + b_1)$, $a^{[2]} = \\mathrm{sigmoid}(W_2^{\\top} a^{[1]} + b_2)$, $\\mathrm{sigmoid}(z) = 1/(1+e^{-z})$.",
    [
        "W 的形状是「输入维 × 本层单元数」：W[i][j] 是第 i 个输入到第 j 个单元的权重。",
        "一层算完把 a1 当下一层的输入再喂一次同一个函数。",
        "别忘了偏置 b[j] 加在求和之后、sigmoid 之前。",
    ],
    ["前向传播", "神经网络", "sigmoid"],
    [{"label": "讲义 4：神经网络与前向传播", "href": "/courses/ml/learn/neural-networks"}],
    fw_todo, fw_main,
    [
        ("2 3 1\n-8.0 7.0 9.0\n0.7 -0.5 1.0\n0.1 0.2 -0.3\n0.5 0.1 0.2\n0.3\n200.0 17.0\n", False),
        ("3 2 2\n1.0 0.0\n0.5 0.5\n0.0 1.0\n0.1 -0.1\n0.2 0.3\n1.0 0.0\n0.0 1.0\n0.5 -0.5\n1.0 2.0 3.0\n", False),
        ("2 4 1\n0.5 -0.3 0.8 0.1\n-0.2 0.4 0.3 0.9\n0.1 0.2 0.3 0.4\n0.5 0.1 -0.2 0.3\n-0.1\n1.0 0.5\n", True),
        ("4 3 2\n0.2 0.4 0.6\n0.1 0.3 0.5\n0.4 0.2 0.1\n0.3 0.1 0.2\n0.1 0.2 0.3\n0.5 0.4 0.3 0.2 0.1 0.3\n1.0 1.0\n0.5 0.5 0.5 0.5\n", True),
    ],
)

# ---------- A3-2 backprop-gradients ----------
bp_todo = '''\
def model_grads(X, y, W1, b1, W2, b2):
    """两层 sigmoid 网络 + 二元交叉熵。返回 (dW1, db1, dW2, db2)——对整批的平均梯度。
    dW1 与 W1 同形（n0 行 n1 列），dW2 是长度 n1 的列表（单输出）。"""
    # TODO: 前向逐样本算 a1、a2；dz2 = a2 - y；反向传给 a1
    return [], [], [], 0.0
'''

bp_main = '''\
def main():
    toks = sys.stdin.read().split()
    it = iter(toks)
    m = int(next(it)); n0 = int(next(it)); n1 = int(next(it))
    W1 = [[float(next(it)) for _ in range(n1)] for _ in range(n0)]
    b1 = [float(next(it)) for _ in range(n1)]
    W2 = [float(next(it)) for _ in range(n1)]
    b2 = float(next(it))
    X = []
    for _ in range(m):
        X.append([float(next(it)) for _ in range(n0)])
    y = [float(next(it)) for _ in range(m)]
    dW1, db1, dW2, db2 = model_grads(X, y, W1, b1, W2, b2)
    for row in dW1:
        print(" ".join(f"{t:.6f}" for t in row))
    print(" ".join(f"{t:.6f}" for t in db1))
    print(" ".join(f"{t:.6f}" for t in dW2))
    print(f"{db2:.6f}")
'''

prob(
    "a3-neural-networks", "backprop-gradients", "backprop.py",
    "第 2 题：两层网络的反向传播梯度",
    "Task 2: Backpropagation Gradients for a Two-Layer Network",
    "hard",
    "手算反向传播：对两层 sigmoid 网络（单输出、二元交叉熵）求整批平均梯度（官方子课 2 的反向传播 lab，见[讲义 4](/courses/ml/learn/neural-networks)）。\n\n"
    "**网络**：$a^{[1]} = \\mathrm{sigmoid}(W_1^{\\top}x + b_1)$（$n_1$ 维），$a^{[2]} = \\mathrm{sigmoid}(w_2^{\\top}a^{[1]} + b_2)$（标量）。\n\n"
    "**输入**（全部空白分隔）：\n\n"
    "- 第 1 行：`m n0 n1`；\n"
    "- `W1`（`n0` 行 × `n1` 列）、`b1`（`n1` 个）、`W2`（`n1` 个，单输出）、`b2`（1 个）；\n"
    "- `m` 行输入（`n0` 个）；再 `m` 个 0/1 标签。\n\n"
    "**输出**（保留 6 位小数）：\n\n"
    "- `n0` 行：$\\partial J/\\partial W_1$（与 $W_1$ 同形，每行 `n1` 个数）；\n"
    "- 1 行：$\\partial J/\\partial b_1$（`n1` 个数）；\n"
    "- 1 行：$\\partial J/\\partial W_2$（`n1` 个数）；\n"
    "- 1 行：$\\partial J/\\partial b_2$。\n\n"
    "**推导**（$m$ 取平均）：$\\delta_2 = a^{[2]} - y$（交叉熵 + sigmoid 的简洁形式）；$\\partial J/\\partial W_2 = \\delta_2 a^{[1]}$；$\\partial J/\\partial b_2 = \\delta_2$；往回传给隐藏层：$\\delta_1^{(j)} = \\delta_2 w_2^{(j)} a_1^{(j)}(1-a_1^{(j)})$；$\\partial J/\\partial W_1^{(i,j)} = \\delta_1^{(j)} x_i$、$\\partial J/\\partial b_1^{(j)} = \\delta_1^{(j)}$。",
    "Backpropagation by hand: compute batch-averaged gradients for a two-layer sigmoid network with a single output and binary cross-entropy (the backprop lab of Course 2; see [Lecture 4](/courses/ml/learn/neural-networks)).\n\n"
    "**Network**: $a^{[1]} = \\mathrm{sigmoid}(W_1^{\\top}x + b_1)$ ($n_1$ units), $a^{[2]} = \\mathrm{sigmoid}(w_2^{\\top}a^{[1]} + b_2)$ (scalar).\n\n"
    "**Input** (whitespace-separated):\n\n"
    "- Line 1: `m n0 n1`;\n"
    "- `W1` (`n0` rows × `n1` columns), `b1` (`n1` values), `W2` (`n1` values, single output), `b2` (one value);\n"
    "- `m` input rows (`n0` values); then `m` 0/1 labels.\n\n"
    "**Output** (6 decimal places):\n\n"
    "- `n0` rows: $\\partial J/\\partial W_1$ (same shape as $W_1$, `n1` values per row);\n"
    "- one row: $\\partial J/\\partial b_1$ (`n1` values);\n"
    "- one row: $\\partial J/\\partial W_2$ (`n1` values);\n"
    "- one row: $\\partial J/\\partial b_2$.\n\n"
    "**Derivation** (averaged over $m$ samples): $\\delta_2 = a^{[2]} - y$ (the compact form for cross-entropy + sigmoid); $\\partial J/\\partial W_2 = \\delta_2 a^{[1]}$; $\\partial J/\\partial b_2 = \\delta_2$; back to the hidden layer: $\\delta_1^{(j)} = \\delta_2 w_2^{(j)} a_1^{(j)}(1-a_1^{(j)})$; $\\partial J/\\partial W_1^{(i,j)} = \\delta_1^{(j)} x_i$, $\\partial J/\\partial b_1^{(j)} = \\delta_1^{(j)}$.",
    [
        "先老老实实做一遍前向（a1、a2 都要存下来），反向全靠它们。",
        "sigmoid 的导数是 a(1−a)；交叉熵配 sigmoid 的输出层误差就是 a2 − y，没有多余项。",
        "每个梯度最后都要除以 m；dW1 的形状与 W1 一样是 n0×n1。",
    ],
    ["反向传播", "梯度", "神经网络"],
    [{"label": "讲义 4：神经网络与前向传播", "href": "/courses/ml/learn/neural-networks"},
     {"label": "讲义 5：训练神经网络", "href": "/courses/ml/learn/nn-training"}],
    bp_todo, bp_main,
    [
        ("3 2 2\n1.0 0.5\n-0.5 0.3\n0.1 -0.2\n0.2 0.4 0.3\n-0.1\n1.0 2.0\n0.5 1.5\n2.5 0.5\n0 1 1\n", False),
        ("2 2 1\n0.5 0.5\n0.5 0.5\n0.0\n0.1\n1.0 1.0\n1.0 2.0\n0 1\n", False),
        ("4 3 2\n0.2 0.1\n0.3 -0.2\n0.1 0.4\n-0.3 0.2\n0.1 0.2\n0.3 -0.1\n0.5 0.4 0.2\n0.4 0.1 -0.3\n1.0 2.0 3.0 4.0\n0.2 0.5 0.8\n0.1 0.3 0.9\n0.7 0.2 0.4\n1 0 1 0\n", True),
        ("2 1 3\n0.5\n-0.4\n0.3\n0.1 -0.2 0.2\n0.6 0.3 -0.1\n0.15\n1.0 3.0\n1 0\n", True),
    ],
    time_ms=3000,
)

# ---------- A3-3 softmax-cross-entropy ----------
sm_todo = '''\
def softmax(z):
    """数值稳定 softmax：先减去最大值。"""
    # TODO
    return []


def cross_entropy(p, y):
    """交叉熵：-log(p[y])。"""
    # TODO
    return 0.0
'''

sm_main = '''\
def main():
    toks = sys.stdin.read().split()
    C = int(toks[0])
    z = [float(t) for t in toks[1:1 + C]]
    y = int(toks[1 + C])
    p = softmax(z)
    print(" ".join(f"{t:.6f}" for t in p))
    print(f"{cross_entropy(p, y):.6f}")
    grad = [pi - (1.0 if i == y else 0.0) for i, pi in enumerate(p)]
    print(" ".join(f"{t:.6f}" for t in grad))
'''

prob(
    "a3-neural-networks", "softmax-cross-entropy", "softmax.py",
    "第 3 题：Softmax、交叉熵与对 logit 的梯度",
    "Task 3: Softmax, Cross-Entropy and the Logit Gradient",
    "medium",
    "实现多分类输出层的三件套：稳定 softmax、交叉熵、对 logit 的梯度（官方子课 2 第三周「Softmax 改进实现」，见[讲义 5：训练神经网络](/courses/ml/learn/nn-training)）。\n\n"
    "**输入**（一行）：`C` 个整数——类别数；再 `C` 个浮点数——logits $z$；最后 1 个整数——真实类别 $y$。\n\n"
    "**输出**（保留 6 位小数，各一行）：\n\n"
    "1. 概率 $p = \\mathrm{softmax}(z)$（`C` 个数，和为 1）；\n"
    "2. 交叉熵损失 $-\\log p_y$；\n"
    "3. 损失对 logit 的梯度 $\\partial L/\\partial z_i = p_i - \\mathbb{1}[i = y]$（`C` 个数）。\n\n"
    "**要求**：softmax 必须用减最大值的稳定写法。",
    "Implement the three pieces of a multi-class output layer: the numerically stable softmax, cross-entropy, and the gradient with respect to the logits (the improved Softmax implementation from Course 2, Week 3; see [Lecture 5: Training Neural Networks](/courses/ml/learn/nn-training)).\n\n"
    "**Input** (one line): `C` integers — the class count; then `C` floats — the logits $z$; then one integer — the true class $y$.\n\n"
    "**Output** (6 decimal places, one line each):\n\n"
    "1. the probabilities $p = \\mathrm{softmax}(z)$ (`C` numbers summing to 1);\n"
    "2. the cross-entropy loss $-\\log p_y$;\n"
    "3. the gradient of the loss w.r.t. the logits, $\\partial L/\\partial z_i = p_i - \\mathbb{1}[i = y]$ (`C` numbers).\n\n"
    "**Requirement**: the softmax must subtract the max for numerical stability.",
    [
        "减最大值不改变结果（分子分母同乘 e^{-max}），但防溢出。",
        "梯度 p − onehot 只有真实类被减 1，其余就是 p 本身。",
        "梯度所有分量之和恰好为 0——可以自查。",
    ],
    ["softmax", "交叉熵", "多分类"],
    [{"label": "讲义 5：训练神经网络", "href": "/courses/ml/learn/nn-training"}],
    sm_todo, sm_main,
    [
        ("3\n2.0 1.0 0.1\n0\n", False),
        ("4\n0.5 -0.5 1.5 0.0\n2\n", False),
        ("5\n3.0 2.0 1.0 0.5 0.0\n4\n", True),
        ("2\n0.0 0.0\n1\n", True),
    ],
)

# ================================================================ 作业 4：a4-trees

PACK_A4 = {
    "id": "a4-trees", "item": "c2-a4", "repo": "assignment/a4", "n": 2,
    "title": "作业 4：决策树与随机森林",
    "intro": (
        "对应官方子课 2 第六周编程练习：熵与信息增益、ID3 决策树构建、有放回抽样（bagging）的随机森林，"
        "见[讲义 7：决策树与树集成](/courses/ml/learn/decision-trees)。输出全部是精确值（0/1 预测或 6 位小数）。"
    ),
}

# ---------- A4-1 entropy-information-gain ----------
ig_todo = '''\
def entropy(labels):
    """熵 H = -sum(p_c * log2(p_c))；空列表或只有一类时为 0。"""
    # TODO
    return 0.0


def info_gain(parent, left, right):
    """IG = H(parent) - (|left|/|parent|)*H(left) - (right 同理)。"""
    # TODO
    return 0.0
'''

ig_main = '''\
def main():
    toks = sys.stdin.read().split()
    it = iter(toks)
    m = int(next(it)); k = int(next(it))
    rows = []
    for _ in range(m):
        rows.append(([float(next(it)) for _ in range(k)], int(next(it))))
    f = int(next(it)); s = float(next(it))
    parent = [lab for _, lab in rows]
    left = [lab for x, lab in rows if x[f] <= s]
    right = [lab for x, lab in rows if x[f] > s]
    print(f"{entropy(parent):.6f}")
    print(f"{entropy(left):.6f}")
    print(f"{entropy(right):.6f}")
    print(f"{info_gain(parent, left, right):.6f}")
'''

prob(
    "a4-trees", "entropy-information-gain", "entropy.py",
    "第 1 题：熵与信息增益",
    "Task 1: Entropy and Information Gain",
    "easy",
    "实现决策树的核心度量：熵与信息增益（官方子课 2 第六周「测量纯度 / 选择拆分」lab，见[讲义 7：决策树](/courses/ml/learn/decision-trees)）。\n\n"
    "**输入**（全部空白分隔）：\n\n"
    "- 第 1 行：`m k` —— 样本数与特征数；\n"
    "- `m` 行：每行 `k` 个浮点数（特征）+ 1 个整数标签；\n"
    "- 最后一行：`f s` —— 用来分裂的特征下标（0 基）与阈值；规则：特征值 $\\le s$ 进左枝、$> s$ 进右枝。\n\n"
    "**输出**（保留 6 位小数，各一行）：父节点熵 $H(\\text{parent})$；左枝熵；右枝熵；信息增益\n\n"
    "$$IG = H(\\text{parent}) - \\frac{|L|}{|P|}H(L) - \\frac{|R|}{|P|}H(R)$$\n\n"
    "熵公式：$H = -\\sum_c p_c\\log_2 p_c$（只数出现过的类别）。",
    "Implement the core decision-tree measures: entropy and information gain (the measure-purity / choose-split lab of Course 2, Week 6; see [Lecture 7: Decision Trees](/courses/ml/learn/decision-trees)).\n\n"
    "**Input** (whitespace-separated):\n\n"
    "- Line 1: `m k` — samples and features;\n"
    "- `m` rows: `k` floats (features) + one integer label;\n"
    "- Last line: `f s` — the feature index (0-based) and threshold for the split; rule: values $\\le s$ go left, $> s$ go right.\n\n"
    "**Output** (6 decimal places, one line each): parent entropy $H(\\text{parent})$; left entropy; right entropy; information gain\n\n"
    "$$IG = H(\\text{parent}) - \\frac{|L|}{|P|}H(L) - \\frac{|R|}{|P|}H(R)$$\n\n"
    "Entropy: $H = -\\sum_c p_c\\log_2 p_c$ (count only the classes that appear).",
    [
        "计数用字典就行；log 的底是 2。",
        "信息增益的分母是父节点的样本数，别用左右枝之和去除（虽然它们相等）。",
        "某一枝为空时它的熵是 0——注意除零保护。",
    ],
    ["熵", "信息增益", "决策树"],
    [{"label": "讲义 7：决策树与树集成", "href": "/courses/ml/learn/decision-trees"}],
    ig_todo, ig_main,
    [
        ("6 1\n1.0 0\n2.0 0\n3.0 1\n4.0 1\n5.0 1\n6.0 0\n0 2.5\n", False),
        ("4 2\n1.0 5.0 1\n2.0 3.0 0\n3.0 1.0 1\n4.0 2.0 0\n1 2.5\n", False),
        ("8 2\n1.0 1.0 0\n1.5 2.0 0\n2.0 1.5 1\n2.5 2.5 1\n3.0 3.0 0\n3.5 1.0 1\n4.0 2.0 1\n4.5 3.5 1\n0 3.0\n", True),
        ("5 1\n1.0 1\n2.0 1\n3.0 1\n4.0 1\n5.0 1\n0 3.5\n", True),
    ],
)

# ---------- A4-2 decision-tree-build ----------
tree_todo = '''\
def entropy(labels):
    """熵（log 底 2）；空为 0。"""
    # TODO
    return 0.0


def majority(labels):
    """多数标签；平票取数值较小的标签。"""
    # TODO
    return 0


def build_tree(rows, features_left, depth, max_depth):
    """ID3：返回树。节点 = ("leaf", 预测标签) 或 ("node", 特征下标, {特征值: 子树})。
    每层选信息增益最大的特征（只用 features_left 里还没用过的）；平票取下标最小的特征；
    纯节点、无特征可用、增益 <= 0 或到达 max_depth 时出叶子。"""
    # TODO
    return ("leaf", 0)


def predict(tree, x):
    # TODO
    return 0
'''

tree_main = '''\
def main():
    toks = sys.stdin.read().split()
    it = iter(toks)
    m = int(next(it)); n = int(next(it)); D = int(next(it))
    rows = []
    for _ in range(m):
        rows.append(([int(next(it)) for _ in range(n)], int(next(it))))
    q = int(next(it))
    queries = [[int(next(it)) for _ in range(n)] for _ in range(q)]
    tree = build_tree(rows, list(range(n)), 0, D)
    for x in queries:
        print(predict(tree, x))
'''

prob(
    "a4-trees", "decision-tree-build", "tree.py",
    "第 2 题：ID3 决策树构建与预测",
    "Task 2: ID3 Decision-Tree Construction and Prediction",
    "hard",
    "实现类别特征的 ID3 决策树（官方子课 2 第六周的决策树 lab，见[讲义 7：决策树](/courses/ml/learn/decision-trees)）。\n\n"
    "**输入**（全部空白分隔）：\n\n"
    "- 第 1 行：`m n D` —— 样本数、特征数、最大深度（根为第 0 层，**子树深度达到 `D` 就出叶**）；\n"
    "- `m` 行：每行 `n` 个整数特征 + 1 个整数标签；\n"
    "- 下一行：`Q`；再 `Q` 行查询（每行 `n` 个整数特征）。\n\n"
    "**建树规则**（保证结果唯一）：\n\n"
    "- 节点纯（标签全同）→ 叶子；无可用特征、最大信息增益 $\\le 0$、或深度达 `D` → 叶子，预测多数标签（**平票取数值较小的标签**）；\n"
    "- 否则选**信息增益最大**的未用特征分裂（平票取下标最小的特征），按该特征的所有取值分叉；每条路径上每个特征只用一次。\n\n"
    "**预测**：沿树走到叶子；查询值不在子树里时输出 0。",
    "Implement the ID3 decision tree for categorical features (the decision-tree lab of Course 2, Week 6; see [Lecture 7: Decision Trees](/courses/ml/learn/decision-trees)).\n\n"
    "**Input** (whitespace-separated):\n\n"
    "- Line 1: `m n D` — samples, features, max depth (the root is level 0; **a subtree reaching depth `D` becomes a leaf**);\n"
    "- `m` rows: `n` integer features + one integer label;\n"
    "- Next line: `Q`; then `Q` query rows (`n` integer features each).\n\n"
    "**Tree rules** (kept deterministic):\n\n"
    "- a pure node is a leaf; no features left, maximum information gain $\\le 0$, or depth `D` reached → a leaf predicting the majority label (**ties break to the smaller label value**);\n"
    "- otherwise split on the unused feature with **maximum information gain** (ties break to the smallest feature index), branching over all its values; each feature is used at most once per path.\n\n"
    "**Prediction**: walk to a leaf; if a query value is missing in the subtree, output 0.",
    [
        "信息增益 = 父熵 − 按特征值分组后的加权熵；对每个候选特征都算一遍。",
        "每条路径上特征不能重复用——把 features_left 传下去时去掉当前特征。",
        "叶子标签的平票规则是「数值小的赢」，majority 里 sorted 一遍就不出错。",
    ],
    ["决策树", "id3", "信息增益"],
    [{"label": "讲义 7：决策树与树集成", "href": "/courses/ml/learn/decision-trees"}],
    tree_todo, tree_main,
    [
        ("6 2 2\n1 1 0\n1 0 0\n0 1 1\n0 0 1\n1 1 1\n0 0 0\n4\n1 1\n1 0\n0 1\n0 0\n", False),
        ("5 2 1\n1 1 1\n1 0 1\n0 1 0\n0 0 0\n1 0 1\n3\n1 1\n0 0\n1 0\n", False),
        ("8 3 2\n1 2 1 0\n1 2 2 0\n2 1 1 1\n2 1 2 1\n1 1 1 1\n1 1 2 0\n2 2 1 1\n2 2 2 1\n4\n1 2 1\n2 1 2\n1 1 1\n2 2 2\n", True),
        ("7 2 3\n1 0 1\n2 1 0\n3 0 1\n1 1 0\n2 0 0\n3 1 1\n2 2 1\n3\n1 0\n2 1\n3 1\n", True),
    ],
)

# ---------- A4-3 bagged-forest ----------
rf_todo = '''\
def entropy(labels):
    # TODO
    return 0.0


def majority(labels):
    """多数标签；平票取数值较小的标签。"""
    # TODO
    return 0


def build_tree(rows, features_left, depth, max_depth):
    # TODO: 与第 2 题相同的 ID3 规则
    return ("leaf", 0)


def predict(tree, x):
    # TODO
    return 0
'''

rf_main = '''\
def main():
    toks = sys.stdin.read().split()
    it = iter(toks)
    m = int(next(it)); n = int(next(it)); D = int(next(it)); B = int(next(it))
    rows = []
    for _ in range(m):
        rows.append(([int(next(it)) for _ in range(n)], int(next(it))))
    bootstraps = []
    for _ in range(B):
        bootstraps.append([int(next(it)) for _ in range(m)])
    q = int(next(it))
    queries = [[int(next(it)) for _ in range(n)] for _ in range(q)]
    forest = []
    for idxs in bootstraps:
        sub = [rows[i] for i in idxs]
        forest.append(build_tree(sub, list(range(n)), 0, D))
    for x in queries:
        votes = {}
        for tree in forest:
            lab = predict(tree, x)
            votes[lab] = votes.get(lab, 0) + 1
        best = None
        for lab in sorted(votes):
            if best is None or votes[lab] > votes[best]:
                best = lab
        print(best)
'''

prob(
    "a4-trees", "bagged-forest", "forest.py",
    "第 3 题：Bagging 随机森林（有放回抽样 + 投票）",
    "Task 3: Bagged Random Forest (Bootstrap + Majority Vote)",
    "hard",
    "实现 bagging：给定 `B` 组**显式提供**的有放回抽样索引，每组建一棵深度受限的 ID3 树，森林投票（官方子课 2 第六周「使用多个决策树」lab，见[讲义 7：决策树](/courses/ml/learn/decision-trees)）。\n\n"
    "**输入**（全部空白分隔）：\n\n"
    "- 第 1 行：`m n D B` —— 样本数、特征数、每棵树的最大深度、树的数量；\n"
    "- `m` 行训练数据（`n` 个整数特征 + 标签）；\n"
    "- `B` 行：每行 `m` 个 0 基索引（这棵树的 bootstrap 样本，允许重复）；\n"
    "- 下一行 `Q`；再 `Q` 行查询。\n\n"
    "**建树**：与第 2 题完全相同的 ID3 规则（纯节点/无特征/增益 $\\le 0$/深度到 `D` 出叶；多数标签平票取小；特征增益平票取下标小）。\n\n"
    "**预测**：每棵树投一票，**平票取数值较小的标签**。",
    "Implement bagging: given `B` **explicitly provided** bootstrap index lists, grow one depth-limited ID3 tree per list, then let the forest vote (the using-multiple-decision-trees lab of Course 2, Week 6; see [Lecture 7: Decision Trees](/courses/ml/learn/decision-trees)).\n\n"
    "**Input** (whitespace-separated):\n\n"
    "- Line 1: `m n D B` — samples, features, per-tree max depth, number of trees;\n"
    "- `m` training rows (`n` integer features + label);\n"
    "- `B` rows: `m` 0-based indices each (that tree's bootstrap sample; repeats allowed);\n"
    "- Next line `Q`; then `Q` query rows.\n\n"
    "**Trees**: exactly the ID3 rules of Task 2 (pure node / no features / gain $\\le 0$ / depth `D` → leaf; majority-label ties break to the smaller label; feature-gain ties break to the smaller index).\n\n"
    "**Prediction**: each tree casts one vote; **ties break to the smaller label value**.",
    [
        "bootstrap 行里同一索引出现几次，样本就被复制几次——直接 rows[i] 取就行。",
        "每棵树独立从头建，特征集也是完整的。",
        "投票统计完别忘了平票取小标签。",
    ],
    ["随机森林", "bagging", "集成学习"],
    [{"label": "讲义 7：决策树与树集成", "href": "/courses/ml/learn/decision-trees"}],
    rf_todo, rf_main,
    [
        ("6 2 2 3\n1 1 0\n1 0 0\n0 1 1\n0 0 1\n1 1 1\n0 0 0\n0 1 2 3 0 1\n5 4 3 2 1 0\n0 0 1 1 2 2\n2\n1 1\n0 1\n", False),
        ("5 2 1 2\n1 1 1\n0 1 1\n1 0 0\n0 0 0\n1 0 1\n0 1 2 3 4\n4 3 2 1 0\n3\n1 1\n0 0\n1 0\n", False),
        ("8 3 2 4\n1 2 1 0\n1 2 2 0\n2 1 1 1\n2 1 2 1\n1 1 1 1\n1 1 2 0\n2 2 1 1\n2 2 2 1\n0 1 2 3 4 5 6 7\n7 6 5 4 3 2 1 0\n0 2 4 6 0 2 4 6\n1 3 5 7 1 3 5 7\n4\n1 2 1\n2 1 2\n1 1 1\n2 2 2\n", True),
        ("7 2 2 3\n1 0 1\n2 1 0\n3 0 1\n1 1 0\n2 0 0\n3 1 1\n2 2 1\n0 0 1 2 3 4 5\n5 4 3 2 1 0 6\n1 3 5 0 2 4 6\n3\n1 0\n2 1\n3 1\n", True),
    ],
    time_ms=3000,
)

# ================================================================ 作业 5：a5-unsupervised

PACK_A5 = {
    "id": "a5-unsupervised", "item": "c3-a5", "repo": "assignment/a5", "n": 3,
    "title": "作业 5：K-Means、异常检测与协同过滤",
    "intro": (
        "对应官方子课 3《无监督学习、推荐系统与强化学习》三块编程练习：K-Means 聚类、高斯异常检测、"
        "协同过滤推荐（见[讲义 8：K-Means](/courses/ml/learn/kmeans)、[讲义 9：异常检测](/courses/ml/learn/anomaly-detection)"
        "与[讲义 10：推荐系统](/courses/ml/learn/recommender-systems)）。浮点按 $10^{-4}$ 容差判题（输出 6 位小数）。"
    ),
}

# ---------- A5-1 k-means ----------
km_todo = '''\
def assign_clusters(points, centroids):
    """返回每个点的簇下标（0 基；到多个质心等距时取下标最小的）。"""
    # TODO
    return []


def update_centroids(points, assign, k):
    """返回新的质心列表（每簇的点均值；空簇的质心保持原位——由调用方传入旧质心处理）。"""
    # TODO
    return []
'''

km_main = '''\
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
'''

prob(
    "a5-unsupervised", "k-means", "kmeans.py",
    "第 1 题：K-Means（给定初始质心的 Lloyd 迭代）",
    "Task 1: K-Means (Lloyd Iterations from Given Centroids)",
    "medium",
    "实现 K-Means 的「分配—更新」循环（官方子课 3 第一周 `find_closest_centroids` / `compute_centroids` lab，见[讲义 8：K-Means](/courses/ml/learn/kmeans)）。\n\n"
    "**输入**（全部空白分隔）：\n\n"
    "- 第 1 行：`k d m iters` —— 簇数、维度、点数、迭代次数（$\\text{iters} \\le 30$）；\n"
    "- `m` 行：每行 `d` 个浮点数（点）；\n"
    "- `k` 行：每行 `d` 个浮点数（**初始质心，显式给出保证确定性**）。\n\n"
    "**输出**（保留 6 位小数）：\n\n"
    "- 前 `k` 行：最终质心（每行 `d` 个数）；\n"
    "- 1 行：每个点的簇下标（0 基，空格分隔）；\n"
    "- 1 行：inertia（各点到所属质心的**平方**距离之和）。\n\n"
    "**规则**：每次迭代先分配（欧氏距离**平方**比较即可，等距取下标最小的簇）、再更新（簇均值）；空簇的质心保持不动。",
    "Implement the assignment-update loop of K-Means (the `find_closest_centroids` / `compute_centroids` lab of Course 3, Week 1; see [Lecture 8: K-Means](/courses/ml/learn/kmeans)).\n\n"
    "**Input** (whitespace-separated):\n\n"
    "- Line 1: `k d m iters` — clusters, dimension, points, iterations ($\\text{iters} \\le 30$);\n"
    "- `m` rows of `d` floats (points);\n"
    "- `k` rows of `d` floats (**initial centroids, given explicitly for determinism**).\n\n"
    "**Output** (6 decimal places):\n\n"
    "- First `k` lines: final centroids (`d` numbers each);\n"
    "- One line: each point's cluster index (0-based, space-separated);\n"
    "- One line: the inertia (sum of **squared** distances to the assigned centroid).\n\n"
    "**Rules**: per iteration, assign first (compare squared Euclidean distances; ties to the smallest cluster index), then update (cluster means); an empty cluster keeps its centroid.",
    [
        "比较距离用平方和就够了，不用开方。",
        "空簇（没有任何点分到）质心保持原样——题目数据也可能构造出这种情形。",
        "inertia 是平方距离和，别开方。",
    ],
    ["k-means", "聚类", "无监督学习"],
    [{"label": "讲义 8：K-Means 聚类", "href": "/courses/ml/learn/kmeans"}],
    km_todo, km_main,
    [
        ("2 2 6 5\n1.0 1.0\n1.5 2.0\n3.0 4.0\n5.0 7.0\n3.5 5.0\n4.5 5.0\n1.0 1.0\n5.0 5.0\n", False),
        ("3 1 7 4\n1.0\n2.0\n10.0\n11.0\n50.0\n51.0\n52.0\n1.0\n11.0\n50.0\n", False),
        ("2 3 8 6\n0.0 0.0 0.0\n1.0 1.0 0.5\n9.0 9.0 9.0\n10.0 8.0 9.5\n0.5 0.5 0.2\n8.5 9.5 9.2\n5.0 5.0 5.0\n1.2 0.8 0.4\n1.0 1.0 1.0\n9.0 9.0 9.0\n", True),
        ("3 2 9 8\n1.0 1.0\n1.2 0.9\n0.8 1.1\n5.0 5.0\n5.2 4.9\n4.8 5.1\n9.0 1.0\n9.1 0.9\n8.9 1.1\n1.0 1.0\n5.0 5.0\n9.0 1.0\n", True),
    ],
    time_ms=3000,
)

# ---------- A5-2 gaussian-anomaly ----------
ga_todo = '''\
def fit_gaussian(data):
    """按列估计 mu_j 与 sigma_j^2（MLE，除以 m）。返回 (mu 列表, var 列表)。"""
    # TODO
    return [], []


def gaussian_pdf(x, mu, var):
    """独立高斯之积：prod_j N(x_j; mu_j, var_j)。"""
    # TODO
    return 0.0
'''

ga_main = '''\
def main():
    toks = sys.stdin.read().split()
    it = iter(toks)
    m = int(next(it)); n = int(next(it))
    data = []
    for _ in range(m):
        data.append([float(next(it)) for _ in range(n)])
    t = int(next(it))
    tests = []
    for _ in range(t):
        tests.append([float(next(it)) for _ in range(n)])
    mu, var = fit_gaussian(data)
    for x in tests:
        print(f"{gaussian_pdf(x, mu, var):.6e}")
'''

prob(
    "a5-unsupervised", "gaussian-anomaly", "anomaly.py",
    "第 2 题：高斯异常检测",
    "Task 2: Gaussian Anomaly Detection",
    "medium",
    "实现高斯异常检测：在正常样本上按维拟合高斯，再算测试样本的概率密度（官方子课 3 第二周 `estimate_gaussian` / `multivariate_gaussian` lab，见[讲义 9：异常检测](/courses/ml/learn/anomaly-detection)）。\n\n"
    "**输入**（全部空白分隔）：\n\n"
    "- 第 1 行：`m n` —— 正常样本数与维度；\n"
    "- `m` 行正常样本；\n"
    "- 下一行：`t`；再 `t` 行测试样本。\n\n"
    "**输出**：每个测试样本一行，概率密度 $p(x) = \\prod_j \\dfrac{1}{\\sqrt{2\\pi\\sigma_j^2}}\\exp\\!\\left(-\\dfrac{(x_j-\\mu_j)^2}{2\\sigma_j^2}\\right)$，用**科学计数法**输出（如 `%.6e`）。\n\n"
    "**估计**：$\\mu_j$、$\\sigma_j^2$ 用 MLE（方差分母是 $m$）。",
    "Implement Gaussian anomaly detection: fit per-dimension Gaussians on normal samples, then evaluate test-sample densities (the `estimate_gaussian` / `multivariate_gaussian` lab of Course 3, Week 2; see [Lecture 9: Anomaly Detection](/courses/ml/learn/anomaly-detection)).\n\n"
    "**Input** (whitespace-separated):\n\n"
    "- Line 1: `m n` — number of normal samples and dimension;\n"
    "- `m` rows of normal samples;\n"
    "- Next line: `t`; then `t` test rows.\n\n"
    "**Output**: one line per test sample — the density $p(x) = \\prod_j \\dfrac{1}{\\sqrt{2\\pi\\sigma_j^2}}\\exp\\!\\left(-\\dfrac{(x_j-\\mu_j)^2}{2\\sigma_j^2}\\right)$ in **scientific notation** (e.g. `%.6e`).\n\n"
    "**Estimation**: $\\mu_j$ and $\\sigma_j^2$ by MLE (variance denominator $m$).",
    [
        "每维独立估计：均值是列均值，方差是列的均方偏差（除 m）。",
        "概率密度是各维密度的连乘，别忘了 1/sqrt(2πσ²) 这一项。",
        "输出用 %.6e——密度可能非常小（正常点 ≈1e-2、异常点 ≈1e-8）。",
    ],
    ["异常检测", "高斯分布", "无监督学习"],
    [{"label": "讲义 9：高斯异常检测", "href": "/courses/ml/learn/anomaly-detection"}],
    ga_todo, ga_main,
    [
        ("4 2\n1.0 2.0\n1.1 2.1\n0.9 1.9\n1.0 2.0\n3\n1.0 2.0\n1.2 2.2\n5.0 5.0\n", False),
        ("5 1\n10.0\n10.2\n9.8\n10.1\n9.9\n3\n10.0\n10.5\n15.0\n", False),
        ("6 3\n0.5 1.0 2.0\n0.6 1.1 2.1\n0.4 0.9 1.9\n0.55 1.05 2.05\n0.45 0.95 1.95\n0.5 1.0 2.0\n4\n0.5 1.0 2.0\n0.7 1.2 2.2\n1.0 1.5 3.0\n3.0 5.0 8.0\n", True),
        ("3 2\n0.0 0.0\n1.0 1.0\n2.0 2.0\n2\n1.0 1.0\n-1.0 -1.0\n", True),
    ],
)

# ---------- A5-3 collaborative-filtering ----------
cf_todo = '''\
def cofilter_cost(Y, R, X, W, b, lam):
    """J = (1/2) * sum_{r(i,j)=1} (w_j·x_i + b_j - y_ij)^2
         + (lam/2) * (sum ||x_i||^2 + sum ||w_j||^2)。"""
    # TODO
    return 0.0


def cofilter_step(Y, R, X, W, b, alpha, lam):
    """一步梯度下降（对 X、W、b 同时更新，用更新前的值算梯度），原地修改。"""
    # TODO
    return
'''

cf_main = '''\
def main():
    toks = sys.stdin.read().split()
    it = iter(toks)
    nm = int(next(it)); nu = int(next(it)); f = int(next(it))
    Y = [[float(next(it)) for _ in range(nu)] for _ in range(nm)]
    R = [[int(next(it)) for _ in range(nu)] for _ in range(nm)]
    X = [[float(next(it)) for _ in range(f)] for _ in range(nm)]
    W = [[float(next(it)) for _ in range(f)] for _ in range(nu)]
    b = [float(next(it)) for _ in range(nu)]
    alpha = float(next(it)); lam = float(next(it)); iters = int(next(it))
    for _ in range(iters):
        cofilter_step(Y, R, X, W, b, alpha, lam)
    print(f"{cofilter_cost(Y, R, X, W, b, lam):.6f}")
    q = int(next(it))
    for _ in range(q):
        u = int(next(it)); i = int(next(it))
        pred = sum(X[i][k] * W[u][k] for k in range(f)) + b[u]
        print(f"{pred:.6f}")
'''

prob(
    "a5-unsupervised", "collaborative-filtering", "cofilter.py",
    "第 3 题：协同过滤推荐（隐向量梯度下降）",
    "Task 3: Collaborative Filtering (Latent-Factor Gradient Descent)",
    "hard",
    "实现协同过滤：物品隐向量 $x_i$ 与用户隐向量 $w_j$ 一起梯度下降，最小化评分矩阵上的平方误差 + L2 正则（官方子课 3 第三周 `cofi_cost_func` lab，见[讲义 10：推荐系统](/courses/ml/learn/recommender-systems)）。\n\n"
    "**输入**（全部空白分隔）：\n\n"
    "- 第 1 行：`nm nu f` —— 物品（电影）数、用户数、隐向量维数；\n"
    "- `nm` 行：每行 `nu` 个数——评分矩阵 $Y$（未评分处填 0，但以 $R$ 为准）；\n"
    "- 再 `nm` 行：每行 `nu` 个 0/1——指示矩阵 $R$（1 = 已评分）；\n"
    "- 再 `nm` 行：物品隐向量初值 $X$（每行 `f` 个）；\n"
    "- 再 `nu` 行：用户隐向量初值 $W$；再 `nu` 个数：偏置 $b$；\n"
    "- 最后：`alpha lambda iters`（$\\text{iters} \\le 100$）、`Q`、`Q` 行 `u i`（0 基，预测 $Y_{u,i}$... 即用户 u 对物品 i 的评分）。\n\n"
    "**损失**：$J = \\dfrac{1}{2}\\sum_{r(i,j)=1}(w_j\\cdot x_i + b_j - y_{ij})^2 + \\dfrac{\\lambda}{2}\\left(\\sum_i\\|x_i\\|^2 + \\sum_j\\|w_j\\|^2\\right)$；$b$ 不正则化。梯度对每个已评分格子算误差，更新 $x_i \\leftarrow x_i - \\alpha(g_{x_i} + \\lambda x_i)$（$W$ 同理，同步更新用旧值）。\n\n"
    "**输出**（保留 6 位小数）：第 1 行：最终 $J$；接下来 `Q` 行：各查询的预测评分 $w_u\\cdot x_i + b_u$。",
    "Implement collaborative filtering: jointly gradient-descend item vectors $x_i$ and user vectors $w_j$ to fit the rating matrix with L2 regularization (the `cofi_cost_func` lab of Course 3, Week 3; see [Lecture 10: Recommender Systems](/courses/ml/learn/recommender-systems)).\n\n"
    "**Input** (whitespace-separated):\n\n"
    "- Line 1: `nm nu f` — items (movies), users, latent dimension;\n"
    "- `nm` rows of `nu` numbers — the rating matrix $Y$ (0 where unrated, but trust $R$);\n"
    "- then `nm` rows of `nu` 0/1 values — the indicator matrix $R$ (1 = rated);\n"
    "- then `nm` rows: initial item vectors $X$ (`f` numbers each);\n"
    "- then `nu` rows: initial user vectors $W$; then `nu` numbers: biases $b$;\n"
    "- finally: `alpha lambda iters` ($\\text{iters} \\le 100$), `Q`, and `Q` rows `u i` (0-based; predict user u's rating of item i).\n\n"
    "**Loss**: $J = \\dfrac{1}{2}\\sum_{r(i,j)=1}(w_j\\cdot x_i + b_j - y_{ij})^2 + \\dfrac{\\lambda}{2}\\left(\\sum_i\\|x_i\\|^2 + \\sum_j\\|w_j\\|^2\\right)$; $b$ is not regularized. Gradients use each rated cell's error; updates $x_i \\leftarrow x_i - \\alpha(g_{x_i} + \\lambda x_i)$ (likewise $W$; simultaneous updates use the old values).\n\n"
    "**Output** (6 decimal places): line 1 — the final $J$; then `Q` lines of predicted ratings $w_u\\cdot x_i + b_u$.",
    [
        "误差只在 r(i,j)=1 的格子上累加——R 的作用就是挑出这些格子。",
        "x_i 的梯度是 Σ_j err·w_j，w_j 的梯度是 Σ_i err·x_i，注意求和方向。",
        "正则只乘在参数上（λx、λw），偏置 b 不动；每步更新用同一步的旧值。",
    ],
    ["协同过滤", "推荐系统", "隐向量"],
    [{"label": "讲义 10：推荐系统", "href": "/courses/ml/learn/recommender-systems"}],
    cf_todo, cf_main,
    [
        ("4 3 2\n5 3 0\n4 0 1\n0 5 4\n2 1 3\n1 1 0\n1 0 1\n0 1 1\n1 1 1\n0.5 0.2\n0.3 0.4\n0.1 0.6\n0.2 0.3\n0.4 0.5\n0.6 0.1\n0.2 0.3\n0.1 0.2 0.3\n0.01 0.1 40\n2\n0 0\n2 1\n", False),
        ("3 2 1\n4 0\n0 5\n1 2\n1 0\n0 1\n1 1\n0.5\n1.0\n0.5\n0.8\n0.3\n0.1 0.05\n0.05 0.5 30\n2\n1 0\n0 1\n", False),
        ("5 4 2\n5 4 0 1\n4 0 2 0\n0 3 4 0\n1 0 5 3\n0 2 0 4\n1 1 0 1\n1 0 1 0\n0 1 1 0\n1 0 1 1\n0 1 0 1\n0.3 0.1\n0.2 0.4\n0.5 0.2\n0.1 0.6\n0.4 0.3\n0.2 0.5\n0.6 0.1\n0.3 0.2\n0.5 0.4\n0.1 0.3 0.2 0.4\n0.01 0.2 60\n3\n0 0\n2 3\n1 4\n", True),
        ("2 2 2\n3 4\n5 1\n1 1\n1 1\n0.2 0.1\n0.3 0.4\n0.1 0.5\n0.2 0.3\n0.4 0.1\n0.02 0.1 50\n2\n0 0\n1 1\n", True),
    ],
    time_ms=4000,
)

# ================================================================ 写出

PACKS = [PACK_A1, PACK_A2, PACK_A3, PACK_A4, PACK_A5]


def build_pack(pack):
    problems = [p for p in PROBLEMS if p["pack"] == pack["id"]]
    prob_jsons = []
    for p in problems:
        cases_full = []
        for inp, hidden in p["cases"]:
            out = run_py(p["solution"], inp)
            cases_full.append({"input": inp, "output": out, "hidden": hidden})
        skel_fail = False
        skel_out = None
        try:
            skel_out = run_py(p["skeleton"], p["cases"][0][0], tries=1)
        except Exception:
            skel_fail = True
        if not skel_fail:
            expect = run_py(p["solution"], p["cases"][0][0], tries=1)
            if skel_out is not None and skel_out.strip() == expect.strip():
                raise RuntimeError(f"{p['id']}：骨架在第一个用例上的输出与参考解相同，骨架不可能判 WA")
        zh_secs = [ln for ln in p["stmt"].split("\n") if ln.startswith("**")]
        en_secs = [ln for ln in p["stmt_en"].split("\n") if ln.startswith("**")]
        if len(zh_secs) != len(en_secs):
            raise RuntimeError(f"{p['id']}：题面小节数不一致 zh={len(zh_secs)} en={len(en_secs)}")
        tests = {
            "kind": "io",
            "cases": [
                {"input": c["input"], "output": c["output"] if not c["hidden"] else "", "hidden": c["hidden"]}
                for c in cases_full
            ],
            "compare": "exact",
        }
        if p["checker"]:
            tests["checker"] = {"kind": "float", "epsilon": p["checker"][1]}
        prob_json = {
            "format": "hiana-problem@1",
            "id": p["id"],
            "title": p["title"],
            "titleEn": p["titleEn"],
            "kind": "function",
            "languages": ["python"],
            "difficulty": p["difficulty"],
            "statement": p["stmt"],
            "statementEn": p["stmt_en"],
            "editable": [p["file"]],
            "focus": {"file": p["file"]},
            "tests": tests,
            "timeMs": p["time_ms"],
            "memoryMb": 256,
            "knowledge": list(p["know"]),
            "hints": p["hints"],
            "tags": p["tags"],
        }
        prob_jsons.append((p, prob_json, cases_full))

    pub_dir = PUB / pack["id"]
    files_dir = pub_dir / "files"
    files_dir.mkdir(parents=True, exist_ok=True)
    for p, _, _ in prob_jsons:
        (files_dir / p["file"]).write_text(p["skeleton"], encoding="utf-8")
    course_map = {1: "https://www.coursera.org/learn/machine-learning",
                  2: "https://www.coursera.org/learn/advanced-learning-algorithms",
                  3: "https://www.coursera.org/learn/unsupervised-learning-recommenders-reinforcement-learning"}
    assignment = {
        "format": "hiana-assignment@1",
        "course": "ml",
        "id": pack["id"],
        "title": pack["title"],
        "semester": "sp22",
        "language": "zh",
        "source": course_map[pack["n"]],
        "license": "题目改编自 Andrew Ng《Machine Learning Specialization》官方编程练习（DeepLearning.AI & Stanford Online，Coursera）；站内判题改造（纯 Python、数据规模裁剪）海纳协会。仅供本校师生内部非商业学习交流使用。",
        "item": pack["item"],
        "repoDir": pack["repo"],
        "intro": pack["intro"],
        "problems": [pj for _, pj, _ in prob_jsons],
    }
    (pub_dir / "assignment.json").write_text(json.dumps(assignment, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")

    JDATA.mkdir(parents=True, exist_ok=True)
    for p, _, cases_full in prob_jsons:
        flat = f"ml__{pack['id']}__{p['id']}"
        tests = {
            "kind": "io",
            "cases": [{"input": c["input"], "output": c["output"], "hidden": c["hidden"]} for c in cases_full],
            "compare": "exact",
        }
        if p["checker"]:
            tests["checker"] = {"kind": "float", "epsilon": p["checker"][1]}
        (JDATA / f"{flat}.json").write_text(
            json.dumps({"id": f"ml/{pack['id']}/{p['id']}", "tests": tests}, ensure_ascii=False, indent=1) + "\n",
            encoding="utf-8")

    n_pub = sum(1 for _, _, cs in prob_jsons for c in cs if not c["hidden"])
    n_hidden = sum(1 for _, _, cs in prob_jsons for c in cs if c["hidden"])
    print(f"✓ {pack['id']}：{len(prob_jsons)} 题 / 公开 {n_pub} + 隐藏 {n_hidden} 用例；判题数据已写出（参考解读自 .staging）")


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    selected = [p for p in PACKS if p["id"] in args] or PACKS
    for pack in selected:
        build_pack(pack)
    print(f"共 {len(PROBLEMS)} 道题")


if __name__ == "__main__":
    main()
