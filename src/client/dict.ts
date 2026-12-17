import { api, invalidate, mutate, useApi } from "./api";
import { DICT_BASE, lookupWith, normalizeWord, shardUrl, type DictEntry, type DictShard, type Lookup, type WordList } from "../shared/dict";

/* 查词（浏览器端）：规则在 src/shared/dict.ts，这里只负责取分片和缓存 */

const shards = new Map<string, DictShard | null>();
const inflight = new Map<string, Promise<DictShard | null>>();

function getShard(name: string): Promise<DictShard | null> {
  if (shards.has(name)) return Promise.resolve(shards.get(name) ?? null);
  const running = inflight.get(name);
  if (running) return running;
  // 没有这个分片（404、或站点回了网页）= 词典里没有这些词，记下来不再取；
  // 断网、服务器出错则抛错（不缓存），让界面说「查词失败」而不是「词典里没有」
  const p = fetch(shardUrl(name))
    .then(async (res) => {
      if (res.status >= 500 || res.status === 429) throw new Error(`词典加载失败（${res.status}）`);
      let data: DictShard | null = null;
      if (res.ok) {
        try {
          data = (await res.json()) as DictShard;
        } catch {
          data = null;
        }
      }
      shards.set(name, data);
      return data;
    })
    .finally(() => inflight.delete(name));
  inflight.set(name, p);
  return p;
}

/** 查一个英文词（含变形还原）；查不到返回 null；网络出错时抛错 */
export function lookup(word: string): Promise<Lookup | null> {
  return lookupWith(word, getShard);
}

/** 同步取已经查过的结果（列表行用来避免闪烁）；没查过返回 undefined */
const looked = new Map<string, Lookup | null>();
export function lookupCached(word: string): Lookup | null | undefined {
  return looked.get(normalizeWord(word));
}
export async function lookupMemo(word: string): Promise<Lookup | null> {
  const k = normalizeWord(word);
  if (looked.has(k)) return looked.get(k) ?? null;
  try {
    const r = await lookup(word);
    looked.set(k, r);
    return r;
  } catch {
    return null; // 出错的结果不缓存，下次还会再试
  }
}

/** 词条的第一行中文释义，列表里用 */
export function firstMeaning(entry: DictEntry): string {
  const line = entry.t.split("\n").map((s) => s.trim()).find(Boolean) ?? "";
  return line;
}

/* ---------- 词表 ---------- */

let listsPromise: Promise<WordList[]> | null = null;
export function loadLists(): Promise<WordList[]> {
  listsPromise ??= fetch(`${DICT_BASE}/lists/index.json`)
    .then((r) => (r.ok ? (r.json() as Promise<WordList[]>) : []))
    .catch(() => {
      listsPromise = null;
      return [] as WordList[];
    });
  return listsPromise;
}

const listCache = new Map<string, Promise<string[]>>();
export function loadList(id: string): Promise<string[]> {
  let p = listCache.get(id);
  if (!p) {
    p = fetch(`${DICT_BASE}/lists/${encodeURIComponent(id)}.json`)
      .then((r) => {
        if (!r.ok) throw new Error("词表加载失败");
        return r.json() as Promise<string[]>;
      })
      .catch((e) => {
        listCache.delete(id);
        throw e;
      });
    listCache.set(id, p);
  }
  return p;
}

/* ---------- 发音（浏览器朗读） ---------- */

let voice: SpeechSynthesisVoice | null | undefined;
export function canSpeak(): boolean {
  return typeof window !== "undefined" && "speechSynthesis" in window;
}
export function speak(word: string) {
  if (!canSpeak()) return;
  const synth = window.speechSynthesis;
  if (voice === undefined) {
    const vs = synth.getVoices();
    if (vs.length) voice = vs.find((v) => v.lang === "en-US") ?? vs.find((v) => v.lang.startsWith("en")) ?? null;
  }
  const u = new SpeechSynthesisUtterance(word);
  u.lang = "en-US";
  if (voice) u.voice = voice;
  u.rate = 0.9;
  synth.cancel();
  synth.speak(u);
}

/* ---------- 生词本（云端） ---------- */

export type VocabStatus = "new" | "learning" | "known";
export interface VocabItem {
  word: string;
  note: string | null;
  context: string | null;
  course: string | null;
  page: string | null;
  status: VocabStatus;
  ease: number;
  intervalDays: number;
  dueAt: number;
  reps: number;
  lapses: number;
  createdAt: number;
  updatedAt: number;
}
export interface VocabStats {
  total: number;
  new: number;
  learning: number;
  known: number;
  due: number;
  today: number;
}

export const STATUS_TEXT: Record<VocabStatus, string> = { new: "新词", learning: "学习中", known: "已掌握" };

export function useVocabStats(enabled = true) {
  return useApi<VocabStats>(enabled ? "/api/vocab/stats" : null);
}
export function useVocabList(enabled = true) {
  return useApi<VocabItem[]>(enabled ? "/api/vocab" : null);
}

function refresh() {
  invalidate("/api/vocab");
}

export async function addWord(w: { word: string; context?: string | null; course?: string; page?: string; note?: string }): Promise<VocabItem> {
  const body: Record<string, unknown> = { word: w.word };
  if (w.context) body.context = w.context;
  if (w.course) body.course = w.course;
  if (w.page) body.page = w.page;
  if (w.note) body.note = w.note;
  const item = await api<VocabItem>("/api/vocab", { body });
  refresh();
  return item;
}
export async function addWords(words: string[], source?: string): Promise<number> {
  let added = 0;
  for (let i = 0; i < words.length; i += 500) {
    const r = await api<{ added: number }>("/api/vocab/bulk", { body: { words: words.slice(i, i + 500), source } });
    added += r.added;
  }
  refresh();
  return added;
}
export async function updateWord(word: string, patch: { note?: string; status?: VocabStatus }): Promise<VocabItem> {
  const item = await api<VocabItem>(`/api/vocab/${encodeURIComponent(word)}`, { body: patch });
  mutate<VocabItem[]>("/api/vocab", (old) => old?.map((x) => (x.word === word ? item : x)));
  invalidate("/api/vocab/stats");
  return item;
}
export async function removeWord(word: string): Promise<void> {
  await api(`/api/vocab/${encodeURIComponent(word)}`, { method: "DELETE" });
  mutate<VocabItem[]>("/api/vocab", (old) => old?.filter((x) => x.word !== word));
  invalidate("/api/vocab/stats");
}
export async function reviewWord(word: string, grade: 0 | 1 | 2 | 3): Promise<VocabItem> {
  const item = await api<VocabItem>(`/api/vocab/${encodeURIComponent(word)}/review`, { body: { grade } });
  invalidate("/api/vocab/stats");
  return item;
}

/** 当前这个词在不在生词本里（需要登录才请求） */
export function useHasWord(word: string, loggedIn: boolean) {
  const { data } = useVocabList(loggedIn);
  const key = normalizeWord(word);
  return !!data?.some((x) => x.word === key);
}
