import { HttpError, json, type Router } from "../http";

/**
 * 字体库和配色库（Material You 第 14 步）：目录接口 + 文件转发。
 *
 * 来源都在 jsDelivr / GitHub 上，国内不稳定，所以一律经本站转发并在 Cloudflare 缓存（和安装包下载同一种做法）：
 *   - Fontsource（约 2000 款开源字体，api.fontsource.org 给目录，文件是 npm 包 @fontsource/*）
 *   - 中文网字计划（免费可商用的中文字体，切成按需加载的小包，npm 包 @chinese-fonts/*，目录是 @chinese-fonts/index）
 *   - tinted-theming 的 Base16 / Base24 配色（MIT，GitHub 仓库 tinted-theming/schemes）
 *
 *   GET /api/library/fonts?q=&cat=        字体目录（按名字搜，按 sans / serif / mono / hand / display / cjk 筛）
 *   GET /api/library/fonts/:source/:id    一款字体要引入的 CSS（本站地址），以及家族名、许可
 *   GET /api/library/palettes?q=          配色目录
 *   GET /api/lib/npm/<包>@<版本>/<路径>     转发字体 CSS 和字体文件（只认白名单里的三个 npm 范围）
 *   GET /api/lib/gh/tinted-theming/schemes@<提交>/<base16|base24>/<名字>.yaml   转发配色文件
 *
 * 转发只认白名单：固定的几个来源、精确的版本号、固定的文件类型（css、woff2、woff、json、yaml），限制大小；绝不转发任意地址。
 * 字体 CSS 里的分包地址是相对路径，转发路径和 jsDelivr 的路径一一对应，所以不用改写就能指回本站。
 * 文件地址带版本号，内容不会变，浏览器和 Cloudflare 都长期缓存；一款中文字体有上百个分包，靠缓存扛，不按 IP 限次数。
 */

const CDN = "https://cdn.jsdelivr.net";
const DAY = 86_400;

const NPM_SCOPES = ["@fontsource", "@fontsource-variable", "@chinese-fonts"] as const;
/** tinted-theming/schemes 的固定提交（spec-0.11 分支，2026-11 核实）；换提交要重新核实许可 */
export const SCHEMES_REF = "fde4a9bbdf33e2acdb997b4a4edaaf0cd27ce7de";
const CN_INDEX = "@chinese-fonts/index@1.2.1/index.json";
/** 中文网字计划里许可对网页分发有附加条款、还没核实的字体，先不列（文档「主题与配色方案」） */
const CN_EXCLUDED = new Set(["jhlst"]);
/** Fontsource 里只列这些许可 */
const LICENSES = new Set(["OFL-1.1", "Apache-2.0", "UFL-1.0", "CC0-1.0", "mit", "MIT", "Unlicense"]);

const LIMITS: Record<string, { type: string; max: number }> = {
  css: { type: "text/css; charset=utf-8", max: 600_000 },
  woff2: { type: "font/woff2", max: 8_000_000 },
  woff: { type: "font/woff", max: 8_000_000 },
  json: { type: "application/json; charset=utf-8", max: 200_000 },
  yaml: { type: "text/yaml; charset=utf-8", max: 32_000 },
};

