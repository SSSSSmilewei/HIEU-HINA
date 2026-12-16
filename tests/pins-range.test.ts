import { describe, expect, test } from "bun:test";
import { memoryD1 } from "../scripts/local-d1";
import type { Env } from "../src/worker/env";
import worker from "../src/worker/index";

function setup() {
  const env = {
    DB: memoryD1(),
    ASSETS: { fetch: async () => new Response("index") },
    SESSION_SECRET: "test-session-secret-0123456789abcdef",
    FIRST_ADMIN_CODE: "first-admin-secret",
  } as unknown as Env;
  const jars = new Map<string, string>();
  async function call(who: string, method: string, path: string, body?: unknown) {
    const headers: Record<string, string> = {};
    if (jars.has(who)) headers.cookie = jars.get(who) as string;
    if (body !== undefined) headers["content-type"] = "application/json";
    const res = await worker.fetch(new Request(`http://localhost${path}`, { method, headers, body: body === undefined ? undefined : JSON.stringify(body) }), env);
    const set = res.headers.get("set-cookie");
    if (set) jars.set(who, set.split(";")[0]);
    const text = await res.text();
    let data: any = text;
    try {
      data = JSON.parse(text);
    } catch {
      /* 非 JSON */
    }
    return { status: res.status, data };
  }
  /** 用邀请码注册一个成员；第一次调用时先注册管理员 boot */
  async function member(who: string, no: string, name: string) {
    if (!jars.has("boot"))
      await call("boot", "POST", "/api/auth/register", { studentNo: "254030411", name: "会长", className: "计科2501", password: "boss-pass-1", confirm: "boss-pass-1", invite: "first-admin-secret" });
    const inv = await call("boot", "POST", "/api/admin/invites", { count: 1 });
    await call(who, "POST", "/api/auth/register", { studentNo: no, name, className: "计科2501", password: `${no}-pass`, confirm: `${no}-pass`, invite: inv.data.codes[0] });
  }
  return { call, member, env };
}

const base = { course: "cs50x", page: "notes-1", anchorKey: "h-c/p3", anchorLabel: "C 第 3 段", xPct: 0, yPct: 0, snippet: "printf 是" };
const range = { startOff: 12, endOff: 40, quote: "printf 是个函数", prefix: "前文", suffix: "后文", color: "green", style: "wavy" };

