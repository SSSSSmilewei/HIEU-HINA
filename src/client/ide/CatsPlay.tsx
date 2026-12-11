import { useEffect, useRef, useState } from "react";
import { pyCall } from "./pyRunner";

/**
 * Cats 试玩面板（故事 3.3）：打字测速，用编辑器里现在的 cats.py 运行，只展示，不判题。
 * 和官方 cats_gui.py 一样：段落用学员的 pick 和 about 选，结束时用学员的 wpm 和 accuracy 算成绩，
 * 打完一个词按空格时用学员的 autocorrect 纠错（依次试 final_diff、minimum_mewtations、furry_fixes）。
 * 官方的多人对战要连伯克利的服务器，这里不做。
 * 纠错用的词表是作业包里的几个词表加上段落里出现过的词（官方的 words.txt 有 2 MB，作业包里只有开头一部分）。
 */

const SETUP = `
import json, random, string
import cats
from utils import lines_from_file

_cache = {}

def _paras():
    if "p" not in _cache:
        _cache["p"] = [p for p in lines_from_file("data/sample_paragraphs.txt") if p.isascii() and len(p.split()) >= 8]
    return _cache["p"]

def _words():
    if "w" not in _cache:
        words = set()
        for path in ("data/common_words.txt", "data/final_diff_words.txt", "data/words.txt"):
            try:
                words.update(w for w in lines_from_file(path) if w and w.isascii() and w.isalpha())
            except OSError:
                pass
        # 段落里出现过的词都算拼对了（官方用 2 MB 的 words.txt，作业包里只有开头一部分）
        for p in _paras():
            words.update(w for w in cats.split(cats.lower(cats.remove_punctuation(p))) if w.isalpha())
        _cache["w"] = sorted(words)
        _cache["ws"] = set(_cache["w"])
        _cache["ls"] = [(w, set(w)) for w in _cache["w"]]
    return _cache["w"]

def cats_paragraph(topics, seed):
    ps = list(_paras())
    random.Random(seed).shuffle(ps)
    select = cats.about(topics) if topics else (lambda x: True)
    return json.dumps(cats.pick(ps, select, 0))

def cats_analyze(prompt, typed, seconds):
    return json.dumps({"wpm": cats.wpm(typed, seconds), "accuracy": cats.accuracy(typed, prompt)})

def _similar(w, v, n):
    i = len(w.intersection(v))
    return i >= len(w) - n and i >= len(v) - n

def _reformat(word, raw):
    if raw and raw[0].isupper():
        word = word.capitalize()
    first = 0
    while first < len(raw) and raw[first] in string.punctuation:
        first += 1
    last = len(raw) - 1
    while last > first and raw[last] in string.punctuation:
        last -= 1
    if raw != word:
        word = raw[:first] + word + raw[last + 1:]
    return word

def cats_autocorrect(raw):
    _words()
    word = cats.lower(cats.remove_punctuation(raw))
    if word in _cache["ws"] or word == "":
        return json.dumps({"word": raw, "fn": None})
    letters = set(word)
    candidates = [w for w, s in _cache["ls"] if _similar(s, letters, 2)]
    for fn in ("final_diff", "minimum_mewtations", "furry_fixes"):
        try:
            guess = cats.autocorrect(word, candidates, getattr(cats, fn), 2)
            if isinstance(guess, str) and guess:
                return json.dumps({"word": _reformat(guess, raw), "fn": fn})
        except BaseException:
            pass
    return json.dumps({"word": raw, "fn": None})
`;

interface Score {
  wpm: number | null;
  accuracy: number | null;
}

const words = (s: string) => s.split(/\s+/).filter(Boolean);
const fmt = (x: number | null, d = 1) => (typeof x === "number" && Number.isFinite(x) ? x.toFixed(d) : "—");

