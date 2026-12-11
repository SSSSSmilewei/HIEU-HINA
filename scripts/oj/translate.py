"""刷题区题面机翻流水线（故事 10.3，PRD v5 决定 36：现成翻译包许可不干净，走机翻）。

用法（在仓库根目录）：
    python3 -I scripts/oj/translate.py --source cf --limit 20   # 先拿 20 题试质量
    python3 -I scripts/oj/translate.py --source cf              # 全量；已翻译的自动跳过

要配（环境变量或 .dev.vars）：
    TRANSLATE_BASE_URL   OpenAI 兼容接口，默认 https://api.openai.com/v1
    TRANSLATE_API_KEY    负责人 NewAPI 中转站的令牌
    TRANSLATE_MODEL      默认 deepseek-v4.1-flash（便宜、快；换模型改这里）

做的东西：
- 读 content/oj/problems/<source 前缀>*/problem.json，把英文题面 statement 翻成简体中文；
- 原文挪进 statementEn，中文进 statement，中文题面开头加一行「机器翻译」标注（决定 36）；
- 硬约束：代码围栏数量、$ 数学定界符数量必须和原文一致（不一致自动重试，仍不一致记失败不落盘），
  变量名 / 数字 / YES / NO / 数据范围这些靠提示词约束；
- 幂等：statementEn 已存在的题跳过（= 已翻译）；--redo 强制重翻。
"""

import concurrent.futures
import glob
import json
import os
import re
import sys
import time
import urllib.error
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
MARK = "> 本题面由机器翻译生成，仅供参考；如有出入，以英文原题为准。\n\n"

SYSTEM = "\n".join([
    "你是专业的算法竞赛题面翻译器。",
    "把用户提供的完整 Markdown 题面翻译成自然、准确、连贯的简体中文。",
    "严格保留 Markdown 层级、列表、表格、代码围栏（``` 的数量一个都不能变）和段落边界。",
    "严格保留 $...$、$$...$$ 中的 LaTeX 公式（$ 的数量一个都不能变）；变量名、数字、复杂度、数据范围、URL、YES/NO、Input/Output 样例内容不得翻译或改写。",
    "标题与普通英文叙述要翻译；表达正式、书面、完整。",
    "不要解题，不要补充说明，不要输出前言、后记或 Markdown 外层代码围栏。",
    "只返回翻译后的完整 Markdown 题面。",
])


def read_vars():
    vals = {k: os.environ.get(k, "") for k in ("TRANSLATE_BASE_URL", "TRANSLATE_API_KEY", "TRANSLATE_MODEL")}
    path = os.path.join(ROOT, ".dev.vars")
    if os.path.exists(path):
        for line in open(path, encoding="utf-8"):
            if "=" in line:
                k, v = line.split("=", 1)
                k = k.strip()
                if k in vals and not vals[k]:
                    vals[k] = v.strip().strip('"')
    return vals


def translate_one(base, key, model, text, tries=3):
    body = json.dumps({
        "model": model,
        "messages": [{"role": "system", "content": SYSTEM}, {"role": "user", "content": text}],
        "temperature": 0.1,
        "max_tokens": 8192,
    }).encode()
    last = ""
    for attempt in range(tries):
        req = urllib.request.Request(f"{base}/chat/completions", data=body, headers={"Content-Type": "application/json", "Authorization": f"Bearer {key}"})
        try:
            with urllib.request.urlopen(req, timeout=180) as r:
                out = json.loads(r.read())["choices"][0]["message"]["content"].strip()
        except urllib.error.HTTPError as e:
            last = f"HTTP {e.code}: {e.read().decode()[:200]}"
            time.sleep(3 * (attempt + 1))
            continue
        except Exception as e:  # 网络抖动等
            last = str(e)[:200]
            time.sleep(3 * (attempt + 1))
            continue
        # 健全性检查：非空、含中文、代码围栏与 $ 数量和原文一致；外层围栏剥掉
        out = re.sub(r"^```(?:markdown)?\n(.*)\n```$", r"\1", out, flags=re.S)
        fences = text.count("```") - out.count("```")
        dollars = text.count("$") - out.count("$")
        if out and re.search(r"[\u4e00-\u9fff]", out) and fences == 0 and dollars == 0:
            return out, None
        last = f"格式校验不过（围栏差 {fences}、$ 差 {dollars}、长度 {len(out)}）"
    return None, last


def main():
    args = sys.argv[1:]
    source = "cf"
    if "--source" in args:
        source = args[args.index("--source") + 1]
    limit = 0
    if "--limit" in args:
        limit = int(args[args.index("--limit") + 1])
    redo = "--redo" in args

    cfg = read_vars()
    if not cfg["TRANSLATE_API_KEY"]:
        sys.exit("要设置 TRANSLATE_API_KEY（负责人的中转站令牌），环境变量或 .dev.vars 里写。")
    base = cfg["TRANSLATE_BASE_URL"] or "https://api.openai.com/v1"
    model = cfg["TRANSLATE_MODEL"] or "deepseek-v4.1-flash"

    files = sorted(glob.glob(os.path.join(ROOT, "content/oj/problems", f"{source}-*", "problem.json")))
    todo = []
    for f in files:
        d = json.load(open(f, encoding="utf-8"))
        if not redo and d.get("statementEn"):
            continue
        todo.append((f, d))
    if limit:
        todo = todo[:limit]
    print(f"待翻译 {len(todo)} / {len(files)} 题（模型 {model}，接口 {base}）")

    lock_fail = []

    def run(item):
        f, d = item
        zh, err = translate_one(base, cfg["TRANSLATE_API_KEY"], model, d["statement"])
        if zh is None:
            return f"{d['id']}: 失败——{err}"
        d["statementEn"] = d["statement"]
        d["statement"] = MARK + zh
        with open(f, "w", encoding="utf-8") as fh:
            fh.write(json.dumps(d, ensure_ascii=False, indent=2) + "\n")
        return None

    done = 0
    with concurrent.futures.ThreadPoolExecutor(max_workers=8) as ex:
        for r in ex.map(run, todo):
            done += 1
            if r:
                lock_fail.append(r)
                print(" ✗", r, flush=True)
            elif done % 20 == 0:
                print(f"  进度 {done}/{len(todo)}", flush=True)
    print(f"完成 {done - len(lock_fail)} / {len(todo)}；失败 {len(lock_fail)}")
    if lock_fail:
        sys.exit(1)


if __name__ == "__main__":
    main()
