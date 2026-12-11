## 题目背景

评测任何「检测器」（bug 预测、垃圾邮件分类、AI 判卷）都要先算混淆矩阵，再由它导出精确率、召回率、F1。大模型时代的「评测框架」（eval harness）本质上是这套指标工程加上数据集管理。本实验（改编自南京大学《生成式软件工程》2026 秋「软件质量保障」讲与 Lab3「蒸馏你自己」）要求你从一份预测报告计算出全部核心指标。

## 实验要求

从标准输入读一个 JSON 对象：

```json
{"positive": "<正类标签>", "items": [{"label": "<真实标签>", "pred": "<预测标签>"}, ...]}
```

对每一项：真实标签 == 正类 且预测 == 正类 → TP；真实 != 正类 且预测 == 正类 → FP；真实 == 正类 且预测 != 正类 → FN；其余（真实 != 正类 且预测 != 正类）→ TN。输出：

- `tp <n> fp <n> fn <n> tn <n>`：四个计数；
- `precision <x>`：TP/(TP+FP)，保留 4 位小数（Python `f"{v:.4f}"`）；分母为 0 输出 `precision none`；
- `recall <x>`：TP/(TP+FN)，同样规则；
- `f1 <x>`：2PR/(P+R)；P 或 R 为 none、或 P+R 为 0 时输出 `f1 none`；
- `accuracy <x>`：(TP+TN)/总数，4 位小数（总数 ≥ 1 保证分母非零）。

## 输入格式

如上 JSON；items ≤ 10000，标签是不含空白的字符串。

## 输出格式

五行，如上。

## 样例

输入：

```json
{"positive": "spam", "items": [{"label": "spam", "pred": "spam"}, {"label": "spam", "pred": "ham"}, {"label": "ham", "pred": "spam"}, {"label": "ham", "pred": "ham"}, {"label": "spam", "pred": "spam"}]}
```

TP=2（第 1、5 项）、FP=1（第 3 项）、FN=1（第 2 项）、TN=1（第 4 项）。precision = 2/3 = 0.6667，recall = 2/3 = 0.6667，f1 = 2×(2/3×2/3)/(4/3) = 0.6667，accuracy = 3/5 = 0.6000。输出：

```text
tp 2 fp 1 fn 1 tn 1
precision 0.6667
recall 0.6667
f1 0.6667
accuracy 0.6000
```

## 说明与提示

- 「保留 4 位小数」用 Python 的 `f"{v:.4f}"`（四舍五入按 Python format 语义），判题逐字节比对——别自己实现舍入；
- none 的判定顺序：先算四个计数，再依次判 precision、recall、f1、accuracy 的分母；
- 想一想：为什么垃圾邮件过滤器更在意 precision 而癌症筛查更在意 recall？指标的选择本身是工程决策——这正是「蒸馏你自己」想让你内化的判断力。

## 数据范围与约束

- items ≤ 10000；时间限制 2000 毫秒，内存限制 256 MB。
