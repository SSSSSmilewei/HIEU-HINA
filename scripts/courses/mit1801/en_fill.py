"""考试页 en.json 填充助手：模板里用 «k» 占位，自动回填中文块的第 k 个 $$ 公式段。

用法（在仓库根）：
  python3 scripts/courses/mit1801/en_fill.py <base> <spec.json>
spec.json：{"块号": "整段英文" 或 {"t": "…«0»…«1»…", "math": {k: "手工覆盖的 $$…$$"}}。
«k» 会被替换成中文块里第 k 个 $$…$$ 段（\\text 标签自动译英文）；"math" 里给出的序号用手写版本。
"""

import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from make_en import OUT, WORK, split_blocks, translate_math  # noqa: E402


def fill(base, spec_path):
    zh = open(os.path.join(OUT, base + ".md"), encoding="utf8").read()
    zb = split_blocks(zh)
    en_path = os.path.join(WORK, base + ".en.json")
    en = json.load(open(en_path, encoding="utf8"))
    for idx, spec in json.load(open(spec_path, encoding="utf8")).items():
        i = int(idx)
        if i >= len(zb):
            raise SystemExit(f"{base}: 块号 {i} 越界（共 {len(zb)} 块）")
        if isinstance(spec, str):
            en[str(i)] = spec
            continue
        text = zb[i][1]
        t = spec["t"]
        overrides = spec.get("math", {})
        segs = re.findall(r"\$\$[\s\S]*?\$\$", text)
        for k, seg in enumerate(segs):
            rep = overrides.get(str(k))
            if rep is None:
                rep = translate_math(seg)
            if f"«{k}»" not in t:
                raise SystemExit(f"{base} block {i}: 模板里没有 «{k}» 占位（公式段 {k} 无处安放）")
            t = t.replace(f"«{k}»", rep)
        if "«" in t:
            raise SystemExit(f"{base} block {i}: 模板里还有未消费的占位符")
        en[str(i)] = t
    json.dump(en, open(en_path, "w", encoding="utf8"), ensure_ascii=False, indent=1)
    print(f"{base}: 填了 {len(json.load(open(spec_path, encoding='utf8')))} 个键")


if __name__ == "__main__":
    fill(sys.argv[1], sys.argv[2])
