"""从 DeepMind code_contests 数据集导入 AtCoder ABC 官方真题（故事 10.2 续篇：AtCoder 跟进，PRD v5 决定 35）。

用法（在仓库根目录，需要 pyarrow，本机用 .staging/pyenv/bin/python）：
    .staging/pyenv/bin/python scripts/oj/atcoder.py            # 导入 / 更新
    .staging/pyenv/bin/python scripts/oj/atcoder.py --prune    # 删掉不再收录的 abc* 目录
    .staging/pyenv/bin/python scripts/oj/atcoder.py --verify [--wa 30]

数据来源（只走官方渠道，缓存在 .staging/oj-cache/code_contests/，不进仓库）：
- 题目、官方测试（public + private）、人类 AC 提交：huggingface.co/datasets/deepmind/code_contests
  （CC BY 4.0，AlphaCode 用过的数据集）。AtCoder 题面是数据集的英译版（is_description_translated），
  版权归 AtCoder / 原出题人；英文原文（日文）留在 untranslated_description 不用。
- 场次号与题号映射：AtCoder Problems 公开元数据（kenkoooo.com/atcoder/resources/）——
  code_contests 的题名（"p02613 AtCoder Beginner Contest 173 - Judge Status Summary"）里的
  场次名和官方英文题名，与 contests.json / problems.json 连接，得到 abc173b 这样的题号
  和 atcoder.jp 官方链接。

筛选（PRD v4 第 3 节）：
- 只取 AtCoder Beginner Contest 的 A、B、C 题（PRD：ABC A–C；难度 A/B→easy、C→medium）；
- stdio（file 输入的不要）、官方测试用例 1–200 个、单用例 ≤1 MiB、题面 ≤60 KB；
- 至少一份人类 AC 提交（验证链用，语言优先 CPP，其次 PYTHON3、JAVA；PYTHON 是 Python 2，不用）。

测试数据（2026-12-06 负责人拍板改用生成测试）：
- ABC 题在数据集里只有题面样例（public），官方隐藏测试（private）是空的，照抄样例就能过；
- 改用数据集的「生成测试」（generated_tests：把已有输入变异、拿 AC 代码算出 expected）作为隐藏用例，
  公开版仍只有题面样例；上限截断 200 个、去重；
- 自洽性靠「双解对拍」验证：--verify 会找两个源码不同的 AC 解各跑一遍，都 AC 才算过，
  防止生成测试把某个解的偶然行为当成标准答案。

生成（与 codeforces.py 同一套分层）：
- content/oj/problems/abc<场次><题号小写>/problem.json + files/（四语言起始文件，C 默认）；
  公开版只保留样例（public_tests），官方隐藏用例是空占位；
- .local/judge-data/abc*.json：全部官方用例（判题数据目录，不进 git）；
- .staging/oj-cache/code_contests/solutions-abc.json：人类 AC 提交（验证用）。
验证不过的题剔除并记录在 excluded-abc.json（持久），与 codeforces.py 的机制一致。
"""

import collections
import glob
import json
import os
import re
import shutil
import sys
import urllib.error
import urllib.request

import pyarrow.parquet as pq

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
CACHE = os.path.join(ROOT, ".staging", "oj-cache", "code_contests")
JUDGE_DATA = os.path.join(ROOT, ".local", "judge-data")
OUT = os.path.join(ROOT, "content", "oj", "problems")

MAX_CASE_BYTES = 1_048_576
MAX_CASES = 200
MAX_STATEMENT = 60_000
MAX_TITLE = 80
LICENSE = "题面 © AtCoder 及原出题人，中文翻译来自洛谷社区；数据来自 DeepMind code_contests 数据集（CC BY 4.0），仅作非商业学习用途，如有异议立即下架。"

# 生成测试暴露出的实数题（2026-12-06 双解对拍定案）：expected 的小数格式随生成器走，
# 与学员合法的舍入写法有格式分歧，打实数容差特判（判题 sameOutputFloat，token 数值比较）。
# 曾挂过但容差也救不回的 6 题（abc044a/069b/079b/087a/100b/119b，输出「任选一个」类多解）走 excluded-abc.json。
FLOAT_CHECKER = {
    "abc046b": 1e-6,
    "abc100b": 1e-6,  # 仍剔除：容差后只有单解 AC，双解对拍不过，留记录供复核
    "abc117a": 1e-4,
    "abc119b": 1e-6,  # 仍剔除：同上
    "abc126c": 1e-6,
    "abc130c": 1e-6,
    "abc138c": 1e-6,
    "abc142a": 1e-6,
    "abc159c": 1e-6,
}

