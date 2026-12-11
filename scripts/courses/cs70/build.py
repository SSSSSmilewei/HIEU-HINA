"""生成 content/courses/cs70/（UCB CS70 离散数学与概率论，2026 秋季讲义）。

用法（在仓库根目录）：python3 scripts/courses/cs70/build.py

数据来源（全部官方公开材料，缓存已下载到 .staging/course-cache/cs70/，不进仓库）：
- 官方主页：https://eecs70.org/（2026 秋季；Note 0–27，Note 14 是官方玩笑占位）
- 官方讲义 PDF：https://eecs70.org/assets/pdf/notes/n<0..27>.pdf（pdftotext 转文本，notes/）
- 官方作业与讨论课：hw/hw00–13(+sol)、disc/dis00–13(+sol)（练手题改编来源）
- 往年真题：https://eecs70.org/resources/previous-exams（考核改编来源，exams/）
- 视频源：哔哩哔哩 2015 春官方课堂录像（BV1e1421r74V，中英双语字幕 28 集，Vazirani 主讲）
  + YouTube 官方 2015 合集（PKUFlyingPig 镜像列表）。

讲义（中英双语）在本目录 notes/<pageid>.md；练手题在 practice/<pageid>.json；
每题的数值答案由 verify/*.py 用 Python/SymPy 实算验算。

产出校验：npx -y bun@1.4.4 scripts/courses/cs70/validate.mts（双语块对齐 + 公式完整性 + CoursePackage / Exam parse；--src 校验编写稿）
考核验算：.staging/mitla-venv/bin/python scripts/courses/cs70/verify_exams.py（sympy）
"""
import json
import os
import shutil

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "../../.."))
OUT = os.path.join(ROOT, "content/courses/cs70")

BILI = "BV1e1421r74V"  # 2015 春录像，中英双语字幕，28 集
EECS = "https://eecs70.org"
PDF = EECS + "/assets/pdf"

YT_2015 = "https://www.youtube.com/playlist?list=PLzAv_uHZw7dTI2e0F8-lxxOWV9zXMzwNE"  # 官方 2015 合集镜像


def L(kind, label, url):
    return {"kind": kind, "label": label[:80], "url": url}


def bili(p, note):
    return L("video", f"讲座录像 · 2015 春（中英字幕）：{note}", f"https://www.bilibili.com/video/{BILI}/?p={p}")


def yt():
    return L("video", "讲座录像合集（官方 2015 春，YouTube）", YT_2015)


