/**
 * 浏览器里的运行环境从哪下载：Python（Pyodide）和 SQL（sql.js），练手题、闯关、项目试玩共用同一个版本，浏览器缓存可以共用。
 * 只在这一处写地址和版本号。现在还在 jsDelivr；负责人 2026-12-06 定改成放在自己的服务器上
 * （docs/deploy.md「运行环境自托管」），到时只改这里。
 */
export const PYODIDE_URL = "https://cdn.jsdelivr.net/pyodide/v0.28.3/full/";
export const SQLJS_URL = "https://cdn.jsdelivr.net/npm/sql.js@1.15.2/dist/";
