"""从 open-r1/codeforces 数据集导入 Codeforces 官方真题（故事 10.2，CF 先行，PRD v4 第 2、3 节）。

用法（在仓库根目录，需要 pyarrow，本机用 .staging/pyenv/bin/python）：
    .staging/pyenv/bin/python scripts/oj/codeforces.py            # 导入 / 更新题库
    .staging/pyenv/bin/python scripts/oj/codeforces.py --prune    # 导入后顺带删掉不再收录的 cf-* 目录
    .staging/pyenv/bin/python scripts/oj/codeforces.py --verify    # 全量实跑判题：每题用自带 AC 提交确认 AC
    .staging/pyenv/bin/python scripts/oj/codeforces.py --verify --wa 30   # 另抽 30 题用空解确认 WA

数据来源（只走 HuggingFace 官方渠道，缓存在 .staging/oj-cache/codeforces/，不进仓库）：
- 题目与官方测试：huggingface.co/datasets/open-r1/codeforces（CC BY 4.0）。本脚本用的是全量（default）
  配置的 12 个 parquet 分片；筛选条件比 verifiable 子集更严（见下），因此结果必然落在 verifiable 内。
- AC 提交：huggingface.co/datasets/open-r1/codeforces-submissions 的 selected_accepted 配置（4.2 万条
  人类 AC 提交，题目字段 executable=True 表示该题至少有 3 份这样的提交）。
  下载：selected_accepted/train-00000-of-00001.parquet（约 70 MB）。

筛选（PRD v4 第 3 节「筛 rating 800–1600、答案唯一、非交互、单用例输出 ≤ 上限」的展开）：
- contest_type == 'CF'（题号才能对上 codeforces.com/contest/<场次>/problem/<题号> 的原题链接）；
- rating 800–1600（int rating 存进题目，显示层仍只有三档难度：800–1000→easy、1100–1300→medium、1400–1600→hard）；
- 答案唯一：数据集 generated_checker 为空（有 checker 的题不收，判题侧 testlib 特判留给后续需要时再开）；
- 非交互：interaction_format 为空；input_mode == 'stdio'（file 模式沙箱不喂 input.txt）；
- executable == True（至少 3 份人类 AC 提交，供全量验证）；
- official_tests_complete == True：官方测试一条不缺。数据集只收录 Codeforces 未截断（< 400 字符）的官方
  用例，complete 为 False 的题缺用例、判不出真 AC，一律不收。不下载 110 GB 的 AI 生成用例（generated_tests）：
  官方口径是权威真题 + 官方测试，AI 生成用例不符合，也用不着；
- 用例数量 ≤ 200（题目格式上限）、单用例 input/output ≤ 1 MiB（题目格式与判题输出收集上限同值）；
- 题面（英文原文，不翻译）≤ 60 KB、标题 ≤ 80 字符、题面 examples 非空。

生成：
- content/oj/problems/cf-<场次><题号小写>/problem.json + files/（c/cpp/java/python 四语言起始文件，C 默认）；
  公开版只保留与题面样例一致的官方用例，其余用例是 hidden 占位（input/output 空串），不含任何隐藏答案。
- .local/judge-data/cf-<场次><题号小写>.json：全部官方用例（判题服务器数据目录，不进公开 git）。
- .staging/oj-cache/codeforces/solutions.json：每题带的人类 AC 提交（验证用，不进仓库）。
同一题在 Div.1 / Div.2 两场各有一个编号时，数据集只保留一行（aliases 记另一个编号），天然不重复。
"""

import collections
import glob
import json
import os
import sys
import urllib.error
import urllib.request

import pyarrow.parquet as pq

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
CACHE = os.path.join(ROOT, ".staging", "oj-cache", "codeforces")
JUDGE_DATA = os.path.join(ROOT, ".local", "judge-data")
OUT = os.path.join(ROOT, "content", "oj", "problems")