# 每份 Note：id、标题（中/英）、page、periods、周、B站分集、链接
NOTES = [
    dict(id="note-0", zh="讲次 0：集合与数学记号", en="Note 0: Review of Sets and Mathematical Notation", page="note-0", week=0, periods=1, p=1, pnote="命题与量词（2015-01-20）",
         links=[("notes", "官方讲义原文（n0.pdf）", f"{PDF}/notes/n0.pdf"), ("other", "官方作业 HW 0 与解答", f"{PDF}/hw00.pdf")]),
    dict(id="note-1", zh="讲次 1：证明", en="Note 1: Proofs", page="note-1", week=0, periods=2, p=2, pnote="证明（2015-01-22）",
         links=[("notes", "官方讲义原文（n1.pdf）", f"{PDF}/notes/n1.pdf"), ("other", "官方作业 HW 0 与解答", f"{PDF}/hw00.pdf"), ("other", "作业解答（hw00-sol.pdf）", f"{PDF}/hw00-sol.pdf")]),
    dict(id="note-2", zh="讲次 2：命题逻辑", en="Note 2: Propositional Logic", page="note-2", week=1, periods=2, p=1, pnote="命题与量词（2015-01-20）",
         links=[("notes", "官方讲义原文（n2.pdf）", f"{PDF}/notes/n2.pdf"), ("other", "官方作业 HW 1 与解答", f"{PDF}/hw01-sol.pdf"), ("other", "讨论课 0 原文与解答", f"{PDF}/dis00-sol.pdf")]),
    dict(id="note-3", zh="讲次 3：证明技巧（二）：逆否与反证", en="Note 3: Proof by Contraposition and Contradiction", page="note-3", week=1, periods=2, p=2, pnote="证明（2015-01-22）",
         links=[("notes", "官方讲义原文（n3.pdf）", f"{PDF}/notes/n3.pdf"), ("other", "官方作业 HW 1 与解答", f"{PDF}/hw01-sol.pdf")]),
    dict(id="note-4", zh="讲次 4：数学归纳法", en="Note 4: Mathematical Induction", page="note-4", week=2, periods=2, p=3, pnote="归纳法（2015-01-27）",
         links=[("notes", "官方讲义原文（n4.pdf）", f"{PDF}/notes/n4.pdf"), ("other", "官方作业 HW 2 与解答", f"{PDF}/hw02-sol.pdf"), ("other", "讨论课 1 原文与解答", f"{PDF}/dis01-sol.pdf")]),
    dict(id="note-5", zh="讲次 5：模算术", en="Note 5: Modular Arithmetic", page="note-5", week=2, periods=2, p=8, pnote="模算术（2015-02-12）",
         links=[("notes", "官方讲义原文（n5.pdf）", f"{PDF}/notes/n5.pdf"), ("other", "官方作业 HW 3 与解答", f"{PDF}/hw03-sol.pdf"), ("other", "讨论课 2 原文与解答", f"{PDF}/dis02-sol.pdf")]),
    dict(id="note-6", zh="讲次 6：求逆元：欧几里得算法、费马小定理与中国剩余定理", en="Note 6: Computing Inverses — Euclid, Fermat, and CRT", page="note-6", week=3, periods=2, p=9, pnote="双射与 RSA（2015-02-19）",
         links=[("notes", "官方讲义原文（n6.pdf）", f"{PDF}/notes/n6.pdf"), ("other", "官方作业 HW 3 与解答", f"{PDF}/hw03-sol.pdf")]),
    dict(id="note-7", zh="讲次 7：RSA 公钥加密", en="Note 7: RSA", page="note-7", week=3, periods=2, p=10, pnote="费马小定理、RSA 与多项式（2015-02-24）",
         links=[("notes", "官方讲义原文（n7.pdf）", f"{PDF}/notes/n7.pdf"), ("other", "官方作业 HW 4 与解答", f"{PDF}/hw04-sol.pdf"), ("other", "讨论课 3 原文与解答", f"{PDF}/dis03-sol.pdf")]),
    dict(id="note-8", zh="讲次 8：多项式", en="Note 8: Polynomials", page="note-8", week=4, periods=2, p=11, pnote="多项式与秘密共享（2015-02-26）",
         links=[("notes", "官方讲义原文（n8.pdf）", f"{PDF}/notes/n8.pdf"), ("other", "官方作业 HW 4 与解答", f"{PDF}/hw04-sol.pdf")]),
    dict(id="note-9", zh="讲次 9：秘密共享与纠错码", en="Note 9: Secret Sharing and Error-Correcting Codes", page="note-9", week=4, periods=2, p=12, pnote="纠错码（2015-03-03）",
         links=[("notes", "官方讲义原文（n9.pdf）", f"{PDF}/notes/n9.pdf"), ("other", "官方作业 HW 5 与解答", f"{PDF}/hw05-sol.pdf"), ("other", "讨论课 4 原文与解答", f"{PDF}/dis04-sol.pdf")]),
    dict(id="note-10", zh="讲次 10：图论", en="Note 10: Graph Theory: An Introduction", page="note-10", week=5, periods=3, p=6, pnote="图与欧拉路径（2015-02-05）",
         links=[("notes", "官方讲义原文（n10.pdf）", f"{PDF}/notes/n10.pdf"), ("other", "官方作业 HW 5 与解答", f"{PDF}/hw05-sol.pdf")]),
    dict(id="note-11", zh="讲次 11：稳定匹配问题", en="Note 11: The Stable Matching Problem", page="note-11", week=6, periods=2, p=5, pnote="稳定匹配（2015-02-03）",
         links=[("notes", "官方讲义原文（n11.pdf）", f"{PDF}/notes/n11.pdf"), ("other", "官方作业 HW 6 与解答", f"{PDF}/hw06-sol.pdf"), ("other", "讨论课 5 原文与解答", f"{PDF}/dis05-sol.pdf")]),
    dict(id="note-12", zh="讲次 12：可数性与对角线法", en="Note 12: Countability", page="note-12", week=6, periods=2, p=13, pnote="无穷与不可数（2015-03-05）",
         links=[("notes", "官方讲义原文（n12.pdf）", f"{PDF}/notes/n12.pdf"), ("other", "官方作业 HW 7 与解答", f"{PDF}/hw07-sol.pdf")]),
    dict(id="note-13", zh="讲次 13：自指与可计算性", en="Note 13: Self-Reference and Computability", page="note-13", week=7, periods=2, p=14, pnote="自指、哥德尔与停机问题（2015-03-10）",
         links=[("notes", "官方讲义原文（n13.pdf）", f"{PDF}/notes/n13.pdf"), ("other", "官方作业 HW 7 与解答", f"{PDF}/hw07-sol.pdf"), ("other", "讨论课 6 原文与解答", f"{PDF}/dis06-sol.pdf")]),
    dict(id="note-15", zh="讲次 14：计数", en="Note 15: Counting", page="note-15", week=8, periods=2, p=15, pnote="计数与概率（2015-03-12）",
         links=[("notes", "官方讲义原文（n15.pdf）", f"{PDF}/notes/n15.pdf"), ("other", "官方作业 HW 8 与解答", f"{PDF}/hw08-sol.pdf"), ("other", "讨论课 7 原文与解答", f"{PDF}/dis07-sol.pdf")]),
    dict(id="note-16", zh="讲次 15：离散概率入门", en="Note 16: Introduction to Discrete Probability", page="note-16", week=8, periods=2, p=16, pnote="概率空间（2015-03-17）",
         links=[("notes", "官方讲义原文（n16.pdf）", f"{PDF}/notes/n16.pdf"), ("other", "官方作业 HW 8 与解答", f"{PDF}/hw08-sol.pdf")]),
    dict(id="note-17", zh="讲次 16：条件概率与贝叶斯法则", en="Note 17: Conditional Probability and Bayes' Rule", page="note-17", week=9, periods=2, p=17, pnote="条件概率（2015-03-19）",
         links=[("notes", "官方讲义原文（n17.pdf）", f"{PDF}/notes/n17.pdf"), ("other", "官方作业 HW 9 与解答", f"{PDF}/hw09-sol.pdf"), ("other", "讨论课 8 原文与解答", f"{PDF}/dis08-sol.pdf")]),
    dict(id="note-18", zh="讲次 17：容斥原理与事件组合", en="Note 18: Inclusion-Exclusion and Combinations of Events", page="note-18", week=9, periods=2, p=15, pnote="计数与概率（2015-03-12）",
         links=[("notes", "官方讲义原文（n18.pdf）", f"{PDF}/notes/n18.pdf"), ("other", "官方作业 HW 9 与解答", f"{PDF}/hw09-sol.pdf")]),
    dict(id="note-19", zh="讲次 18：随机变量与期望", en="Note 19: Random Variables: Distribution and Expectation", page="note-19", week=10, periods=2, p=19, pnote="随机变量与期望（2015-04-07）",
         links=[("notes", "官方讲义原文（n19.pdf）", f"{PDF}/notes/n19.pdf"), ("other", "官方作业 HW 10 与解答", f"{PDF}/hw10-sol.pdf"), ("other", "讨论课 9 原文与解答", f"{PDF}/dis09-sol.pdf")]),
    dict(id="note-20", zh="讲次 19：随机变量（二）：期望的线性性与重要分布", en="Note 20: Random Variables II — Linearity of Expectation", page="note-20", week=10, periods=2, p=20, pnote="期望的线性性与马尔可夫不等式（2015-04-09）",
         links=[("notes", "官方讲义原文（n20.pdf）", f"{PDF}/notes/n20.pdf"), ("other", "官方作业 HW 10 与解答", f"{PDF}/hw10-sol.pdf")]),
    dict(id="note-21", zh="讲次 20：方差与优惠券收集", en="Note 21: Variance and Coupon Collecting", page="note-21", week=11, periods=2, p=21, pnote="方差与切比雪夫不等式（2015-04-14）",
         links=[("notes", "官方讲义原文（n21.pdf）", f"{PDF}/notes/n21.pdf"), ("other", "官方作业 HW 11 与解答", f"{PDF}/hw11-sol.pdf"), ("other", "讨论课 10 原文与解答", f"{PDF}/dis10-sol.pdf")]),
    dict(id="note-22", zh="讲次 21：方差与协方差（标准化随机变量）", en="Note 22: Standardized Random Variables and Covariance", page="note-22", week=11, periods=2, p=21, pnote="方差与切比雪夫不等式（2015-04-14）",
         links=[("notes", "官方讲义原文（n22.pdf）", f"{PDF}/notes/n22.pdf"), ("other", "官方作业 HW 11 与解答", f"{PDF}/hw11-sol.pdf")]),
    dict(id="note-23", zh="讲次 22：集中不等式与大数定律", en="Note 23: Concentration Inequalities and the Laws of Large Numbers", page="note-23", week=12, periods=2, p=21, pnote="方差与切比雪夫不等式（2015-04-14）",
         links=[("notes", "官方讲义原文（n23.pdf）", f"{PDF}/notes/n23.pdf"), ("other", "官方作业 HW 12 与解答", f"{PDF}/hw12-sol.pdf"), ("other", "讨论课 11 原文与解答", f"{PDF}/dis11-sol.pdf")]),
    dict(id="note-24", zh="讲次 23：连续概率分布", en="Note 24: Continuous Probability Distributions", page="note-24", week=12, periods=2, p=23, pnote="连续概率（2015-04-21）",
         links=[("notes", "官方讲义原文（n24.pdf）", f"{PDF}/notes/n24.pdf"), ("other", "官方作业 HW 12 与解答", f"{PDF}/hw12-sol.pdf")]),
    dict(id="note-25", zh="讲次 24：正态分布与中心极限定理", en="Note 25: Normal Distribution and the CLT", page="note-25", week=13, periods=2, p=23, pnote="连续概率（2015-04-21）",
         links=[("notes", "官方讲义原文（n25.pdf）", f"{PDF}/notes/n25.pdf"), ("other", "官方作业 HW 13 与解答", f"{PDF}/hw13-sol.pdf"), ("other", "讨论课 12 原文与解答", f"{PDF}/dis12-sol.pdf")]),
    dict(id="note-26", zh="讲次 25：有限马尔可夫链", en="Note 26: Finite Markov Chains", page="note-26", week=14, periods=2, p=None, pnote=None,
         links=[("notes", "官方讲义原文（n26.pdf）", f"{PDF}/notes/n26.pdf"), ("other", "官方作业 HW 13 与解答", f"{PDF}/hw13-sol.pdf"), ("other", "官方推荐可视化：马尔可夫链交互演示（英文）", "https://setosa.io/ev/markov-chains/")]),
    dict(id="note-27", zh="讲次 26：马尔可夫链的收敛与文本生成", en="Note 27: Convergence to the Invariant Distribution", page="note-27", week=14, periods=2, p=None, pnote=None,
         links=[("notes", "官方讲义原文（n27.pdf）", f"{PDF}/notes/n27.pdf"), ("other", "讨论课 13 原文与解答", f"{PDF}/dis13-sol.pdf"), ("other", "官方推荐可视化：马尔可夫链交互演示（英文）", "http://markov.yoriz.co.uk/")]),
]

