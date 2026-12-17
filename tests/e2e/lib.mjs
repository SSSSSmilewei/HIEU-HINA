// 端到端测试的公共部分：找 playwright、起本地服务、注册测试用户、很小的断言框架。
// 文件不叫 *.test.ts，bun test 不会拿它们当单元测试。
import { spawn } from "node:child_process";
import { createRequire } from "node:module";
import { execSync } from "node:child_process";
import { mkdirSync, mkdtempSync, rmSync } from "node:fs";
import { createServer } from "node:net";
import { tmpdir } from "node:os";
import { join, resolve } from "node:path";
import { fileURLToPath } from "node:url";

export const ROOT = resolve(fileURLToPath(new URL("../..", import.meta.url)));
export const SHOTS = join(ROOT, ".staging/e2e");

/** playwright 可能装在项目里，也可能只装在全局 */
export function loadPlaywright() {
  const require = createRequire(import.meta.url);
  try {
    return require("playwright");
  } catch {
    const globalRoot = execSync("npm root -g", { encoding: "utf8" }).trim();
    return createRequire(join(globalRoot, "x.js"))("playwright");
  }
}

export const freePort = () =>
  new Promise((res, rej) => {
    const s = createServer();
    s.once("error", rej);
    s.listen(0, "127.0.0.1", () => {
      const { port } = s.address();
      s.close(() => res(port));
    });
  });

export async function startServer() {
  const dir = mkdtempSync(join(tmpdir(), "hina-e2e-"));
  const port = await freePort();
  const child = spawn("npx", ["-y", "bun@1.4.4", "scripts/dev.ts"], {
    cwd: ROOT,
    env: { ...process.env, HW_SESSION_SECRET: "e2e-session-secret-0123456789abcdef", HW_FIRST_ADMIN_CODE: "e2e-first-admin", DEV_DB: join(dir, "e2e.sqlite"), PORT: String(port) },
    stdio: ["ignore", "pipe", "pipe"],
    detached: true,
  });
  let log = "";
  child.stdout.on("data", (d) => (log += d));
  child.stderr.on("data", (d) => (log += d));
  const base = `http://127.0.0.1:${port}`;
  const deadline = Date.now() + 90_000;
  for (;;) {
    try {
      if ((await fetch(`${base}/api/auth/me`)).ok) break;
    } catch {
      // 还没起来
    }
    if (Date.now() > deadline || child.exitCode !== null) throw new Error(`本地服务没有起来：\n${log}`);
    await new Promise((r) => setTimeout(r, 300));
  }
  child.on("exit", (code, sig) => console.log(`\n[本地服务退出 code=${code} signal=${sig}]\n${log.slice(-1500)}`));
  const stop = () => {
    child.removeAllListeners("exit");
    try {
      process.kill(-child.pid, "SIGTERM");
    } catch {
      // 已经退出
    }
    rmSync(dir, { recursive: true, force: true });
  };
  return { base, stop };
}

/** 通过接口注册，返回登录后的 Cookie（给浏览器上下文用） */
export async function register(base, body) {
  const res = await fetch(`${base}/api/auth/register`, {
    method: "POST",
    headers: { "content-type": "application/json" },
    body: JSON.stringify({ className: "计科2501", password: "pass-2026-x", confirm: "pass-2026-x", ...body }),
  });
  if (!res.ok) throw new Error(`注册失败 ${res.status}：${await res.text()}`);
  const cookie = res.headers.get("set-cookie").split(";")[0];
  return { cookie, data: await res.json() };
}

export async function setupUsers(base) {
  const admin = await register(base, { studentNo: "254030411", name: "会长", invite: "e2e-first-admin" });
  const inv = await fetch(`${base}/api/admin/invites`, { method: "POST", headers: { "content-type": "application/json", cookie: admin.cookie }, body: JSON.stringify({ count: 2, days: 7, note: "e2e" }) });
  const { codes } = await inv.json();
  const lin = await register(base, { studentNo: "250101001", name: "林同学", invite: codes[0] });
  const chen = await register(base, { studentNo: "250101002", name: "陈同学", invite: codes[1] });
  return { admin, lin, chen };
}

export async function api(base, user, method, path, body) {
  const res = await fetch(`${base}${path}`, { method, headers: { "content-type": "application/json", ...(user ? { cookie: user.cookie } : {}) }, body: body === undefined ? undefined : JSON.stringify(body) });
  return { status: res.status, data: await res.json().catch(() => null) };
}

