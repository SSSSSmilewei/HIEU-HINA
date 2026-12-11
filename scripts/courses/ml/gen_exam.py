#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""吴恩达机器学习专项结课考核生成（content/exams/ml-final.json，hiana-exam@1）。

覆盖三门子课核心考点，24 题、5 大题、共 100 分。数值题答案在本脚本内用 Python
重算校验（CHECKS 表），不过不写文件。

用法：python3 scripts/courses/ml/gen_exam.py
"""
import json
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / "content" / "exams" / "ml-final.json"

CHECKS = []


def _reg(qid, declared, expr):
    CHECKS.append((qid, declared, expr))


def text(qid, pts, prompt, accept, explain):
    return {"id": qid, "type": "text", "points": pts, "prompt": prompt, "accept": accept, "explain": explain}


def choice(qid, pts, prompt, options, answer, explain):
    return {"id": qid, "type": "choice", "points": pts, "prompt": prompt, "choices": options, "answer": answer, "explain": explain}


def multi(qid, pts, prompt, options, answers, explain):
    return {"id": qid, "type": "multi", "points": pts, "prompt": prompt, "choices": options, "answers": answers, "explain": explain}


EXAM = {
    "format": "hiana-exam@1",
    "id": "ml-final",
    "course": "ml",
    "item": "exam-final",
    "title": "结课考核（覆盖三门子课核心考点）",
    "source": "Machine Learning Specialization（DeepLearning.AI & Stanford Online，Coursera 2022 版）官方课程内容改编",
    "license": "题目为海纳协会依据 Andrew Ng《Machine Learning Specialization》官方课程内容改编；仅协会内部学习交流使用。",
    "minutes": 60,
    "pass": 0.7,
    "certificate": False,
    "intro": (
        "范围：线性回归与梯度下降、逻辑回归与正则化、神经网络与训练技巧、模型评估与偏差方差、决策树与随机森林、"
        "K-Means、异常检测、推荐系统与强化学习入门——对应三门子课全部 11 个讲座条目。\n\n"
        "- 限时 60 分钟，点「开始」后计时，到时自动交卷；作答自动保存。\n"
        "- 可以看讲义和自己的笔记，**不能**用 AI，也不要和别人讨论；测验进行中作业台的 AI 助教会停用。\n"
        "- 数值题算出准确值（按题目要求保留位数）；填空题忽略首尾空白。交卷后能看到每题得分、答案和讲解，可以重考，成绩取最好的一次。"
    ),
    "sections": [
        {
            "title": "第 1 大题：回归与分类（20 分）",
            "intro": "",
            "questions": [
                text("q1", 4,
                     "单变量线性回归 $f_{w,b}(x)=wx+b$。只有一个样本 $x=3$、$y=10$，取 $w=2$、$b=1$。按官方代价 $J=\\dfrac{1}{2m}\\sum(f-y)^2$，$J$ 等于多少？",
                     ["4.5", "4.50"],
                     "$f(3)=7$，误差 $=-3$，$J=\\tfrac{9}{2}=4.5$。"),
                text("q2", 4,
                     "接上题：梯度 $\\dfrac{\\partial J}{\\partial w}=\\dfrac{1}{m}\\sum(f-y)x$ 等于多少？",
                     ["-9", "−9", "-9.0"],
                     "$(7-10)\\times 3 = -9$。梯度下降用它把 $w$ 往减小误差的方向推。"),
                choice("q3", 4,
                       "学习率 $\\alpha$ 过大时，梯度下降会？",
                       ["来回跨过谷底、损失震荡甚至发散", "收敛得更快", "不受影响", "自动变小"], 0,
                       "$\\alpha$ 太大每步越过最小值来回弹；太小则收敛极慢。官方建议跨数量级试探。"),
                text("q4", 4,
                     "$\\mathrm{sigmoid}(z)=\\dfrac{1}{1+e^{-z}}$。$\\mathrm{sigmoid}(2)$ 等于多少（保留 4 位小数）？",
                     ["0.8808", "0.881", "0.88"],
                     "$1/(1+e^{-2}) = 0.8808$。sigmoid 把任意得分压进 $(0,1)$ 当概率用。"),
                choice("q5", 4,
                       "正则化强度 $\\lambda$ 取得过大，逻辑回归会？",
                       ["欠拟合（高偏差）：权重被压向 0、边界过度平滑", "过拟合", "完全不变", "梯度消失"], 0,
                       "$\\lambda$ 大 → 惩罚主导 → $w$ 全被压小 → 边界退化成近乎线性。"),
            ],
        },
        {
            "title": "第 2 大题：神经网络与训练（20 分）",
            "intro": "",
            "questions": [
                text("q6", 4,
                     "神经元 $a=g(w\\cdot x+b)$，sigmoid 激活，$w\\cdot x + b = 4$。输出 $a$ 等于多少（保留 4 位小数）？",
                     ["0.9820", "0.982"],
                     "$\\mathrm{sigmoid}(4) = 1/(1+e^{-4}) = 0.9820$。"),
                choice("q7", 4,
                       "为什么层与层之间必须放非线性激活函数？",
                       ["否则多层线性变换叠起来仍等价于一层线性变换", "为了美观", "为了参数更多", "没有理由，习惯而已"], 0,
                       "$W_2(W_1x)=(W_2W_1)x$，线性套线性还是线性——「深」的表意全靠非线性。"),
                text("q8", 4,
                     "Softmax 得分 $z=(2,-1)$。第一类的概率是多少（保留 4 位小数）？",
                     ["0.9526", "0.953", "0.95"],
                     "$e^2/(e^2+e^{-1}) = 7.389/(7.389+0.368) = 0.9526$。实现时先减最大值，结果不变。"),
                choice("q9", 4,
                       "Adam 优化器相对普通梯度下降的优势是？",
                       ["动量定向 + 二阶矩自适应步长，对学习率不那么挑", "不需要学习率", "每步计算更便宜", "只对凸问题有效"], 0,
                       "一阶动量平滑震荡、二阶矩按参数自适应缩放，是深度学习默认优化器。"),
                multi("q10", 4,
                      "关于多分类的 Softmax 输出层，下列说法正确的有哪些？",
                      ["输出层单元数等于类别数", "先减去最大得分再做指数，结果不变但防溢出",
                       "交叉熵对 logit 的梯度是 $p-\\mathrm{onehot}$", "必须对输出做归一化才能当概率用，这一步可以省略"],
                      [0, 1, 2],
                      "前三个都是官方「改进版 softmax」的要点；省略归一化就不是概率分布了。"),
            ],
        },
        {
            "title": "第 3 大题：评估与偏差方差（20 分）",
            "intro": "",
            "questions": [
                choice("q11", 4,
                       "60/20/20 划分里，交叉验证集的用途是？",
                       ["选模型（多项式次数、$\\lambda$ 等超参）", "拟合参数", "最终评估", "训练时也算损失"], 0,
                       "训练集拟合参数、交叉验证集选模型、测试集只在最后各评估一次。"),
                choice("q12", 4,
                       "训练误差很低、交叉验证误差明显更高，诊断结论是？",
                       ["过拟合（高方差）：加正则、增数据、减特征", "欠拟合（高偏差）", "数据泄漏", "学习率太小"], 0,
                       "「训练好、验证差」= 背了训练集。反过来「两边都差」才是高偏差。"),
                text("q13", 4,
                     "混淆矩阵 TP=7、FP=3、FN=5。精确率（precision）是多少？",
                     ["0.7", "0.700", "70%"],
                     "precision = TP/(TP+FP) = 7/10 = 0.7；召回率 = 7/12 ≈ 0.583。"),
                choice("q14", 4,
                       "类别极度不均衡（99% 负例）时，挑阈值 $\\epsilon$ / 评估模型应该看什么？",
                       ["F1 分数（精确率与召回率的调和平均）", "准确率", "平方误差", "熵"], 0,
                       "全预测负例也有 99% 准确率；F1 才对漏报敏感。"),
                choice("q15", 4,
                       "诊断出「高偏差（欠拟合）」时，下面哪个做法**没有**帮助？",
                       ["再收集更多训练数据", "增加特征 / 换更大的模型", "减小 $\\lambda$", "构造多项式特征"], 0,
                       "高偏差时更多数据只是重复同一张错误的图——加容量、加特征才有用。"),
            ],
        },
        {
            "title": "第 4 大题：决策树与集成（20 分）",
            "intro": "",
            "questions": [
                text("q16", 5,
                     "标签分布 $[5,5]$ 的熵（$H=-\\sum p\\log_2 p$）是多少？",
                     ["1", "1.0"],
                     "两类各半：$2\\times\\tfrac{1}{2}\\times 1 = 1$。熵在五五开时最大。"),
                text("q17", 5,
                     "父节点 10 个样本两类各 5（熵 1.0）。分裂后左枝 5 个样本 $[4,1]$、右枝 5 个样本 $[1,4]$。信息增益是多少（保留 4 位小数；$H(4,1)=0.7219$）？",
                     ["0.2781", "0.278", "0.27810"],
                     "$IG = 1.0 - (\\tfrac{5}{10}\\times 0.7219 + \\tfrac{5}{10}\\times 0.7219) = 0.2781$。ID3 每步挑增益最大的分裂。"),
                choice("q18", 5,
                       "随机森林相对单棵决策树能降方差，靠的是？",
                       ["有放回抽样 + 每次分裂只看随机特征子集，让树去相关再平均",
                        "树更深", "训练更快", "不需要剪枝"], 0,
                       "Bagging 平均消单树抖动，特征子集再打散树间相关性——两招合起来才叫随机森林。"),
                choice("q19", 5,
                       "Boosting（如 XGBoost）与 Bagging 的本质区别是？",
                       ["Boosting 串行纠错（降偏差），Bagging 并行平均（降方差）", "完全一样",
                        "Boosting 不用决策树", "Bagging 不能用于分类"], 0,
                       "每棵新树拟合前面全体树的残差，是「逐个纠错」；Bagging 的树彼此独立。"),
            ],
        },
        {
            "title": "第 5 大题：无监督与强化学习（20 分）",
            "intro": "",
            "questions": [
                choice("q20", 4,
                       "K-Means 的目标函数（inertia）是？",
                       ["各点到所属质心的平方距离之和，越小越紧", "各簇大小的方差", "质心间距离", "分类准确率"], 0,
                       "两大步（分配、更新）都在单调降这个目标，直到收敛。"),
                text("q21", 4,
                     "高斯分布 $\\mathcal{N}(0,\\sigma^2)$ 的密度峰值 $\\dfrac{1}{\\sigma\\sqrt{2\\pi}}$。$\\sigma=4$ 时等于多少（保留 4 位小数）？",
                     ["0.0997", "0.0997 ", "0.1"],
                     "$1/(4\\sqrt{2\\pi}) = 1/10.027 = 0.0997$。$\\sigma$ 越大分布越摊、峰值越低。"),
                choice("q22", 4,
                       "什么场景该用异常检测而不是监督分类？",
                       ["正常样本极多、异常样本极少且形态不断翻新", "正负样本各一半",
                        "异常类型固定且样本充足", "特征只有一维"], 0,
                       "坏引擎千奇百怪学不过来：用大量正常样本拟合高斯、低概率点报警才靠谱。"),
                text("q23", 4,
                     "强化学习：折扣 $\\gamma=0.5$，奖励序列 $[1,2,1]$（从 $t=0$ 起）。回报是多少？",
                     ["2.25"],
                     "$1 + 0.5\\times 2 + 0.25\\times 1 = 2.25$。回报把未来奖励按 $\\gamma^t$ 折现求和。"),
                choice("q24", 4,
                       "协同过滤做推荐时，主要依据是什么？",
                       ["用户—物品评分矩阵里已评分的格子（不看物品内容特征）", "商品的图片", "用户的注册资料", "随机"], 0,
                       "只看「谁给谁打了几分」：学出的用户/物品隐向量点积预测缺失评分，内容特征一概不用。"),
            ],
        },
    ],
}

# ---------------- 数值答案自检（不过不写出） ----------------
_reg("q1", 4.5, "((2*3+1)-10)**2/2")
_reg("q2", -9.0, "((2*3+1)-10)*3")
_reg("q4", 0.8808, "round(1/(1+math.exp(-2)), 4)")
_reg("q6", 0.9820, "round(1/(1+math.exp(-4)), 4)")
_reg("q8", 0.9526, "round(math.exp(2)/(math.exp(2)+math.exp(-1)), 4)")
_reg("q13", 0.7, "7/(7+3)")
_reg("q16", 1.0, "-0.5*math.log2(0.5)*2")
_reg("q17", 0.2781, "round(1-(5/10)*0.7219-(5/10)*0.7219, 4)")
_reg("q21", 0.0997, "round(1/(4*math.sqrt(2*math.pi)), 4)")
_reg("q23", 2.25, "1+0.5*2+0.25*1")


def verify():
    bad = 0
    ns = {"math": math}
    for qid, declared, expr in CHECKS:
        got = float(eval(expr, ns))  # noqa: S307
        if abs(got - float(declared)) > 1e-9 * max(1.0, abs(float(declared))):
            print(f"✗ {qid}: 声明 {declared}，重算 {got}")
            bad += 1
    n_q = 0
    total = 0.0
    seen = set()
    for s in EXAM["sections"]:
        for q in s["questions"]:
            n_q += 1
            total += q["points"]
            if q["id"] in seen:
                print(f"✗ 题号重复 {q['id']}")
                bad += 1
            seen.add(q["id"])
            if q["type"] == "choice" and not (0 <= q["answer"] < len(q["choices"])):
                print(f"✗ {q['id']} choice 下标越界")
                bad += 1
            if q["type"] == "multi" and (not q["answers"] or any(a >= len(q["choices"]) for a in q["answers"])):
                print(f"✗ {q['id']} multi 下标越界")
                bad += 1
            if q["type"] == "text" and not q["accept"]:
                print(f"✗ {q['id']} text 无 accept")
                bad += 1
    if abs(total - 100) > 1e-9:
        print(f"✗ 总分 {total} ≠ 100")
        bad += 1
    if n_q < 20:
        print(f"✗ 题数 {n_q} < 20")
        bad += 1
    course = json.loads((ROOT / "content/courses/ml/course.json").read_text(encoding="utf-8"))
    items = [it["id"] for m in course["modules"] for it in m["items"]]
    if EXAM["item"] not in items:
        print(f"✗ item {EXAM['item']} 不在 course.json 条目里")
        bad += 1
    return bad, n_q, total


def main():
    bad, n_q, total = verify()
    if bad:
        print(f"{bad} 个自检问题，不写出")
        sys.exit(1)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(EXAM, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"✓ ml-final.json 写出：{len(EXAM['sections'])} 大题 / {n_q} 小题 / 共 {total} 分 / 限时 {EXAM['minutes']} 分钟；数值答案全部重算通过")


if __name__ == "__main__":
    main()
