#!/usr/bin/env python3
"""生成 content/oj/assignments/signals-and-systems-avo/（MIT 6.007 站内编程作业包）。

4 份作业包共 12 题（Python 3，纯标准库——判题沙箱没有 numpy）：
- hw1-convolution（对应第 4–6 讲）：离散线性卷积、循环卷积、差分方程递归响应
- hw2-fourier（对应第 7–11 讲）：CTFS 系数数值计算、Cooley-Tukey 基-2 FFT/IFFT、DTFT 按定义求值
- hw3-sampling-filtering（对应第 12、16–19 讲）：采样混叠表观频率、FIR 滤波、频域理想低通
- hw4-transform-domain（对应第 20–24 讲）：二阶极点与稳定性、双线性变换、连续二阶系统参数

数据来源与许可：题面为海纳协会依据 MIT RES.6-007（Alan V. Oppenheim，MIT OpenCourseWare，
CC BY-NC-SA）课程内容自编；参考解（.staging/signals-and-systems-avo-refs/，不进仓库）实跑
得出期望输出。公开用例在 assignment.json 里带真实数据；隐藏用例只留占位，全文在
.local/judge-data/<题号>.json（判题服务读取，见 judge/src/problems.ts）。

用法（仓库根目录）：
  1. python3 scripts/courses/signals-and-systems-avo/gen_oj.py        # 生成包与骨架
  2. npx -y bun@1.4.4 run scripts/courses/signals-and-systems-avo/fill_and_verify.ts
     # 沙箱实跑参考解回填期望输出 + 参考解 AC / 骨架 WA 三态验证（会写 .local/judge-data）
"""
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "../../.."))
OUT = os.path.join(ROOT, "content/oj/assignments/signals-and-systems-avo")
REFS = os.path.join(ROOT, ".staging/signals-and-systems-avo-refs")
JUDGE_DATA = os.path.join(ROOT, ".local/judge-data")
OCW = "https://ocw.mit.edu/courses/res-6-007-signals-and-systems-spring-2011/"

LICENSE = ("站内编程作业由海纳协会依据 MIT RES.6.007 Signals and Systems（Alan V. Oppenheim，"
           "MIT OpenCourseWare，CC BY-NC-SA）课程内容自编；判题期望输出由站内参考解实跑得出。"
           "仅供本校师生内部非商业学习交流使用，不得对外转载。")


def run_ref(py, inp):
    """宿主机实跑参考解拿期望输出（判题沙箱另有 fill_and_verify.ts 全量复核）。"""
    r = subprocess.run([sys.executable, py], input=inp, capture_output=True, text=True, timeout=120)
    if r.returncode != 0:
        print(f"参考解 {py} 跑挂了：{r.stderr[:500]}", file=sys.stderr)
        sys.exit(1)
    return r.stdout


def case(inp, hidden=False, output=None):
    return {"input": inp, "output": output if output is not None else "", "hidden": hidden}


def problem(pid, title_zh, title_en, difficulty, statement, statement_en, skeleton, ref_file,
            cases, hints, knowledge, tags, time_ms=2000, memory_mb=256):
    """cases: [(pack_id, [case dict])] 由 gen 阶段填 output；隐藏用例 output 由 fill 脚本回填。"""
    return {
        "pid": pid, "title_zh": title_zh, "title_en": title_en, "difficulty": difficulty,
        "statement": statement, "statement_en": statement_en, "skeleton": skeleton,
        "ref_file": ref_file, "cases": cases, "hints": hints, "knowledge": knowledge,
        "tags": tags, "time_ms": time_ms, "memory_mb": memory_mb,
    }


def build_problem(p):
    tests = {"kind": "io", "cases": [], "compare": "exact", "checker": {"kind": "float", "epsilon": 1e-4}}
    for c in p["cases"]:
        tests["cases"].append(c)
    return {
        "id": p["pid"],
        "title": p["title_zh"],
        "titleEn": p["title_en"],
        "kind": "function",
        "languages": ["python"],
        "difficulty": p["difficulty"],
        "timeMs": p.get("time_ms", 2000),
        "memoryMb": p.get("memory_mb", 256),
        "statement": p["statement"],
        "statementEn": p["statement_en"],
        "editable": [p["pid"] + ".py"],
        "focus": {"file": p["pid"] + ".py"},
        "tests": tests,
        "hints": p["hints"],
        "knowledge": p["knowledge"],
        "tags": p["tags"],
    }


def emit(pack_id, pack_title, item, repo_dir, intro, problems, files_extra=None):
    """写 assignment.json + files/ 骨架 + .local/judge-data 骨架（隐藏用例真数据、空输出）。"""
    pack_dir = os.path.join(OUT, pack_id)
    os.makedirs(os.path.join(pack_dir, "files"), exist_ok=True)
    pub_problems = []
    jd_problems = []
    for p in problems:
        p["cases"] = [case(inp, hidden=h) for h, inp in p["cases_fn"]()]
        # 公开用例的 output 由参考解实跑填入（题面示例与公开用例一致）
        for c in p["cases"]:
            if not c["hidden"]:
                c["output"] = run_ref(os.path.join(REFS, pack_id, p["ref_file"]), c["input"])
        prob = build_problem(p)
        pub_problems.append(prob)
        # 学员骨架（可编译可运行，输出必错 → WA）
        open(os.path.join(pack_dir, "files", p["pid"] + ".py"), "w", encoding="utf8").write(p["skeleton"])
        # 判题数据：完整用例（隐藏用例全文；output 由 fill 脚本回填）
        full = json.loads(json.dumps(prob["tests"]))
        jd_problems.append((p["pid"], full))
    assignment = {
        "format": "hiana-assignment@1",
        "course": "signals-and-systems-avo",
        "id": pack_id,
        "title": pack_title,
        "semester": "sp11",
        "language": "zh",
        "source": OCW + "pages/assignments/",
        "license": LICENSE,
        "item": item,
        "repoDir": repo_dir,
        "intro": intro,
        "problems": pub_problems,
    }
    with open(os.path.join(pack_dir, "assignment.json"), "w", encoding="utf8") as f:
        json.dump(assignment, f, ensure_ascii=False, indent=1)
        f.write("\n")
    for extra_name, extra_body in (files_extra or {}).items():
        open(os.path.join(pack_dir, "files", extra_name), "w", encoding="utf8").write(extra_body)
    os.makedirs(JUDGE_DATA, exist_ok=True)
    for pid, full in jd_problems:
        flat = f"signals-and-systems-avo__{pack_id}__{pid}"
        with open(os.path.join(JUDGE_DATA, flat + ".json"), "w", encoding="utf8") as f:
            json.dump({"id": f"signals-and-systems-avo/{pack_id}/{pid}", "tests": full}, f, ensure_ascii=False, indent=1)
    print(f"作业包 {pack_id}：{len(problems)} 题，用例 "
          f"{sum(len(p['cases']) for p in problems)}（隐藏 "
          f"{sum(1 for p in problems for c in p['cases'] if c['hidden'])}）")


def main():
    sys.path.insert(0, HERE)
    from oj_problems import PACKS
    for pack in PACKS:
        emit(pack["id"], pack["title"], pack["item"], pack["repoDir"], pack["intro"], pack["problems"])
    total = sum(len(p["problems"]) for p in PACKS)
    print(f"共 {len(PACKS)} 份作业包、{total} 题")


if __name__ == "__main__":
    main()