describe("划线（区间钉子）", () => {
  test("区间字段存取；旧的点状钉子这几项是 null", async () => {
    const { call, member } = setup();
    await member("lin", "250101001", "林同学");
    const hl = await call("lin", "POST", "/api/pins", { ...base, kind: "note", body: "", ...range });
    expect(hl.status).toBe(200);
    expect(hl.data).toMatchObject({ kind: "note", isPublic: false, messages: [], ...range });
    const old = await call("lin", "POST", "/api/pins", { ...base, xPct: 0.4, yPct: 0.5, kind: "question", body: "这里为什么？" });
    expect(old.status).toBe(200);
    expect(old.data).toMatchObject({ startOff: null, endOff: null, quote: null, prefix: null, suffix: null, color: null, style: null });
    const page = await call("lin", "GET", "/api/pins?course=cs50x&page=notes-1&notes=1");
    expect(page.data).toHaveLength(2);
    expect(page.data.find((p: any) => p.id === hl.data.id)).toMatchObject(range);
    // 讨论也能带区间
    const q = await call("lin", "POST", "/api/pins", { ...base, kind: "question", body: "为何？", ...range, color: "blue" });
    expect(q.data).toMatchObject({ startOff: 12, endOff: 40, color: "blue", isPublic: true });
  });

  test("校验", async () => {
    const { call, member } = setup();
    await member("lin", "250101001", "林同学");
    const mk = (extra: object) => call("lin", "POST", "/api/pins", { ...base, kind: "note", body: "", ...extra });
    expect((await mk({ startOff: 10, endOff: 10 })).status).toBe(400);
    expect((await mk({ startOff: 10, endOff: 5 })).status).toBe(400);
    expect((await mk({ startOff: -1, endOff: 5 })).status).toBe(400);
    expect((await mk({ startOff: 1.5, endOff: 5 })).status).toBe(400);
    expect((await mk({ ...range, color: "red" })).status).toBe(400);
    expect((await mk({ ...range, style: "bold" })).status).toBe(400);
    expect((await mk({ ...range, quote: "x".repeat(1001) })).status).toBe(400);
    expect((await mk({ ...range, prefix: "x".repeat(65) })).status).toBe(400);
    expect((await mk({ startOff: 0, endOff: 3 })).status).toBe(200);
  });

  test("改样式只有本人；别人看不到只给自己的划线", async () => {
    const { call, member } = setup();
    await member("lin", "250101001", "林同学");
    await member("chen", "250101002", "陈同学");
    const hl = await call("lin", "POST", "/api/pins", { ...base, kind: "note", body: "", ...range });
    const id = hl.data.id;
    expect((await call("guest", "POST", `/api/pins/${id}/style`, { color: "pink" })).status).toBe(401);
    expect((await call("chen", "POST", `/api/pins/${id}/style`, { color: "pink" })).status).toBe(404);
    expect((await call("chen", "GET", "/api/pins?course=cs50x&page=notes-1&notes=1")).data).toEqual([]);
    const ok = await call("lin", "POST", `/api/pins/${id}/style`, { color: "pink" });
    expect(ok.data).toMatchObject({ color: "pink", style: "wavy" });
    expect((await call("lin", "POST", `/api/pins/${id}/style`, { style: "line" })).data).toMatchObject({ color: "pink", style: "line" });
    expect((await call("lin", "POST", `/api/pins/${id}/style`, { color: "red" })).status).toBe(400);
    // 公开后别人能看到，但仍不能改样式
    await call("lin", "POST", `/api/pins/${id}/visibility`, { isPublic: true });
    expect((await call("chen", "POST", `/api/pins/${id}/style`, { color: "blue" })).status).toBe(403);
    expect((await call("chen", "GET", "/api/pins?course=cs50x&page=notes-1&notes=1")).data).toHaveLength(1);
    // 讨论的样式也只有本人能改
    const q = await call("lin", "POST", "/api/pins", { ...base, kind: "question", body: "?", ...range });
    expect((await call("chen", "POST", `/api/pins/${q.data.id}/style`, { color: "blue" })).status).toBe(403);
    expect((await call("lin", "POST", `/api/pins/${q.data.id}/style`, { color: "blue" })).data.color).toBe("blue");
  });

  test("/api/pins/mine：只有我的，含私密想法，可按课程过滤，带课程名", async () => {
    const { call, member } = setup();
    await member("lin", "250101001", "林同学");
    await member("chen", "250101002", "陈同学");
    expect((await call("guest", "GET", "/api/pins/mine")).status).toBe(401);
    const a = await call("lin", "POST", "/api/pins", { ...base, kind: "note", body: "", ...range });
    await new Promise((r) => setTimeout(r, 5));
    const b = await call("lin", "POST", "/api/pins", { ...base, kind: "note", body: "我的想法", ...range });
    await new Promise((r) => setTimeout(r, 5));
    const q = await call("lin", "POST", "/api/pins", { ...base, kind: "question", body: "问题" });
    await call("chen", "POST", "/api/pins", { ...base, kind: "note", body: "陈的", ...range });
    await call("chen", "POST", "/api/pins", { ...base, kind: "question", body: "陈问" });
    await new Promise((r) => setTimeout(r, 5)); // 避免同一毫秒，排序才确定
    await call("lin", "POST", `/api/pins/${a.data.id}/messages`, { body: "补一句" }); // a 最近更新
    const mine = await call("lin", "GET", "/api/pins/mine");
    expect(mine.status).toBe(200);
    expect(mine.data.map((p: any) => p.id)).toEqual([a.data.id, q.data.id, b.data.id]);
    expect(mine.data.every((p: any) => p.mine)).toBe(true);
    expect(mine.data[0]).toMatchObject({ courseTitle: expect.any(String), itemTitle: expect.any(String), quote: range.quote });
    expect((await call("lin", "GET", "/api/pins/mine?course=cs50x")).data).toHaveLength(3);
    expect((await call("lin", "GET", "/api/pins/mine?course=nope")).data).toEqual([]);
    expect((await call("chen", "GET", "/api/pins/mine")).data).toHaveLength(2);
    // 旧接口仍在
    expect((await call("guest", "GET", "/api/pins/recent")).status).toBe(200);
  });
});