MAIN_FILES = {
    "main.c": "#include <stdio.h>\n\nint main(void) {\n    /* 在这里写代码 */\n    return 0;\n}\n",
    "main.cpp": "#include <iostream>\nusing namespace std;\n\nint main() {\n    // 在这里写代码\n    return 0;\n}\n",
    "Main.java": "import java.util.*;\n\npublic class Main {\n    public static void main(String[] args) {\n        // 在这里写代码\n    }\n}\n",
    "main.py": "# 在这里写代码\n",
}
LANGUAGES = ["c", "cpp", "java", "python"]
LICENSE = "题面与官方测试 © Codeforces 及原出题人；数据来自 open-r1/codeforces 数据集（CC BY 4.0），仅作非商业学习用途，如有异议立即下架。"
MAX_CASE_BYTES = 1_048_576  # 与题目格式 IoCase、判题 MAX_OUTPUT_BYTES 对齐
MAX_CASES = 200
MAX_STATEMENT = 60_000
MAX_TITLE = 80

# 数据集 AC 提交的语言名 → 我们的判题语言（验证用；顺序即优先级）
SUBMISSION_LANG = [("C++", "cpp"), ("Java", "java"), ("PyPy", "python"), ("Python", "python")]


def difficulty_of(rating: int) -> str:
    if rating <= 1000:
        return "easy"
    if rating <= 1300:
        return "medium"
    return "hard"


def norm(s: str) -> str:
    return (s or "").replace("\r\n", "\n")


def to_judge_lang(name: str):
    if "MS C++" in name:
        return None
    for key, lang in SUBMISSION_LANG:
        if key in name:
            return lang
    return None


def load_rows():
    """读入全部题目行，按 id 去重（数据集有少量整行重复，保留信息更全的一行）。"""
    files = sorted(glob.glob(os.path.join(CACHE, "train-*.parquet"))) + sorted(glob.glob(os.path.join(CACHE, "test-*.parquet")))
    if not files:
        sys.exit(f"没有找到数据集分片，先下到 {CACHE}（HuggingFace open-r1/codeforces）")
    by_id = {}
    for path in files:
        t = pq.ParquetFile(path).read()
        for i in range(t.num_rows):
            row = {c: t[c][i].as_py() for c in t.column_names}
            pid = row["id"]
            old = by_id.get(pid)
            # 同 id 保留官方测试更完整 / 可执行的一行
            if old is None or (row["official_tests_complete"], row["executable"]) > (old["official_tests_complete"], old["executable"]):
                by_id[pid] = row
    return by_id


def load_solutions():
    path = os.path.join(CACHE, "selected_accepted.parquet")
    if not os.path.exists(path):
        sys.exit(f"没有找到 AC 提交数据 {path}（HuggingFace open-r1/codeforces-submissions 的 selected_accepted 配置）")
    t = pq.ParquetFile(path).read()
    per = collections.defaultdict(list)
    for i in range(t.num_rows):
        lang = to_judge_lang(t["programmingLanguage"][i].as_py() or "")
        if lang is None:
            continue
        per[t["problem_id"][i].as_py()].append({"lang": lang, "source": t["source"][i].as_py() or "", "id": t["submission_id"][i].as_py()})
    # 同题按判题语言优先级排（cpp 最快最稳），每种语言最多留 2 份
    rank = {"cpp": 0, "java": 1, "python": 2}
    for k, v in per.items():
        v.sort(key=lambda s: (rank[s["lang"]], s["id"]))
        picked, count = [], collections.Counter()
        for s in v:
            if count[s["lang"]] < 2:
                picked.append(s)
                count[s["lang"]] += 1
        per[k] = picked
    return per


