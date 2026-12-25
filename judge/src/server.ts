/**
 * 判题服务（故事 1.2）。部署在学校服务器上，平台的 Worker 通过 HTTP 调用。
 *
 *   JUDGE_TOKEN=... SANDBOX_URL=http://127.0.0.1:5050 bun judge/src/server.ts
 *
 * 接口（都要带 Authorization: Bearer <JUDGE_TOKEN>，除了 /v1/health）：
 *   GET  /v1/health          服务和沙箱是否正常
 *   POST /v1/run             只跑公开用例，或者跑自带的输入
 *   POST /v1/submit          跑全部用例
 *   POST /v1/exec            运行任意代码（不对应题目，不判对错；VSCode 插件的「运行」）
 * 请求体是 JudgeRequest（src/shared/judge.ts），返回 JudgeResult。
 * 日志只记题目、语言、结果，不记学员代码。
 */
import { createHash, timingSafeEqual } from "node:crypto";
import { join } from "node:path";
import { ExecRequest, JudgeRequest, MAX_SUBMIT_BYTES } from "../../src/shared/judge";
import { exec } from "./exec";
import { judge, type Mode } from "./judge";
import { loadProblems } from "./problems";
import { GoJudge } from "./sandbox";

const ROOT = join(import.meta.dir, "../..");
const PORT = Number(process.env.PORT ?? 8790);
const TOKEN = process.env.JUDGE_TOKEN ?? "";
const SANDBOX_URL = process.env.SANDBOX_URL ?? "http://127.0.0.1:5050";
const SANDBOX_TOKEN = process.env.SANDBOX_TOKEN ?? "";
/** 同时判几份提交；多出来的排队 */
const CONCURRENCY = Number(process.env.JUDGE_CONCURRENCY ?? 4);
const MAX_QUEUE = Number(process.env.JUDGE_MAX_QUEUE ?? 64);

if (TOKEN.length < 16) {
  console.error("要设置 JUDGE_TOKEN（至少 16 个字符）");
  process.exit(1);
}

const problems = loadProblems(ROOT);
const sandbox = new GoJudge(SANDBOX_URL, SANDBOX_TOKEN || undefined);

class QueueFullError extends Error {}
class AbortedError extends Error {}

interface Waiter {
  resolve: () => void;
  reject: (e: Error) => void;
  signal?: AbortSignal;
  onAbort?: () => void;
}

let running = 0;
const highWaiting: Waiter[] = [];
const normalWaiting: Waiter[] = [];
const queueSize = () => highWaiting.length + normalWaiting.length;

function dequeueNext(): void {
  while (running < CONCURRENCY) {
    const q = highWaiting.length ? highWaiting : normalWaiting;
    const next = q.shift();
    if (!next) return;
    if (next.onAbort) next.signal?.removeEventListener("abort", next.onAbort);
    if (next.signal?.aborted) {
      next.reject(new AbortedError("请求已取消"));
      continue;
    }
    running++;
    next.resolve();
    return;
  }
}

async function slot<T>(fn: () => Promise<T>, opts: { priority?: "high" | "normal"; signal?: AbortSignal } = {}): Promise<T> {
  if (opts.signal?.aborted) throw new AbortedError("请求已取消");
  if (running >= CONCURRENCY) {
    if (queueSize() >= MAX_QUEUE) throw new QueueFullError("判题队列已满，请稍后再试");
    const q = opts.priority === "high" ? highWaiting : normalWaiting;
    await new Promise<void>((resolve, reject) => {
      const w: Waiter = { resolve, reject, signal: opts.signal };
      if (opts.signal) {
        w.onAbort = () => {
          const i = q.indexOf(w);
          if (i >= 0) q.splice(i, 1);
          reject(new AbortedError("请求已取消"));
        };
        opts.signal.addEventListener("abort", w.onAbort, { once: true });
      }
      q.push(w);
    });
  } else {
    running++;
  }
  try {
    return await fn();
  } finally {
    running--;
    dequeueNext();
  }
}

const json = (body: unknown, status = 200) => Response.json(body, { status });

const EXPECTED_AUTH_DIGEST = createHash("sha256").update(`Bearer ${TOKEN}`).digest();

function authorized(req: Request): boolean {
  const got = req.headers.get("authorization") ?? "";
  const gotDigest = createHash("sha256").update(got).digest();
  return timingSafeEqual(gotDigest, EXPECTED_AUTH_DIGEST);
}

