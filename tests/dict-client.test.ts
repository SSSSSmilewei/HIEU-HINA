import { afterAll, describe, expect, test } from "bun:test";

/** 网页端取词典分片：断网或服务器出错要抛错（界面显示「查词失败」），分片不存在才算「词典里没有」 */
describe("词典分片加载（网页端）", () => {
  const realFetch = globalThis.fetch;
  const hadWindow = "window" in globalThis;
  afterAll(() => {
    globalThis.fetch = realFetch;
    if (!hadWindow) delete (globalThis as { window?: unknown }).window;
  });

  test("断网 / 5xx 抛错且不缓存；分片不存在（回了网页）返回 null", async () => {
    (globalThis as { window?: unknown }).window ??= {};
    let down = true;
    globalThis.fetch = (async (u: string) => {
      if (String(u).includes("/zz.")) return new Response("<html>", { status: 200 });
      if (String(u).includes("/ca.")) return down ? new Response("oops", { status: 503 }) : new Response('{"cat":{"w":"cat","t":"n. 猫"}}');
      throw new TypeError("network");
    }) as unknown as typeof fetch;
    const m = await import("../src/client/dict");
    await expect(m.lookup("abstract")).rejects.toBeTruthy();
    await expect(m.lookup("zzzz")).resolves.toBeNull();
    await expect(m.lookup("cat")).rejects.toBeTruthy();
    expect(await m.lookupMemo("cat")).toBeNull();
    expect(m.lookupCached("cat")).toBeUndefined(); // 出错的结果没缓存
    down = false;
    expect((await m.lookup("cat"))?.entry.t).toBe("n. 猫");
  });
});
