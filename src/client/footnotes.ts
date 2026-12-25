/**
 * 脚注 [^x]：marked 不支持，这里在解析之前换成普通 HTML。
 * 注释留在原来的位置（教材里大多紧跟着引用它的那段，旁注比翻到页尾好读），引用处是可点的上标编号。
 * 编号按引用出现的先后排；没有对应注释的引用原样保留，由全站渲染体检（audit_render.ts）报出来。
 */
// 注释可能写在引用块或列表的缩进里，前缀照原样留着
const DEF = /^([ \t>]*)\[\^([^\]\s]+)\]:[ \t]*(.*)$/;
const FENCE = /^\s*(`{3,}|~{3,})/;

/** 逐行走，跳过代码块；text 是代码块以外的行 */
function walk(md: string, onText: (line: string) => string): string {
  let fence = "";
  return md
    .split("\n")
    .map((line) => {
      const m = FENCE.exec(line);
      if (fence) {
        if (m && m[1][0] === fence[0] && m[1].length >= fence.length && !line.trim().slice(m[1].length).trim()) fence = "";
        return line;
      }
      if (m) {
        fence = m[1];
        return line;
      }
      return onText(line);
    })
    .join("\n");
}

export function footnotes(md: string): string {
  if (!md.includes("[^")) return md;
  const defs = new Set<string>();
  walk(md, (line) => {
    const m = DEF.exec(line);
    if (m) defs.add(m[2]);
    return line;
  });
  if (!defs.size) return md;

  const numbers = new Map<string, number>();
  const numberOf = (key: string) => {
    if (!numbers.has(key)) numbers.set(key, numbers.size + 1);
    return numbers.get(key);
  };
  const refs = (text: string) =>
    text.replace(/(`+)[^`]*\1|\[\^([^\]\s]+)\]/g, (m, _tick, key?: string) => (key && defs.has(key) ? `<sup><a href="#fn-${numberOf(key)}">[${numberOf(key)}]</a></sup>` : m));

  // 先按正文里出现的顺序编号，注释排在引用前面时编号也不会乱
  walk(md, (line) => (DEF.test(line) ? line : refs(line)));
  return walk(md, (line) => {
    const m = DEF.exec(line);
    return m ? `${m[1]}<span id="fn-${numberOf(m[2])}" class="fn">[${numberOf(m[2])}]</span> ${refs(m[3])}` : refs(line);
  });
}
