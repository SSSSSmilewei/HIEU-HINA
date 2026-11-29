/**
 * 项目试玩用的 Python 运行器（故事 3.3，Cats、Ants）：在 Web Worker 里用 Pyodide 运行学员自己的代码，只展示、不判题。
 * 和 Hog 的 hogRunner 一样，Pyodide 和练手题是同一个版本，浏览器缓存共用。
 *
 * 文件只在内容变了时重新写入并重新导入，所以 Python 里的全局变量（比如 Ants 进行中的一局）在两次调用之间保留；
 * 文件一变（学员改了代码）就从头加载，旧的状态随之作废。死循环或太慢就结束 Worker，下次再新建。
 */

const PYODIDE = "https://cdn.jsdelivr.net/pyodide/v0.28.3/full/";
const TIMEOUT_MS = 10_000;
/** 第一次要下载 Pyodide，多给一些时间 */
const FIRST_TIMEOUT_MS = 60_000;

const BOOT = `
import json, os, sys

_loaded = {"key": None}

def _load(key, folder, files, setup):
    if _loaded["key"] == key:
        return False
    base = "/home/pyodide/" + folder
    for path, content in files.items():
        full = base + "/" + path
        os.makedirs(os.path.dirname(full), exist_ok=True)
        with open(full, "w") as f:
            f.write(content)
    os.chdir(base)
    if base not in sys.path:
        sys.path.insert(0, base)
    for path in files:
        if path.endswith(".py") and "/" not in path:
            sys.modules.pop(path[:-3], None)
    exec(setup, globals())
    _loaded["key"] = key
    return True
`;

const WORKER = `
importScripts(${JSON.stringify(`${PYODIDE}pyodide.js`)});
let py = null;
const ready = (async () => {
  py = await loadPyodide({ indexURL: ${JSON.stringify(PYODIDE)} });
  py.runPython(${JSON.stringify(BOOT)});
})();
onmessage = async (e) => {
  const m = e.data;
  try { await ready; } catch (err) { postMessage({ error: "Python 运行环境加载失败：" + (err && err.message || err) }); return; }
  let out = "";
  py.setStdout({ batched: (s) => { out += s + "\\n"; } });
  py.setStderr({ batched: (s) => { out += s + "\\n"; } });
  try {
    py.globals.set("_m", py.toPy(m));
    const fresh = py.runPython("_load(_m['key'], _m['folder'], _m['files'], _m['setup'])");
    py.globals.set("_a", py.toPy(m.args));
    const res = py.runPython(m.code);
    postMessage({ result: JSON.parse(res), output: out, fresh });
  } catch (err) {
    postMessage({ error: String(err && err.message || err).split("\\n").slice(-10).join("\\n"), output: out });
  }
};`;

let worker: Worker | null = null;
let started = false;

/** 文件内容的指纹：内容一变就重新加载 */
export function filesKey(folder: string, files: Record<string, string>): string {
  let h = 0x811c9dc5;
  const text = `${folder}\0${Object.keys(files)
    .sort()
    .map((k) => `${k}\0${files[k]}`)
    .join("\0")}`;
  for (let i = 0; i < text.length; i++) {
    h ^= text.charCodeAt(i);
    h = Math.imul(h, 0x01000193);
  }
  return `${folder}:${(h >>> 0).toString(16)}:${text.length}`;
}

export interface PyCall {
  /** 文件写在 /home/pyodide/<folder> 下，工作目录也切到这里 */
  folder: string;
  files: Record<string, string>;
  /** 文件变了以后运行一次的 Python 代码（导入模块、打补丁、定义要调用的函数） */
  setup: string;
  /** 每次调用运行的 Python 表达式，结果要是 JSON 字符串；参数在 _a 里 */
  code: string;
  args?: unknown;
}

let queue: Promise<unknown> = Promise.resolve();

/** fresh：这次调用前是否重新加载了文件（之前的全局状态都没了）。调用按顺序排队，一次只跑一个 */
export function pyCall<T>(c: PyCall): Promise<{ result: T; output: string; fresh: boolean }> {
  const next = queue.then(() => run<T>(c));
  queue = next.catch(() => {});
  return next;
}

function run<T>(c: PyCall): Promise<{ result: T; output: string; fresh: boolean }> {
  if (!worker) worker = new Worker(URL.createObjectURL(new Blob([WORKER], { type: "text/javascript" })));
  const w = worker;
  const limit = started ? TIMEOUT_MS : FIRST_TIMEOUT_MS;
  return new Promise((resolve, reject) => {
    const timer = setTimeout(() => {
      w.terminate();
      worker = null;
      started = false;
      reject(new Error(`运行超过 ${limit / 1000} 秒还没结束，可能是代码里有死循环`));
    }, limit);
    w.onmessage = (e: MessageEvent<{ result?: T; output?: string; error?: string; fresh?: boolean }>) => {
      clearTimeout(timer);
      started = true;
      if (e.data.error) reject(new Error(e.data.error + (e.data.output ? `\n${e.data.output}` : "")));
      else resolve({ result: e.data.result as T, output: e.data.output ?? "", fresh: !!e.data.fresh });
    };
    w.postMessage({ key: filesKey(c.folder, c.files), folder: c.folder, files: c.files, setup: c.setup, code: c.code, args: c.args ?? null });
  });
}
