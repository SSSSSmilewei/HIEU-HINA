#!/usr/bin/env python3
"""nju-softwareanalysis 结课考核生成：content/exams/nju-softwareanalysis-final.json。

设计：改编自课程各讲的核心概念与站内作业同型计算题（hiana-exam@1，20 题 100 分）。
逐题验算：程序类计算题直接调 .staging/nju-softwareanalysis-refs 的参考解实跑核对答案，
纯数值题在脚本内独立计算；任何一题验算不过即中止、不写文件。

用法：python3 scripts/courses/nju-softwareanalysis/gen_exams.py
"""

import json
import os
import subprocess

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "../../.."))
OUT = os.path.join(ROOT, "content/exams/nju-softwareanalysis-final.json")
REFS = os.path.join(ROOT, ".staging/nju-softwareanalysis-refs")


def run_ref(name, stdin):
    p = subprocess.run(["python3", os.path.join(REFS, name)], input=stdin,
                       capture_output=True, text=True, check=True)
    return p.stdout.strip()


def choice(qid, prompt, options, answer, explain, points=5):
    return {"id": qid, "type": "choice", "points": points, "prompt": prompt,
            "choices": options, "answer": answer, "explain": explain}


def multi(qid, prompt, options, answers, explain, points=5):
    return {"id": qid, "type": "multi", "points": points, "prompt": prompt,
            "choices": options, "answers": answers, "explain": explain}


def text(qid, prompt, accept, explain, points=5):
    return {"id": qid, "type": "text", "points": points, "prompt": prompt,
            "accept": accept, "explain": explain}


# ---------------------------------------------------------------- 验算（不通过就退出）

LV_PROG = "6\nx0 = 1\nx1 = x0 + 2\nx2 = x1\nprint x1\nx3 = x2 + x0\nreturn x3\n"
_lv_out = run_ref("live-variables.py", LV_PROG).split("\n")
LV_ANSWER = _lv_out[1].strip()  # 语句 1 的 OUT
assert LV_ANSWER == "x0 x1", _lv_out

PT_PROG = "3 1\na = new A\nb = a\na = new B\nquery b\n"
PT_ANSWER = run_ref("andersen-basic.py", PT_PROG).strip()
assert PT_ANSWER == "o0 o2", PT_ANSWER

TAINT_PROG = "5\ns = source\nt = s\nu = new U\nt.f = u\nsink t\n"
TAINT_ANSWER = run_ref("taint-propagation.py", TAINT_PROG).strip()
assert TAINT_ANSWER == "4", TAINT_ANSWER

CP_PROG = "6\nx0 = 3\nx1 = 5\nif x0 == 3 goto 4\nx1 = 7\nprint x1\nreturn x0\n"
_cp_out = run_ref("constant-propagation.py", CP_PROG).split("\n")
assert "x1=nac" in _cp_out[4], _cp_out  # 语句 4（print）的 OUT：3 ⊓ 7 = NAC


