import { afterAll, describe, expect, test } from "bun:test";
import { JSDOM } from "jsdom";
import { parsePackage } from "../src/shared/package";

// 使用真实 DOM 解析器，覆盖浏览器会还原的字符实体和畸形 HTML。
const dom = new JSDOM("");
const previousWindow = Object.getOwnPropertyDescriptor(globalThis, "window");
Object.defineProperty(globalThis, "window", { configurable: true, value: dom.window });
const { renderMarkdown, renderInline } = await import("../src/client/markdown");
afterAll(() => {
  dom.window.close();
  if (previousWindow) Object.defineProperty(globalThis, "window", previousWindow);
  else Reflect.deleteProperty(globalThis, "window");
});

function fragment(html: string) {
  return JSDOM.fragment(html);
}

describe("课程内容安全过滤", () => {
  test("整篇和行内渲染均移除脚本、事件、样式、表单和嵌入内容", () => {
    const payload = '<script>alert(1)</script><img src="/valid.png" onerror="alert(1)" style="position:fixed"><iframe src="https://evil.example"></iframe><svg onload="alert(1)"></svg><math><mtext>x</mtext></math><form action="/api/auth/login"><input type="submit" formaction="https://evil.example"></form><a href="/ok" onclick="alert(1)">正常链接</a>';
    for (const render of [renderMarkdown, renderInline]) {
      const doc = fragment(render(payload));
      expect(doc.querySelector("script, iframe, svg, math, form, style")).toBeNull();
      expect(doc.querySelector("[onerror], [onload], [onclick], [style], [formaction]")).toBeNull();
      expect(doc.querySelector("img")?.getAttribute("src")).toBe("/valid.png");
      expect(doc.querySelector("a")?.getAttribute("href")).toBe("/ok");
      for (const input of doc.querySelectorAll("input")) {
        expect(input.type).toBe("checkbox");
        expect(input.disabled).toBe(true);
      }
    }
  });

  test("拦截控制字符、字符实体和危险协议链接及图片", () => {
    for (const render of [renderMarkdown, renderInline]) {
      for (const href of ["javascript:alert(1)", "java\tscript:alert(1)", "java\nscript:alert(1)", "&#106;avascript:alert(1)", "jav&#x09;ascript:alert(1)", "data:text/html,evil", "vbscript:msgbox(1)", "//evil.example", "/\\evil.example"]) {
        const doc = fragment(render(`<a href="${href}">链接</a><img src="${href}">`));
        expect({ href, a: doc.querySelector("a")?.hasAttribute("href"), img: doc.querySelector("img")?.hasAttribute("src") }).toEqual({ href, a: false, img: false });
      }
      const doc = fragment(render('[坏链接](javascript:alert%281%29) ![图片](data:image/svg+xml,evil)'));
      for (const el of doc.querySelectorAll("[href], [src]")) {
        expect(el.getAttribute("href") ?? el.getAttribute("src")).toBe("#");
      }
    }
  });

  test("保留标题锚点、中文加粗、代码高亮、表格、折叠块和正常链接", () => {
    const doc = fragment(renderMarkdown('# 中文标题\n\n**“引号”**的说明\n\n```js\nconst x = 1;\n```\n\n| A | B |\n| - | - |\n| 1 | 2 |\n\n<details open><summary>展开</summary>正文</details>\n\n[官网](https://example.edu/) [讲义](/courses/demo) [邮件](mailto:teacher@example.edu)\n\n- [x] 已完成'));
    expect(doc.querySelector("h1")?.id).toBe("中文标题");
    expect(doc.querySelector("h1 a")?.getAttribute("href")).toBe("#中文标题");
    expect(doc.querySelector("strong")?.textContent).toBe("“引号”");
    expect(doc.querySelector("pre[data-lang='js'] code .hljs-keyword")).not.toBeNull();
    expect(doc.querySelector(".table-wrap table td")?.textContent).toBe("1");
    expect(doc.querySelector("details[open] summary")?.textContent).toBe("展开");
    const external = doc.querySelector('a[href="https://example.edu/"]');
    expect(external?.getAttribute("target")).toBe("_blank");
    expect(external?.getAttribute("rel")).toBe("noopener noreferrer");
    expect(doc.querySelector('a[href="/courses/demo"]')).not.toBeNull();
    expect(doc.querySelector('a[href="mailto:teacher@example.edu"]')).not.toBeNull();
    expect(doc.querySelector("input:checked:disabled")).not.toBeNull();
  });

  test("课程包结构化链接拒绝危险协议、协议相对地址、反斜杠和控制字符", () => {
    const pkg = (url: string) => ({ format: "hiana-course@1", slug: "safe-course", title: "安全课程", links: [{ label: "链接", url }] });
    for (const url of ["javascript:alert(1)", "data:text/html,evil", "//evil.example", "/\\evil.example", "https://example.edu/\u0000"]) {
      expect({ url, ok: parsePackage(pkg(url)).ok }).toEqual({ url, ok: false });
    }
    for (const url of ["http://example.edu", "https://example.edu/course?a=1#b", "/courses/demo", "/"]) expect(parsePackage(pkg(url)).ok).toBe(true);
  });
});

