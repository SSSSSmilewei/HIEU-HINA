import { describe, expect, test } from "bun:test";
import { readFileSync, existsSync } from "node:fs";
import { guesses, isLookupable, lemmaOf, lookupWith, normalizeWord, parseForms, sentenceAround, shardOf, splitTranslation, tagLabels, type DictShard } from "../src/shared/dict";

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
});
