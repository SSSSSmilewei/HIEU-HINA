#!/usr/bin/env python3
"""回填 njuse 作业包的期望输出：用 .staging/njuse-refs/ 的参考解逐用例实跑。

与 njuos 版同构：参考解是 Python 单文件；每个用例全新工作目录；
回填 .local/judge-data/njuse__*.json（全部）与公开 assignment.json 的公开用例。

运行：python3 scripts/courses/njuse/fill_outputs.py
"""
import json
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
OUT_DIR = ROOT / "content/oj/assignments/njuse"
REFS = ROOT / ".staging/njuse-refs"
JUDGE_DATA = ROOT / ".local/judge-data"

REF_FILE = {
    ("lab1-git", "hash-object"): "hash-object.py",
    ("lab1-git", "tree-parse"): "tree-parse.py",
    ("lab1-git", "commit-graph"): "commit-graph.py",
    ("prompt-context", "template-render"): "template-render.py",
    ("prompt-context", "context-budget"): "context-budget.py",
    ("agent-harness", "react-harness"): "react-harness.py",
    ("agent-harness", "tool-scheduler"): "tool-scheduler.py",
    ("lab3-quality", "coverage"): "coverage.py",
    ("lab3-quality", "diff-fuzz"): "diff-fuzz.py",
    ("lab3-quality", "eval-metrics"): "eval-metrics.py",
}


def main() -> None:
    problems_done = 0
    for pack_dir in sorted(OUT_DIR.iterdir()):
        if not (pack_dir / "assignment.json").exists():
            continue
        pack = pack_dir.name
        assign_path = pack_dir / "assignment.json"
        assign = json.loads(assign_path.read_text())
        for spec in assign["problems"]:
            problem = spec["id"]
            key = (pack, problem)
            if key not in REF_FILE:
                sys.exit(f"没有参考解：{key}")
            flat = f"njuse__{pack}__{problem}"
            judge_path = JUDGE_DATA / f"{flat}.json"
            judge = json.loads(judge_path.read_text())
            ref = REFS / pack / REF_FILE[key]
            work = Path(tempfile.mkdtemp(prefix=f"njuse-fill-{pack}-"))
            outs = []
            for c in judge["tests"]["cases"]:
                r = subprocess.run(["python3", str(ref)], input=c.get("input", ""),
                                   capture_output=True, text=True, cwd=work, timeout=60)
                outs.append(r.stdout)
            for c, out in zip(judge["tests"]["cases"], outs):
                c["output"] = out
            judge_path.write_text(json.dumps(judge, ensure_ascii=False, indent=1) + "\n")
            pub_spec = next(p for p in assign["problems"] if p["id"] == problem)
            public_outputs = [o for c, o in zip(judge["tests"]["cases"], outs) if not c.get("hidden")]
            idx = 0
            for c in pub_spec["tests"]["cases"]:
                if c.get("hidden"):
                    continue
                c["output"] = public_outputs[idx]
                idx += 1
            problems_done += 1
            print(f"[ok] {pack}/{problem}: {len(outs)} 用例回填（公开 {idx}）")
        assign_path.write_text(json.dumps(assign, ensure_ascii=False, indent=1) + "\n")
    print(f"共回填 {problems_done} 题")


if __name__ == "__main__":
    main()
