> 本页上半部分为英文原文、下半部分为中文翻译，或按你的语言设置只显示其一。英文原文来自 UC Berkeley CS161 官方教材 Computer Security（textbook.cs161.org，David Wagner、Nicholas Weaver、Peyrin Kao 等，CC BY-SA 4.0 署名—相同方式共享），由生成脚本自官方源仓库汇编，未作改写；中文翻译由海纳协会借助机器翻译批量完成、经抽查修订，是非官方译文，如有出入以英文原文为准。本站内容仅供本校师生内部非商业学习交流使用，不得对外转载。

# 18. Web 简介

## 18.1. URLs

Web 上的每个资源（网页、图像、PDF 等）都由 URL（Uniform Resource Locator，统一资源定位符）标识。URL 旨在准确描述在互联网上何处可以找到某条信息。一个基本 URL 由三个必需部分组成：

<p style="text-align: center">
  <code>
    <span style="color:blue">http</span
    >://<span style="color:green">www.example.com</span
    ><span style="color:red">/index.html</span>
  </code>
</p>

第一个必需部分是 _协议_，也称为 _方案_，位于 URL 中前面。在上面的示例中，协议是 <code style="color: blue">http</code>。协议告诉浏览器如何获取资源。在本课程中，你只需要知道两个协议：HTTP（我们将在下一节介绍）和 HTTPS（使用 TLS 的 HTTP 安全版本，更多细节请参阅网络单元）。其他协议包括 `git+ssh://`（通过使用 `ssh` 的加密隧道获取 git 归档）或 `ftp://`（使用旧的 FTP（File Transfer Protocol）获取数据）。

第二个必需部分是 _位置_，也称为 _域名_，位于 URL 中协议之后、下一个正斜杠之前。在上面的示例中，位置是 <code style="color: green">www.example.com</code>。它告诉浏览器要联系哪个 Web 服务器来获取资源。

可选地，位置中可能包含一个可选的 _用户名_；如果存在，其后会跟一个 `@` 字符。例如，<code class="green">evanbot@www.example.com</code> 是一个用户名为 `evanbot` 的位置。所有位置都必须包含计算机标识符。这通常是域名，例如 <code class="green">www.example.com</code>。有时位置还会包含端口号，例如 <code class="green">www.example.com:81</code>，以区分同一 Web 服务器上运行的不同应用。我们将在网络部分讨论 TCP 时再稍微多讨论一下端口。

第三个必需部分是 _路径_，位于 URL 中第一个单独的正斜杠之后。在上面的示例中，路径是 <code class="red">/index.html</code>。路径告诉浏览器要请求 Web 服务器上的哪个资源。Web 服务器使用路径来确定应向你返回哪个页面或资源。

理解路径的一种方式是想象你正在联系的 Web 服务器上有一个文件系统。Web 服务器可以把路径当作文件路径来定位特定页面或资源。路径至少必须包含 `/`，它被称为远程网站文件系统的“根”[^1]。

可选地，路径之后可以有一个 `?` 字符。这表示你在 URL 中提供了额外参数供 Web 服务器处理。在 `?` 字符之后，你可以提供一组可选的 _参数_，它们由 `&` 字符分隔。每个参数通常按 `key=value` 格式编码为键值对。浏览器在获取 URL 时会把所有这些信息发送给 Web 服务器。有关 URL 参数的更多细节，请参见下一节。

最后，参数之后可以有一个可选的 _锚点_，它以 `#` 字符开头。锚点文本不会发送给服务器，但在网页于浏览器中运行时可供网页使用。

锚点常用于告诉浏览器在加载网页时滚动到网页的某个部分。例如，尝试加载 <https://en.wikipedia.org/wiki/Dwinelle_Hall#Floor_plan> 和 <https://en.wikipedia.org/wiki/Dwinelle_Hall#Construction>，并注意浏览器会跳到锚点所指定的文章部分。

总之，包含所有元素的 URL 可能如下所示：

