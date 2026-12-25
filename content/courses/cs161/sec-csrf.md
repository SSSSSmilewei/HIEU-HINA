> 本页上半部分为英文原文、下半部分为中文翻译，或按你的语言设置只显示其一。英文原文来自 UC Berkeley CS161 官方教材 Computer Security（textbook.cs161.org，David Wagner、Nicholas Weaver、Peyrin Kao 等，CC BY-SA 4.0 署名—相同方式共享），由生成脚本自官方源仓库汇编，未作改写；中文翻译由海纳协会借助机器翻译批量完成、经抽查修订，是非官方译文，如有出入以英文原文为准。本站内容仅供本校师生内部非商业学习交流使用，不得对外转载。

# 21. 跨站请求伪造（CSRF）

## 21.1. CSRF 攻击

使用 Cookie 和会话令牌让用户保持登录状态会带来一些相关的安全风险。在跨站请求伪造（CSRF）攻击中，攻击者强迫受害者发出非预期的请求。受害者的浏览器会自动将会话令牌 Cookie 附加到该非预期请求上，而服务器会接受该请求，认为它来自受害者。

例如，假设某个网站有一个端点 `http://example.com/logout`。为了注销，用户会向该 URL 发出一个附带相应会话令牌的 GET 请求，服务器会检查该会话令牌并执行注销。如果攻击者能诱骗受害者点击此链接，受害者就会在不知情的情况下被注销出该网站。

CSRF 攻击也可以针对带有更恶意操作的 URL 执行。例如，向 `https://bank.com/transfer?amount=100&recipient=mallory` 发出一个带有有效会话令牌的 GET 请求，可能会向 Mallory 发送 \$100。攻击者可以向受害者发送一封包含以下 HTML 代码片段的电子邮件：

<p style="text-align: center">
  <code>
    &lt;img
    src=&quot;https://bank.com/transfer?amount=100&amp;recipient=mallory&quot;
    /&gt;
  </code>
</p>

这会导致浏览器通过发出 GET 请求来尝试从该恶意 URL 获取图像。由于浏览器会自动将会话令牌附加到该请求上，这会导致受害者在不知情的情况下向 Mallory 发送 \$100。

让 HTTP GET 端点能够更改服务器状态通常是不良实践，因此这类 CSRF 攻击在实践中不太常见。然而，CSRF 攻击仍然可以通过 HTTP POST 请求实施。HTML 表单是生成 HTTP POST 请求的 Web 功能的一个常见示例。用户填写表单字段，当他们点击提交按钮时，浏览器会生成一个包含已填写表单字段的 POST 请求。考虑攻击者网页上的以下 HTML 代码片段：

```
<form name=evilform action=https://bank.com/transfer>
  <input name=amount value=100>
  <input name=recipient value=mallory>
</form>
<script>document.evilform.submit();</script>
```

当受害者访问攻击者的网站时，这段 HTML 片段会使受害者的浏览器向 `https://bank.com/transfer` 发起一个 POST 请求，其中的表单输入值会将 \$100 转账给 Mallory。和之前一样，受害者的浏览器会自动将会话令牌附加到请求中，因此服务器会接受这个 POST 请求，就好像它来自受害者一样。

## 21.2. 防御：CSRF 令牌

防御 CSRF 攻击的一个好方法是，在网页中包含一个 CSRF 令牌。当合法用户从服务器加载带有表单的网页时，服务器会随机生成一个 CSRF 令牌，并将其作为额外字段包含在表单中。（在实践中，这个字段通常设置了 hidden 属性，因此它只在 HTML 中可见，所以用户每次提交表单时不会看到随机字符串。）当用户提交表单时，表单会包含该 CSRF 令牌，服务器会检查该 CSRF 令牌是否有效。如果 CSRF 令牌无效或缺失，服务器将拒绝该请求。

要实现 CSRF 令牌，服务器需要在用户每次请求表单时生成一个新的 CSRF 令牌。CSRF 令牌应当是随机且不可预测的，这样攻击者就无法猜出该 CSRF 令牌。服务器还需要维护 CSRF 令牌到会话令牌的映射，以便验证带有某个会话令牌的请求是否具有正确的对应 CSRF 令牌。如果服务器预期会有大量流量，这可能要求服务器存储大量状态。

如果攻击者尝试上一节中的攻击，他们在自己网站上创建的恶意表单将不再包含有效的 CSRF 令牌。攻击者可以尝试向服务器查询一个 CSRF 令牌，但它无法正确映射到受害者的会话令牌，因为受害者从未合法地请求过该表单。

## 21.3. 防御：Referer 验证

防御 CSRF 攻击的另一种方法是检查 HTTP 头中的 Referer[^1] 字段。当浏览器发出 HTTP 请求时，它会包含一个 Referer 头，该头指示请求是从哪个 URL 发出的。例如，如果用户从合法的银行网站填写表单，Referer 头将被设置为 `bank.com`；但如果用户访问攻击者的网站，并且攻击者填写并提交表单，Referer 头将被设置为 `evil.com`。服务器可以在每个请求上检查 Referer 头，并拒绝任何具有不可信或可疑 Referer 头的请求。

如果每个请求都包含 Referer 验证，这是一种很好的防御措施，但如果有人提交请求时将 Referer 头留空，就会带来一些问题。如果服务器接受 Referer 头为空的请求，它可能容易受到 CSRF 攻击；但如果服务器拒绝 Referer 头为空的请求，则可能会降低某些用户的功能。

在实践中，出于隐私问题，Referer 头可能会被浏览器、操作系统或网络监控系统移除。例如，如果你从 Google 搜索中点击链接访问某个网站，该网站可以通过 Referer 头知道你进行了什么 Google 搜索才访问其网站。一些现代浏览器还提供选项，让用户禁用所有请求中发送 Referer 头。由于并非所有请求都保证带有 Referer 头，它通常只作为 CSRF 令牌之外的纵深防御策略使用，而不是作为抵御 CSRF 攻击的唯一防御措施。

_进一步阅读：_ [OWASP CSRF 速查表](https://owasp.org/www-community/attacks/csrf)

## 历年考题

我们在此汇总了一份涵盖 CSRF 的历年考题列表。

- [2023 年秋季期末第 7 题：Unscramble](https://assets.cs161.org/exams/fa23/fa23final.pdf#page=13)
- [2023 年春季期末第 7 题：Botgram](https://assets.cs161.org/exams/sp23/sp23final.pdf#page=12)

[^1]: 是的，“Referer”字段代表的是大约三十年前对 referrer 的拼写错误。这是一个可笑的例子，说明“遗留”（即旧的设计决策）如何在几十年后仍然产生影响，因为要改变这些东西可能非常困难

## 21.4. 防御：SameSite Cookie 属性

最后一种防御 CSRF 攻击的方法是在 Cookie 中添加一个标志，指定仅当 Cookie 的域与源的域完全匹配时才应发送该 Cookie。例如，使用此标志时，如果 `evil.com` 导致浏览器向 `bank.com` 发起请求，那么由于源域（`evil.com`）和 Cookie 域（`bank.com`）不同，`bank.com` 的 Cookie 将不会被发送。不幸的是，这种浏览器端防御并未在所有浏览器上实现，因此通常仅用作纵深防御策略。
