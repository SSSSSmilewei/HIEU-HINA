#!/usr/bin/env python3
"""生成 content/oj/assignments/cs149/（Stanford CS149 站内编程作业包）。

4 份作业包共 10 题（对应官方 PA1–PA4 主题）：
- pa1-parallel-perf：多线程 Mandelbrot（静态划分 / 原子动态调度）、TTAS 自旋锁（C++ io 型）
- pa2-task-system：任务依赖图调度器、有界队列生产者-消费者（C++ io 型）
- pa3-data-parallel：Blelloch 排他扫描、流压缩（C++ io 型）
- pa4-graphs-shared：PageRank、并行分层 BFS（C++ io 型）+ OpenMP Mandelbrot（C，ctest 型，
  官方驱动只读文件 + cflags -fopenmp；沙箱实测支持）

数据来源与许可：题面为海纳协会依据 Stanford CS149（Kayvon Fatahalian、Kunle Olukotun）
官方作业主题自编；参考解（.staging/cs149-refs/，不进仓库）实跑并经判题沙箱验证
（AC/WA 三态 + 多线程题重复运行查竞态）。公开用例在 assignment.json 里带真实数据；
隐藏用例只留占位，全文在 .local/judge-data/<题号>.json。

用法（仓库根目录）：
  1. python3 scripts/courses/cs149/gen_oj.py
  2. npx -y bun@1.4.4 run scripts/courses/cs149/fill_and_verify.ts
"""
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "../../.."))
OUT = os.path.join(ROOT, "content/oj/assignments/cs149")
REFS = os.path.join(ROOT, ".staging/cs149-refs")
JUDGE_DATA = os.path.join(ROOT, ".local/judge-data")
CS149 = "https://gfxcourses.stanford.edu/cs149/fall21"

LICENSE = ("站内编程作业由海纳协会依据 Stanford CS149 Parallel Computing（Kayvon Fatahalian、"
           "Kunle Olukotun，gfxcourses.stanford.edu/cs149）官方作业主题自编改编；"
           "判题期望输出由站内参考解实跑得出。仅供本校师生内部非商业学习交流使用，不得对外转载。")

OMP_PASS = "ALL TESTS PASSED\n"


def run_ref_gpp(pack_id, ref_file, inp):
    """宿主机按判题同款命令编译参考解并实跑拿期望输出（沙箱另有全量复核）。"""
    src = os.path.join(REFS, pack_id, ref_file)
    exe = os.path.join(REFS, "bin", f"gen-{pack_id}-{os.path.splitext(ref_file)[0]}")
    os.makedirs(os.path.join(REFS, "bin"), exist_ok=True)
    if not os.path.exists(exe) or os.path.getmtime(exe) < os.path.getmtime(src):
        r = subprocess.run(["g++", "-O2", "-std=c++17", "-o", exe, src], capture_output=True, text=True)
        if r.returncode != 0:
            print(f"参考解编译失败 {src}：{r.stderr[:500]}", file=sys.stderr)
            sys.exit(1)
    # 多线程题跑 3 遍要求逐字节一致（竞态检查）
    outs = []
    for _ in range(3):
        r = subprocess.run([exe], input=inp, capture_output=True, text=True, timeout=120)
        if r.returncode != 0:
            print(f"参考解跑挂 {src}：rc={r.returncode} {r.stderr[:300]}", file=sys.stderr)
            sys.exit(1)
        outs.append(r.stdout)
    if len(set(outs)) > 1:
        print(f"参考解 {src} 三次运行输出不一致（竞态），拒绝生成", file=sys.stderr)
        sys.exit(1)
    return outs[0]


def case(inp, hidden=False, output=None, args=None):
    c = {"input": inp, "output": output if output is not None else "", "hidden": hidden}
    if args is not None:
        c["args"] = args
    return c


def build_problem(p):
    if p.get("tests_kind") == "ctest":
        tests = {
            "kind": "ctest",
            "testFiles": ["test_mandelbrot_omp.c"],
            "cflags": ["-fopenmp", "-std=c11"],
            "cases": p["cases"],
            "compare": "exact",
        }
    else:
        tests = {
            "kind": "io",
            "cases": p["cases"],
            "compare": "exact",
            "checker": p.get("checker", {"kind": "float", "epsilon": 1e-4}),
        }
    return {
        "id": p["pid"],
        "title": p["title_zh"],
        "titleEn": p["title_en"],
        "kind": "function",
        "languages": [p["lang"]],
        "difficulty": p["difficulty"],
        "timeMs": p.get("time_ms", 2000),
        "memoryMb": p.get("memory_mb", 256),
        "statement": p["statement"],
        "statementEn": p["statement_en"],
        "editable": [p["pid"] + (".c" if p.get("tests_kind") == "ctest" else ".cpp")],
        "focus": {"file": p["pid"] + (".c" if p.get("tests_kind") == "ctest" else ".cpp")},
        "tests": tests,
        "hints": p["hints"],
        "knowledge": p["knowledge"],
        "tags": p["tags"],
    }