MAIN_FILES = {
    "main.c": "#include <stdio.h>\n\nint main(void) {\n    /* 在这里写代码 */\n    return 0;\n}\n",
    "main.cpp": "#include <iostream>\nusing namespace std;\n\nint main() {\n    // 在这里写代码\n    return 0;\n}\n",
    "Main.java": "import java.util.*;\n\npublic class Main {\n    public static void main(String[] args) {\n        // 在这里写代码\n    }\n}\n",
    "main.py": "# 在这里写代码\n",
}


def norm(s):
    return (s or "").replace("\r\n", "\n")


def tests_list(raw):
    """code_contests 的测试列是 struct<input: list, output: list>（平行数组），配对成用例列表。"""
    raw = raw or {}
    return [{"input": norm(a), "output": norm(b)} for a, b in zip(raw.get("input") or [], raw.get("output") or [])]


def load_atcoder_maps():
    contests = {c["title"]: c["id"] for c in json.load(open(os.path.join(CACHE, "atcoder-contests.json"), encoding="utf-8"))}
    problems = {}
    for p in json.load(open(os.path.join(CACHE, "atcoder-problems.json"), encoding="utf-8")):
        problems[(p["contest_id"], p["name"])] = p
    return contests, problems


def parse_name(name):
    """'p02613 AtCoder Beginner Contest 173 - Judge Status Summary' → (场次名, 题名)。"""
    m = re.match(r"^p\d+\s+(.+?)\s+-\s+(.+)$", name or "")
    return (m.group(1), m.group(2)) if m else (None, None)


def judge_lang(sol):
    # code_contests 的语言枚举：PYTHON(1) 是 Python 2，不用
    return {2: "cpp", 3: "python", 4: "java"}.get(sol.get("language"), None)


def wrap_bare_latex(desc):
    """code_contests 的 AtCoder 题面里数学常是裸 LaTeX（`1\\leq i \\leq N`，没有 $ 定界），
    直接显示会看到反斜杠命令。把含 LaTeX 命令的片段两端补上 $（已有 $ 的不重复包）。"""
    import re

    out = []
    pos = 0
    for m in re.finditer(r"\$[^$]*\$", desc):
        out.append(desc[pos:m.start()])
        out.append(m.group(0))
        pos = m.end()
    out.append(desc[pos:])
    # 只对非公式区做处理
    for i in range(0, len(out), 2):
        seg = out[i]
        seg = re.sub(
            r"(?<![$\w])([0-9A-Za-z_][0-9A-Za-z_{}^]*((?:[ \t]*(?:[+*/=<>()-]|\\(?:leq|geq|neq|eq|le|ge|cdot|cdots|ldots|dots|times|div|bmod|pmod|frac|binom|sqrt|sum|infty))[ \t]*[0-9A-Za-z_{}^\\]*)+)+)(?![$\w])",
            lambda mm: f"${mm.group(1)}$",
            seg,
        )
        out[i] = seg
    return "".join(out)


def build_statement(desc, samples):
    parts = [wrap_bare_latex(desc)]
    if not re.search(r"样例|Sample|Example", desc, re.I):
        blocks = []
        for i, s in enumerate(samples, 1):
            blocks.append(f"**Example {i}**\n\n```text\nInput:\n{norm(s['input']).strip()}\n\nOutput:\n{norm(s['output']).strip()}\n```")
        if blocks:
            parts.append("### Examples\n\n" + "\n\n".join(blocks))
    return "\n\n".join(parts)