export function CatsPlay({ files }: { files: Record<string, string> }) {
  const [topics, setTopics] = useState("");
  const [prompt, setPrompt] = useState<string | null>(null);
  const [typed, setTyped] = useState("");
  const [start, setStart] = useState<number | null>(null);
  const [end, setEnd] = useState<number | null>(null);
  const [score, setScore] = useState<Score | null>(null);
  const [auto, setAuto] = useState(true);
  const [fixes, setFixes] = useState<{ from: string; to: string; fn: string }[]>([]);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [now, setNow] = useState(Date.now());
  const box = useRef<HTMLTextAreaElement>(null);
  const call = <T,>(code: string, args: unknown) => pyCall<T>({ folder: "cats", files, setup: SETUP, code, args }).then((r) => r.result);

  useEffect(() => {
    if (start === null || end !== null) return;
    const t = setInterval(() => setNow(Date.now()), 500);
    return () => clearInterval(t);
  }, [start, end]);

  const newParagraph = async () => {
    setBusy(true);
    setError(null);
    try {
      const keys = words(topics.toLowerCase().replace(/[^a-z\s]/g, " "));
      const p = await call<string | null>("cats_paragraph(list(_a['topics']), _a['seed'])", { topics: keys, seed: Math.floor(Math.random() * 1e9) });
      if (typeof p !== "string") throw new Error(`pick 返回了 ${JSON.stringify(p)}，应该返回一段文字。先完成 Problem 1${keys.length ? " 和 Problem 2（about）" : ""}。`);
      if (!p) throw new Error(keys.length ? "没有找到含有这些关键词的段落，换几个关键词试试（关键词要是英文单词）。" : "pick 返回了空字符串，检查一下 Problem 1。");
      setPrompt(p);
      setTyped("");
      setStart(null);
      setEnd(null);
      setScore(null);
      setFixes([]);
      setTimeout(() => box.current?.focus(), 0);
    } catch (e) {
      setError(e instanceof Error ? e.message : String(e));
    } finally {
      setBusy(false);
    }
  };

  const analyze = async (text: string, t0: number, t1: number) => {
    try {
      const r = await call<Score>("cats_analyze(_a['prompt'], _a['typed'], _a['seconds'])", { prompt, typed: text, seconds: Math.max(1, (t1 - t0) / 1000) });
      setScore(r);
      if (r.wpm === null || r.accuracy === null) setError(`${r.wpm === null ? "wpm（Problem 4）" : "accuracy（Problem 3）"} 返回了 None，还没写完。`);
    } catch (e) {
      setError(e instanceof Error ? e.message : String(e));
    }
  };

  const finish = (text = typed) => {
    if (start === null || end !== null) return;
    const t = Date.now();
    setEnd(t);
    void analyze(text, start, t);
  };

  const onChange = async (value: string) => {
    if (!prompt || end !== null) return;
    const t0 = start ?? Date.now();
    if (start === null) setStart(t0);
    setTyped(value);
    const done = words(value);
    // 打完一个词（刚按了空格）：纠错，并用学员的函数更新成绩
    if (/\s$/.test(value) && !/\s\s$/.test(value) && done.length) {
      let text = value;
      if (auto) {
        const last = done[done.length - 1];
        try {
          const r = await call<{ word: string; fn: string | null }>("cats_autocorrect(_a['w'])", { w: last });
          if (r.fn && r.word !== last) {
            text = value.replace(/(\S+)(\s)$/, `${r.word}$2`);
            setFixes((f) => [{ from: last, to: r.word, fn: r.fn! }, ...f].slice(0, 8));
            setTyped((cur) => (cur.startsWith(value.trimEnd()) ? text + cur.slice(value.length) : cur));
          }
        } catch (e) {
          setError(e instanceof Error ? e.message : String(e));
        }
      }
      if (words(text).length >= words(prompt).length) finish(text.trim());
      else void analyze(text, t0, Date.now());
    }
  };

  const promptWords = prompt ? words(prompt) : [];
  const typedWords = words(typed);
  const current = /\s$/.test(typed) || !typed ? typedWords.length : typedWords.length - 1;
  const seconds = start === null ? 0 : ((end ?? now) - start) / 1000;

  return (
    <div className="ide-hog ide-cats">
      <div className="ide-hog-bar">
        <label>
          主题关键词
          <input className="ide-input" value={topics} onChange={(e) => setTopics(e.target.value)} placeholder="可选，英文，如 cat dog" disabled={busy} onKeyDown={(e) => e.key === "Enter" && void newParagraph()} />
        </label>
        <button className="ide-btn" onClick={() => void newParagraph()} disabled={busy}>
          {prompt ? "换一段" : "开始"}
        </button>
        <label className="ide-hog-check">
          <input type="checkbox" checked={auto} onChange={(e) => setAuto(e.target.checked)} />
          自动纠错（用你的 autocorrect）
        </label>
        <span className="ide-muted">用的是编辑器里现在的 cats.py；只展示，不判题</span>
      </div>
      {busy && <span className="ide-muted">运行中…（第一次要下载 Python 运行环境，稍等）</span>}
      {!prompt && !busy && <p className="ide-muted">点「开始」用你写的 pick 选一段文字（填了关键词会再用 about 筛选），然后照着打。打完最后一个词或点「结束」后，用你写的 wpm 和 accuracy 算成绩。</p>}

      {prompt && (
        <>
          <p className="ide-cats-prompt" aria-label="要打的文字">
            {promptWords.map((w, i) => {
              const t = typedWords[i];
              const cls = i === current && end === null ? "is-current" : i < current || (end !== null && t !== undefined) ? (t === w ? "is-ok" : "is-bad") : "";
              return (
                <span key={i} className={cls}>
                  {w}{" "}
                </span>
              );
            })}
          </p>
          <textarea
            ref={box}
            className="ide-input ide-cats-box"
            rows={3}
            value={typed}
            onChange={(e) => void onChange(e.target.value)}
            disabled={end !== null}
            placeholder="照着上面的文字打字，计时从第一个字开始"
            spellCheck={false}
            autoCapitalize="off"
            autoCorrect="off"
          />
          <div className="ide-hog-scores">
            <div className="ide-hog-player">
              <span>每分钟词数（wpm）</span>
              <strong>{fmt(score?.wpm ?? null)}</strong>
            </div>
            <div className="ide-hog-player">
              <span>准确率（accuracy）</span>
              <strong>{score?.accuracy === null || score?.accuracy === undefined ? "—" : `${fmt(score.accuracy)}%`}</strong>
            </div>
            <div className="ide-hog-player">
              <span>用时</span>
              <strong>{seconds.toFixed(0)} 秒</strong>
            </div>
          </div>
          <div className="ide-hog-bar">
            {end === null ? (
              <button className="ide-btn ide-btn-ghost" onClick={() => finish()} disabled={start === null}>
                结束
              </button>
            ) : (
              <span className="ide-hog-status">已结束。点「换一段」再来一次。</span>
            )}
          </div>
          {fixes.length > 0 && (
            <ol className="ide-hog-log">
              {fixes.map((f, i) => (
                <li key={i}>
                  <span className="ide-hog-who">纠错</span>
                  {f.from} → {f.to}
                  <span className="ide-muted">{f.fn}</span>
                </li>
              ))}
            </ol>
          )}
        </>
      )}
      {error && <pre className="ide-error ide-pre">{error}</pre>}
    </div>
  );
}
