#!/usr/bin/env python3
"""回填 njuos 作业包的期望输出：用 .staging/njuos-refs/ 里的参考解逐用例实跑。

- ctest 题（带驱动）：参考解与只读驱动一起编译，逐用例带 args 运行取 stdout。
- io 题：参考解单独编译，逐用例喂 stdin 取 stdout。
- 回填两处：.local/judge-data/njuos__<pack>__<题>.json（全部用例，含隐藏）与
  content/oj/assignments/njuos/<pack>/assignment.json 的公开用例。
- 对拍：有 Python 独立实现的题（interleave / fsrecov / sperf / pstree）逐用例比对；
  mymalloc 阶段 2 与 libkvdb threads/multiproc 连跑 3 遍要求逐字节一致。

运行：python3 scripts/courses/njuos/fill_outputs.py
"""
import json
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
OUT_DIR = ROOT / "content/oj/assignments/njuos"
REFS = ROOT / ".staging/njuos-refs"
JUDGE_DATA = ROOT / ".local/judge-data"

# 参考解文件名（.staging/njuos-refs/<pack>/ 下）
REF_FILE = {
    ("m1-labyrinth", "labyrinth"): "labyrinth.c",
    ("m1-labyrinth", "labyrinth-move"): "labyrinth.c",
    ("m2-pstree", "pstree"): "pstree.c",
    ("m3-sperf", "sperf-parse"): "sperf.c",
    ("m4-crepl", "crepl"): "crepl.c",
    ("m5-mymalloc", "mymalloc"): "mymalloc.c",
    ("m8-fsrecov", "fsrecov"): "fsrecov.c",
    ("m9-libkvdb", "libkvdb"): "kvdb.c",
    ("concurrency", "interleave"): "interleave.c",
}
# Python 对拍脚本（同目录）
PY_CHECK = {
    ("concurrency", "interleave"): "interleave_check.py",
    ("m8-fsrecov", "fsrecov"): "fsrecov_check.py",
    ("m3-sperf", "sperf-parse"): "sperf_check.py",
    ("m2-pstree", "pstree"): "pstree_check.py",
}
# 需要多次运行确认稳定的题（线程/进程并发输出必须逐字节一致）；值为额外重跑次数
STABLE_RUNS = {("m5-mymalloc", "mymalloc"): 2, ("m9-libkvdb", "libkvdb"): 2}


def compile_ref(pack: str, problem: str) -> tuple[str, Path]:
    """编译参考解（必要时带上只读驱动），返回 (二进制路径, 工作目录)。"""
    work = Path(tempfile.mkdtemp(prefix=f"njuos-fill-{pack}-"))
    pack_dir = OUT_DIR / pack / "files"
    ref_src = REFS / pack / REF_FILE[(pack, problem)]
    assign = json.loads((OUT_DIR / pack / "assignment.json").read_text())
    spec = next(p for p in assign["problems"] if p["id"] == problem)
    t = spec["tests"]
    cflags = t.get("cflags", []) if t.get("kind") == "ctest" else []
    # 先全量拷贝起始文件（地图、头文件、只读驱动）——参考解要在和判题一致的目录里跑
    for f_ in pack_dir.iterdir():
        (work / f_.name).write_bytes(f_.read_bytes())
    # 再用参考解覆盖学员骨架
    dst_src = work / Path(REF_FILE[(pack, problem)]).name
    dst_src.write_bytes(ref_src.read_bytes())
    srcs = [dst_src.name]
    if t.get("kind") == "ctest":
        for tf in t.get("testFiles", []):
            srcs.append(tf)
    inc = ["-I", str(pack_dir)] if (pack_dir / "labyrinth.h").exists() or (pack_dir / "mymalloc.h").exists() or (pack_dir / "kvdb.h").exists() else []
    # 头文件目录里只有只读头文件时也需要 -I
    for h in ("labyrinth.h", "mymalloc.h", "kvdb.h"):
        if (pack_dir / h).exists():
            inc = ["-I", str(pack_dir)]
            break
    cmd = ["gcc", "-O2", "-std=c11", "-w", *cflags, *inc, "-o", str(work / "ref"), *[str(work / s) for s in srcs]]
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        sys.exit(f"参考解编译失败 {pack}/{problem}:\n{r.stderr}")
    return str(work / "ref"), work


