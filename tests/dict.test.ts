import { describe, expect, test } from "bun:test";
import { readFileSync, existsSync } from "node:fs";
import { csvCell, guesses, isLookupable, lemmaOf, lookupWith, normalizeWord, parseForms, sentenceAround, shardOf, splitTranslation, tagLabels, type DictShard } from "../src/shared/dict";

const get = async (s: string): Promise<DictShard | null> => {
  const p = `public/dict/${s}.json`;
  return existsSync(p) ? JSON.parse(readFileSync(p, "utf8")) : null;
};

describe("查词", () => {
  test("规范化与分片", () => {
    expect(normalizeWord("  “Recursion,” ")).toBe("recursion");
    expect(normalizeWord("don’t")).toBe("don't");
    expect(shardOf("a")).toBe("a_");
    expect(shardOf("x-ray")).toBe("x_");
    expect(shardOf("'tis")).toBe("_t");
  });
  test("能不能查", () => {
    expect(isLookupable("lambda")).toBe(true);
    expect(isLookupable("take off")).toBe(true);
    expect(isLookupable("递归")).toBe(false);
    expect(isLookupable("one two three four")).toBe(false);
    expect(isLookupable("x = 1")).toBe(false);
  });
  test("真实分片：原形、变形跳转、去后缀", async () => {
    expect((await lookupWith("Recursion", get))?.entry.w).toBe("recursion");
    const went = await lookupWith("went", get);
    expect(went?.entry.w).toBe("went");
    expect(went && lemmaOf(went.entry)?.lemma).toBe("go");
    const fns = await lookupWith("iterators", get);
    expect(fns?.entry.w).toBe("iterator");
    expect(await lookupWith("qwzxv", get)).toBeNull();
  });
  test("变形与标签", () => {
    expect(parseForms("p:ran/i:running/d:run/0:run/3:runs").map((f) => f.label)).toEqual(["过去式", "现在分词", "过去分词", "第三人称单数"]);
    expect(lemmaOf({ w: "running", t: "", x: "0:run/1:i/i:running" })).toEqual({ lemma: "run", label: "现在分词" });
    expect(tagLabels("cet4 cet6 xx")).toEqual(["四级", "六级"]);
    expect(splitTranslation("n. 跑\nvi. 奔跑")[1]).toEqual({ pos: "vi.", text: "奔跑" });
    expect(guesses("studies")).toContain("study");
    expect(guesses("stopped")).toContain("stop");
  });
  test("取语境句子", () => {
    const t = "First sentence. A function is called recursive if it calls itself. Third.";
    const i = t.indexOf("recursive");
    expect(sentenceAround(t, i, i + 9)).toBe("A function is called recursive if it calls itself.");
  });

  test("计算机术语表：Python、hashable 等有准确释义；词组、缩写、复合词", async () => {
    expect((await lookupWith("Python", get))?.entry).toMatchObject({ w: "Python" });
    expect((await lookupWith("Python", get))?.entry.t.split("\n")[0]).toContain("编程语言");
    expect((await lookupWith("hashable", get))?.entry.t).toContain("哈希");
    expect((await lookupWith("GitHub", get))?.entry.w).toBe("GitHub");
    expect((await lookupWith("closure", get))?.entry.t.split("\n")[0]).toContain("闭包");
    expect((await lookupWith("look up", get))?.entry.w).toBe("look up");
    expect((await lookupWith("don’t", get))?.entry.w).toBe("don't");
    expect((await lookupWith("mice", get))?.entry.w).toBe("mouse");
    expect((await lookupWith("wolves", get))?.entry.w).toBe("wolf");
    // 连字符复合词：词典里没有就按各部分拼
    const c = await lookupWith("pre-compute", get);
    expect(c?.entry.t).toContain("预先");
    expect(c?.entry.t).toContain("compute");
    expect(c?.formNote).toContain("复合词");
    expect(await lookupWith("foo-qwzxv", get)).toBeNull();
  });
  test("讲义覆盖率：CS61A/B/C 英文讲义随机 300 个词形至少 95% 能查到", async () => {
    const { readdirSync, statSync } = await import("node:fs");
    const walk = (d: string): string[] => readdirSync(d).flatMap((n) => (statSync(`${d}/${n}`).isDirectory() ? walk(`${d}/${n}`) : n.endsWith(".en.md") ? [`${d}/${n}`] : []));
    const toks: string[] = [];
    for (const c of ["cs61a", "cs61b", "cs61c"]) {
      if (!existsSync(`content/courses/${c}`)) continue;
      for (const f of walk(`content/courses/${c}`)) {
        const t = readFileSync(f, "utf8").replace(/```[\s\S]*?```/g, " ").replace(/`[^`]*`/g, " ").replace(/\$\$[\s\S]*?\$\$/g, " ").replace(/https?:\/\/\S+/g, " ");
        for (const m of t.matchAll(/[A-Za-z][A-Za-z'’-]*[A-Za-z]|[A-Za-z]/g)) toks.push(m[0]);
      }
    }
    if (toks.length < 1000) return; // 没有课程内容（精简检出）就跳过
    let seed = 42;
    const rnd = () => (seed = (seed * 1664525 + 1013904223) % 4294967296) / 4294967296;
    let hit = 0;
    for (let i = 0; i < 300; i++) if (await lookupWith(toks[Math.floor(rnd() * toks.length)], get)) hit++;
    expect(hit / 300).toBeGreaterThanOrEqual(0.95);
  });
  test("CSV 单元格：转义引号、逗号和换行，公式前缀加单引号", () => {
    expect(csvCell('a,"b"\nc')).toBe('"a,""b""\nc"');
    for (const bad of ["=1+1", "+1", "-2", "@SUM(A1)", "\tx", "\rx"]) expect(csvCell(bad)).toBe(`"'${bad}"`);
    expect(csvCell("normal")).toBe('"normal"');
    expect(csvCell("")).toBe('""');
  });
});