def emit(pack):
    pack_id = pack["id"]
    pack_dir = os.path.join(OUT, pack_id)
    os.makedirs(os.path.join(pack_dir, "files"), exist_ok=True)
    pub_problems = []
    jd_problems = []
    for p in pack["problems"]:
        p["cases"] = [case(inp, hidden=h, args=[] if p.get("tests_kind") == "ctest" else None)
                      for h, inp in p["cases_fn"]()]
        if p.get("tests_kind") == "ctest":
            for c in p["cases"]:
                c["output"] = OMP_PASS  # 驱动通过行，确定且无秘密
        else:
            for c in p["cases"]:
                if not c["hidden"]:
                    c["output"] = run_ref_gpp(pack_id, p["ref_file"], c["input"])
        prob = build_problem(p)
        pub_problems.append(prob)
        ext = ".c" if p.get("tests_kind") == "ctest" else ".cpp"
        if p["skeleton"] is not None:
            open(os.path.join(pack_dir, "files", p["pid"] + ext), "w", encoding="utf8").write(p["skeleton"])
        full = json.loads(json.dumps(prob["tests"]))
        jd_problems.append((p["pid"], full))
    assignment = {
        "format": "hiana-assignment@1",
        "course": "cs149",
        "id": pack_id,
        "title": pack["title"],
        "semester": "fa21",
        "language": "zh",
        "source": CS149,
        "license": LICENSE,
        "item": pack["item"],
        "repoDir": pack["repoDir"],
        "intro": pack["intro"],
        "problems": pub_problems,
    }
    with open(os.path.join(pack_dir, "assignment.json"), "w", encoding="utf8") as f:
        json.dump(assignment, f, ensure_ascii=False, indent=1)
        f.write("\n")
    os.makedirs(JUDGE_DATA, exist_ok=True)
    for pid, full in jd_problems:
        flat = f"cs149__{pack_id}__{pid}"
        with open(os.path.join(JUDGE_DATA, flat + ".json"), "w", encoding="utf8") as f:
            json.dump({"id": f"cs149/{pack_id}/{pid}", "tests": full}, f, ensure_ascii=False, indent=1)
    print(f"作业包 {pack_id}：{len(pack['problems'])} 题，用例 "
          f"{sum(len(p['cases']) for p in pack['problems'])}（隐藏 "
          f"{sum(1 for p in pack['problems'] for c in p['cases'] if c['hidden'])}）")


def main():
    sys.path.insert(0, HERE)
    from oj_problems import PACKS
    # ctest 题的学员骨架与官方驱动（只读）单独生成/搬运
    omp_skel = """/* OpenMP Mandelbrot——学员文件：实现 render_parallel（结果必须与串行版逐像素一致）。
 * 编译带 -fopenmp（判题自动加）；可以包含 <omp.h> 使用 OpenMP 运行时。 */
#include <omp.h>

void render_serial(int width, int height, int max_iter, int num_threads, int *out) {
    (void)num_threads;
    for (int r = 0; r < height; ++r) {
        for (int c = 0; c < width; ++c) {
            double cr = -2.5 + 3.5 * c / width;
            double ci = -1.0 + 2.0 * r / height;
            double zr = 0.0, zi = 0.0;
            int it = 0;
            while (it < max_iter && zr * zr + zi * zi <= 4.0) {
                double nr = zr * zr - zi * zi + cr;
                zi = 2.0 * zr * zi + ci;
                zr = nr;
                ++it;
            }
            out[r * width + c] = it;
        }
    }
}

void render_parallel(int width, int height, int max_iter, int num_threads, int *out) {
    /* TODO: 把上面的行循环用 #pragma omp parallel for 并行化（线程数用 num_threads）。
     * 行与行之间没有依赖，不需要任何同步。 */
    (void)width; (void)height; (void)max_iter; (void)num_threads; (void)out;
}
"""
    for pack in PACKS:
        emit(pack)
    # OpenMP 题的骨架与官方驱动
    pdir = os.path.join(OUT, "pa4-graphs-shared", "files")
    open(os.path.join(pdir, "openmp-mandelbrot.c"), "w", encoding="utf8").write(omp_skel)
    driver = open(os.path.join(REFS, "pa4-graphs-shared", "test_mandelbrot_omp.c"), encoding="utf8").read()
    open(os.path.join(pdir, "test_mandelbrot_omp.c"), "w", encoding="utf8").write(driver)
    total = sum(len(p["problems"]) for p in PACKS)
    print(f"共 {len(PACKS)} 份作业包、{total} 题")


if __name__ == "__main__":
    main()