<p style="text-align: center">
  <code>
    <span style="color:blue">http://</span
    ><span style="color:red">evanbot@</span
    ><span style="color:blue">www.cs161.org</span
    ><span style="color:red">:161</span
    ><span style="color:blue">/whoami</span
    ><span style="color:red">?k1=v1&amp;k2=v2</span
    ><span style="color:blue">#anchor</span>
  </code>
</p>

其中 <code class="blue">http</code> 是协议，<code class="red">evanbot</code> 是用户名，<code class="blue">www.cs161.org</code> 是计算机位置（域），<code class="red">161</code> 是端口，<code class="blue">/whoami</code> 是路径，<code class="red">k1=v1&amp;k2=v2</code> 是 URL 参数，而 <code class="blue">anchor</code> 是锚点。

_延伸阅读：_ [什么是 URL？](https://developer.mozilla.org/en-US/docs/Learn/Common_questions/What_is_a_URL)

## 18.2. HTTP

支撑万维网的协议是超文本传输协议，缩写为 HTTP。它是客户端用来与服务器通信以获取资源并发出其他请求的语言。虽然我们无法为你提供 HTTP 的完整概述，但本节旨在让你熟悉该协议中对于理解 Web 安全很重要的几个方面。

## 18.3. HTTP：请求-响应模型

从根本上说，HTTP 遵循请求-响应模型，其中客户端（例如浏览器）必须主动向服务器发起连接并发出请求，然后由服务器进行响应。这个请求可以是类似“给我发送一个网页”或“将我的用户账户密码改为 `foobar`。”这样的内容。在第一个例子中，服务器可能会用网页内容进行响应；在第二个例子中，响应可能简单到只是“好的，我已经更改了你的密码。”这些请求的确切结构将在接下来几节中进一步详细说明。

HTTP 的原始版本 HTTP 1.1 是一种基于文本的协议，其中每个 HTTP 请求和响应都包含一个 _头部_，其中带有关于该请求或响应的一些元数据，以及一个 _载荷_，其中包含该请求或响应的实际内容。HTTP2 是 HTTP 的一个较新版本，为了提高效率而采用二进制编码协议，但相同的概念仍然适用。

对于所有请求，服务器都会生成并发送一个响应。该响应包含一系列头部，并在载荷中包含所请求数据的正文。

## 18.4. HTTP：请求的结构

下面是一个非常简单的 HTTP 请求。

```
GET / HTTP/1.1
Host: squigler.com
Dnt: 1
```

请求的第一行包含请求的方法（`GET`）、请求的路径（`/`）和协议版本（`HTTP/1.1`）。这是一个 GET 请求的示例。第一行之后的每一行都是一个请求头。在这个示例中，有两个头：DNT 头和 Host 头。HTTP 规范中定义了许多 HTTP 头，用于传递各种信息，但本章我们只会介绍其中几个。

下面是另一个 HTTP 请求：

```
POST /login HTTP/1.1
Host: squigler.com
Content-Length: 40
Content-Type: application/x-url-formencoded
Dnt: 1

username=alice@foo.com&password=12345678
```

这里，我们有几个更多的头和一个不同的请求类型：POST 请求。

## 18.5. HTTP：GET 与 POST

虽然请求方法有很多种，但本课程将重点关注两种类型：GET 请求和 POST 请求。GET 请求通常用于从服务器“获取”信息。POST 请求用于向服务器发送信息，从而以某种方式修改其内部状态，例如在论坛中添加评论或更改密码。

在最初的 HTTP 模型中，GET 请求不应改变任何服务器状态。然而，现代 Web 应用程序经常在查询参数中响应 GET 请求而改变服务器状态。

值得注意的是，只有 POST 请求可以在请求头之外包含请求体。注意第二个示例请求的请求体中包含用户 `alice` 用于登录的用户名和密码。虽然 GET 请求不能有请求体，但它仍然可以通过 URL 本身传递查询参数。这样的请求可能看起来像这样：

```
GET /posts?search=security&sortby=popularity
Host: squigler.com
Dnt: 1
```

在这种情况下，有两个查询参数 `search` 和 `sortby`，它们的值分别为 `security` 和 `popularity`。

## 18.6. 网页的组成元素

HTTP 协议旨在返回任意文件。响应头通常会指定一个 [媒体类型](https://en.wikipedia.org/wiki/Media_type)，告诉浏览器如何解释响应体中的数据。

尽管 Web 可用于返回任何类型的文件，但 Web 的很大一部分是用三种语言构建的，这些语言提供了对 Web 应用有用的功能。

现代网页可以被视为一个分布式应用：有一个组件运行在 Web 服务器上，还有一个组件运行在 Web 浏览器中。首先，浏览器向 Web 服务器发出 HTTP 请求。Web 服务器执行一些服务器端计算，生成并发送 HTTP 响应。然后，浏览器对 HTTP 响应执行一些浏览器端计算，并将结果显示给用户。

## 18.7. 网页的组成元素：HTML

HTML（超文本标记语言）让我们能够创建结构化文档，其中包含段落、链接、可填写表单和嵌入图像等功能。本课程不要求你了解 HTML 语法，但一些基础知识对我们将要介绍的一些攻击有用。

以下是 HTML 能做什么的一些示例：

- 创建一个指向 Google 的链接：`<a href="http://google.com">Click me</a>`

- 在网页中嵌入一张图片：`<img src="http://cs161.org/picture.png">`

- 在网页中包含 JavaScript：`<script>alert(1)</script>`

- 在网页中嵌入 CS161 网页：`<iframe src="http://cs161.org"></iframe>`

框架会带来安全风险，因为外部页面现在包含了一个内部页面，而该内部页面可能来自不同的、甚至可能是恶意的来源。为防止这种情况，现代浏览器会强制执行框架隔离，这意味着外部页面不能更改内部页面的内容，内部页面也不能更改外部页面的内容。

## 18.8. 网页的组成元素：CSS

CSS（层叠样式表）让我们能够通过使用不同的字体、颜色和间距等功能来修改 HTML 页面的外观。本课程不要求你了解 CSS 语法，但你应该知道，CSS 在被恶意使用时与 JavaScript 一样强大。如果攻击者能够迫使受害者加载一些恶意 CSS，这在功能上等同于攻击者迫使受害者加载恶意 JavaScript。

## 18.9. 网页的组成元素：JavaScript

JavaScript 是一种在浏览器中运行的编程语言。它是一种非常强大的语言——一般来说，你可以假定 JavaScript 能够任意修改网页上的任何 HTML 或 CSS。网页可以在其 HTML 中包含 JavaScript，以实现交互式按钮等动态功能。几乎所有现代网页都使用 JavaScript。

当浏览器接收到 HTML 文档时，它首先将 HTML 转换为一种称为 DOM（文档对象模型）的内部形式。随后，JavaScript 被应用到 DOM 上，以修改页面向用户显示的方式。然后，浏览器渲染 DOM，将结果展示给用户。

由于 JavaScript 如此强大，现代 Web 浏览器在沙箱中运行 JavaScript，以便从网页加载的任何 JavaScript 代码都无法访问你计算机上的敏感数据，甚至无法访问其他网页上的数据。

大多数针对 Web 浏览器本身的漏洞利用都需要 JavaScript，要么是因为漏洞存在于浏览器的 JavaScript 引擎中，要么是因为 JavaScript 被用来塑造程序的内存布局，以提高攻击的成功率。

几乎所有 Web 浏览器都将 JavaScript 实现为即时编译器（Just In Time compiler），动态地将 JavaScript 转换为机器码[^2]。许多现代桌面应用程序（尤其是 Slack 的桌面客户端）实际上是用 Electron 框架编写的，而该框架实际上就是一个运行 JavaScript 的精简版 Web 浏览器。

[^1]: 它被称为根（root），因为文件系统可以被视为一棵树，而这里正是树的起点。
[^2]: 冷知识：快速运行 JavaScript 被认为如此重要，以至于 ARM 最近引入了一条专用指令 FJCVTZS（Floating-point Javascript Convert to Signed fixed-point, rounding toward Zero），专门用于处理 JavaScript 的数学运算方式。