export async function newContext(browser, base, user, opts = {}) {
  const ctx = await browser.newContext({ viewport: { width: 1400, height: 900 }, locale: "zh-CN", permissions: ["clipboard-read", "clipboard-write"], ...opts });
  if (user) await ctx.addCookies([{ name: user.cookie.split("=")[0], value: user.cookie.slice(user.cookie.indexOf("=") + 1), url: base }]);
  return ctx;
}

/* ---------- 很小的测试框架 ---------- */
const tests = [];
export const test = (name, fn) => tests.push({ name, fn });
export function ok(cond, msg) {
  if (!cond) throw new Error(`断言失败：${msg}`);
}
export function eq(a, b, msg) {
  if (JSON.stringify(a) !== JSON.stringify(b)) throw new Error(`断言失败：${msg}（实际 ${JSON.stringify(a)}，期望 ${JSON.stringify(b)}）`);
}

export async function runAll(ctxFactory) {
  mkdirSync(SHOTS, { recursive: true });
  let failed = 0;
  const env = await ctxFactory();
  for (const t of tests) {
    const t0 = Date.now();
    try {
      await t.fn(env);
      console.log(`  通过  ${t.name}  (${Date.now() - t0} ms)`);
    } catch (e) {
      failed++;
      console.log(`  失败  ${t.name}\n        ${String(e.stack ?? e).split("\n").slice(0, 6).join("\n        ")}`);
    }
  }
  console.log(`\n${tests.length - failed} / ${tests.length} 通过`);
  return failed;
}

export const shot = (page, name) => page.screenshot({ path: join(SHOTS, `${name}.png`) });

/* ---------- 页面里的选区辅助 ---------- */
/** 在 scope 里找 needle（在单个文字节点内的第 nth 处），返回它起点或终点在视口里的坐标；找之前先把它滚到视口中间 */
export async function textPoint(page, scope, needle, edge = "start", nth = 0, scroll = true) {
  const p = await page.evaluate(
    ({ scope, needle, edge, nth, scroll }) => {
      let seen = 0;
      // scope 可以匹配多个元素（比如每一对中英段落里的 .bi-zh），按文档顺序都找
      for (const root of document.querySelectorAll(scope)) {
        const w = document.createTreeWalker(root, NodeFilter.SHOW_TEXT);
        for (let n = w.nextNode(); n; n = w.nextNode()) {
          if (n.parentElement.closest(".katex-mathml, .hl-layer, .pin-layer")) continue;
          let i = n.nodeValue.indexOf(needle);
          while (i >= 0) {
            if (seen++ === nth) {
              if (scroll) n.parentElement.scrollIntoView({ block: "center" });
              const r = document.createRange();
              r.setStart(n, i);
              r.setEnd(n, i + needle.length);
              const rects = [...r.getClientRects()].filter((q) => q.width > 0);
              const q = edge === "start" ? rects[0] : rects[rects.length - 1];
              return { x: edge === "start" ? q.left + 1 : q.right - 1, y: q.top + q.height / 2 };
            }
            i = n.nodeValue.indexOf(needle, i + 1);
          }
        }
      }
      return null;
    },
    { scope, needle, edge, nth, scroll },
  );
  if (!p) throw new Error(`页面里找不到文字「${needle}」（${scope}）`);
  return p;
}

/** 用真实鼠标从 from 拖到 to（先算起点，再算终点，保证都在视口里） */
export async function dragSelect(page, from, to) {
  const a = await textPoint(page, from.scope, from.needle, from.edge ?? "start", from.nth ?? 0);
  // 终点不再滚动（滚了起点坐标就不对了），所以起点和终点要在同一屏里
  const b = await textPoint(page, to.scope, to.needle, to.edge ?? "end", to.nth ?? 0, false);
  await page.mouse.move(a.x, a.y);
  await page.mouse.down();
  await page.mouse.move((a.x + b.x) / 2, (a.y + b.y) / 2, { steps: 4 });
  await page.mouse.move(b.x, b.y, { steps: 6 });
  await page.mouse.up();
}

/** 整个单词：双击 */
export async function dblclickWord(page, scope, word, nth = 0) {
  const a = await textPoint(page, scope, word, "start", nth);
  const b = await textPoint(page, scope, word, "end", nth, false);
  await page.mouse.dblclick((a.x + b.x) / 2, a.y);
}

export const selectionText = (page) => page.evaluate(() => String(getSelection()));