describe("数学公式", () => {
  test("行内和独立公式都渲染成 KaTeX", () => {
    const doc = fragment(renderMarkdown("行内 $x^2$ 和 \\(\\pi\\)。\n\n$$\n\\frac{1}{2}\n$$\n\n\\[ a + b \\]"));
    expect(doc.querySelectorAll(".katex").length).toBe(4);
    expect(doc.querySelectorAll(".math-block .katex-display").length).toBe(2);
    expect(doc.querySelector(".math-ph")).toBeNull();
  });

  test("钱数、命令行提示符和代码里的 $ 不当作公式", () => {
    const doc = fragment(renderMarkdown("花了 $15，又花了 $10 more。\n\n`echo $HOME $PATH`\n\n```sh\n$ ls $x$\n```\n\n$ ls"));
    expect(doc.querySelector(".katex")).toBeNull();
    expect(doc.textContent).toContain("$15");
    expect(doc.querySelector("code")?.textContent).toBe("echo $HOME $PATH");
  });

  test("练手题选项里的公式也渲染", () => {
    expect(fragment(renderInline("答案是 $\\Theta(n)$")).querySelector(".katex")).not.toBeNull();
  });

  test("原始 HTML 里伪造的占位符不会被填进公式", () => {
    const doc = fragment(renderMarkdown('<span class="math-ph" id="math-ph-0"></span>正文'));
    expect(doc.querySelector(".katex")).toBeNull();
  });

  test("公式里的链接命令不会生成链接", () => {
    const doc = fragment(renderMarkdown("$\\href{javascript:alert(1)}{x}$"));
    expect(doc.querySelector("a")).toBeNull();
  });
});

describe("中文加粗", () => {
  const strong = (md: string) => [...fragment(renderMarkdown(md)).querySelectorAll("strong")].map((e) => e.textContent);
  test("标点、百分号、行内代码紧挨汉字时也生效", () => {
    expect(strong("选民中，**62.5%**的人")).toEqual(["62.5%"]);
    expect(strong("用**“引号”**括起来")).toEqual(["“引号”"]);
    expect(strong("**警告：**此处")).toEqual(["警告："]);
    expect(strong("这里的**`x`**是变量")).toEqual(["x"]);
  });
  test("代码里的 ** 不动", () => {
    expect(fragment(renderMarkdown("乘方 `a**b` 和 `c**d` 都行")).textContent).toContain("a**b 和 c**d");
    expect(fragment(renderMarkdown("```python\n# 乘方**一**下\nx = 2**3\n```")).textContent).toContain("乘方**一**下");
  });
});

describe("脚注", () => {
  test("引用变成可点的编号，注释留在原处", () => {
    const f = fragment(renderMarkdown("甲[^b]乙[^a]\n\n[^a]: 注释 **一**\n\n[^b]: 注释二"));
    expect([...f.querySelectorAll("sup a")].map((e) => [e.textContent, e.getAttribute("href")])).toEqual([["[1]", "#fn-1"], ["[2]", "#fn-2"]]);
    expect(f.querySelector("#fn-1")?.parentElement?.textContent).toBe("[1] 注释二");
    expect(f.querySelector("#fn-2")?.parentElement?.querySelector("strong")?.textContent).toBe("一");
  });
  test("代码里的 [^…] 和没有注释的引用不动", () => {
    const text = fragment(renderMarkdown("正则 `[^a]` 见[^x]\n\n[^a]: 有")).textContent;
    expect(text).toContain("正则 [^a] 见[^x]");
  });
});

test("折叠块标题里的公式和行内代码照常渲染，不影响标题锚点编号", () => {
  const f = fragment(renderMarkdown("## 甲\n\n<details><summary>为什么 $x^2$ 用 `a*b`？</summary>\n\n正文\n\n</details>\n\n## 甲"));
  expect(f.querySelector("summary .katex")).not.toBeNull();
  expect(f.querySelector("summary code")?.textContent).toBe("a*b");
  expect([...f.querySelectorAll("h2")].map((e) => e.id)).toEqual(["甲", "甲-1"]);
});
