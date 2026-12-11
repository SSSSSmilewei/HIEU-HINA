> 本页上半部分为英文原文、下半部分为中文翻译，或按你的语言设置只显示其一。英文原文来自 UC Berkeley CS161 官方教材 Computer Security（textbook.cs161.org，David Wagner、Nicholas Weaver、Peyrin Kao 等，CC BY-SA 4.0 署名—相同方式共享），由生成脚本自官方源仓库汇编，未作改写；中文翻译由海纳协会借助机器翻译批量完成、经抽查修订，是非官方译文，如有出入以英文原文为准。本站内容仅供本校师生内部非商业学习交流使用，不得对外转载。

# 19. 同源策略

浏览多个网页会带来安全风险。例如，如果你打开了一个恶意网站（`www.evil.com`）和 Gmail（`www.gmail.com`），你不会希望该恶意网站能够访问任何敏感邮件或以你的身份发送恶意邮件。

现代 Web 浏览器通过强制执行同源策略来防御这些攻击，该策略会隔离浏览器中的每个网页，除非两个网页具有相同的源。

## 19.1. 源

网页的源由其协议、域名和端口决定。例如，以下 URL 的协议为 `http`，域名为 `www.example.com`，端口为 `80`。

<p style="text-align: center">
  <code>http://www.example.com/index.html</code>
</p>

为了检查两个网页是否具有相同的源，同源策略会对协议、域名和端口执行字符串匹配。如果两个网站的协议、域名和端口全部完全匹配，则它们具有相同的源。

同源策略的一些示例：

- `http://wikipedia.org/a/` 和 `http://wikipedia.org/b/` 具有相同的源。协议（`http`）、域名（`wikipedia.org`）和端口（无）都匹配。注意，同源策略不检查路径。

- `http://wikipedia.org` 和 `http://www.wikipedia.org` 不具有相同的源，因为域名（`wikipedia.org` 和 `www.wikipedia.org`）不同。

- `http://wikipedia.org` 和 `https://wikipedia.org` 不具有相同的源，因为协议（`http` 和 `https`）不同。

- `http://wikipedia.org:81` 和 `http://wikipedia.org:82` 不具有相同的源，因为端口（`81` 和 `82`）不同。

如果未指定端口，则 http 的端口默认为 80，https 的端口默认为 443。这意味着 `http://wikipedia.org` 与 `http://wikipedia.org:80` 具有相同的源，但它与 `http://wikipedia.org:81` 不具有相同的源。

## 19.2. 例外

一般来说，网页的源由其 URL 定义。然而，这条规则有几个例外：

- JavaScript 以其加载它的页面的源运行。例如，如果你在 `http://cs161.org` 上包含 `<script src="http://google.com/tracking.js"></script>`，则该脚本具有 `http://cs161.org` 的源。

- 图像具有其来源页面的源。例如，如果你在 `http://cs161.org` 上包含 `<img src="http://google.com/logo.jpg">`，则该图像具有 `http://google.com` 的源。加载该图像的页面（`http://cs161.org`）在加载时只知道该图像的尺寸。

- 框架具有从中获取该框架的 URL 的源，而不是加载它的网站的源。例如，如果你在 `http://cs161.org` 上包含 `<iframe src="http://google.com"></iframe>`，则该框架具有 `http://google.com` 的源。

JavaScript 有一个特殊函数 `postMessage`，它允许来自不同源的网页相互通信。然而，该函数只允许非常有限的功能。

_延伸阅读：_ [同源策略](https://developer.mozilla.org/en-US/docs/Web/Security/Same-origin_policy)
