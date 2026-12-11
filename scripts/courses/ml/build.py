#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""吴恩达机器学习专项（Machine Learning Specialization，DeepLearning.AI & Stanford Online）课程包生成脚本。

学期口径：2022 版专项课程（Coursera machine-learning-introduction，三门子课）；
视频按 B 站分 P 映射（BV19B4y1W76i，共 142 分 P，已用官方 pagelist API 逐条核对）。

产物：content/courses/ml/course.json（hiana-course@1），并把 scripts/courses/ml/pages/
下的页面源文件同步过去。练习题数值答案构建时逐题重算校验。

用法：python3 scripts/courses/ml/build.py
"""
import json
import math
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
SRC = Path(__file__).resolve().parent
DEST = ROOT / "content" / "courses" / "ml"

BILI = "https://www.bilibili.com/video/BV19B4y1W76i"  # 142 分 P，P 号即官方小节顺序
SPEC = "https://www.coursera.org/specializations/machine-learning-introduction"
C1 = "https://www.coursera.org/learn/machine-learning"
C2 = "https://www.coursera.org/learn/advanced-learning-algorithms"
C3 = "https://www.coursera.org/learn/unsupervised-learning-recommenders-reinforcement-learning"

CHECKS = []


def _reg(qid, declared, expr):
    CHECKS.append((qid, declared, expr))


def T(qid, prompt, accept, explain, origin="review"):
    return {"id": qid, "type": "text", "prompt": prompt, "answer": accept, "explain": explain, "origin": origin}


def C(qid, prompt, options, answer, explain, origin="review"):
    return {"id": qid, "type": "choice", "prompt": prompt, "options": options, "answer": answer, "explain": explain, "origin": origin}


def B(p_from, p_to, note):
    return {"kind": "video", "label": f"讲座录像 · B 站 P{p_from}–P{p_to}（{note}）", "url": f"{BILI}?p={p_from}"}


# ---------------- 第一门课 W1：概论 ----------------
p_intro = [
    C("mi-q1", "监督学习与无监督学习的区别是？",
      ["监督学习的训练数据带标签（答案），无监督学习不带", "监督学习有人盯着", "无监督学习更简单",
       "监督学习只能用于分类"], 0,
      "回归、分类都是监督学习（每个样本都有正确答案 $y$）；聚类、异常检测是无监督（只有 $x$）。这是官方第一周给的全景图。", "official"),
    C("mi-q2", "垃圾邮件过滤（输入邮件、判断是不是垃圾邮件）属于哪类问题？",
      ["监督学习——分类问题", "监督学习——回归问题", "无监督学习", "强化学习"], 0,
      "有历史邮件和「是否垃圾」标签，输出离散类别：监督分类。", "official"),
]

# ---------------- 第一门课 W2：线性回归 ----------------
p_linreg = [
    T("lr-q1", "单变量线性回归 $f_{w,b}(x) = wx + b$。$w=1$、$b=1$，只有一个样本 $x=2$、$y=4$。按官方代价函数 $J=\\dfrac{1}{2m}\\sum(f_{w,b}(x)-y)^2$，$J$ 等于多少？",
      ["0.5", "0.50"], "$f(2) = 3$，误差 $= -1$，$J = \\dfrac{1}{2}\\times 1 = 0.5$。官方的 $\\frac{1}{2}$ 系数就是为了让求导后少一个 2。", "official"),
    T("lr-q2", "接上题：梯度 $\\dfrac{\\partial J}{\\partial w} = \\dfrac{1}{m}\\sum (f_{w,b}(x)-y)\\,x$ 等于多少（$m=1$）？",
      ["-2", "-2.0", "−2"], "$(3-4)\\times 2 = -1\\times 2 = -2$。梯度下降用 $w \\leftarrow w - \\alpha\\dfrac{\\partial J}{\\partial w}$，负梯度会把 $w$ 往上推。", "official"),
    C("lr-q3", "学习率 $\\alpha$ 设得过大，梯度下降会怎样？",
      ["每次跨过谷底、损失来回震荡甚至发散（变大）", "永远收敛但很慢", "立即找到最优", "没有影响"], 0,
      "$\\alpha$ 太小收敛慢，太大可能越过最小值来回弹、$J$ 越弹越高。官方第 4 周的建议：从大跨度往下试（…0.1、0.03、0.01…）。", "official"),
    C("lr-q4", "特征缩放（把各特征归一到相近范围）的目的是？",
      ["让梯度下降收敛更快、更稳——各维度的步长互相匹配，椭圆等高线变圆",
       "让模型更准", "减少特征个数", "防止过拟合"], 0,
      "房价（百万级）和卧室数（个位数）不缩放的话，等高线被压成细长椭圆，梯度下降会锯齿状爬行。", "official"),
]

# ---------------- 第一门课 W3：逻辑回归与正则化 ----------------
p_logreg = [
    T("lc-q1", "$\\mathrm{sigmoid}(z) = \\dfrac{1}{1+e^{-z}}$。$\\mathrm{sigmoid}(0)$ 等于多少？",
      ["0.5", "0.500", "1/2"], "$e^0 = 1$，所以 $1/(1+1) = 0.5$。$z=0$ 正好在决策边界上，两类概率各半。", "official"),
    C("lc-q2", "逻辑回归的决策边界在哪里？",
      ["$w\\cdot x + b = 0$ 的那条线（面），两侧预测类别不同", "$w\\cdot x + b = 0.5$",
       "$y=0.5$ 的水平线", "没有边界"], 0,
      "$\\mathrm{sigmoid}(z) \\ge 0.5 \\Leftrightarrow z \\ge 0$，所以边界就是线性得分恰好为 0 的集合。", "official"),
    T("lc-q3", "交叉熵损失的一个样本：真实 $y=1$，模型输出 $f=0.8$。损失 $-\\log(f)$ 等于多少（保留 4 位小数）？",
      ["0.2231", "0.223", "0.22314"], "$-\\ln 0.8 = 0.2231$。预测越接近 1 损失越接近 0，越接近 0 损失爆炸——这正是逻辑回归要的形状。", "official"),
    C("lc-q4", "正则化强度 $\\lambda$ 取得过大，模型会怎样？",
      ["欠拟合（高偏差）：权重被压得几乎为 0，模型过度平滑", "过拟合", "不变", "梯度消失"], 0,
      "$\\lambda$ 大 → 惩罚项主导 → $w$ 全被推向 0 → 回归线变平、分类边界退化。$\\lambda=0$ 才会过拟合。", "official"),
]

# ---------------- 第二门课 W1：神经网络 ----------------
p_nn = [
    T("nn-q1", "神经元 $a = g(w\\cdot x + b)$，$w=(1,2)$、$x=(3,1)$、$b=0$、$g$ 是 sigmoid。$a$ 等于多少（保留 4 位小数）？",
      ["0.9933", "0.993"], "$z = 1\\times3 + 2\\times1 = 5$，$\\mathrm{sigmoid}(5) = 0.9933$。神经元就是加权求和 + 非线性。", "official"),
    C("nn-q2", "为什么每层之间必须有非线性激活函数？",
      ["没有非线性的话，多层线性变换叠加仍等价于一个线性变换——深就白深了",
       "为了加快计算", "为了让输出为正", "为了有梯度"], 0,
      "$W_2(W_1x) = (W_2W_1)x$，线性套线性还是线性；激活函数才是「深度」有意义的来源。", "official"),
    C("nn-q3", "隐藏层用 ReLU 替代 sigmoid 的主要好处是？",
      ["正区间不饱和（梯度恒 1）、计算便宜，缓解深层梯度消失", "ReLU 输出总是对的",
       "sigmoid 不能用于分类", "ReLU 不需要偏置"], 0,
      "sigmoid 两侧饱和、梯度最多 0.25；ReLU 在正区间梯度为 1，深层网络的信号传得更稳，这是现代默认选择。", "official"),
    T("nn-q4", "一层隐藏层：输入 4 个特征、隐藏层 3 个单元、输出 1 个单元（sigmoid）。隐藏层激活向量 $a^{[1]}$ 有几个分量？",
      ["3"], "每层的激活向量长度就是该层单元数：$a^{[1]} \\in \\mathbb{R}^3$，$W^{[1]}$ 是 $3\\times4$。官方记法 $a^{[l]} = g(W^{[l]} a^{[l-1]} + b^{[l]})$。", "official"),
]

# ---------------- 第二门课 W2–W3：训练、Softmax 与 Adam ----------------
p_train = [
    T("nt-q1", "Softmax：得分 $z=(2, 1)$。第一类的概率是多少（保留 4 位小数）？",
      ["0.7311", "0.731", "0.73"], "$e^2/(e^2+e^1) = 7.389/(7.389+2.718) = 0.7311$。softmax 把任意得分变成和为 1 的分布；实现时先减最大值防溢出，结果不变。", "official"),
    C("nt-q2", "Adam 相对普通梯度下降的优势是？",
      ["自适应每个参数的学习率（一阶动量定向、二阶动量定步长），并对缩放不变",
       "不需要学习率", "每步计算更便宜", "只对凸函数有效"], 0,
      "动量项平滑震荡方向、二阶矩自动缩放大梯度参数的步长；对学习率也不那么挑，是深度学习默认优化器。", "official"),
    C("nt-q3", "softmax 的「数值稳定实现」为什么要先减去最大得分？",
      ["防止 $e^{z}$ 上溢出（结果数学上完全等价）", "为了让概率更大", "为了变成 sigmoid",
       "为了省一次指数"], 0,
      "$e^{600}$ 直接 inf；减去 $\\max z$ 后指数参数非正，上下同乘 $e^{-\\max}$ 概率不变。", "official"),
    C("nt-q4", "多类分类（10 个类别）的输出层要几个单元？",
      ["10 个（每类一个分数，再 softmax）", "1 个", "2 个", "任意"], 0,
      "多类用 one-vs-softmax：输出向量维度 = 类别数 $C$，配合 softmax 激活与交叉熵损失。", "official"),
]

# ---------------- 第二门课 W4：模型评估与偏差方差 ----------------
p_eval = [
    C("ev-q1", "官方推荐的 60/20/20 划分里，训练 / 交叉验证 / 测试集分别用来干什么？",
      ["训练集拟合参数；交叉验证集选模型（阶数、$\\lambda$）；测试集只做最终评估",
       "三个集轮流训练", "测试集用来调参", "训练集用来评估"], 0,
      "原则：模型选择不能碰测试集，否则测试集就「用脏了」，最终数字不再可信。", "official"),
    C("ev-q2", "训练误差很低、交叉验证误差高，是哪种问题、怎么办？",
      ["过拟合（高方差）：加正则、减少特征、增大训练量", "欠拟合：加特征、减小 $\\lambda$",
       "数据泄漏", "学习率太大"], 0,
      "「训练好、验证差」= 模型背了训练集 = 高方差；「训练差、验证也差」= 高偏差。这是官方第 11 讲的诊断表。", "official"),
    T("ev-q3", "混淆矩阵：TP=3、FP=1、FN=2。精确率（precision）是多少？",
      ["0.75", "0.750"], "$\\text{precision} = \\dfrac{TP}{TP+FP} = 3/4 = 0.75$。查准率答「报出来的有多少是对的」；召回率 $3/5=0.6$ 答「该抓的抓全了没有」。", "review"),
]

# ---------------- 第二门课 W5：决策树与树集成 ----------------
p_tree = [
    T("dt-q1", "标签分布 $[9, 9]$ 的熵（$H = -\\sum p_i\\log_2 p_i$）是多少？",
      ["1", "1.0"], "两类各半：$-0.5\\log_2 0.5 \\times 2 = 1$。熵在五五开时最大（最不纯），全一类时为 0。", "official"),
    T("dt-q2", "父节点 12 个样本、两类各 6（熵 1.0）。某次分裂后：左枝 6 个样本两类 $[4,2]$、右枝 6 个样本两类 $[2,4]$。信息增益是多少（保留 4 位小数；$H(4,2)=0.9183$）？",
      ["0.0817", "0.08170", "0.082"], "$IG = 1.0 - \\left(\\tfrac{6}{12}\\times 0.9183 + \\tfrac{6}{12}\\times 0.9183\\right) = 0.0817$。ID3/CART 每一步就在所有候选分裂里挑 $IG$ 最大的。", "official"),
    C("dt-q3", "随机森林相对单棵决策树能降低方差的原因是？",
      ["有放回抽样 + 每次分裂只看随机子集特征：树之间去相关，平均后方差互相抵消",
       "树变深了", "训练更快", "不需要剪枝"], 0,
      "Bagging 平均能消单树的抖动，特征子集再把树之间的相关性打散，两招合起来是「随机」森林。", "official"),
    C("dt-q4", "Boosting（如 XGBoost）与 Bagging 的本质区别是？",
      ["Boosting 串行训练，每棵树专门拟合前面所有树的残差；Bagging 并行训练彼此独立的树",
       "两者一样", "Boosting 用更深的树", "Bagging 不能用于分类"], 0,
      "Boosting 是「逐个纠错」（降低偏差），Bagging 是「平均多个独立观点」（降低方差）。", "official"),
]

# ---------------- 第三门课 W1：K-Means ----------------
p_km = [
    C("km-q1", "K-Means 属于哪类学习算法？",
      ["无监督学习（不需要标签，按几何距离自动分簇）", "监督学习", "强化学习", "半监督"], 0,
      "K-Means 只用 $x$：交替执行「分配到最近质心」与「移动质心到簇均值」，目标函数是各点到质心的平方距离和。", "official"),
    C("km-q2", "K-Means 的目标函数（inertia）是？",
      ["各点到其所属质心的平方距离之和，越小越紧", "各簇大小的方差",
       "质心之间的距离和", "分类准确率"], 0,
      "$J = \\sum_i \\|x^{(i)} - \\mu_{c^{(i)}}\\|^2$。两大步（分配、更新）都在单调降这个目标。", "official"),
    C("km-q3", "K-Means 为什么要用多组随机初始化、取最好的那次？",
      ["它只收敛到局部最优，不同初始化结果差别可能很大", "为了并行加速",
       "官方规定", "为了找离群点"], 0,
      "坏初始化会让两簇各咬走一半点。多试几组（官方 lab 用 50 次）按 inertia 取最优，缓解但不根治。", "official"),
]

# ---------------- 第三门课 W2：异常检测 ----------------
p_ad = [
    T("ad-q1", "高斯分布 $\\mathcal{N}(\\mu=0, \\sigma=2)$ 的概率密度峰值 $\\dfrac{1}{\\sigma\\sqrt{2\\pi}}$ 是多少（保留 4 位小数）？",
      ["0.1995", "0.199", "0.2"], "$\\dfrac{1}{2\\sqrt{2\\pi}} = \\dfrac{1}{5.013} = 0.1995$。$\\sigma$ 越大概率越「摊平」，尖峰越低。", "official"),
    C("ad-q2", "什么情况下异常检测比监督学习更合适？",
      ["正常样本极多、异常样本极少且形态千变万化（标签极度不均衡、未来异常没见过）",
       "正负样本各一半", "异常类型固定且样本充足", "特征只有一维"], 0,
      "飞机引擎检测里坏引擎千奇百怪，学不过来；用大量正常样本拟合高斯、把低概率点标异常才靠谱。", "official"),
    C("ad-q3", "倾斜数据（99% 正常）下该用什么指标挑阈值 $\\epsilon$？",
      ["F1 分数（精确率与召回率的调和平均），不用准确率", "准确率", "平方误差", "熵"], 0,
      "全预测「正常」也有 99% 准确率；F1 才对漏报（FN）敏感。交叉验证集上扫 $\\epsilon$ 取 F1 最高者。", "official"),
]

# ---------------- 第三门课 W3：推荐系统 ----------------
p_rec = [
    C("rec-q1", "协同过滤（collaborative filtering）靠什么做推荐？",
      ["用户—物品评分矩阵：学出每个用户和每件商品的隐向量，用向量点积预测缺失评分",
       "商品的文字描述", "用户的注册信息", "随机"], 0,
      "不看任何内容特征，只看「谁给谁打了几分」；$w^{(j)}\\cdot x^{(i)}$ 预测用户 $j$ 对商品 $i$ 的评分。", "official"),
    C("rec-q2", "均值归一化（mean normalization）解决什么问题？",
      ["从没评过分的用户：预测值退化为全 0，归一化后至少退化为各商品的均分",
       "算得太快", "让评分变成 0/1", "防止负分"], 0,
      "把每人每件评分减去商品均分、模型在残差上拟合；新用户的预测 = 均分本身，比 0 合理得多。", "official"),
    C("rec-q3", "基于内容的过滤（content-based）对用户和商品学什么？",
      ["把用户与商品都映射到同一个「偏好空间」的向量，用两向量点积打分",
       "只学商品向量", "只学用户向量", "聚类"], 0,
      "深度学习版（官方 lab 的双塔结构）各自编码属性，最后一层同维同空间，靠内积匹配。", "official"),
]

# ---------------- 第三门课 W4：强化学习 ----------------
p_rl = [
    C("rl-q1", "强化学习里的「回报」（return）指什么？",
      ["从当前状态起未来奖励的加权和（越远折扣越重：$\\sum_t \\gamma^t r_t$）",
       "即时奖励", "所有状态的和", "最终输赢"], 0,
      "火星探测器每步 +1/+100，但更远的奖励要打折扣 $\\gamma$（官方取 0.5）：眼前的 1 分好过两步后的 1 分。", "official"),
    T("rl-q2", "折扣 $\\gamma=0.5$，奖励序列 $[1, 0, 1]$（从 $t=0$ 起）。回报是多少？",
      ["1.25"], "$1 + 0.5\\times 0 + 0.25\\times 1 = 1.25$。回报把未来收益按 $\\gamma^t$ 折现加总。", "official"),
    C("rl-q3", "$\\epsilon$-greedy 策略在做什么？",
      ["以 $1-\\epsilon$ 选当前最优动作、以 $\\epsilon$ 随机探索，平衡利用与探索",
       "永远选最优", "永远随机", "按动作出价竞标"], 0,
      "不探索永远发现不了更好的路，不利用又浪费已知信息；软更新（小步逼近目标网络）同理为了稳。", "official"),
]

_reg("lr-q1", 0.5, "((1*2+1)-4)**2/2")
_reg("lr-q2", -2.0, "(1*2+1-4)*2")
_reg("lc-q1", 0.5, "1/(1+math.exp(0))")
_reg("lc-q3", 0.2231, "round(-math.log(0.8), 4)")
_reg("nn-q1", 0.9933, "round(1/(1+math.exp(-5)), 4)")
_reg("nn-q4", 3.0, "3")
_reg("nt-q1", 0.7311, "round(math.exp(2)/(math.exp(2)+math.exp(1)), 4)")
_reg("ev-q3", 0.75, "3/(3+1)")
_reg("dt-q1", 1.0, "-0.5*math.log2(0.5)*2")
_reg("dt-q2", 0.0817, "round(1-(6/12)*0.9182958340544896-(6/12)*0.9182958340544896, 4)")
_reg("ad-q1", 0.1995, "round(1/(2*math.sqrt(2*math.pi)), 4)")
_reg("rl-q2", 1.25, "1+0.5*0+0.25*1")

COURSE = {
    "format": "hiana-course@1",
    "slug": "ml",
    "title": "吴恩达机器学习专项（Machine Learning Specialization，DeepLearning.AI & Stanford Online）",
    "titleEn": "Machine Learning Specialization (Andrew Ng, DeepLearning.AI & Stanford Online)",
    "category": "机器学习",
    "provider": "DeepLearning.AI & Stanford Online",
    "instructors": ["吴恩达（Andrew Ng）", "Aarti Bagul", "Geoff Ladwig"],
    "language": "Python（NumPy）",
    "prerequisites": "Python 基础与高中数学（函数、求导）；不要求任何机器学习先修",
    "difficulty": 2,
    "hours": "60 小时",
    "summary": "吴恩达的成名入门课 2022 新版：三门子课讲监督学习（线性/逻辑回归）、高级学习算法（神经网络、决策树）与无监督学习（聚类、异常检测、推荐系统、强化学习），数学直白、例子贴生活，公认最友好的机器学习第一课。",
    "tags": ["机器学习入门", "回归", "神经网络", "决策树", "无监督学习"],
    "license": "介绍文字 © csdiy.wiki（MIT 许可）；官方课程与视频 © DeepLearning.AI & Stanford Online（Coursera）；站内讲义为海纳协会依据官方课程大纲自行编写（非官方，仅供本校师生内部非商业学习交流）；作业题改编自官方编程练习（Python 版，站内判题改造、数据规模裁剪），转载需注明原出处。",
    "mapBiome": "sakura",
    "intro": {
        "community": "## 课程简介\n\n说起吴恩达，在 AI 届应该无人不晓。他是著名在线教育平台 [Coursera](https://www.coursera.org) 的创始人之一，同时也是 Stanford 的网红教授。这门机器学习入门课应该算得上是他的成名作之一（另一个是深度学习课程），在 Coursera 上拥有数十万的学习者，白嫖学习者数量更是另一个数量级。\n\n这门课对新手极其友好，吴恩达拥有把机器学习讲成 1+1=2 一样直白的能力。你将会学习到线性回归、逻辑回归、神经网络、决策树、聚类、异常检测和推荐系统等等知识，并且在编程实践中夯实自己的理解。作业背景多取自生活，让人学以致用。\n\n2022 新版（也就是本站收录的版本）全面改用 Python/NumPy，三门子课环环相扣；站内讲义与官方课程一一对应，配纯 Python OJ 作业（沙箱秒判）。当然，这门课作为公开慕课难度上刻意放低了些，很多数学推导一带而过——想深究算法背后的理论，可以继续修 [CS229](/courses/cs229)。\n\n## 课程资源\n\n- 课程网站：<https://www.coursera.org/specializations/machine-learning-introduction>（可免费旁听全部视频，申请助学金可免订阅）\n- 课程视频：[B 站全集（142 分 P，中英字幕）](https://www.bilibili.com/video/BV19B4y1W76i)，Coursera 官方同步\n- 课程教材：无官方教材，官方 slides 可在 [DeepLearning.AI 课程页](https://www.deeplearning.ai/courses/machine-learning-specialization/) 下载\n- 社区笔记：[kaieye/2022-Machine-Learning-Specialization（中文笔记与练习答案）](https://github.com/kaieye/2022-Machine-Learning-Specialization)",
        "communitySource": {"kind": "website", "label": "csdiy.wiki", "url": "https://csdiy.wiki/%E6%9C%BA%E5%99%A8%E5%AD%A6%E4%B9%A0/ML/"},
        "official": "本专项是由 Stanford Online 和 DeepLearning.AI 创建的初学者友好的 3 门课程项目，由 Andrew Ng 领导。课程教授基本的机器学习概念和构建实际 AI 应用的实践技能。内容包括监督学习技术（线性和逻辑回归、使用 TensorFlow 构建的神经网络、决策树）和无监督学习方法（聚类、异常检测、推荐系统和强化学习）。课程强调实际应用而非纯理论，为期约 2 个月。",
        "officialSource": {"kind": "website", "label": "www.coursera.org", "url": SPEC},
    },
    "links": [
        {"kind": "website", "label": "专项课程主页（可免费旁听）", "url": SPEC},
        {"kind": "website", "label": "子课 1：监督学习之回归与分类", "url": C1},
        {"kind": "website", "label": "子课 2：高级学习算法", "url": C2},
        {"kind": "website", "label": "子课 3：无监督学习、推荐系统与强化学习", "url": C3},
        {"kind": "video", "label": "视频 · B 站全集（142 分 P，中英字幕）", "url": BILI},
        {"kind": "other", "label": "官方 slides（DeepLearning.AI 课程页）", "url": "https://www.deeplearning.ai/courses/machine-learning-specialization/"},
        {"kind": "translation", "label": "社区中文笔记（kaieye，含练习答案）", "url": "https://github.com/kaieye/2022-Machine-Learning-Specialization"},
    ],
    "modules": [
        {
            "id": "prep",
            "title": "开始之前",
            "items": [
                {
                    "id": "guide",
                    "kind": "reading",
                    "title": "学习指南：课程怎么学、作业怎么交",
                    "periods": 1,
                    "pages": [{"id": "guide", "title": "学习指南"}],
                    "videos": [B(1, 8, "欢迎来到机器学习")],
                    "links": [{"kind": "website", "label": "专项课程主页", "url": SPEC}],
                    "practice": [],
                },
            ],
        },
        {
            "id": "course1",
            "title": "第一门课：监督学习之回归与分类",
            "summary": "机器学习全景、线性回归与梯度下降、多特征与特征缩放、逻辑回归与正则化。",
            "items": [
                {
                    "id": "c1-intro",
                    "kind": "lecture",
                    "title": "讲义 1：什么是机器学习",
                    "periods": 1,
                    "pages": [{"id": "ml-overview", "title": "机器学习概论：监督、无监督与回归分类"}],
                    "videos": [B(1, 8, "欢迎、应用、监督与无监督、Jupyter")],
                    "links": [
                        {"kind": "website", "label": "官方子课 1 页面", "url": C1},
                        {"kind": "other", "label": "官方 Jupyter 环境说明（Coursera 内置 lab）", "url": C1},
                    ],
                    "practice": p_intro,
                },
                {
                    "id": "c1-regression",
                    "kind": "lecture",
                    "title": "讲义 2：线性回归与梯度下降",
                    "periods": 3,
                    "pages": [{"id": "linear-regression", "title": "线性回归：代价函数、梯度下降与特征缩放"}],
                    "videos": [B(9, 30, "线性回归模型 → 代价函数 → 梯度下降 → 多元 → 特征缩放")],
                    "links": [
                        {"kind": "website", "label": "官方子课 1 第二周", "url": C1},
                    ],
                    "practice": p_linreg,
                },
                {
                    "id": "c1-a1",
                    "kind": "assignment",
                    "title": "作业 1：线性回归与多项式回归（梯度下降）",
                    "periods": 3,
                    "pages": [],
                    "videos": [],
                    "links": [
                        {"kind": "assignments", "label": "官方练习（子课 1 各周 lab，英文）", "url": C1},
                    ],
                    "practice": [],
                },
                {
                    "id": "c1-classification",
                    "kind": "lecture",
                    "title": "讲义 3：逻辑回归与正则化",
                    "periods": 3,
                    "pages": [{"id": "logistic-regression", "title": "逻辑回归：sigmoid、交叉熵损失与正则化"}],
                    "videos": [B(31, 41, "动机 → 逻辑回归 → 决策边界 → 损失函数 → 过拟合与正则化")],
                    "links": [
                        {"kind": "website", "label": "官方子课 1 第三周", "url": C1},
                    ],
                    "practice": p_logreg,
                },
                {
                    "id": "c1-a2",
                    "kind": "assignment",
                    "title": "作业 2：逻辑回归与正则化逻辑回归",
                    "periods": 2,
                    "pages": [],
                    "videos": [],
                    "links": [
                        {"kind": "assignments", "label": "官方练习（子课 1 第三周 lab，英文）", "url": C1},
                    ],
                    "practice": [],
                },
            ],
        },
        {
            "id": "course2",
            "title": "第二门课：高级学习算法",
            "summary": "神经网络与前向传播、训练细节与 Softmax/Adam、模型评估与偏差方差、决策树与随机森林。",
            "items": [
                {
                    "id": "c2-neural-networks",
                    "kind": "lecture",
                    "title": "讲义 4：神经网络与前向传播",
                    "periods": 3,
                    "pages": [{"id": "neural-networks", "title": "神经网络：神经元、层与前向传播"}],
                    "videos": [B(42, 58, "神经元与大脑 → 层 → 前向传播 → 矩阵乘法")],
                    "links": [
                        {"kind": "website", "label": "官方子课 2 页面", "url": C2},
                    ],
                    "practice": p_nn,
                },
                {
                    "id": "c2-training",
                    "kind": "lecture",
                    "title": "讲义 5：训练神经网络——激活、Softmax 与 Adam",
                    "periods": 3,
                    "pages": [{"id": "nn-training", "title": "训练细节：激活函数、多分类 Softmax 与 Adam 优化器"}],
                    "videos": [B(59, 70, "TensorFlow 实现 → 激活函数 → Softmax → Adam")],
                    "links": [
                        {"kind": "website", "label": "官方子课 2 第二/三周", "url": C2},
                    ],
                    "practice": p_train,
                },
                {
                    "id": "c2-a3",
                    "kind": "assignment",
                    "title": "作业 3：前向传播、反向传播梯度与 Softmax 交叉熵",
                    "periods": 3,
                    "pages": [],
                    "videos": [],
                    "links": [
                        {"kind": "assignments", "label": "官方练习（子课 2 各周 lab，英文）", "url": C2},
                    ],
                    "practice": [],
                },
                {
                    "id": "c2-evaluation",
                    "kind": "lecture",
                    "title": "讲义 6：模型评估、偏差方差与迭代改进",
                    "periods": 2,
                    "pages": [{"id": "model-evaluation", "title": "模型评估：训练/验证/测试、偏差方差与误差分析"}],
                    "videos": [B(71, 87, "模型选择 → 偏差方差诊断 → 学习曲线 → 误差分析 → 精确率召回率")],
                    "links": [
                        {"kind": "website", "label": "官方子课 2 第四/五周", "url": C2},
                    ],
                    "practice": p_eval,
                },
                {
                    "id": "c2-trees",
                    "kind": "lecture",
                    "title": "讲义 7：决策树与树集成",
                    "periods": 3,
                    "pages": [{"id": "decision-trees", "title": "决策树：熵、信息增益与随机森林/提升"}],
                    "videos": [B(88, 100, "决策树模型 → 熵与信息增益 → 随机森林 → XGBoost")],
                    "links": [
                        {"kind": "website", "label": "官方子课 2 第六周", "url": C2},
                    ],
                    "practice": p_tree,
                },
                {
                    "id": "c2-a4",
                    "kind": "assignment",
                    "title": "作业 4：信息增益、决策树构建与 Bagging 随机森林",
                    "periods": 2,
                    "pages": [],
                    "videos": [],
                    "links": [
                        {"kind": "assignments", "label": "官方练习（子课 2 决策树 lab，英文）", "url": C2},
                    ],
                    "practice": [],
                },
            ],
        },
        {
            "id": "course3",
            "title": "第三门课：无监督学习、推荐系统与强化学习",
            "summary": "K-Means 聚类、高斯异常检测、协同过滤推荐与强化学习入门。",
            "items": [
                {
                    "id": "c3-clustering",
                    "kind": "lecture",
                    "title": "讲义 8：K-Means 聚类",
                    "periods": 2,
                    "pages": [{"id": "kmeans", "title": "K-Means：分配与更新两步循环"}],
                    "videos": [B(101, 107, "什么是聚类 → K-Means → 优化目标 → 初始化与簇数")],
                    "links": [
                        {"kind": "website", "label": "官方子课 3 页面", "url": C3},
                    ],
                    "practice": p_km,
                },
                {
                    "id": "c3-anomaly",
                    "kind": "lecture",
                    "title": "讲义 9：高斯异常检测",
                    "periods": 2,
                    "pages": [{"id": "anomaly-detection", "title": "异常检测：高斯分布、阈值与 F1"}],
                    "videos": [B(108, 113, "异常事件 → 高斯分布 → 检测算法 → 评估与特征选择")],
                    "links": [
                        {"kind": "website", "label": "官方子课 3 第二周", "url": C3},
                    ],
                    "practice": p_ad,
                },
                {
                    "id": "c3-a5",
                    "kind": "assignment",
                    "title": "作业 5：K-Means、高斯异常检测与协同过滤",
                    "periods": 3,
                    "pages": [],
                    "videos": [],
                    "links": [
                        {"kind": "assignments", "label": "官方练习（子课 3 各周 lab，英文）", "url": C3},
                    ],
                    "practice": [],
                },
                {
                    "id": "c3-recommenders",
                    "kind": "lecture",
                    "title": "讲义 10：推荐系统",
                    "periods": 2,
                    "pages": [{"id": "recommender-systems", "title": "推荐系统：协同过滤与基于内容的过滤"}],
                    "videos": [B(114, 125, "推荐 → 协同过滤 → 均值归一化 → 基于内容 → TensorFlow 实现")],
                    "links": [
                        {"kind": "website", "label": "官方子课 3 第三周", "url": C3},
                    ],
                    "practice": p_rec,
                },
                {
                    "id": "c3-rl",
                    "kind": "lecture",
                    "title": "讲义 11：强化学习入门（选学）",
                    "periods": 2,
                    "pages": [{"id": "reinforcement-learning", "title": "强化学习：回报、Bellman 方程与 Q 学习"}],
                    "videos": [B(126, 142, "什么是 RL → 火星探测器 → Q 函数与 Bellman → 月球着陆器")],
                    "links": [
                        {"kind": "website", "label": "官方子课 3 第四周", "url": C3},
                    ],
                    "practice": p_rl,
                    "optional": True,
                },
            ],
        },
        {
            "id": "final",
            "title": "结课考核",
            "items": [
                {
                    "id": "exam-final",
                    "kind": "exam",
                    "title": "结课考核（限时测验）",
                    "periods": 2,
                    "pages": [],
                    "videos": [],
                    "links": [],
                    "practice": [],
                },
            ],
        },
    ],
}


def run_checks():
    bad = 0
    ns = {"math": math}
    for qid, declared, expr in CHECKS:
        got = float(eval(expr, ns))  # noqa: S307
        if abs(got - float(declared)) > 1e-9 * max(1.0, abs(float(declared))):
            print(f"✗ {qid}: 声明答案 {declared}，重算 {got}")
            bad += 1
    return bad


def main():
    bad = run_checks()
    if bad:
        print(f"{bad} 个练习题答案自检不过，不写出 course.json")
        sys.exit(1)

    DEST.mkdir(parents=True, exist_ok=True)
    (DEST / "course.json").write_text(json.dumps(COURSE, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")

    pages_dir = SRC / "pages"
    want = {(it["pages"][0]["id"]) for m in COURSE["modules"] for it in m["items"] if it["pages"]}
    have = set()
    if pages_dir.exists():
        for f in sorted(pages_dir.iterdir()):
            if f.suffix == ".md":
                shutil.copyfile(f, DEST / f.name)
                have.add(f.name[:-3])
    missing = sorted(pid for pid in want if pid not in have)
    missing_en = sorted(pid for pid in want if not (pages_dir / f"{pid}.en.md").exists())

    n_items = sum(len(m["items"]) for m in COURSE["modules"])
    n_practice = sum(len(it.get("practice", [])) for m in COURSE["modules"] for it in m["items"])
    print(f"✓ course.json 写出：{len(COURSE['modules'])} 模块 / {n_items} 条目 / {n_practice} 练习题")
    print(f"✓ 页面已同步 {len(have)} 对；缺中文 {missing or '无'}；缺英文 {missing_en or '无'}")


if __name__ == "__main__":
    main()
