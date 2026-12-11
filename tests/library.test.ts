import { describe, expect, test } from "bun:test";
import { memoryD1 } from "../scripts/local-d1";
import { type LibFont, SCHEMES_REF, libUpstream, libraryFile, paletteName, searchFonts } from "../src/worker/api/library";
import type { Env } from "../src/worker/env";
import worker from "../src/worker/index";

/** 字体库和配色库的转发（故事 7.1 第 14 步）：只认白名单 */

describe("转发白名单", () => {
  test("认得的地址", () => {
    expect(libUpstream("/api/lib/npm/@fontsource/jetbrains-mono@5.3.0/400.css")).toEqual({ url: "https://cdn.jsdelivr.net/npm/@fontsource/jetbrains-mono@5.3.0/400.css", ext: "css" });
    expect(libUpstream("/api/lib/npm/@fontsource/noto-serif-sc@5.3.1/files/noto-serif-sc-4-400-normal.woff2")?.ext).toBe("woff2");
    // 中文网字计划的目录名是中文
    const cn = libUpstream(`/api/lib/npm/@chinese-fonts/dyzgt@3.0.0/${encodeURI("dist/斗鱼追光体/result.css")}`);
    expect(cn?.url).toBe(`https://cdn.jsdelivr.net/npm/@chinese-fonts/dyzgt@3.0.0/dist/${encodeURIComponent("斗鱼追光体")}/result.css`);
    expect(libUpstream(`/api/lib/gh/tinted-theming/schemes@${SCHEMES_REF}/base16/gruvbox-dark-hard.yaml`)?.ext).toBe("yaml");
  });
  test("不认的地址", () => {
    for (const bad of [
      "/api/lib/npm/react@18.3.1/index.js",
      "/api/lib/npm/@fontsource/inter@latest/400.css",
      "/api/lib/npm/@fontsource/inter@5/400.css",
      "/api/lib/npm/@fontsource/inter@5.3.0/../../react@18.3.1/x.css",
      "/api/lib/npm/@fontsource/inter@5.3.0/index.js",
      "/api/lib/npm/@evil/inter@5.3.0/400.css",
      "/api/lib/gh/someone/else@abc/base16/x.yaml",
      `/api/lib/gh/tinted-theming/schemes@${"0".repeat(40)}/base16/x.yaml`,
      `/api/lib/gh/tinted-theming/schemes@${SCHEMES_REF}/README.md`,
      "/api/lib/https://evil.example/x.css",
      "/api/lib/npm/@fontsource/inter@5.3.0/400.css?x=1",
      "/api/lib/npm/@fontsource/inter@5.3.0/%2e%2e/x.css",
    ])
      expect(libUpstream(bad)).toBeNull();
  });
  test("任意地址返回 400，不发请求", async () => {
    let called = 0;
    const res = await libraryFile(new Request("http://localhost/api/lib/https://evil.example/x.css"), async () => (called++, new Response("x")));
    expect(res.status).toBe(400);
    expect(called).toBe(0);
  });
  test("太大的文件不转发；正常的带长期缓存", async () => {
    const big = await libraryFile(new Request("http://localhost/api/lib/npm/@fontsource/inter@5.3.0/400.css"), async () => new Response("x".repeat(700_000)));
    expect(big.status).toBe(502);
    const ok = await libraryFile(new Request("http://localhost/api/lib/npm/@fontsource/inter@5.3.0/400.css"), async (u) => (expect(u).toBe("https://cdn.jsdelivr.net/npm/@fontsource/inter@5.3.0/400.css"), new Response("@font-face{}")));
    expect(ok.status).toBe(200);
    expect(ok.headers.get("content-type")).toContain("text/css");
    expect(ok.headers.get("cache-control")).toContain("immutable");
    const post = await libraryFile(new Request("http://localhost/api/lib/npm/@fontsource/inter@5.3.0/400.css", { method: "POST" }), async () => new Response(""));
    expect(post.status).toBe(405);
  });
  test("经过 Worker 入口：不在白名单的返回 400", async () => {
    const env = { DB: memoryD1(), ASSETS: { fetch: async () => new Response("x") }, SESSION_SECRET: "test-session-secret-0123456789abcdef" } as unknown as Env;
    const res = await worker.fetch(new Request("http://localhost/api/lib/npm/react@18.3.1/index.js"), env);
    expect(res.status).toBe(400);
  });
});

describe("目录", () => {
  const F = (id: string, label: string, category: LibFont["category"], cjk = false): LibFont => ({ source: cjk ? "cn" : "fontsource", id, family: label, label, category, cjk, license: "OFL-1.1" });
  const all = [F("jetbrains-mono", "JetBrains Mono", "mono"), F("fira-code", "Fira Code", "mono"), F("lxgwwenkai", "霞鹜文楷", "hand", true), F("noto-serif-sc", "Noto Serif SC", "serif", true), F("inter", "Inter", "sans")];
  test("按名字搜，忽略大小写和空格", () => {
    expect(searchFonts(all, "jetbrains", "").map((x) => x.id)).toEqual(["jetbrains-mono"]);
    expect(searchFonts(all, "JetBrainsMono", "").map((x) => x.id)).toEqual(["jetbrains-mono"]);
    expect(searchFonts(all, "文楷", "").map((x) => x.id)).toEqual(["lxgwwenkai"]);
  });
  test("按分类筛，中文字体排前面", () => {
    expect(searchFonts(all, "", "mono").map((x) => x.id)).toEqual(["fira-code", "jetbrains-mono"]);
    expect(searchFonts(all, "", "cjk").every((x) => x.cjk)).toBe(true);
    expect(searchFonts(all, "", "")[0]!.cjk).toBe(true);
  });
  test("配色名", () => {
    expect(paletteName("gruvbox-dark-hard.yaml")).toBe("Gruvbox Dark Hard");
  });
});