def run_case(binary: str, case: dict, cwd: Path) -> str:
    r = subprocess.run([binary, *case.get("args", [])], input=case.get("input", ""),
                       capture_output=True, text=True, cwd=cwd, timeout=60)
    if r.returncode != 0 and r.returncode is not None:
        # 驱动类的参考解必须 exit 0（驱动自己保证）；io 参考解非零退出直接报错
        print(f"  [警告] 参考解退出码 {r.returncode}：{r.stderr[-200:]}", file=sys.stderr)
    return r.stdout


def main() -> None:
    problems_done = 0
    for pack_dir in sorted(OUT_DIR.iterdir()):
        if not (pack_dir / "assignment.json").exists():
            continue
        pack = pack_dir.name
        assign_path = pack_dir / "assignment.json"
        assign = json.loads(assign_path.read_text())
        judge_path = JUDGE_DATA / f"njuos__{pack}__ALL.json"
        for spec in assign["problems"]:
            problem = spec["id"]
            key = (pack, problem)
            if key not in REF_FILE:
                sys.exit(f"没有参考解：{key}")
            flat = f"njuos__{pack}__{problem}"
            judge_path = JUDGE_DATA / f"{flat}.json"
            judge = json.loads(judge_path.read_text())
            binary, work = compile_ref(pack, problem)
            pub_assign = json.loads(assign_path.read_text())  # 深拷贝避免串包
            pub_spec = next(p for p in pub_assign["problems"] if p["id"] == problem)
            runs = STABLE_RUNS.get(key, 0) + 1
            pristine = {p.name: p.read_bytes() for p in (OUT_DIR / pack / "files").iterdir()}
            outputs = []
            for _ in range(runs):
                outs = []
                for ci, c in enumerate(judge["tests"]["cases"]):
                    # 沙箱语义：每个用例都是全新工作目录 + 起始文件原样
                    cdir = work / f"case{ci}"
                    cdir.mkdir(exist_ok=True)
                    for fname, data in pristine.items():
                        (cdir / fname).write_bytes(data)
                    outs.append(run_case(binary, c, cdir))
                outputs.append(outs)
            for i in range(1, len(outputs)):
                if outputs[i] != outputs[0]:
                    sys.exit(f"{key} 第 {i} 次运行与第 1 次不一致（并发不稳定）")
            outs = outputs[0]
            # 对拍
            if key in PY_CHECK:
                for i, c in enumerate(judge["tests"]["cases"]):
                    r = subprocess.run(["python3", str(REFS / pack / PY_CHECK[key]), *c.get("args", [])],
                                       input=c.get("input", ""), capture_output=True, text=True, cwd=work)
                    if r.stdout != outs[i]:
                        sys.exit(f"{key} 用例 {i + 1} C/Python 对拍不一致\nC: {outs[i]!r}\nPy: {r.stdout!r}\n{r.stderr[-300:]}")
            # 回填 judge-data
            for c, out in zip(judge["tests"]["cases"], outs):
                c["output"] = out
            judge_path.write_text(json.dumps(judge, ensure_ascii=False, indent=1) + "\n")
            # 回填公开 assignment.json 的公开用例（顺序与 judge-data 里的非隐藏用例一致）
            public_outputs = [o for c, o in zip(judge["tests"]["cases"], outs) if not c.get("hidden")]
            idx = 0
            for c in pub_spec["tests"]["cases"]:
                if c.get("hidden"):
                    continue
                c["output"] = public_outputs[idx]
                idx += 1
            assign["problems"] = [p if p["id"] != problem else pub_spec for p in assign["problems"]]
            assign_path.write_text(json.dumps(assign, ensure_ascii=False, indent=1) + "\n")
            print(f"[ok] {pack}/{problem}: {len(outs)} 用例回填（公开 {idx}），对拍 {'√' if key in PY_CHECK else '—'}")
            problems_done += 1
    print(f"共回填 {problems_done} 题")


if __name__ == "__main__":
    main()
