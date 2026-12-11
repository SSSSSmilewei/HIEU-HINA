> 本页上半部分为英文原文、下半部分为中文翻译，或按你的语言设置只显示其一。英文原文来自 UC Berkeley CS161 官方教材 Computer Security（textbook.cs161.org，David Wagner、Nicholas Weaver、Peyrin Kao 等，CC BY-SA 4.0 署名—相同方式共享），由生成脚本自官方源仓库汇编，未作改写；中文翻译由海纳协会借助机器翻译批量完成、经抽查修订，是非官方译文，如有出入以英文原文为准。本站内容仅供本校师生内部非商业学习交流使用，不得对外转载。

# 22. 跨站脚本（XSS）

XSS 是一类攻击，攻击者将恶意 JavaScript 注入网页。当受害用户加载该网页时，用户的浏览器将运行恶意 JavaScript。

XSS 攻击之所以强大，是因为它们破坏了同源策略。通常，攻击者只能在自己控制的网站（例如 `https://evil.com`）上运行 JavaScript，因此他们的 JavaScript 无法影响源不同于 `https://evil.com` 的网站。然而，如果攻击者能够将 JavaScript 注入 `https://google.com`，那么当用户加载 `https://google.com` 时，其浏览器将以 `https://google.com` 的源运行攻击者的 JavaScript。

XSS 攻击允许恶意 JavaScript 在用户浏览器中运行，且其源与合法网站相同。这使攻击者能够执行用户在 `https://google.com` 上可以执行的任何操作，或窃取与 Google 关联的任何用户机密并将其发送回攻击者。

XSS 攻击主要分为两大类：存储型 XSS 和反射型 XSS。

## 22.1. 存储型 XSS

在存储型 XSS 攻击中，攻击者找到一种将恶意 JavaScript 持久存储在 Web 服务器上的方法。当受害者加载网页时，Web 服务器将加载此恶意 JavaScript 并将其显示给用户。

一个经典的存储型 XSS 例子是 Facebook 帖子。当用户发布 Facebook 帖子时，帖子的内容会存储在 Facebook 的服务器上，以便其他用户可以加载他们朋友的帖子。如果 Facebook 没有正确检查用户输入，攻击者可以发布一条帖子，内容为

<p style="text-align: center">
  <code>&lt;script&gt;alert(&quot;XSS attack!&quot;)&lt;/script&gt;</code>
</p>

这篇帖子现在存储在 Facebook 的服务器上。如果另一个用户加载攻击者的帖子，他们将收到一个包含此脚本的 HTML 页面，浏览器将运行该脚本并触发一个弹窗，显示 `XSS attack!`

## 22.2. 反射型 XSS

在反射型 XSS 攻击中，攻击者找到一个存在漏洞的网页，服务器在该网页中通过 HTTP 请求接收用户输入，并在响应中显示该用户输入。

反射型 XSS 的一个经典例子是 Google 搜索。当你发起一个用于 Google 搜索的 HTTP GET 请求时，例如 `https://www.google.com/search?&q=cs161`，返回的包含搜索结果的网页会包含类似这样的内容

<p style="text-align: center">
  <code>你搜索了：<span style="color:red">cs161</span></code>
</p>

如果 Google 没有正确检查用户输入，攻击者就可以创建一个恶意 URL `https://www.google.com/search?&q=<script>alert("XSS attack!")</script>`。当受害者加载此 URL 时，Google 将返回

<p style="text-align: center">
  <code>
    你搜索了：
    <span style="color:red"
      >&lt;script&gt;alert(&quot;XSS attack!&quot;)&lt;/script&gt;</span
    >
  </code>
</p>

受害者的浏览器将运行该脚本，并触发一个弹出窗口，显示 `XSS attack!`

## 22.3. 防御：净化输入

防御 XSS 的一个好方法是检查可能使 JavaScript 运行的恶意输入，例如 `<script>` 标签。然而，编写一个能捕获所有 XSS 攻击的良好检测器非常困难。例如，以下输入在完全不使用 `<script>` 标签的情况下导致 JavaScript 运行：

<p style="text-align: center">
  <code>
    &lt;img src=1 href=1 onerror=&quot;JavaScript:alert(&quot;XSS
    attack!&quot;)&quot; /&gt;
  </code>
</p>

就像 SQL 输入转义一样，净化潜在危险的输入可能非常棘手。例如，考虑一个转义器，它会搜索 `<script>` 和 `</script>` 的所有实例并将它们删除。攻击者可以提供以下恶意输入：

<p style="text-align: center">
  <code>
    &lt;scr&lt;script&gt;ipt&gt;alert(&quot;XSS
    attack!&quot;)&lt;/scr&lt;script&gt;ipt&gt;
  </code>
</p>

在转义器删除它看到的两个 `<script>` 标签后，结果是 `<script>alert("XSS attack!")</script>`，攻击者仍然可以执行 JavaScript！

另一种转义输入的方法是将潜在危险的字符替换为它们的 HTML 编码。例如，小于号（`<`）和大于号（`>`）分别被编码为 `&lt;` 和 `&gt;`。这些编码会使小于号和大于号显示在网页上，而不会被解释为 HTML。

幸运的是，有一套标准化的净化处理，已知是稳健的。

## 22.4. 防御：内容安全策略

另一种 XSS 防御是使用内容安全策略（CSP），它指定允许从中加载脚本的域名列表。例如，`cs161.org` 可能允许从 `*.cs161.org` 或 `*.google.com` 加载的脚本，并禁止所有其他脚本，包括攻击者注入的任何内联脚本。

CSP 由 Web 服务器定义并由浏览器强制执行。在 HTTP 响应中，服务器附加一个 `Content-Security-Policy` 头，浏览器会根据该头检查任何脚本。

如果启用 CSP，你就不能再运行 _任何_ 直接嵌入 HTML 文档中的脚本。你只能加载由 `script` 标签和外部 URL 指定的外部脚本。这些脚本只能从 CSP 中指定的站点获取。这可以防止攻击者直接将脚本注入 HTML 文档，或修改 HTML 文档以从攻击者的域名获取脚本。

_延伸阅读：_ [OWASP 关于 XSS 的备忘单](https://owasp.org/www-community/attacks/xss/)

## 历年考题

这里我们整理了一份涵盖 XSS 的历年考题列表。

- [2023 年秋季期末第 7 题：解乱序](https://assets.cs161.org/exams/fa23/fa23final.pdf#page=13)