/** 转发地址 → jsDelivr 上的地址；不在白名单里返回 null（单独导出给测试） */
export function libUpstream(pathname: string): { url: string; ext: string } | null {
  let rest: string;
  try {
    rest = decodeURIComponent(pathname);
  } catch {
    return null;
  }
  if (!rest.startsWith("/api/lib/")) return null;
  rest = rest.slice("/api/lib/".length);
  if (rest.includes("..") || rest.includes("\\") || rest.includes("//") || /[\s?#%"'<>]/.test(rest)) return null;
  const ext = rest.match(/\.([a-z0-9]+)$/)?.[1] ?? "";
  if (rest.startsWith("npm/")) {
    const m = rest.match(/^npm\/(@[a-z-]+)\/([a-z0-9][a-z0-9-]{0,80})@(\d+\.\d+\.\d+)\/(.+)$/);
    if (!m || !(NPM_SCOPES as readonly string[]).includes(m[1]!)) return null;
    if (!["css", "woff2", "woff", "json"].includes(ext)) return null;
    // 文件路径：字母、数字、中文、. _ - 和 /（中文网字计划的目录名是中文）
    if (!/^[\p{L}\p{N}._\-/]+$/u.test(m[4]!)) return null;
    const path = m[4]!.split("/").map(encodeURIComponent).join("/");
    return { url: `${CDN}/npm/${m[1]}/${m[2]}@${m[3]}/${path}`, ext };
  }
  const g = rest.match(/^gh\/tinted-theming\/schemes@([0-9a-f]{40})\/(base16|base24)\/([a-z0-9][a-z0-9_-]{0,80})\.yaml$/);
  if (g && g[1] === SCHEMES_REF) return { url: `${CDN}/gh/tinted-theming/schemes@${g[1]}/${g[2]}/${g[3]}.yaml`, ext: "yaml" };
  return null;
}

type Fetcher = (url: string, init?: RequestInit) => Promise<Response>;
const cached = (f: Fetcher, url: string, ttl: number) => f(url, { cf: { cacheEverything: true, cacheTtl: ttl } } as RequestInit);

/** /api/lib/… 文件转发（在路由之前处理，路径层数不固定） */
export async function libraryFile(req: Request, f: Fetcher = (u, i) => fetch(u, i)): Promise<Response> {
  if (req.method !== "GET" && req.method !== "HEAD") return json({ error: "只能读取" }, 405);
  const up = libUpstream(new URL(req.url).pathname);
  if (!up) return json({ error: "不在字体库和配色库的白名单里" }, 400);
  const limit = LIMITS[up.ext]!;
  const res = await cached(f, up.url, 30 * DAY).catch(() => null);
  if (!res || !res.ok) return json({ error: res?.status === 404 ? "没有这个文件" : "取文件失败，稍后再试" }, res?.status === 404 ? 404 : 502);
  const len = Number(res.headers.get("content-length") ?? "0");
  if (len > limit.max) return json({ error: "文件太大" }, 502);
  const body = await res.arrayBuffer();
  if (body.byteLength > limit.max) return json({ error: "文件太大" }, 502);
  return new Response(body, {
    headers: {
      "content-type": limit.type,
      "cache-control": "public, max-age=31536000, immutable",
      "access-control-allow-origin": "*",
      "x-content-type-options": "nosniff",
    },
  });
}

// ---------- 目录 ----------

export type FontCategory = "sans" | "serif" | "mono" | "hand" | "display";
export interface LibFont {
  source: "fontsource" | "cn";
  id: string;
  family: string;
  /** 中文名（中文网字计划有）或英文名 */
  label: string;
  category: FontCategory;
  cjk: boolean;
  license: string;
}

const FS_CATEGORY: Record<string, FontCategory> = { "sans-serif": "sans", serif: "serif", monospace: "mono", handwriting: "hand", display: "display" };

interface FsFont {
  id: string;
  family: string;
  subsets: string[];
  weights: number[];
  category: string;
  license: string;
}
interface CnIndex {
  [id: string]: { name: string; remotePath: { path: string; css: { family: string; weight: number | string } }[] };
}

/** 中文网字计划的字体按名字猜个分类（目录里没有分类） */
function cnCategory(name: string, family: string): FontCategory {
  if (/mono|等宽|cef/i.test(`${name}${family}`)) return "mono";
  if (/宋|明朝|serif|仿宋/i.test(`${name}${family}`)) return "serif";
  if (/楷|行书|手写|硬笔|草/i.test(name)) return "hand";
  if (/黑|圆|sans|gothic/i.test(`${name}${family}`)) return "sans";
  return "display";
}

async function catalog(f: Fetcher): Promise<LibFont[]> {
  const [fs, cn] = await Promise.all([
    cached(f, "https://api.fontsource.org/v1/fonts", DAY)
      .then((r) => (r.ok ? (r.json() as Promise<FsFont[]>) : []))
      .catch(() => [] as FsFont[]),
    cached(f, `${CDN}/npm/${CN_INDEX}`, DAY)
      .then((r) => (r.ok ? (r.json() as Promise<CnIndex>) : {}))
      .catch(() => ({}) as CnIndex),
  ]);
  const out: LibFont[] = [];
  for (const [id, v] of Object.entries(cn)) {
    if (CN_EXCLUDED.has(id) || !/^[a-z0-9-]+$/.test(id) || !v.remotePath?.length) continue;
    const family = v.remotePath[0]!.css.family;
    out.push({ source: "cn", id, family, label: v.name, category: cnCategory(v.name, family), cjk: true, license: "免费可商用（中文网字计划收录）" });
  }
  for (const x of fs) {
    if (!LICENSES.has(x.license) || !FS_CATEGORY[x.category] || !/^[a-z0-9-]+$/.test(x.id)) continue;
    const cjk = x.subsets.some((s) => s.startsWith("chinese"));
    out.push({ source: "fontsource", id: x.id, family: x.family, label: x.family, category: FS_CATEGORY[x.category]!, cjk, license: x.license });
  }
  return out;
}

/** 按名字搜（不分大小写、忽略空格和连字符），中文字体排在前面 */
export function searchFonts(all: LibFont[], q: string, cat: string): LibFont[] {
  const norm = (s: string) => s.toLowerCase().replace(/[\s_-]+/g, "");
  const k = norm(q);
  return all
    .filter((x) => (cat === "cjk" ? x.cjk : !cat || x.category === cat))
    .filter((x) => !k || norm(x.family).includes(k) || norm(x.label).includes(k) || norm(x.id).includes(k))
    .sort((a, b) => Number(b.cjk) - Number(a.cjk) || Number(k ? !norm(a.family).startsWith(k) : 0) - Number(k ? !norm(b.family).startsWith(k) : 0) || a.label.localeCompare(b.label))
    .slice(0, 60);
}

export interface LibPalette {
  id: string;
  name: string;
  system: "base16" | "base24";
  /** 转发地址 */
  url: string;
}

export function paletteName(file: string): string {
  return file
    .replace(/\.yaml$/, "")
    .split(/[-_]/)
    .map((w) => (w ? w[0]!.toUpperCase() + w.slice(1) : w))
    .join(" ");
}

async function paletteCatalog(f: Fetcher): Promise<LibPalette[]> {
  const r = await cached(f, `https://data.jsdelivr.com/v1/packages/gh/tinted-theming/schemes@${SCHEMES_REF}?structure=flat`, DAY).catch(() => null);
  if (!r?.ok) return [];
  const d = (await r.json()) as { files: { name: string }[] };
  const out: LibPalette[] = [];
  for (const { name } of d.files) {
    const m = name.match(/^\/(base16|base24)\/([a-z0-9][a-z0-9_-]{0,80})\.yaml$/);
    if (!m) continue;
    out.push({ id: `${m[1]}/${m[2]}`, name: paletteName(m[2]!), system: m[1] as "base16" | "base24", url: `/api/lib/gh/tinted-theming/schemes@${SCHEMES_REF}/${m[1]}/${m[2]}.yaml` });
  }
  return out;
}

/** 找一个 npm 包的最新确切版本（jsDelivr 的解析接口，缓存一天） */
async function resolveVersion(f: Fetcher, pkg: string): Promise<string | null> {
  const r = await cached(f, `https://data.jsdelivr.com/v1/packages/npm/${pkg}/resolved`, DAY).catch(() => null);
  if (!r?.ok) return null;
  const v = ((await r.json()) as { version?: string }).version;
  return v && /^\d+\.\d+\.\d+$/.test(v) ? v : null;
}

export function libraryRoutes(api: Router, fetcher?: Fetcher) {
  const f: Fetcher = fetcher ?? ((u, i) => fetch(u, i));

  api.get("/api/library/fonts", async (c) => {
    const q = (c.url.searchParams.get("q") ?? "").slice(0, 60);
    const cat = c.url.searchParams.get("cat") ?? "";
    const all = await catalog(f);
    if (!all.length) throw new HttpError(502, "字体库暂时连不上，稍后再试");
    return json({ fonts: searchFonts(all, q, cat) });
  });

  api.get("/api/library/fonts/:source/:id", async (c) => {
    const { source, id } = c.params;
    if (!/^[a-z0-9-]{1,80}$/.test(id!)) throw new HttpError(400, "字体名不对");
    if (source === "fontsource") {
      const r = await cached(f, `https://api.fontsource.org/v1/fonts/${id}`, DAY).catch(() => null);
      if (!r?.ok) throw new HttpError(r?.status === 404 ? 404 : 502, r?.status === 404 ? "字体库里没有这款字体" : "字体库暂时连不上，稍后再试");
      const d = (await r.json()) as FsFont & { npmVersion?: string };
      if (!LICENSES.has(d.license)) throw new HttpError(404, "这款字体的许可不在允许的范围里");
      const version = d.npmVersion && /^\d+\.\d+\.\d+$/.test(d.npmVersion) ? d.npmVersion : await resolveVersion(f, `@fontsource/${id}`);
      if (!version) throw new HttpError(502, "字体库暂时连不上，稍后再试");
      // 至少要 400 和 700 两个字重（做题界面的关键字是粗体，不能让浏览器硬描粗）
      const near = (w: number) => d.weights.reduce((a, b) => (Math.abs(b - w) < Math.abs(a - w) ? b : a), d.weights[0] ?? 400);
      const weights = [...new Set([near(400), near(700)])];
      return json({ family: d.family, label: d.family, license: d.license, css: weights.map((w) => `/api/lib/npm/@fontsource/${id}@${version}/${w}.css`) });
    }
    if (source === "cn") {
      if (CN_EXCLUDED.has(id!)) throw new HttpError(404, "这款字体还没核实许可，先不提供");
      const r = await cached(f, `${CDN}/npm/${CN_INDEX}`, DAY).catch(() => null);
      const index = r?.ok ? ((await r.json()) as CnIndex) : null;
      const v = index?.[id!];
      if (!v) throw new HttpError(404, "字体库里没有这款字体");
      const version = await resolveVersion(f, `@chinese-fonts/${id}`);
      if (!version) throw new HttpError(502, "字体库暂时连不上，稍后再试");
      const family = v.remotePath[0]!.css.family;
      // 同一家族名的常规体和粗体；别的字重（家族名不同的）不要
      const pick = v.remotePath.filter((p) => p.css.family === family && /\/dist\//.test(p.path));
      const byWeight = (w: number) => pick.find((p) => Number(p.css.weight) === w);
      const files = [byWeight(400) ?? pick[0], byWeight(700)].filter((p, i, a): p is NonNullable<typeof p> => !!p && a.indexOf(p) === i);
      // 目录和 npm 包对不上的情况有（目录里有粗体、包里没有），用包的文件列表核对一遍
      const listing = await cached(f, `https://data.jsdelivr.com/v1/packages/npm/@chinese-fonts/${id}@${version}?structure=flat`, DAY).catch(() => null);
      const have = listing?.ok ? new Set(((await listing.json()) as { files: { name: string }[] }).files.map((x) => x.name)) : null;
      const css = files
        .map((p) => p.path.replace(/^packages\/[^/]+\//, ""))
        .filter((rel) => !have || have.has(`/${rel}`))
        .map((rel) => `/api/lib/npm/@chinese-fonts/${id}@${version}/${rel}`)
        .filter((u) => libUpstream(u));
      if (!css.length) throw new HttpError(404, "这款字体的文件地址不对");
      return json({ family, label: v.name, license: "免费可商用（中文网字计划收录）", css });
    }
    throw new HttpError(404, "没有这个字体来源");
  });

  api.get("/api/library/palettes", async (c) => {
    const q = (c.url.searchParams.get("q") ?? "").toLowerCase().replace(/\s+/g, "").slice(0, 60);
    const all = await paletteCatalog(f);
    if (!all.length) throw new HttpError(502, "配色库暂时连不上，稍后再试");
    const hits = all.filter((p) => !q || p.id.replace(/[-_\s]/g, "").includes(q.replace(/[-_]/g, "")));
    // 同名的 base16 和 base24 只留 base24（颜色更多）
    const seen = new Set<string>();
    const out = hits
      .sort((a, b) => (a.system === b.system ? a.name.localeCompare(b.name) : a.system === "base24" ? -1 : 1))
      .filter((p) => {
        const k = p.id.split("/")[1]!;
        if (seen.has(k)) return false;
        seen.add(k);
        return true;
      })
      .sort((a, b) => a.name.localeCompare(b.name))
      .slice(0, 80);
    return json({ palettes: out, total: all.length });
  });
}

