import { describe, expect, test } from "bun:test";
import { readFileSync } from "node:fs";
import { memoryD1 } from "../scripts/local-d1";
import type { Env } from "../src/worker/env";
import worker from "../src/worker/index";

describe("强制 HTTPS", () => {
  test("页面、静态资源、API 在访问任何绑定前以 308 跳转，保留路径和参数", async () => {
    for (const path of ["/", "/courses/local-demo?tab=content", "/intro/", "/assets/app.js", "/api/auth/login"]) {
      // 空环境保证跳转前不会访问数据库或静态资源；POST 也必须先跳转。
      const req = new Request(`http://study.example${path}`, { method: path.startsWith("/api/") ? "POST" : "GET" });
      const res = await worker.fetch(req, {} as Env);
      expect(res.status).toBe(308);
      expect(res.headers.get("location")).toBe(`https://study.example${path}`);
    }
  });

  test("HTTPS 不重定向，保留静态响应内容、状态和缓存头，并加 HSTS", async () => {
    let called = 0;
    const env = { ASSETS: { fetch: async () => {
      called++;
      return new Response("课程内容", { status: 200, headers: { "content-type": "text/html", "cache-control": "public, max-age=60" } });
    } } } as unknown as Env;
    const res = await worker.fetch(new Request("https://study.example/courses"), env);
    expect(called).toBe(1);
    expect(res.status).toBe(200);
    expect(await res.text()).toBe("课程内容");
    expect(res.headers.get("location")).toBeNull();
    expect(res.headers.get("cache-control")).toBe("public, max-age=60");
    expect(res.headers.get("strict-transport-security")).toBe("max-age=31536000");
  });

  test("本地开发可继续使用 HTTP，普通公网域名不能伪装成 localhost", async () => {
    const env = { ASSETS: { fetch: async () => new Response("local") } } as unknown as Env;
    for (const host of ["localhost:8787", "dev.localhost:8787", "127.0.0.1:8787", "127.0.0.2:8787", "[::1]:8787"]) {
      const res = await worker.fetch(new Request(`http://${host}/`), env);
      expect(res.status).toBe(200);
      expect(res.headers.get("strict-transport-security")).toBeNull();
    }
    for (const host of ["localhost.example", "127.0.0.1.example"]) {
      expect((await worker.fetch(new Request(`http://${host}/`), {} as Env)).status).toBe(308);
    }
  });

  test("HTTPS API 正常返回并带 HSTS", async () => {
    const env = { DB: memoryD1(), SESSION_SECRET: "test-session-secret-0123456789abcdef" } as unknown as Env;
    const res = await worker.fetch(new Request("https://study.example/api/health"), env);
    expect(res.status).toBe(200);
    expect((await res.json()).ok).toBe(true);
    expect(res.headers.get("strict-transport-security")).toBe("max-age=31536000");
  });

  test("反代后面（X-Forwarded-Proto: https）不再 308：API 和静态资源照常服务，并加 HSTS", async () => {
    // Caddy、cloudflared 终结 TLS 后转发给 Worker 的是 HTTP socket；进程只绑 127.0.0.1，
    // 外面没有直达入口，所以按 X-Forwarded-Proto 判断客户端真实协议，老逻辑会无限 308。
    const assetsEnv = { ASSETS: { fetch: async () => new Response("课程内容", { status: 200, headers: { "content-type": "text/html", "cache-control": "public, max-age=60" } }) } } as unknown as Env;
    const page = await worker.fetch(new Request("http://hieu.hina.club/courses/local-demo?tab=content", { headers: { "x-forwarded-proto": "https" } }), assetsEnv);
    expect(page.status).toBe(200);
    expect(page.headers.get("location")).toBeNull();
    expect(page.headers.get("cache-control")).toBe("public, max-age=60");
    expect(await page.text()).toBe("课程内容");
    expect(page.headers.get("strict-transport-security")).toBe("max-age=31536000");
    const apiEnv = { DB: memoryD1(), SESSION_SECRET: "test-session-secret-0123456789abcdef" } as unknown as Env;
    const api = await worker.fetch(new Request("http://study.hina.club/api/health", { headers: { "x-forwarded-proto": "https" } }), apiEnv);
    expect(api.status).toBe(200);
    expect((await api.json()).ok).toBe(true);
    expect(api.headers.get("strict-transport-security")).toBe("max-age=31536000");
  });

  test("X-Forwarded-Proto 取逗号列表的第一个值（客户端真实协议），大小写不敏感", async () => {
    const env = { ASSETS: { fetch: async () => new Response("页面") } } as unknown as Env;
    for (const value of ["https", "HTTPS", " https ", "https, http"]) {
      const res = await worker.fetch(new Request("http://study.example/", { headers: { "x-forwarded-proto": value } }), env);
      expect(res.status).toBe(200);
      expect(res.headers.get("strict-transport-security")).toBe("max-age=31536000");
    }
    // 客户端确实是 HTTP（或没带这个头）时照旧 308 跳 HTTPS
    for (const headers of [{ "x-forwarded-proto": "http" }, { "x-forwarded-proto": "HTTP" }, { "x-forwarded-proto": "http, https" }, {}]) {
      const res = await worker.fetch(new Request("http://study.example/", { headers }), {} as Env);
      expect(res.status).toBe(308);
      expect(res.headers.get("location")).toBe("https://study.example/");
    }
  });

  test("localhost 即使带 X-Forwarded-Proto 也不加 HSTS，本地开发继续用 HTTP", async () => {
    const env = { ASSETS: { fetch: async () => new Response("local") } } as unknown as Env;
    const res = await worker.fetch(new Request("http://localhost:8787/", { headers: { "x-forwarded-proto": "https" } }), env);
    expect(res.status).toBe(200);
    expect(res.headers.get("strict-transport-security")).toBeNull();
  });

  test("Cloudflare 配置确保静态资源也经过 Worker", () => {
    const config = readFileSync("wrangler.jsonc", "utf8");
    expect(config).toMatch(/"run_worker_first"\s*:\s*true/);
  });
});