async function readBody(req: Request): Promise<{ text: string } | Response> {
  const len = Number(req.headers.get("content-length") ?? "0");
  if (Number.isFinite(len) && len > MAX_SUBMIT_BYTES) return json({ error: "提交的代码太大" }, 413);
  const buf = await req.arrayBuffer();
  if (buf.byteLength > MAX_SUBMIT_BYTES) return json({ error: "提交的代码太大" }, 413);
  return { text: new TextDecoder().decode(buf) };
}

async function handleJudge(req: Request, mode: Mode): Promise<Response> {
  const body = await readBody(req);
  if (body instanceof Response) return body;
  let raw: unknown;
  try {
    raw = JSON.parse(body.text);
  } catch {
    return json({ error: "请求不是合法的 JSON" }, 400);
  }
  const parsed = JudgeRequest.safeParse(raw);
  if (!parsed.success) return json({ error: "请求格式不对", detail: parsed.error.issues.slice(0, 5).map((i) => `${i.path.join(".")}：${i.message}`) }, 400);
  let lp;
  try {
    lp = await problems.getWithTests(parsed.data.problem);
  } catch (e) {
    return json({ error: (e as Error).message }, 500);
  }
  if (!lp) return json({ error: "没有这道题" }, 404);
  const started = Date.now();
  try {
    const result = await slot(() => judge(sandbox, lp, parsed.data, mode), {
      priority: mode === "submit" ? "high" : "normal",
      signal: req.signal,
    });
    console.log(`${new Date().toISOString()} ${mode} ${parsed.data.problem} ${parsed.data.language} ${result.verdict} ${result.passed}/${result.total} ${Date.now() - started}ms`);
    return json(result);
  } catch (e) {
    if (e instanceof QueueFullError) return json({ error: e.message }, 503);
    if (e instanceof AbortedError) return json({ error: e.message }, 499);
    console.error("judge error:", e);
    return json({ verdict: "SE", passed: 0, total: 0, timeMs: 0, memoryKb: 0, cases: [], message: "判题服务内部出错" }, 500);
  }
}

async function handleExec(req: Request): Promise<Response> {
  const body = await readBody(req);
  if (body instanceof Response) return body;
  let raw: unknown;
  try {
    raw = JSON.parse(body.text);
  } catch {
    return json({ error: "请求不是合法的 JSON" }, 400);
  }
  const parsed = ExecRequest.safeParse(raw);
  if (!parsed.success) return json({ error: parsed.error.issues[0]?.message ?? "请求格式不对" }, 400);
  const started = Date.now();
  try {
    const result = await slot(() => exec(sandbox, parsed.data), { priority: "normal", signal: req.signal });
    console.log(`${new Date().toISOString()} exec ${parsed.data.language} ${result.status} ${Date.now() - started}ms`);
    return json(result);
  } catch (e) {
    if (e instanceof QueueFullError) return json({ error: e.message }, 503);
    if (e instanceof AbortedError) return json({ error: e.message }, 499);
    console.error("exec error:", e);
    return json({ status: "error", exitCode: -1, timeMs: 0, memoryKb: 0, stdout: "", stderr: "判题服务内部出错" }, 500);
  }
}

Bun.serve({
  port: PORT,
  hostname: process.env.HOST ?? "127.0.0.1",
  maxRequestBodySize: MAX_SUBMIT_BYTES + 4096,
  // 兜底：没料到的错误也回 JSON，不漏出堆栈
  error(e) {
    console.error("unhandled:", e);
    return json({ error: "判题服务内部出错" }, 500);
  },
  async fetch(req) {
    const { pathname } = new URL(req.url);
    if (pathname === "/v1/health") {
      const headers = SANDBOX_TOKEN ? { authorization: `Bearer ${SANDBOX_TOKEN}` } : undefined;
      const ok = await fetch(`${SANDBOX_URL}/version`, { headers, signal: AbortSignal.timeout(3_000) }).then((r) => r.ok, () => false);
      return json({ ok, problems: problems.size, queue: queueSize(), running }, ok ? 200 : 503);
    }
    if (!authorized(req)) return json({ error: "令牌不对" }, 401);
    if (req.method === "POST" && pathname === "/v1/run") return handleJudge(req, "run");
    if (req.method === "POST" && pathname === "/v1/submit") return handleJudge(req, "submit");
    if (req.method === "POST" && pathname === "/v1/exec") return handleExec(req);
    return json({ error: "没有这个接口" }, 404);
  },
});
console.log(`判题服务已启动：http://127.0.0.1:${PORT}，${problems.size} 道题，沙箱 ${SANDBOX_URL}`);