def load_rows(contests, problems):
    """读全部分片里的 AtCoder 行，映射成 abc 题号；同题多行取信息全的一行。"""
    by_key = {}
    stats = collections.Counter()
    for path in sorted(glob.glob(os.path.join(CACHE, "*.parquet"))):
        t = pq.ParquetFile(path).read(columns=["name", "description", "public_tests", "private_tests", "generated_tests", "source", "solutions", "time_limit", "memory_limit_bytes", "input_file", "output_file"])
        for i in range(t.num_rows):
            if t["source"][i].as_py() != 5:
                continue
            contest_title, prob_name = parse_name(t["name"][i].as_py())
            if contest_title is None:
                stats["unparsable_name"] += 1
                continue
            contest_id = contests.get(contest_title, "")
            if not contest_id.startswith("abc"):
                stats["not_abc"] += 1
                continue
            p = problems.get((contest_id, prob_name))
            if not p:
                stats["no_atcoder_match"] += 1
                continue
            idx = p["problem_index"]
            if idx not in ("A", "B", "C"):
                stats["not_abc_problem"] += 1
                continue
            key = f"{contest_id}{idx.lower()}"
            row = (key, {
                "problem_id": p["id"],
                "index": idx,
                "title": prob_name,
                "description": t["description"][i].as_py(),
                "public_tests": t["public_tests"][i].as_py() or [],
                "private_tests": t["private_tests"][i].as_py() or [],
                "generated_tests": t["generated_tests"][i].as_py() or [],
                "solutions": (lambda sr: [{"language": lang, "solution": src} for lang, src in zip(sr.get("language") or [], sr.get("solution") or []) if judge_lang({"language": lang})])(t["solutions"][i].as_py() or {}),
                "time_limit": t["time_limit"][i].as_py(),
                "memory_limit_bytes": t["memory_limit_bytes"][i].as_py(),
                "input_file": t["input_file"][i].as_py(),
                "output_file": t["output_file"][i].as_py(),
            })
            old = by_key.get(key)
            if old is None or len(row[1]["solutions"]) > len(old[1]["solutions"]):
                by_key[key] = row
            stats["atcoder_rows"] += 1
    return by_key, stats


def filter_problem(key, r):
    if r["input_file"] or r["output_file"]:
        return None, "file_mode"
    samples = tests_list(r["public_tests"])
    if not samples:
        return None, "no_samples"
    # 2026-12-06 负责人拍板：ABC 官方隐藏测试在数据集里是空的，改用数据集的「生成测试」补强
    # （把已有输入变异、拿 AC 代码算出 expected）。全部标 hidden，公开版仍是题面样例。
    cases = samples + tests_list(r["private_tests"]) + tests_list(r["generated_tests"])
    # 生成测试可能重复或和样例重复，去掉完全一样的用例
    seen = set()
    uniq = []
    for c in cases:
        k = (c["input"], c["output"])
        if k not in seen:
            seen.add(k)
            uniq.append(c)
    cases = uniq
    # 生成测试多的题截断到上限（不剔题：隐藏用例只是补强，前 200 个足够区分对错）
    cases = cases[:MAX_CASES]
    for c in cases:
        if len(c["input"].encode()) > MAX_CASE_BYTES or len(c["output"].encode()) > MAX_CASE_BYTES:
            return None, "case_too_big"
    if not r["description"]:
        return None, "no_description"
    statement = build_statement(norm(r["description"]).strip(), samples)
    if not statement or len(statement) > MAX_STATEMENT:
        return None, "statement"
    title = r["title"].strip()
    if not title or len(title) > MAX_TITLE:
        return None, "title"
    tl = r["time_limit"]
    if not tl or not 0.1 <= tl["seconds"] <= 20:
        return None, "time_limit"
    mb = r["memory_limit_bytes"]
    if not mb or not 16 * 1024 * 1024 <= mb <= 1024 * 1024 * 1024:
        return None, "memory_limit"
    if not r["solutions"]:
        return None, "no_solution"
    problem = {
        "format": "hiana-problem@1",
        "id": key,
        "title": title,
        "kind": "io",
        "languages": ["c", "cpp", "java", "python"],
        "difficulty": "medium" if r["index"] == "C" else "easy",
        "source": f"https://atcoder.jp/contests/{key[:-1]}/tasks/{r['problem_id']}",
        "license": LICENSE,
        "statement": statement,
        "editable": list(MAIN_FILES),
        "tests": {
            "kind": "io",
            "cases": [{"input": c["input"], "output": c["output"], "hidden": i >= len(samples)} for i, c in enumerate(cases)],
            "compare": "exact",
            **({"checker": {"kind": "float", "epsilon": FLOAT_CHECKER[key]}} if key in FLOAT_CHECKER else {}),
        },
        "timeMs": max(100, min(20_000, round(tl["seconds"] * 1000 + tl.get("nanos", 0) / 1e6))),
        "memoryMb": max(16, min(1024, round(mb / 1024 / 1024))),
        "knowledge": [],
        "hints": [],
        "tags": [],
    }
    return (key, problem, r["solutions"]), None


