> 本页上半部分为英文原文、下半部分为中文翻译，或按你的语言设置只显示其一。英文原文来自 UC Berkeley CS161 官方教材 Computer Security（textbook.cs161.org，David Wagner、Nicholas Weaver、Peyrin Kao 等，CC BY-SA 4.0 署名—相同方式共享），由生成脚本自官方源仓库汇编，未作改写；中文翻译由海纳协会借助机器翻译批量完成、经抽查修订，是非官方译文，如有出入以英文原文为准。本站内容仅供本校师生内部非商业学习交流使用，不得对外转载。

# 20. Cookie 与会话管理

HTTP 是一种无状态协议，这意味着每个请求和响应都独立于所有其他请求和响应。然而，Web 上的许多功能需要维护某种形式的状态。例如，当你登录电子邮件账户后，你可以在许多请求和响应之间保持登录状态。如果你在某个网站上启用深色模式，并向该网站发出后续请求，你希望返回的页面具有深色背景。如果你正在浏览在线购物网站，你希望购物车中的商品在许多请求和响应之间被保存。浏览器和服务器存储 HTTP Cookie 来支持这些功能。

从高层来看，你可以把 Cookie 看作存储在浏览器中的数据片段。当你发出启用深色模式的请求，或将商品添加到购物车的请求时，服务器会发送一个带有 `Set-Cookie` 头的响应，告诉浏览器存储一个新的 Cookie。这些 Cookie 编码了应在多个请求和响应之间持久保留的状态，例如你的深色模式偏好或购物车中的商品列表。在未来的请求中，浏览器会自动将相关 Cookie 附加到请求中，并将其发送到 Web 服务器。这些 Cookie 中的附加信息可帮助 Web 服务器定制其响应。

## 20.1. Cookie 属性

每个 Cookie 都是一个名称-值对。例如，Cookie `darkmode=true` 的名称是 `darkmode`，值是 `true`。

出于安全性和功能性的原因，我们不希望浏览器在每个请求中都发送每个 Cookie。用户可能希望在某个网站上启用深色模式，但不希望在另一个网站上启用，因此我们需要一种只将某些 Cookie 发送到某些 URL 的方法。此外，正如我们稍后将看到的，Cookie 可能包含敏感的登录信息，因此在所有请求中发送所有 Cookie 会带来安全风险。这些额外的 Cookie 属性帮助浏览器确定每个请求应附加哪些 Cookie。

- `Domain` 和 `Path` 属性告诉浏览器将 Cookie 发送到哪些 URL。更多细节见下一节。
- `Secure` 属性告诉浏览器仅通过安全的 HTTPS 连接发送该 Cookie。
- `HttpOnly` 属性阻止 JavaScript 访问和修改该 Cookie。
- `expires` 字段告诉浏览器何时停止记住该 Cookie。

## 20.2. Cookie 策略：域和路径

浏览器会将 Cookie 发送到给定 URL，如果该 Cookie 的 `Domain` 属性是 URL 域名的域后缀，并且该 Cookie 的 `Path` 属性是 URL 路径的前缀。换句话说，URL 域名应以该 Cookie 的 `Domain` 属性结尾，URL 路径应以该 Cookie 的 `Path` 属性开头。

例如，一个带有 <code>Domain=<span style="color:red">example.com</span></code> 和 <code>Path=<span style="color:green">/some/path</span></code> 的 Cookie 会被包含在发往 <code>http://foo.<span style="color:red">example.com</span><span style="color:green">/some/path</span>/index.html</code> 的请求中，因为 URL 域名以该 Cookie 域名结尾，并且 URL 路径以该 Cookie 路径开头。

请注意，Cookie 策略使用的规则集与同源策略不同。这在过去曾造成问题。
## 20.3. Cookie 策略：设置 Domain 和 Path

出于安全原因，我们不希望恶意网站 `evil.com` 能够设置域为 `bank.com` 的 Cookie，因为这将允许攻击者影响合法银行网站的功能。为防止这种情况，Cookie 策略规定，当服务器设置 Cookie 时，该 Cookie 的域必须是服务器 URL 的 URL 后缀。换句话说，要设置该 Cookie，服务器 URL 必须以该 Cookie 的 `Domain` 属性结尾。否则，浏览器将拒绝该 Cookie。

例如，域为 `eecs.berkeley.edu` 的网页可以设置域为 `eecs.berkeley.edu` 或 `berkeley.edu` 的 Cookie，因为该网页域名以这两个域结尾。

该策略有一个例外：Cookie 的域不能设置为顶级域，例如 `.edu` 或 `.com`，因为这些域过于宽泛并构成安全风险。如果 `evil.com` 能够设置域为 `.com` 的 Cookie，攻击者将能够影响所有 `.com` 网站，因为该 Cookie 会被发送到所有 `.com` 网站。Web 浏览器维护一个顶级域列表，其中包括像 `.co.uk` 这样的二级 TLD。

Cookie 策略允许服务器设置 `Path` 属性，且没有任何限制。[^1]

_延伸阅读：_ [Cookies](https://developer.mozilla.org/en-US/docs/Web/HTTP/Cookies)

## 20.4. 会话管理

Cookie 常用于让用户在多次请求和响应之间保持登录网站状态。当用户发送带有有效用户名和密码的登录请求时，服务器会生成一个新的会话令牌，并将其作为 Cookie 发送给用户。在后续请求中，浏览器会附带会话令牌 Cookie 并将其发送给服务器。服务器维护会话令牌到用户的映射，因此当它收到带有会话令牌 Cookie 的请求时，就能查找对应的用户并据此定制响应。

安全的会话令牌应当是随机且不可预测的，这样攻击者就无法猜出他人的会话令牌并访问其账户。许多服务器还会在会话令牌上设置 `HttpOnly` 和 `Secure` 标志，以分别保护它们不被 XSS 漏洞或网络攻击者访问。

很容易混淆会话令牌和 Cookie。会话令牌是浏览器发送给服务器的值，用于将请求与已登录用户关联起来。Cookie 是浏览器存储会话令牌并将其发送给服务器的方式。如前所述，Cookie 还可用于保存其他状态。换句话说，会话令牌是一种特殊类型的 Cookie，用于使用户在多次请求和响应中保持登录状态。

## 往年考题

下面我们整理了一份涉及 Cookie 的往年考题列表。

- [2023 年秋季期末第 7 题：Unscramble](https://assets.cs161.org/exams/fa23/fa23final.pdf#page=13)
- [2023 年夏季期末第 8 题：EvanBank](https://assets.cs161.org/exams/su23/su23final.pdf#page=13)
- [2023 年春季期末第 7 题：Botgram](https://assets.cs161.org/exams/sp23/sp23final.pdf#page=12)

[^1]: 对 `Path` 属性缺乏限制在过去造成了问题，因为 Cookie 会以无序的名称/值对集合呈现给服务器和 JavaScript，但在内部存储为名称/路径/值元组，因此如果存在两个名称和主机相同但路径不同的 Cookie，两者都会以未指定的顺序呈现给服务器。

## 20.5 Cookie 策略与同源策略

Cookie 策略与同源策略之间存在细微差异。例如，两个不同的源可以共享 Cookie。如果为域 `berkeley.edu` 设置了 Cookie，那么 `eecs.berkeley.edu` 和 `auth.berkeley.edu` 都可以读取和写入该 Cookie，即使它们不具有相同的源。攻击者可以利用这一点：假设攻击者控制了 `eecs.berkeley.edu`。然后他们可以为 `berkeley.edu` 设置 Cookie，浏览器会将其发送到 `auth.berkeley.edu` 请求中。
