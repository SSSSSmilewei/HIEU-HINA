#!/usr/bin/env python3
"""用参考解（.staging/csapp-refs/，不进仓库）实跑每个用例，把期望输出
（assignment.json 的 cases[].output）回填。参考解退出码非 0 或输出可疑时立即失败。

运行：python3 scripts/courses/csapp/fill_outputs.py
（必须在 gen_datalab.py / gen_other_labs.py 之后跑——生成器会写空输出。）
"""
import json
import os
import subprocess
import sys
import tempfile

ROOT = os.path.join(os.path.dirname(__file__), "../../..")
PACKS = os.path.join(ROOT, "content/oj/assignments/csapp")
REFS = os.path.join(ROOT, ".staging/csapp-refs")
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


def fill_csapp():
    # ---- datalab：驱动按谜题名跑，输出函数值 ----
    path, data = load("datalab")
    with tempfile.TemporaryDirectory() as tmp:
        # 驱动从当前目录读 bits.c：参考解要拷进去
        subprocess.run(["cp", os.path.join(REFS, "datalab/bits.c"), tmp], check=True)
        subprocess.run(GCC + ["-fwrapv", "-o", f"{tmp}/btest", files_dir("datalab") + "/btest_hiana.c",
                              os.path.join(REFS, "datalab/bits.c")], check=True)
        for p in data["problems"]:
            for c in p["tests"]["cases"]:
                c["output"] = sh([f"{tmp}/btest"] + c["args"], cwd=tmp, timeout=120)
    save(path, data)
    print("datalab ✓")

    # ---- cachelab ----
    path, data = load("cachelab")
    fd = files_dir("cachelab")
    csim = [p for p in data["problems"] if p["id"] == "csim"][0]
    tr = [p for p in data["problems"] if p["id"] == "transpose"][0]
    with tempfile.TemporaryDirectory() as tmp:
        subprocess.run(GCC + ["-o", f"{tmp}/csim", os.path.join(REFS, "cachelab/csim.c")], check=True)
        subprocess.run(GCC + ["-o", f"{tmp}/ttrans", f"{fd}/test_transpose_hiana.c",
                              os.path.join(REFS, "cachelab/trans.c")], check=True)
        for c in csim["tests"]["cases"]:
            c["output"] = sh([f"{tmp}/csim"] + c["args"], cwd=fd)
        for c in tr["tests"]["cases"]:
            c["output"] = sh([f"{tmp}/ttrans"] + c["args"], timeout=120)
    save(path, data)
    print("cachelab ✓")

    # ---- link-lab ----
    path, data = load("link-lab")
    fd = files_dir("link-lab")
    with tempfile.TemporaryDirectory() as tmp:
        # 驱动内置 sample.elf 字节，运行时自己写盘，无需任何数据文件
        subprocess.run(GCC + ["-o", f"{tmp}/dump", f"{fd}/test_symtab_hiana.c",
                              os.path.join(REFS, "link-lab/symtab.c"), "-I", fd], check=True)
        for p in data["problems"]:
            for c in p["tests"]["cases"]:
                c["output"] = sh([f"{tmp}/dump"], cwd=tmp)
    save(path, data)
    print("link-lab ✓")

    # ---- shell-lab ----
    path, data = load("shell-lab")
    with tempfile.TemporaryDirectory() as tmp:
        subprocess.run(GCC + ["-o", f"{tmp}/mysh", os.path.join(REFS, "shell-lab/mysh.c")], check=True)
        for p in data["problems"]:
            for c in p["tests"]["cases"]:
                c["output"] = sh([f"{tmp}/mysh"], inp=c["input"], timeout=60)
    save(path, data)
    print("shell-lab ✓")

    # ---- malloc-lab ----
    path, data = load("malloc-lab")
    fd = files_dir("malloc-lab")
    with tempfile.TemporaryDirectory() as tmp:
        subprocess.run(GCC + ["-o", f"{tmp}/mdr", f"{fd}/mdriver_hiana.c", f"{fd}/memlib_hiana.c",
                              os.path.join(REFS, "malloc-lab/mm.c")], check=True)
        for p in data["problems"]:
            for c in p["tests"]["cases"]:
                c["output"] = sh([f"{tmp}/mdr"] + c["args"], timeout=120)
    save(path, data)
    print("malloc-lab ✓")

    # ---- concurrency-lab ----
    path, data = load("concurrency-lab")
    fd = files_dir("concurrency-lab")
    with tempfile.TemporaryDirectory() as tmp:
        subprocess.run(GCC + ["-pthread", "-o", f"{tmp}/bank", f"{fd}/test_bank_hiana.c",
                              os.path.join(REFS, "concurrency-lab/bank.c")], check=True)
        outs = ["", "", ""]
        for _ in range(3):  # 竞态题跑 3 遍，输出必须完全一致才回填
            outs = [sh([f"{tmp}/bank"], timeout=120) for _ in range(3)]
            if len(set(outs)) != 1:
                print("concurrency 参考解输出不稳定，拒绝回填", file=sys.stderr)
                sys.exit(1)
        for p in data["problems"]:
            for c in p["tests"]["cases"]:
                c["output"] = outs[0]  # outs 上面必然已赋值（失败会 sys.exit）
    save(path, data)
    print("concurrency-lab ✓")


if __name__ == "__main__":
    fill_csapp()
    print("CSAPP 全部期望输出回填完成")