def build_statement(row) -> str | None:
    """英文原文拼成 Markdown：题面 + Input + Output + Examples + Note，$$$ 数学定界符换 $。"""
    desc = norm(row["description"]).strip()
    parts = [desc]
    for head, field in (("Input", "input_format"), ("Output", "output_format"), ("Note", "note")):
        text = norm(row[field]).strip()
        if text:
            parts.append(f"### {head}\n\n{text}")
    examples = row["examples"] or []
    if examples:
        blocks = []
        for i, ex in enumerate(examples, 1):
            blocks.append(f"**Example {i}**\n\n```text\nInput:\n{norm(ex['input']).strip()}\n\nOutput:\n{norm(ex['output']).strip()}\n```")
        parts.append("### Examples\n\n" + "\n\n".join(blocks))
    return "\n\n".join(parts).replace("$$$", "$")


def build_cases(row):
    """官方用例列表 + 哪些是公开样例。公开样例 = 与题面 examples 完全一致的官方用例；
    官方用例里找不到样例时（少见），把题面样例补在最前面当公开用例。"""
    tests = [{"input": norm(t["input"]), "output": norm(t["output"])} for t in (row["official_tests"] or [])]
    examples = [{"input": norm(e["input"]), "output": norm(e["output"])} for e in (row["examples"] or [])]
    public = set()
    for ex in examples:
        for i, t in enumerate(tests):
            if i in public:
                continue
            if t == ex:
                public.add(i)
                break
    prepended = []
    if examples and not public:
        prepended = examples
    cases = [{"input": e["input"], "output": e["output"], "hidden": False} for e in prepended]
    cases += [{"input": t["input"], "output": t["output"], "hidden": i not in public} for i, t in enumerate(tests)]
    if not any(not c["hidden"] for c in cases):
        return None
    return cases


def filter_problem(row, solutions):
    """返回 (题目数据, 拒绝原因)。题目数据含 problem.json 内容和完整用例。"""
    if row["contest_type"] != "CF":
        return None, "contest_type"
    if row["interaction_format"]:
        return None, "interactive"
    if row["input_mode"] != "stdio":
        return None, "file_mode"
    rating = row["rating"]
    if not isinstance(rating, int) or not 800 <= rating <= 1600:
        return None, "rating"
    if row["generated_checker"]:
        return None, "checker"
    if not row["executable"]:
        return None, "not_executable"
    if not row["official_tests_complete"]:
        return None, "tests_incomplete"
    if not row["examples"]:
        return None, "no_examples"
    if not (row["contest_id"] or "").isdigit() or not row["index"]:
        return None, "bad_id"
    cases = build_cases(row)
    if cases is None:
        return None, "no_public_sample"
    if len(cases) > MAX_CASES:
        return None, "too_many_cases"
    for c in cases:
        if not c["input"] and not c["output"]:
            return None, "empty_case"
        if len(c["input"].encode()) > MAX_CASE_BYTES or len(c["output"].encode()) > MAX_CASE_BYTES:
            return None, "case_too_big"
    title = norm(row["title"]).strip()
    if not title or len(title) > MAX_TITLE:
        return None, "title"
    statement = build_statement(row)
    if not statement or len(statement) > MAX_STATEMENT:
        return None, "statement"
    tl = row["time_limit"]
    if not tl or not 0.1 <= tl <= 20:
        return None, "time_limit"
    ml = row["memory_limit"]
    if not ml or not 16 <= ml <= 1024:
        return None, "memory_limit"
    if not solutions:
        return None, "no_solution"
    pid = f"cf-{row['contest_id']}{row['index'].lower()}"
    if not all(ch.isalnum() or ch in "-_" for ch in pid) or len(pid) > 48:
        return None, "bad_problem_id"
    problem = {
        "format": "hiana-problem@1",
        "id": pid,
        "title": title,
        "kind": "io",
        "languages": LANGUAGES,
        "difficulty": difficulty_of(rating),
        "source": f"https://codeforces.com/contest/{row['contest_id']}/problem/{row['index']}",
        "license": LICENSE,
        "rating": rating,
        "statement": statement,
        "editable": list(MAIN_FILES),
        "tests": {"kind": "io", "cases": cases, "compare": "exact"},
        "timeMs": max(100, min(20_000, round(tl * 1000))),
        "memoryMb": max(16, min(1024, round(ml))),
        "knowledge": [],
        "hints": [],
        "tags": [t for t in (row["tags"] or []) if t and len(t) <= 20][:10],
    }
    return (pid, problem), None


