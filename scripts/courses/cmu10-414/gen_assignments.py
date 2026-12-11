#!/usr/bin/env python3
"""cmu10-414 站内作业包生成器（驱动 + 共享设施）。

产出：
  content/oj/assignments/cmu10-414/<包 id>/assignment.json        （公开版：隐藏用例留空占位）
  content/oj/assignments/cmu10-414/<包 id>/files/<题文件>          （学员起始代码）
  .local/judge-data/cmu10-414__<包>__<题>.json                    （完整判题数据，不进公开仓库）
  （读入）.staging/cmu10-414-refs/…                               （参考解：只在本机私有目录，本脚本只核对存在，不内嵌、不写出）

设计口径：把官方 Needle 作业 HW0–HW4 的核心算法改编成可自动判题的文本输入输出题。
Python 为主，HW4 的两道内核题按要求开 C++（im2col 双语言）。浮点题按 1e-4 容差判题，
整数题（NDArray 布局、矩阵乘、im2col）按逐字节判题。期望输出由 fill_outputs.mts 在
判题沙箱实跑参考解生成。

用法：
  python3 scripts/courses/cmu10-414/gen_assignments.py      # 生成骨架与 assignment.json（用例占位）
  npx -y bun@1.4.4 scripts/courses/cmu10-414/fill_outputs.mts   # 沙箱实跑参考解回填期望输出
"""

import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "../../.."))
COURSE_DIR = os.path.join(ROOT, "content/oj/assignments/cmu10-414")
REF_DIR = os.path.join(ROOT, ".staging/cmu10-414-refs")
JUDGE_DATA_DIR = os.path.join(ROOT, ".local/judge-data")


def require_ref(name):
    """参考解（出题材料）不进公开仓库：只在本机 .staging/cmu10-414-refs/ 里，本脚本只核对存在、不内嵌、不写出。
    期望输出由 fill_outputs.mts 在判题沙箱实跑这些参考解回填。"""
    path = os.path.join(REF_DIR, name)
    if not os.path.isfile(path):
        raise SystemExit(f"参考解缺失：{path}（出题材料只放本机 .staging，不进公开仓库）")

LICENSE = ("题目改编自 CMU 10-414/714 Deep Learning Systems 官方作业 HW0–HW4"
           "（dlsyscourse.org / github.com/dlsyscourse，Needle 框架）；"
           "站内判题改造（文本化输入、数据规模裁剪、Python/C++ 判题） 海纳协会。"
           "仅供本校师生内部非商业学习交流使用。")


def bi(paras):
    """[(zh, en), ...] → (statement, statementEn)，逐段 1:1。"""
    return "\n".join(z for z, _ in paras), "\n".join(e for _, e in paras)


def cases_io(public_inputs, hidden_inputs, time_ms=2000, mem=256, checker=None, compare="exact"):
    t = {"kind": "io",
         "cases": ([{"input": x, "output": "", "hidden": False} for x in public_inputs]
                   + [{"input": x, "output": "", "hidden": True} for x in hidden_inputs]),
         "compare": compare}
    if checker:
        t["checker"] = checker
    return {"tests": t, "_timeMs": time_ms, "_mem": mem}


FLOAT_CHECKER = {"kind": "float", "epsilon": 0.0001}


def write_package(pkg_id, title_zh, title_en, item, intro_zh, intro_en, problems):
    d = os.path.join(COURSE_DIR, pkg_id)
    files_dir = os.path.join(d, "files")
    os.makedirs(files_dir, exist_ok=True)
    public = []
    judge_data_problems = []
    for p in problems:
        spec = p.pop("spec")  # {"tests", "_timeMs", "_mem"}
        t = spec["tests"]
        p["timeMs"], p["memoryMb"] = spec.get("_timeMs", 2000), spec.get("_mem", 256)
        pub_tests = {"kind": "io",
                     "cases": [{"input": c["input"], "output": c["output"] if not c["hidden"] else "",
                                "hidden": c["hidden"]} for c in t["cases"]],
                     "compare": t["compare"]}
        if "checker" in t:
            pub_tests["checker"] = t["checker"]
        judge_tests = {"kind": "io",
                       "cases": [{"input": c["input"], "output": c["output"], "hidden": c["hidden"]} for c in t["cases"]],
                       "compare": t["compare"]}
        if "checker" in t:
            judge_tests["checker"] = t["checker"]
        q = dict(p)
        q["tests"] = pub_tests
        public.append(q)
        jd = {"id": f"cmu10-414/{pkg_id}/{p['id']}", "tests": judge_tests}
        judge_data_problems.append((p["id"], jd))
        open(os.path.join(files_dir, p["editable"][0]), "w").write(p.pop("_skeleton"))
    assign = {
        "format": "hiana-assignment@1", "course": "cmu10-414", "id": pkg_id,
        "title": title_zh, "semester": "fa22", "language": "zh",
        "source": "https://dlsyscourse.org/assignments/",
        "license": LICENSE, "item": item, "repoDir": f"homework/{pkg_id.split('-')[0]}",
        "intro": intro_zh, "introEn": intro_en, "problems": public,
    }
    with open(os.path.join(d, "assignment.json"), "w", encoding="utf8") as f:
        json.dump(assign, f, ensure_ascii=False, indent=1)
    for pid, jd in judge_data_problems:
        flat = jd["id"].replace("/", "__")
        with open(os.path.join(JUDGE_DATA_DIR, flat + ".json"), "w", encoding="utf8") as f:
            json.dump(jd, f, ensure_ascii=False, indent=1)
    print(f"{pkg_id}: {len(problems)} 题")


SKELETON_PY = '''\
# 读入题目输入，实现算法，把结果打印到标准输出。
# 判题用 stdin / stdout；浮点数保留 6 位小数。
import sys


def main():
    data = sys.stdin.read().split()
    # TODO: 解析输入、计算、输出
    print(len(data))  # 占位输出：换成真正的答案


if __name__ == "__main__":
    main()
'''

SKELETON_CPP = '''\
// 读入题目输入，实现算法，把结果打印到标准输出。
// 编译命令：g++ -O2 -std=c++17 -o main main.cpp
#include <bits/stdc++.h>
using namespace std;

int main() {
    int n;
    // TODO: 读入输入、计算、输出
    return 0;
}
'''


def main_gen():
    os.makedirs(JUDGE_DATA_DIR, exist_ok=True)
    from gen_hw0 import gen_hw0
    from gen_hw1 import gen_hw1
    from gen_hw2 import gen_hw2
    from gen_hw3 import gen_hw3
    from gen_hw4 import gen_hw4
    gen_hw0()
    gen_hw1()
    gen_hw2()
    gen_hw3()
    gen_hw4()


if __name__ == "__main__":
    main_gen()