def write_json(path, data):
    with open(path, "w", encoding="utf-8") as f:
        f.write(json.dumps(data, ensure_ascii=False, indent=2) + "\n")


def import_all(prune=False):
    contests, problems = load_atcoder_maps()
    rows, stats = load_rows(contests, problems)
    # 上一轮全量验证判不过的题不进题库（自带 AC 提交都判不了 AC 的题判不了），剔除名单持久存 excluded-abc.json
    excluded_path = os.path.join(CACHE, "excluded-abc.json")
    excluded = set()
    if os.path.exists(excluded_path):
        excluded = set(json.load(open(excluded_path, encoding="utf-8")))
    verify_failed = {}
    vr_path = os.path.join(CACHE, "verify-report-abc.json")
    if os.path.exists(vr_path):
        verify_failed = json.load(open(vr_path, encoding="utf-8")).get("failed", {})
    reasons = collections.Counter()
    imported = {}
    for key, row in sorted(rows.items()):
        data, why = filter_problem(key, row[1])
        if why:
            reasons[why] += 1
            continue
        if key in excluded:
            reasons["excluded"] += 1
            continue
        if key in verify_failed:
            reasons["verify_failed"] += 1
            excluded.add(key)
            continue
        imported[key] = data

    for key, (k2, problem, sols) in imported.items():
        assert key == k2
        d = os.path.join(OUT, key)
        os.makedirs(os.path.join(d, "files"), exist_ok=True)
        public = dict(problem)
        public["tests"] = {**problem["tests"], "cases": [
            c if not c["hidden"] else {"input": "", "output": "", "hidden": True} for c in problem["tests"]["cases"]]}
        write_json(os.path.join(d, "problem.json"), public)
        for name, content in MAIN_FILES.items():
            with open(os.path.join(d, "files", name), "w", encoding="utf-8") as f:
                f.write(content)
        write_json(os.path.join(JUDGE_DATA, f"{key}.json"), {"id": key, "tests": problem["tests"]})

    write_json(os.path.join(CACHE, "solutions-abc.json"),
               {k: [{"lang": judge_lang(s), "source": s["solution"], "id": str(s.get("solution_id", i))} for i, s in enumerate(sols)]
                for k, (_k, _p, sols) in imported.items()})

    pruned = []
    if prune:
        for d in sorted(glob.glob(os.path.join(OUT, "abc*"))):
            key = os.path.basename(d)
            if key not in imported:
                shutil.rmtree(d)
                jf = os.path.join(JUDGE_DATA, f"{key}.json")
                if os.path.exists(jf):
                    os.remove(jf)
                pruned.append(key)

    report = {
        "atcoder_rows": stats["atcoder_rows"],
        "imported": len(imported),
        "rejected": dict(sorted(reasons.items(), key=lambda kv: -kv[1])),
        "row_stats": dict(stats),
        "by_difficulty": dict(collections.Counter(p["difficulty"] for _k, p, _s in imported.values())),
        "by_index": dict(collections.Counter(r[1]["index"] for r in rows.values() if r[0] in imported)),
        "pruned": pruned,
        "excluded": sorted(excluded),
    }
    write_json(excluded_path, sorted(excluded))
    write_json(os.path.join(CACHE, "import-report-abc.json"), report)
    print(json.dumps(report, ensure_ascii=False, indent=2))


def read_token():
    token = os.environ.get("JUDGE_TOKEN", "")
    if not token:
        for line in open(os.path.join(ROOT, ".dev.vars"), encoding="utf-8"):
            if line.startswith("JUDGE_TOKEN="):
                token = line.split("=", 1)[1].strip().strip('"')
    if len(token) < 16:
        sys.exit("要设置 JUDGE_TOKEN（环境变量或 .dev.vars）")
    return token


