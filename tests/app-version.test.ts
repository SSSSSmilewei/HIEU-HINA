import { describe, expect, test } from "bun:test";
import { memoryD1 } from "../scripts/local-d1";
import type { Env } from "../src/worker/env";
import worker from "../src/worker/index";

/** /api/app/version：旧字段不变，新增可选 ?platform= 给桌面端和 iOS 用。 */
function setup() {
  const DB = memoryD1();
  const env = {
    DB,
    ASSETS: { fetch: async () => new Response("index") },
    SESSION_SECRET: "test-session-secret-0123456789abcdef",
    FIRST_ADMIN_CODE: "first-admin-secret",
  } as unknown as Env;
  const get = async (path: string) => {
    const res = await worker.fetch(new Request(`http://localhost${path}`), env);
    return { status: res.status, data: (await res.json()) as any };
  };
  return { DB, get };
}

describe("/api/app/version", () => {
  test("不带 platform：原有字段不变，downloadUrl 同 apkUrl", async () => {
    const { DB, get } = setup();
    await get("/api/app/version"); // 先请求一次，让迁移建好表
    await DB.prepare("INSERT INTO settings (key, value) VALUES ('app_latest_version', '0.6.0')").run();
    const r = await get("/api/app/version?scheme=0");
    expect(r.status).toBe(200);
    expect(r.data.latest).toBe("0.6.0");
    expect(r.data.min).toBe("0.0.0");
    expect(r.data.apkUrl).toBe("http://localhost/api/app/apk?v=0.6.0");
    expect(r.data.downloadUrl).toBe(r.data.apkUrl);
    expect(r.data.downloadPage).toBe("http://localhost/download");
  });

  test("桌面和 iOS：downloadUrl 是 Release 里的稳定文件名", async () => {
    const { get } = setup();
    const base = "https://github.com/SSSSSmilewei/HIEU-HINA/releases/latest/download/";
    for (const [p, file] of [
      ["windows", "hiana-windows-x64.zip"],
      ["linux", "hiana-linux-x64.tar.gz"],
      ["macos", "hiana-macos.zip"],
      ["ios", "hiana-ios-unsigned.ipa"],
    ]) {
      const r = await get(`/api/app/version?scheme=0&platform=${p}`);
      expect(r.status).toBe(200);
      expect(r.data.downloadUrl).toBe(base + file);
    }
  });

  test("未知平台回 400", async () => {
    const { get } = setup();
    expect((await get("/api/app/version?platform=beos")).status).toBe(400);
  });
});