WEEKS = {
    0: ("第 0 周", "证明入门"),
    1: ("第 1 周", "命题逻辑与证明技巧"),
    2: ("第 2 周", "归纳法与模算术"),
    3: ("第 3 周", "欧几里得、费马与中国剩余定理"),
    4: ("第 4 周", "多项式与纠错码"),
    5: ("第 5 周", "图论"),
    6: ("第 6 周", "稳定匹配与可数性"),
    7: ("第 7 周", "可计算性与期中测验"),
    8: ("第 8 周", "计数与离散概率"),
    9: ("第 9 周", "条件概率"),
    10: ("第 10 周", "随机变量与期望"),
    11: ("第 11 周", "方差与协方差"),
    12: ("第 12 周", "集中不等式与连续概率"),
    13: ("第 13 周", "高斯分布与中心极限定理"),
    14: ("第 14 周", "马尔可夫链"),
}


def load_practice():
    d = os.path.join(HERE, "practice")
    out = {}
    if not os.path.isdir(d):
        return out
    for f in sorted(os.listdir(d)):
        if f.endswith(".json"):
            out[f[:-5]] = json.load(open(os.path.join(d, f), encoding="utf8"))
    return out


def main():
    pm = load_practice()
    modules = [{
        "id": "start", "title": "开始之前", "items": [{
            "id": "guide", "kind": "reading", "title": "开始之前：这门课怎么学", "periods": 1,
            "pages": [{"id": "guide", "title": "学习指南"}], "videos": [], "links": [
                L("website", "CS70 官方主页（2026 秋季，站内讲义按这一版整理）", EECS + "/"),
                L("video", "哔哩哔哩：2015 春录像（中英字幕，28 集）", f"https://www.bilibili.com/video/{BILI}/"),
                L("exams", "官方往年试卷与解答", EECS + "/resources/previous-exams"),
            ], "practice": []}],
    }]
    for w in range(15):
        title, sub = WEEKS[w]
        modules.append({"id": f"week-{w}", "title": f"{title}：{sub}", "items": []})
    exam_modules = {7: "exam-mt1", 14: "exam-final"}

    for n in NOTES:
        videos = []
        if n["p"]:
            videos.append(bili(n["p"], n["pnote"]))
        videos.append(yt())
        links = [L(k, lab, u) for k, lab, u in n["links"]]
        it = {
            "id": n["id"], "kind": "lecture", "title": n["zh"], "periods": n["periods"],
            "pages": [{"id": n["page"], "title": "讲义"}],
            "videos": videos, "links": links,
            "practice": pm.get(n["page"], []),
        }
        modules[n["week"] + 1]["items"].append(it)

    modules[7 + 1]["items"].append({
        "id": "exam-mt1", "kind": "exam", "title": "期中测验（离散数学部分）", "periods": 2,
        "pages": [], "videos": [], "links": [
            L("exams", "官方往年试卷与解答（期中）", EECS + "/resources/previous-exams"),
        ], "practice": []})
    modules[14 + 1]["items"].append({
        "id": "exam-final", "kind": "exam", "title": "结课测验（全课程综合）", "periods": 3,
        "pages": [], "videos": [], "links": [
            L("exams", "官方往年试卷与解答（期末）", EECS + "/resources/previous-exams"),
        ], "practice": []})

    c = json.load(open(os.path.join(OUT, "course.json"), encoding="utf8"))
    c["title"] = "UCB CS70：离散数学与概率论（Discrete Mathematics and Probability Theory）"
    c["titleEn"] = "CS 70: Discrete Mathematics and Probability Theory"
    c["provider"] = "UC Berkeley"
    c["instructors"] = ["Josh Hug", "Manuel Sabin"]
    c["language"] = "无（数学证明为主）"
    c["prerequisites"] = "无；建议先学过一门编程入门课（CS50x 或 CS61A）"
    c["difficulty"] = 3
    c["hours"] = "120 小时"
    c["license"] = ("讲义与习题 © UC Berkeley CS70 课程组（eecs70.org，内部学习交流使用）；"
                    "讲座录像 © UC Berkeley（2015 春季，哔哩哔哩中英字幕搬运版）；"
                    "中文翻译与改编 海纳协会，非官方、仅限本校非商业学习")
    c["links"] = [
        L("website", "CS70 官方主页（站内讲义按 2026 秋季整理）", EECS + "/"),
        L("video", "哔哩哔哩：2015 春录像（中英字幕，28 集）", f"https://www.bilibili.com/video/{BILI}/"),
        L("exams", "官方往年试卷与解答", EECS + "/resources/previous-exams"),
        L("website", "官方作业与讨论课存档（GitHub：Kettenkrado/UCB-CS70，2024 春）", "https://github.com/Kettenkrado/UCB-CS70"),
    ] + [l for l in c.get("links", []) if "eecs70" not in l.get("url", "")]
    c["modules"] = modules

    os.makedirs(OUT, exist_ok=True)
    for f in os.listdir(OUT):
        if f.endswith(".md"):
            os.remove(os.path.join(OUT, f))
    used = [p["id"] for m in modules for it in m["items"] for p in it["pages"]]
    assert len(used) == len(set(used)), "页面 id 重复"
    copied, missing = [], []
    for pid in used:
        if pid == "guide":
            continue
        src = os.path.join(HERE, "notes", f"{pid}.md")
        if os.path.exists(src):
            shutil.copyfile(src, os.path.join(OUT, f"{pid}.md"))
            copied.append(pid)
            src_en = os.path.join(HERE, "notes", f"{pid}.en.md")
            if os.path.exists(src_en):
                shutil.copyfile(src_en, os.path.join(OUT, f"{pid}.en.md"))
        else:
            missing.append(pid)
    for lang, suffix in (("zh", ""), ("en", ".en")):
        g = os.path.join(HERE, f"guide{suffix}.md")
        if os.path.exists(g):
            shutil.copyfile(g, os.path.join(OUT, f"guide{suffix}.md"))
    open(os.path.join(OUT, "course.json"), "w", encoding="utf8").write(json.dumps(c, ensure_ascii=False, indent=1) + "\n")

    items = [it for m in modules for it in m["items"]]
    n_practice = sum(len(it["practice"]) for it in items)
    print(f"模块 {len(modules)} / 条目 {len(items)} / 页面 {len(used)}（讲义已生成 {len(copied)}）")
    print(f"练手题 {n_practice}；无视频讲次：{[it['id'] for it in items if it['kind'] == 'lecture' and len(it['videos']) < 2]}")
    if missing:
        print(f"⚠ 缺讲义页：{missing}")


if __name__ == "__main__":
    main()