def write_json(path, data):
    with open(path, "w", encoding="utf-8") as f:
        f.write(json.dumps(data, ensure_ascii=False, indent=2) + "\n")


def import_all(prune=False):
    solutions_by_problem = load_solutions()
    rows = load_rows()
    # 同一题可能以别名编号被提交过（Div.1/Div.2 同题双场），把别名也指到同一组 AC 提交
    for row in rows.values():
        sols = []
        for alias in row.get("aliases") or []:
            sols += solutions_by_problem.get(alias, [])
        if sols:
            solutions_by_problem.setdefault(row["id"], [])
            existing = {s["id"] for s in solutions_by_problem[row["id"]]}
            solutions_by_problem[row["id"]] += [s for s in sols if s["id"] not in existing]

    reasons = collections.Counter()
    # 上一轮全量验证判不过的题不进题库：自带 AC 提交都判不了 AC 的题（多解 / 空白不敏感特判，
    # open-r1 标了 executable 但没给 checker），我们的判题口径判不了，剔除并记录在报告里。
    # 名单持久存 excluded.json（verify-report.json 会被下一轮覆盖，不能当依据）。
    excluded_path = os.path.join(CACHE, "excluded.json")
    excluded = set()
    if os.path.exists(excluded_path):
        excluded = set(json.load(open(excluded_path, encoding="utf-8")))
    verify_failed = {}
    vr_path = os.path.join(CACHE, "verify-report.json")
    if os.path.exists(vr_path):
        verify_failed = json.load(open(vr_path, encoding="utf-8")).get("failed", {})
    imported = {}
    for pid, row in sorted(rows.items(), key=lambda kv: (int(kv[1]["contest_id"] or 0), kv[1]["index"])):
        data, why = filter_problem(row, solutions_by_problem.get(row["id"]))
        if why:
            reasons[why] += 1
            continue
        if data[0] in excluded:
            reasons["excluded"] += 1
            continue
        if data[0] in verify_failed:
            reasons["verify_failed"] += 1
            excluded.add(data[0])
            continue
        imported[pid] = (data, row)

    # 落盘
    kept_ids = set()
    for (_row_id, (data, row)) in imported.items():
        pid, problem = data
        d = os.path.join(OUT, pid)
        os.makedirs(os.path.join(d, "files"), exist_ok=True)
        # 公开版（进 git）：隐藏用例只留占位（input/output 空串），不含任何隐藏答案
        public = dict(problem)
        public["tests"] = {**problem["tests"], "cases": [
            c if not c["hidden"] else {"input": "", "output": "", "hidden": True} for c in problem["tests"]["cases"]]}
        write_json(os.path.join(d, "problem.json"), public)
        for name, content in MAIN_FILES.items():
            with open(os.path.join(d, "files", name), "w", encoding="utf-8") as f:
                f.write(content)
        os.makedirs(JUDGE_DATA, exist_ok=True)
        write_json(os.path.join(JUDGE_DATA, f"{pid}.json"), {"id": pid, "tests": problem["tests"]})
        kept_ids.add(pid)

    out_solutions = {}
    for row_id, (data, _row) in imported.items():
        pid, _problem = data
        sols = solutions_by_problem.get(row_id, [])
        if sols:
            out_solutions[pid] = sols
    write_json(os.path.join(CACHE, "solutions.json"), out_solutions)

    # prune：删掉以前导入过、这次筛选不再收录的 cf-* 目录
    pruned = []
    if prune:
        for d in sorted(glob.glob(os.path.join(OUT, "cf-*"))):
            pid = os.path.basename(d)
            if pid not in kept_ids:
                import shutil
                shutil.rmtree(d)
                judge_file = os.path.join(JUDGE_DATA, f"{pid}.json")
                if os.path.exists(judge_file):
                    os.remove(judge_file)
                pruned.append(pid)

    stale = sorted(set(glob.glob(os.path.join(OUT, "cf-*"))) - {os.path.join(OUT, p) for p in kept_ids})
    report = {
        "rows": len(rows),
        "imported": len(imported),
        "rejected": dict(sorted(reasons.items(), key=lambda kv: -kv[1])),
        "by_difficulty": dict(collections.Counter(data[1]["difficulty"] for (data, _row) in imported.values())),
        "by_rating": {str(r): n for r, n in sorted(collections.Counter(
            data[1]["rating"] for (data, _row) in imported.values()).items())},
        "pruned": pruned,
        "stale_not_pruned": [os.path.basename(s) for s in stale],
        "excluded": sorted(excluded),
        "solutions_with_problem": len(imported),
    }
    write_json(excluded_path, sorted(excluded))
    write_json(os.path.join(CACHE, "import-report.json"), report)
    print(json.dumps(report, ensure_ascii=False, indent=2))