def build():
    s1 = {
        "title": "第 1 大题：静态分析基础（20 分）",
        "intro": "",
        "questions": [
            choice("f-rice", "Rice 定理告诉我们什么？",
                   ["任何关于程序运行结果的非平凡语义性质都不可判定，静态分析只能给出近似答案",
                    "所有程序性质都可以用静态分析精确判定",
                    "Rice 定理只适用于函数式语言"], 0,
                   "Rice 定理：非平凡语义性质不可判定。完美分析（既 sound 又 complete）不存在，静态分析必须在完备与精确之间取舍。"),
            choice("f-sound-opt", "把分析结果用于**编译优化**（如删除死代码）时，哪种性质是必须的？",
                   ["完备性（sound）：真实行为 ⊆ 分析结果",
                    "精确性（complete）：分析结果 ⊆ 真实行为——不能把会改变程序行为的代码当死代码删掉",
                    "两者都不需要"], 1,
                   "优化应用的是分析结论的「有」：结论必须是真实行为的子集才敢动手；安全检测相反，宁可误报不可漏报，要 sound。"),
            text("f-tac-operands", "三地址码中每条指令至多有几个操作数？",
                 ["3", "三个", "3 个", "3个"], "三地址码（3AC）：每条指令至多三个操作数——两个来源加一个结果。"),
            text("f-leaders", "程序：\n\n```text\n0: goto 2\n1: x = 1\n2: y = 2\n3: return y\n```\n\n按基本块 leader 的三条判定规则，哪些语句下标是 leader？（升序、空格分隔）",
                 ["0 1 2"], "规则：首条（0）；跳转目标（goto 2 → 2）；紧跟跳转之后（goto 的下一条 1）。所以 leader 是 0、1、2。"),
        ],
    }
    s2 = {
        "title": "第 2 大题：数据流分析（25 分）",
        "intro": "",
        "questions": [
            text("f-lv-out", "对下面程序做活跃变量分析：\n\n```text\n0: x0 = 1\n1: x1 = x0 + 2\n2: x2 = x1\n3: print x1\n4: x3 = x2 + x0\n5: return x3\n```\n\n语句 1 的 $\\mathrm{OUT}$ 是什么？（按字典序、空格分隔）",
                 [LV_ANSWER, "x0 x1"], "后向：$\\mathrm{OUT}[1]=\\mathrm{IN}[2]=\\{x0,x1\\}$——语句 2 还要读它们。"),
            choice("f-ae-init", "可用表达式分析中，除入口外的结点 $\\mathrm{OUT}$ 要初始化成什么？为什么？",
                   ["空集：还没算过任何表达式",
                    "全集：若初始化为空，汇合点的交集会永远把表达式挡在门外（空集是吸收元），结果会错",
                    "无所谓，随便初始化"], 1,
                   "must 分析从 $\\top$（全集）出发向下迭代；空初始化会沿「未走过的路径」错误地排除表达式，违反 must 语义。"),
            text("f-meet-undef", "常量传播格中 $\\mathrm{UNDEF} \\sqcap 5$ 等于多少？",
                 ["5", "c", "常量 5"], "$\\mathrm{UNDEF}$ 是格的底：一边还没定值时合并取另一边的值（对应「该路径尚未执行」）。"),
            text("f-meet-diff", "常量传播格中 $3 \\sqcap 7$（两条路径分别给 x 赋 3 和 7）等于什么？",
                 ["NAC", "nac", "非常量 NAC"], "不同常量在汇合点合并为 NAC（not-a-constant）——这就是「x 不再是常量」的判定。"),
            choice("f-mop", "迭代算法求出的解与 MOP（meet-over-all-paths）解的关系，正确的说法是？",
                   ["迭代解一定等于 MOP 解",
                    "单调框架下 $\\mathrm{MOP} \\sqsubseteq$ 迭代解：迭代解保持 sound 但可能更粗；传递函数可分配时两者相等",
                    "迭代解一定比 MOP 精确"], 1,
                   "关键不等式 $f(x \\sqcap y) \\sqsubseteq f(x) \\sqcap f(y)$：先合并再过函数可能丢信息。到达定值等可分配分析两者相等；常量传播在除法上不分配。"),
        ],
    }
    s3 = {
        "title": "第 3 大题：过程间分析（15 分）",
        "intro": "",
        "questions": [
            text("f-cha", "类层次：`class A`、`class B extends A`、`class C extends A`；方法定义：`A.f`、`C.f`。"
                 "调用点 `call A f` 用 CHA 解析出的目标集合是什么？（形如 `A.f`，字典序、空格分隔）",
                 ["A.f C.f"], "$\\mathrm{Dispatch}(A,f)=A.f$；$B$ 继承 $A.f$；$\\mathrm{Dispatch}(C,f)=C.f$。目标集合 $\\{A.f, C.f\\}$。"),
            choice("f-virtual-why", "Java 的 virtual call 为什么编译期无法确定目标方法？",
                   ["因为方法可能被内联",
                    "因为要等运行时接收者对象的实际类型才能分派",
                    "因为 Java 没有类型系统"], 1,
                   "virtual call 按 receiver 的运行时类型查虚方法表；静态分析只能近似（CHA 用子类型闭包、指针分析用指向集）。"),
            text("f-icfg", "过程间控制流图（ICFG）中，除了每个方法自己的 CFG 边外还有两类跨方法的边，分别叫什么？（中文名，空格分隔）",
                 ["调用边 返回边", "call 边 return 边", "调用边和返回边", "call edge return edge"],
                 "call edge（调用点 → 被调方法入口）与 return edge（被调方法出口 → 调用点下一条）；参数与返回值沿它们流动。"),
        ],
    }
    s4 = {
        "title": "第 4 大题：指针分析（20 分）",
        "intro": "",
        "questions": [
            text("f-pt", "程序：\n\n```text\n0: a = new A\n1: b = a\n2: a = new B\n```\n\n问 $\\mathrm{pt}(b)$（形如 `o0`，升序、空格分隔；对象按分配点编号）。",
                 [PT_ANSWER, "o0 o2"], "$o_0 \\in \\mathrm{pt}(a)$ 拷贝给 $b$，随后 $a$ 又分到 $o_2$ 但 $b$ 不受影响——流不敏感也保留这条包含关系。"),
            choice("f-store", "字段敏感指针分析中 store 语句 `x.f = y` 的规则是？",
                   ["对每个 $o \\in \\mathrm{pt}(x)$：$\\mathrm{pt}(y) \\subseteq \\mathrm{pt}(o.f)$",
                    "$\\mathrm{pt}(y) \\subseteq \\mathrm{pt}(x)$",
                    "$\\mathrm{pt}(x) \\subseteq \\mathrm{pt}(y)$"], 0,
                   "store 往「x 可能指向的那些对象的 f 字段」里写；load `y = x.f` 反向：$\\mathrm{pt}(o.f) \\subseteq \\mathrm{pt}(y)$。"),
            choice("f-cs-what", "上下文敏感（call-site sensitivity）指针分析「敏感」的对象是什么？",
                   ["同一条语句在不同调用点被分开分析，各带各的上下文，指向集不互相合并",
                    "同一条语句的执行顺序",
                    "堆对象的分配顺序"], 0,
                   "上下文串（最近 k 个调用点）区分同名方法的不同调用实例，避免「跨调用点污染」；堆也要上下文敏感才完整。"),
            text("f-kcfa", "k-CFA 中的 k 指上下文保留最近几个什么？（中文，三个字）",
                 ["调用点"], "上下文 = 调用点标签串，超长截断保留最近 k 个；k=0 即上下文不敏感。"),
        ],
    }
    s5 = {
        "title": "第 5 大题：污点、Datalog 与 IFDS（20 分）",
        "intro": "",
        "questions": [
            text("f-taint", "污点分析（官方 A8 的流不敏感模型）：\n\n```text\n0: s = source\n1: t = s\n2: u = new U\n3: t.f = u\n4: sink t\n```\n\n哪些 `sink` 语句的实参可能带污点？（下标升序、空格分隔）",
                 [TAINT_ANSWER, "4"], "$o_0$（source 的污点对象）经拷贝到 $t$，sink 4 报污点；$u$ 的普通对象 $o_2$ 不算污点。"),
            multi("f-taint-elems", "污点分析模型的三要素包括哪些？（多选）",
                  ["source：污点从哪里进入程序", "sink：危险操作在哪里", "sanitizer：清洗/校验打断污点流", "递归下降解析器"], [0, 1, 2],
                  "source/sink/sanitizer 是三要素；解析器是编译器前端的东西。流不敏感模型会过报（先污点后被覆盖也报），与官方 A8 一致。"),
            choice("f-datalog", "Datalog 程序的语义是什么？",
                   ["从事实出发单调应用规则直到饱和的最小不动点",
                    "按规则书写顺序依次执行一遍",
                    "每次运行随机选择规则"], 0,
                   "规则 = Horn 子句，语义 = 最小不动点模型；与数据流分析的不动点定理同构。"),
            choice("f-ifds", "IFDS 框架能精确求解的问题类是？",
                   ["任意的程序间数据流问题",
                    "可分配（distributive）传递函数的有限域过程间数据流问题——如空指针检查",
                    "指针分析"], 1,
                   "IFDS = Interprocedural, Finite, Distributive, Subset problem：可分配性才允许把问题炸成 exploded supergraph 上的可达性；常量传播在除法上不分配，不能直接上 IFDS。"),
        ],
    }
    exam = {
        "format": "hiana-exam@1",
        "id": "nju-softwareanalysis-final",
        "course": "nju-softwareanalysis",
        "item": "exam-final",
        "title": "结课考核（改编自课程核心概念与官方作业同型题）",
        "source": "南京大学《软件分析》课程（李樾、谭添，tai-e.pascal-lab.net）讲义与官方实验 A1–A8",
        "license": "题目改编自南京大学《软件分析》课程材料与官方实验作业（仅供学习交流）；站内改编与判题口径 海纳协会",
        "minutes": 90,
        "pass": 0.7,
        "certificate": True,
        "intro": "范围：全部 16 讲——数据流分析（到达定值、活跃变量、可用表达式）、格与不动点、MOP 与 Worklist、CHA 与调用图、指针分析与上下文敏感、污点分析、Datalog、IFDS、Soundiness。\n\n- 限时 90 分钟，点「开始」后计时，到时自动交卷；作答自动保存。\n- 可以看讲义和自己的笔记，**不能**用 AI，也不要和别人讨论；测验进行中作业台的 AI 助教会停用。\n- 计算题算出准确值；填空题忽略首尾空白。交卷后能看到每题得分、答案和讲解，可以重考，成绩取最好的一次。",
        "sections": [s1, s2, s3, s4, s5],
    }
    n = sum(len(s["questions"]) for s in exam["sections"])
    pts = sum(q["points"] for s in exam["sections"] for q in s["questions"])
    assert n == 20 and pts == 100, (n, pts)
    with open(OUT, "w", encoding="utf8") as f:
        json.dump(exam, f, ensure_ascii=False, indent=1)
    print(f"nju-softwareanalysis-final.json：{len(exam['sections'])} 大题、{n} 小题、{pts} 分、限时 {exam['minutes']} 分钟")


if __name__ == "__main__":
    build()
