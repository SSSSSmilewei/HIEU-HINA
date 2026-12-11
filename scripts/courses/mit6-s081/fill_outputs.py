#!/usr/bin/env python3
"""用参考解（.staging/mit6-s081-refs/，不进仓库）实跑每个用例，把期望输出
（assignment.json 的 cases[].output）回填。参考解退出码非 0 时立即失败。

运行：python3 scripts/courses/mit6-s081/fill_outputs.py
（必须在 gen_assignments.py 之后跑——生成器会写空输出。）
"""
import json
import os
import subprocess
import sys
import tempfile

ROOT = os.path.join(os.path.dirname(__file__), "../../..")
PACKS = os.path.join(ROOT, "content/oj/assignments/mit6-s081")
REFS = os.path.join(ROOT, ".staging/mit6-s081-refs")
GCC = ["gcc", "-O2", "-Wall"]


def sh(cmd, cwd=None, inp=None, timeout=60):
    r = subprocess.run(cmd, cwd=cwd, input=inp, capture_output=True, text=True, timeout=timeout)
    if r.returncode != 0:
        print(f"参考解执行失败：{' '.join(cmd[:4])}… 退出码 {r.returncode}\n{r.stderr[-1500:]}", file=sys.stderr)
        sys.exit(1)
    return r.stdout


def load(pack):
    path = os.path.join(PACKS, pack, "assignment.json")
    return path, json.load(open(path, encoding="utf8"))


def save(path, data):
    with open(path, "w", encoding="utf8") as f:
        json.dump(data, f, ensure_ascii=False, indent=1)


def files_dir(pack):
    return os.path.join(PACKS, pack, "files")


def fill_mit():
    # ---- lab-util：四题都是单文件 C，stdin/stdout 判题 ----
    path, data = load("lab-util")
    fd = files_dir("lab-util")
    for p in data["problems"]:
        with tempfile.TemporaryDirectory() as tmp:
            binary = f"{tmp}/{p['id']}"
            subprocess.run(GCC + ["-o", binary, os.path.join(REFS, "lab-util", p["id"] + ".c")], check=True)
            for c in p["tests"]["cases"]:
                # find 要在判题 files 目录里跑（目录树 a/ 在那）；其余在哪跑都行
                c["output"] = sh([binary], cwd=fd if p["id"] == "find" else tmp,
                                 inp=c["input"] or None, timeout=90)
    save(path, data)
    print("lab-util ✓")

    # ---- lab-os-core：三题都是判题驱动 + 学生实现 ----
    path, data = load("lab-os-core")
    fd = files_dir("lab-os-core")
    for p in data["problems"]:
        with tempfile.TemporaryDirectory() as tmp:
            binary = f"{tmp}/{p['id']}"
            subprocess.run(GCC + ["-o", binary, os.path.join(fd, f"test_{p['id']}_hiana.c"),
                                  os.path.join(REFS, "lab-os-core", p["id"] + ".c")], check=True)
            for c in p["tests"]["cases"]:
                c["output"] = sh([binary] + c["args"], timeout=90)
    save(path, data)
    print("lab-os-core ✓")


if __name__ == "__main__":
    fill_mit()
    print("MIT 6.S081 全部期望输出回填完成")