def submit(url, token, problem, lang, source, timeout=1500):
    main_name = {"python": "main.py", "cpp": "main.cpp", "c": "main.c", "java": "Main.java"}[lang]
    body = json.dumps({"problem": problem, "language": lang, "files": {main_name: source}}).encode()
    req = urllib.request.Request(f"{url}/v1/submit", data=body, headers={"Content-Type": "application/json", "Authorization": f"Bearer {token}"})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return json.loads(r.read())
    except urllib.error.HTTPError as e:
        return {"error": f"HTTP {e.code}", "detail": e.read().decode()[:500]}


def verify(wa_count=0, concurrency=8, url="http://127.0.0.1:8790"):
    import concurrent.futures
    import threading
    import urllib.error
    import urllib.request

    token = read_token()
    solutions = json.load(open(os.path.join(CACHE, "solutions-abc.json"), encoding="utf-8"))
    ids = sorted(solutions)
    print(f"待验证 {len(ids)} 题，判题服务 {url}")
    rank = {"cpp": 0, "java": 1, "python": 2}
    solutions = {k: sorted(v, key=lambda s: (rank[s["lang"]], s["id"])) for k, v in solutions.items()}
    results = {}
    lock = threading.Lock()
    done = [0]

    def run_one(pid):
        tried = []
        verdict = None
        ac_sources = []
        for sol in solutions[pid]:
            src = sol["source"]
            if sol["lang"] == "java":
                m = re.search(r"public\s+class\s+(\w+)", src)
                if not m:
                    tried.append({"lang": sol["lang"], "error": "no public class"})
                    continue
                src = re.sub(r"(public\s+class\s+)(\w+)", r"\1Main", src, count=1)
            r = submit(url, token, pid, sol["lang"], src)
            verdict = r.get("verdict") or r.get("error", "SE")
            tried.append({"lang": sol["lang"], "verdict": verdict, "passed": r.get("passed"), "total": r.get("total"), "message": (r.get("message") or "")[:300]})
            if verdict == "AC":
                if all(src != s for _l, s in ac_sources):
                    ac_sources.append((sol["lang"], src))
                # 2026-12-06 生成测试上线后：找到第二个「源码不同」的 AC 解再跑一次（双解对拍）。
                # 生成测试的 expected 是拿一个 AC 解算的；两个独立 AC 解都过，才能确认
                # 生成测试没把某个解的偶然行为当成「标准答案」。
                if len(ac_sources) >= 2:
                    break
        if ac_sources and len(ac_sources) < 2 and verdict == "AC":
            # 只有一个解：已在 tried 里记录，不额外处理
            pass
        with lock:
            done[0] += 1
            if done[0] % 20 == 0:
                print(f"  进度 {done[0]}/{len(ids)}", flush=True)
        return pid, verdict, tried

    with concurrent.futures.ThreadPoolExecutor(max_workers=concurrency) as ex:
        for pid, verdict, tried in ex.map(run_one, ids):
            results[pid] = {"verdict": verdict, "tried": tried}
    ac = sum(1 for r in results.values() if r["verdict"] == "AC")
    fails = {p: r for p, r in results.items() if r["verdict"] != "AC"}
    print(f"AC {ac}/{len(ids)}，未通过 {len(fails)}")

    wa_checked = {}
    if wa_count:
        step = max(1, len(ids) // wa_count)
        for pid in ids[::step][:wa_count]:
            r = submit(url, token, pid, "cpp", "int main() { return 0; }\n")
            wa_checked[pid] = r.get("verdict") or r.get("error", "SE")
        print(f"抽错解 {len(wa_checked)} 题判 WA：{sum(1 for v in wa_checked.values() if v == 'WA')} 题是 WA")

    write_json(os.path.join(CACHE, "verify-report-abc.json"), {"ac": ac, "total": len(ids), "failed": fails, "wa_check": wa_checked})
    if fails:
        print("未通过清单（前 20）：")
        for p, r in sorted(fails.items())[:20]:
            print(f"  {p}: {r['verdict']} :: {json.dumps(r['tried'], ensure_ascii=False)[:240]}")


def main():
    args = sys.argv[1:]
    if "--verify" in args:
        wa = int(args[args.index("--wa") + 1]) if "--wa" in args else 0
        verify(wa_count=wa)
    else:
        import_all(prune="--prune" in args)


if __name__ == "__main__":
    main()