def read_token():
    token = os.environ.get("JUDGE_TOKEN", "")
    if not token:
        vars_path = os.path.join(ROOT, ".dev.vars")
        if os.path.exists(vars_path):
            for line in open(vars_path, encoding="utf-8"):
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
    token = read_token()
    with open(os.path.join(CACHE, "solutions.json"), encoding="utf-8") as f:
        solutions = json.load(f)
    ids = sorted(solutions)
    print(f"待验证 {len(ids)} 题，判题服务 {url}")

    from concurrent.futures import ThreadPoolExecutor

    results = {}
    lock = __import__("threading").Lock()
    done = [0]

    def run_one(pid):
        tried = []
        verdict = None
        for sol in solutions[pid]:
            # Java 的类名必须叫 Main：把主类名换掉
            src = sol["source"]
            if sol["lang"] == "java":
                import re
                m = re.search(r"public\s+class\s+(\w+)", src)
                if not m:
                    tried.append({"lang": sol["lang"], "error": "no public class"})
                    continue
                src = re.sub(r"(public\s+class\s+)(\w+)", r"\1Main", src, count=1)
            r = submit(url, token, pid, sol["lang"], src)
            verdict = r.get("verdict") or r.get("error", "SE")
            tried.append({"lang": sol["lang"], "verdict": verdict, "passed": r.get("passed"), "total": r.get("total"), "message": (r.get("message") or "")[:300]})
            if verdict == "AC":
                break
        with lock:
            done[0] += 1
            if done[0] % 20 == 0:
                print(f"  进度 {done[0]}/{len(ids)}", flush=True)
        return pid, verdict, tried

    with ThreadPoolExecutor(max_workers=concurrency) as ex:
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
        wa_ok = sum(1 for v in wa_checked.values() if v == "WA")
        print(f"抽错解 {len(wa_checked)} 题判 WA：{wa_ok} 题是 WA")

    write_json(os.path.join(CACHE, "verify-report.json"),
               {"ac": ac, "total": len(ids), "failed": fails, "wa_check": wa_checked})
    if fails:
        print("未通过清单（前 20）：")
        for p, r in sorted(fails.items())[:20]:
            print(f"  {p}: {r['verdict']} :: {json.dumps(r['tried'], ensure_ascii=False)[:300]}")


def main():
    args = sys.argv[1:]
    if "--verify" in args:
        wa = 0
        if "--wa" in args:
            wa = int(args[args.index("--wa") + 1])
        verify(wa_count=wa)
    else:
        import_all(prune="--prune" in args)


if __name__ == "__main__":
    main()
