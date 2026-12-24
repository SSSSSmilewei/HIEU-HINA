> 来源：Full Stack Open 官方英文教材（© University of Helsinki，CC BY-NC-SA 3.0）。中文为海纳协会机器辅助翻译的非官方译文，仅抽查校对，按同一协议共享，仅供非商业学习；版权归原作者所有。

在这一部分，我们的重心转向后端，也就是在技术栈的服务器端实现功能。

我们将在 [NodeJS](https://nodejs.org/en/) 之上构建后端。NodeJS 是一个基于 Google 的 [Chrome V8](https://developers.google.com/v8/) JavaScript 引擎的 JavaScript 运行时。

本教材是基于 Node.js <i>v22.3.0</i> 编写的。请确保你的 Node 版本不低于教材使用的版本（可以在命令行运行 _node -v_ 查看版本）。

正如[第 1 部分](https://fullstackopen.com/en/part1/java_script)提到的，浏览器还不支持 JavaScript 的最新特性，所以在浏览器中运行的代码必须先用 [babel](https://babeljs.io/) 之类的工具<i>转译</i>（transpile）。在后端运行的 JavaScript 则不一样。最新版本的 Node 支持绝大多数最新的 JavaScript 特性，因此我们不用转译代码就能直接使用它们。

我们的目标是实现一个能与[第 2 部分](https://fullstackopen.com/en/part2/)的笔记应用配合工作的后端。不过，我们还是从基础做起，先实现一个经典的「hello world」应用。

**注意**，这一部分的应用和练习并不都是 React 应用，所以我们不会用 <i>create vite@latest -- --template react</i> 工具来初始化这个应用的项目。

我们在第 2 部分已经提到过 [npm](https://fullstackopen.com/en/part2/getting_data_from_server#npm)，它是用来管理 JavaScript 包的工具。事实上，npm 正是起源于 Node 生态系统。

先进入一个合适的目录，然后用 _npm init_ 命令为应用创建一个新模板。回答工具提出的问题后，项目根目录下会自动生成一个 <i>package.json</i> 文件，里面包含项目的相关信息。

```json
{
  "name": "backend",
  "version": "0.0.1",
  "description": "",
  "main": "index.js",
  "scripts": {
    "test": "echo \"Error: no test specified\" && exit 1"
  },
  "author": "Matti Luukkainen",
  "license": "MIT"
}
```

比如，这个文件指定了应用的入口是 <i>index.js</i> 文件。

我们来对 <i>scripts</i> 对象做个小改动，添加一条新的脚本命令。

```json
{
  // ...
  "scripts": {
    "start": "node index.js", // highlight-line
    "test": "echo \"Error: no test specified\" && exit 1"
  },
  // ...
}
```

接下来，创建应用的第一个版本：在项目根目录下添加一个 <i>index.js</i> 文件，代码如下：

```js
console.log('hello world')
```

我们可以在命令行中直接用 Node 运行这个程序：

```bash
node index.js
```

也可以把它作为 [npm 脚本](https://docs.npmjs.com/misc/scripts)运行：

```bash
npm start
```

<i>start</i> 这个 npm 脚本之所以能用，是因为我们在 <i>package.json</i> 文件里定义了它：

```json
{
  // ...
  "scripts": {
    "start": "node index.js",
    "test": "echo \"Error: no test specified\" && exit 1"
  },
  // ...
}
```

虽然在命令行调用 _node index.js_ 就能启动项目，但 npm 项目的惯例是通过 npm 脚本来执行这类任务。

默认情况下，<i>package.json</i> 文件还定义了另一个常用的 npm 脚本 <i>npm test</i>。由于我们的项目还没有测试库，_npm test_ 命令只是执行下面这条命令：

```bash
echo "Error: no test specified" && exit 1
```

### 简单的 Web 服务器（Simple web server）

我们按如下方式编辑 _index.js_ 文件，把应用改成一个 Web 服务器：

```js
const http = require('http')

const app = http.createServer((request, response) => {
  response.writeHead(200, { 'Content-Type': 'text/plain' })
  response.end('Hello World')
})

const PORT = 3001
app.listen(PORT)
console.log(`Server running on port ${PORT}`)
```

应用运行起来后，控制台会打印出下面的消息：

```bash
Server running on port 3001
```

在浏览器中访问 <http://localhost:3001>，就能打开我们这个简陋的应用：

![hello world 页面截图](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/3/1.png)

不管 URL 后面的部分是什么，服务器的行为都一样。访问 <http://localhost:3001/foo/bar> 也会显示同样的内容。

**注意**：如果 3001 端口已经被其他应用占用，启动服务器时就会出现下面的错误消息：

```bash
➜  hello npm start

> hello@1.0.0 start /Users/mluukkai/opetus/_2019fullstack-code/part3/hello
> node index.js

Server running on port 3001
events.js:167
      throw er; // Unhandled 'error' event
      ^

Error: listen EADDRINUSE :::3001
    at Server.setupListenHandle [as _listen2] (net.js:1330:14)
    at listenInCluster (net.js:1378:12)
```

你有两个选择：要么关掉占用 3001 端口的应用（教材上一部分的 JSON Server 用的就是 3001 端口），要么让这个应用使用别的端口。

我们来仔细看看代码的第一行：

```js
const http = require('http')
```

在第一行中，应用导入了 Node 内置的 [web server](https://nodejs.org/docs/latest-v18.x/api/http.html) 模块。这件事我们在浏览器端代码里其实一直在做，只是语法略有不同：

```js
import http from 'http'
```

如今，在浏览器中运行的代码使用 ES6 模块。模块用 [export](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference/Statements/export) 定义，再用 [import](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference/Statements/import) 引入到当前文件。

Node.js 使用的是 [CommonJS](https://en.wikipedia.org/wiki/CommonJS) 模块。原因是早在 JavaScript 语言规范支持模块之前很久，Node 生态系统就已经需要模块了。现在 Node 也支持 ES6 模块，但支持得还不够完善，所以我们继续使用 CommonJS 模块。

CommonJS 模块的工作方式与 ES6 模块几乎完全一样，至少就本课程的需要而言是这样。

代码的下一段如下：

```js
const app = http.createServer((request, response) => {
  response.writeHead(200, { 'Content-Type': 'text/plain' })
  response.end('Hello World')
})
```

这段代码用 [http](https://nodejs.org/docs/latest-v18.x/api/http.html) 模块的 _createServer_ 方法创建了一个新的 Web 服务器。服务器上注册了一个<i>事件处理函数</i>，<i>每当</i>有 HTTP 请求发到服务器地址 <http://localhost:3001> 时，它就会被调用。

服务器以状态码 200 响应请求，把 <i>Content-Type</i> 头设为 <i>text/plain</i>，返回的网站内容设为 <i>Hello World</i>。

最后几行让赋给 _app_ 变量的 http 服务器监听发往 3001 端口的 HTTP 请求：

```js
const PORT = 3001
app.listen(PORT)
console.log(`Server running on port ${PORT}`)
```

在本课程中，后端服务器的主要用途是向前端提供 JSON 格式的原始数据。因此，我们马上修改服务器，让它以 JSON 格式返回一个写死的笔记列表：

```js
const http = require('http')

// highlight-start
let notes = [
  {
    id: "1",
    content: "HTML is easy",
    important: true
  },
  {
    id: "2",
    content: "Browser can execute only JavaScript",
    important: false
  },
  {
    id: "3",
    content: "GET and POST are the most important methods of HTTP protocol",
    important: true
  }
]

const app = http.createServer((request, response) => {
  response.writeHead(200, { 'Content-Type': 'application/json' })
  response.end(JSON.stringify(notes))
})
// highlight-end

const PORT = 3001
app.listen(PORT)
console.log(`Server running on port ${PORT}`)
```

重启服务器（在控制台按 _Ctrl+C_ 可以关闭服务器），然后刷新浏览器。

<i>Content-Type</i> 头中的 <i>application/json</i> 值告诉接收方，数据是 JSON 格式的。<em>JSON.stringify(notes)</em> 方法把 _notes_ 数组转换成 JSON 格式的字符串。这一步是必要的，因为 response.end() 方法要求用字符串或 buffer 作为响应体发送。

打开浏览器，显示的格式与[第 2 部分](https://fullstackopen.com/en/part2/getting_data_from_server/)中用 [json-server](https://github.com/typicode/json-server) 提供笔记列表时完全一样：

![格式化后的 JSON 笔记数据](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/3/2new.png)

### Express

直接用 Node 内置的 [http](https://nodejs.org/docs/latest-v18.x/api/http.html) Web 服务器来实现服务器端代码是可行的。但这样很麻烦，应用规模一大就更是如此。

为了让 Node 服务器端开发更轻松，人们开发了许多库，它们提供了比内置 http 模块更好用的接口。这些库旨在为构建后端服务器时常见的通用场景提供更好的抽象。其中最流行的库是 [Express](http://expressjs.com)，而且遥遥领先。

用下面的命令把 Express 定义为项目依赖，开始使用它：

```bash
npm install express
```

这个依赖也会添加到我们的 <i>package.json</i> 文件中：

```json
{
  // ...
  "dependencies": {
    "express": "^5.1.0"
  }
}
```

依赖的源代码安装在项目根目录下的 <i>node\_modules</i> 目录中。除了 Express，你还能在这个目录里看到大量其他依赖：

![用 ls 命令列出目录中的依赖](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/3/4.png)

它们是 Express 库的依赖，以及这些依赖各自的依赖，依此类推。这些统称为项目的[传递依赖（transitive dependencies）](https://lexi-lambda.github.io/blog/2016/08/24/understanding-the-npm-dependency-model/)。

我们的项目安装的是 Express 5.1.0 版本。<i>package.json</i> 中版本号前面的插入符号（^）是什么意思呢？

```json
"express": "^5.1.0"
```

npm 使用的版本编号模型叫做[语义化版本（semantic versioning）](https://docs.npmjs.com/about-semantic-versioning)。

<i>^5.1.0</i> 前面的插入符号表示：当项目依赖更新时，安装的 Express 版本至少是 <i>5.1.0</i>。不过，安装的版本也可以有更大的<i>补丁（patch）</i>号（最后一个数字），或更大的<i>次版本（minor）</i>号（中间的数字）。第一个数字即<i>主版本（major）</i>号所表示的库主版本必须保持一致。

可以用下面的命令更新项目依赖：

```bash
npm update
```

同样，如果我们在另一台电脑上继续开发这个项目，只需在项目根目录运行下面这条命令，就能安装 <i>package.json</i> 中定义的全部项目依赖的最新版本：

```bash
npm install
```

如果依赖的<i>主版本</i>号没有变化，那么新版本应当是[向后兼容](https://en.wikipedia.org/wiki/Backward_compatibility)的。也就是说，假如将来我们的应用用上了 Express 5.99.175 版本，本部分实现的所有代码无需任何改动仍然应当能正常工作。相反，将来的 Express 6.0.0 版本可能包含会导致应用无法工作的改动。

### Web 与 Express（Web and Express）

回到我们的应用，做如下修改：

```js
const express = require('express')
const app = express()

let notes = [
  ...
]

app.get('/', (request, response) => {
  response.send('<h1>Hello World!</h1>')
})

app.get('/api/notes', (request, response) => {
  response.json(notes)
})

const PORT = 3001
app.listen(PORT, () => {
  console.log(`Server running on port ${PORT}`)
})
```

要让应用的新版本生效，首先得重启它。

应用的变化并不大。在代码开头，我们导入了 _express_，这次它是一个<i>函数</i>，用来创建 Express 应用，并存放在 _app_ 变量中：

```js
const express = require('express')
const app = express()
```

接下来，我们为应用定义两个<i>路由</i>。第一个定义了一个事件处理函数，用来处理发往应用根路径 <i>/</i> 的 HTTP GET 请求：

```js
app.get('/', (request, response) => {
  response.send('<h1>Hello World!</h1>')
})
```

事件处理函数接收两个参数。第一个 [request](https://expressjs.com/en/5x/api/request/) 参数包含 HTTP 请求的全部信息，第二个 [response](https://expressjs.com/en/5x/api/response/) 参数用来定义如何响应请求。

在我们的代码中，应答请求用的是 _response_ 对象的 [send](https://expressjs.com/en/5x/api/response/#ressendbody) 方法。调用它后，服务器会向 HTTP 请求发回一个响应，内容就是传给 _send_ 方法的字符串 <code>\<h1>Hello World!\</h1></code>。由于参数是字符串，Express 会自动把 <i>Content-Type</i> 头的值设为 <i>text/html</i>。响应的状态码默认为 200。

我们可以在开发者工具的 <i>Network</i> 标签页中验证这一点：

![开发者工具中的 network 标签页](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/3/5.png)

第二个路由定义了一个事件处理函数，处理发往应用 <i>notes</i> 路径的 HTTP GET 请求：

```js
app.get('/api/notes', (request, response) => {
  response.json(notes)
})
```

应答请求用的是 _response_ 对象的 [json](https://expressjs.com/en/5x/api/response/#resjsonbody) 方法。调用它会把传入的 __notes__ 数组作为 JSON 格式的字符串发送出去。Express 会自动把 <i>Content-Type</i> 头设为相应的值 <i>application/json</i>。

![api/notes 再次返回格式化的 JSON 数据](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/3/6new.png)

接下来，我们快速看一下以 JSON 格式发送的数据。

在之前只用 Node 的版本里，我们必须用 _JSON.stringify_ 方法把数据转换成 JSON 格式的字符串：

```js
response.end(JSON.stringify(notes))
```

用了 Express 就不需要这么做了，因为这个转换会自动完成。

值得注意的是，[JSON](https://en.wikipedia.org/wiki/JSON) 是一种数据格式。它通常以字符串的形式表示，和赋给 _notes_ 的那种 JavaScript 对象不是一回事。

下面的实验说明了这一点：

![Node 终端演示 json 的类型是字符串](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/assets/3/5.png)

上面的实验是在交互式的 [node-repl](https://nodejs.org/docs/latest-v18.x/api/repl.html) 中做的。在命令行输入 _node_ 就能启动交互式 node-repl。写应用代码时，用 repl 测试命令的行为特别方便。强烈推荐！

### 自动跟踪变化（Automatic Change Tracking）

如果修改了应用代码，我们得先在控制台停掉应用（_ctrl_ + _c_），再重新启动，改动才会生效。React 的工作流很顺畅，代码一变浏览器就自动更新，相比之下重启显得很麻烦。

启动服务器时加上 _--watch_ 选项，就能让它跟踪我们的改动：

```bash
node --watch index.js
```

现在，应用代码一旦改动，服务器就会自动重启。注意，虽然服务器自动重启了，你仍然需要刷新浏览器。与 React 不同，在这种场景下（我们返回的是 JSON 数据），没有也不可能有自动更新浏览器的热重载（hot reload）功能。

我们在 <i>package.json</i> 文件中定义一个自定义的 <i>npm 脚本</i>，用来启动开发服务器：

```json
{
  // ..
  "scripts": {
    "start": "node index.js",
    "dev": "node --watch index.js", // highlight-line
    "test": "echo \"Error: no test specified\" && exit 1"
  },
  // ..
}
```

现在可以用下面的命令以开发模式启动服务器：

```bash
npm run dev
```

与运行 <i>start</i> 或 <i>test</i> 脚本不同，这条命令必须带上 <i>run</i>。

### REST

我们来扩展应用，让它提供与 [json-server](https://github.com/typicode/json-server#routes) 相同的 RESTful HTTP API。

表述性状态转移（Representational State Transfer，即 REST）由 Roy Fielding 于 2000 年在他的[博士论文](https://www.ics.uci.edu/~fielding/pubs/dissertation/rest_arch_style.htm)中提出。REST 是一种用于构建可扩展 Web 应用的架构风格。

我们不打算深挖 Fielding 对 REST 的定义，也不会花时间琢磨什么算 RESTful、什么不算。我们采用一个[较狭义的视角](https://en.wikipedia.org/wiki/Representational_state_transfer#Applied_to_web_services)，只关心 Web 应用中通常如何理解 RESTful API。REST 的原始定义甚至并不局限于 Web 应用。

我们在[上一部分](https://fullstackopen.com/en/part2/altering_data_in_server#rest)提到过，单个事物（比如本应用中的笔记）在 RESTful 思想中称为<i>资源（resource）</i>。每个资源都有一个关联的 URL，也就是它的唯一地址。

生成唯一地址的一种惯例是，把资源类型的名称和资源的唯一标识符组合起来。

假设我们服务的根 URL 是 <i>www.example.com/api</i>。

如果把笔记的资源类型定义为 <i>notes</i>，那么标识符为 10 的笔记资源就有唯一地址 <i>www.example.com/api/notes/10</i>。

全部笔记资源组成的集合，其 URL 是 <i>www.example.com/api/notes</i>。

我们可以对资源执行不同的操作。要执行的操作由 HTTP <i>动词（verb）</i>决定：

| URL                   | 动词                | 功能                                                             |
| --------------------- | ------------------- | -----------------------------------------------------------------|
| notes/10              | GET                 | 获取单个资源                                                     |
| notes                 | GET                 | 获取集合中的所有资源                                             |
| notes                 | POST                | 根据请求数据创建一个新资源                                       |
| notes/10              | DELETE              | 删除指定的资源                                                   |
| notes/10              | PUT                 | 用请求数据替换整个指定资源                                       |
| notes/10              | PATCH               | 用请求数据替换指定资源的一部分                                   |
|                       |                     |                                                                  |

这样，我们就大致界定了 REST 所说的[统一接口（uniform interface）](https://en.wikipedia.org/wiki/Representational_state_transfer#Architectural_constraints)，即用一种一致的方式定义接口，让系统之间能够协作。

这种对 REST 的理解属于 Richardson 成熟度模型中的 [RESTful 成熟度第二级](https://martinfowler.com/articles/richardsonMaturityModel.html)。按照 Roy Fielding 给出的定义，我们定义的并不是 [REST API](http://roy.gbiv.com/untangled/2008/rest-apis-must-be-hypertext-driven)。事实上，世界上绝大多数所谓的「REST」API 都不符合 Fielding 在论文中提出的原始标准。

在一些地方（例如 [Richardson, Ruby: RESTful Web Services](http://shop.oreilly.com/product/9780596529260.do)），你会看到我们这种简单直接的 [CRUD](https://en.wikipedia.org/wiki/Create,_read,_update_and_delete) API 模型被称为[面向资源的架构（resource-oriented architecture）](https://en.wikipedia.org/wiki/Resource-oriented_architecture)的例子，而不是 REST。我们就不纠结于术语之争了，还是回来继续开发应用吧。

### 获取单个资源（Fetching a single resource）

我们来扩展应用，让它提供操作单条笔记的 REST 接口。首先，创建一个用于获取单个资源的[路由](https://expressjs.com/en/5x/guide/routing/)。

单条笔记的唯一地址采用 <i>notes/10</i> 这种形式，末尾的数字是笔记的唯一 id。

在 Express 中，可以用冒号语法为路由定义[参数](https://expressjs.com/en/5x/guide/routing/#route-parameters)：

```js
app.get('/api/notes/:id', (request, response) => {
  const id = request.params.id
  const note = notes.find(note => note.id === id)
  response.json(note)
})
```

现在 <code>app.get('/api/notes/:id', ...)</code> 会处理所有形如 <i>/api/notes/SOMETHING</i> 的 HTTP GET 请求，其中 <i>SOMETHING</i> 是任意字符串。

请求路由中的 <i>id</i> 参数可以通过 [request](https://expressjs.com/en/5x/api/request/) 对象访问：

```js
const id = request.params.id
```

这里用我们已经熟悉的数组方法 _find_ 查找 id 与参数匹配的笔记，然后把这条笔记返回给请求方。

现在可以在浏览器中访问 <http://localhost:3001/api/notes/1> 来测试应用：

![api/notes/1 返回单条笔记的 JSON](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/3/9new.png)

不过，我们的应用还有另一个问题。

如果查找一个 id 不存在的笔记，服务器的响应是：

![网络工具显示状态码 200、content-length 为 0](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/3/10ea.png)

返回的 HTTP 状态码是 200，表示请求成功。响应没有带回任何数据，因为 <i>content-length</i> 头的值是 0，在浏览器里也能看出这一点。

出现这种行为的原因是：没找到匹配的笔记时，_note_ 变量被设为 _undefined_。服务器需要更好地处理这种情况。如果没有找到笔记，服务器应该返回状态码 [404 not found](https://www.rfc-editor.org/rfc/rfc9110.html#name-404-not-found)，而不是 200。

我们对代码做如下修改：

```js
app.get('/api/notes/:id', (request, response) => {
  const id = request.params.id
  const note = notes.find(note => note.id === id)
  
  // highlight-start
  if (note) {
    response.json(note)
  } else {
    response.status(404).end()
  }
  // highlight-end
})
```

由于响应不附带任何数据，我们用 [status](https://expressjs.com/en/5x/api/response/#resstatuscode) 方法设置状态码，再用 [end](https://expressjs.com/en/5x/api/response/#resenddata-encoding-callback) 方法在不发送任何数据的情况下结束响应。

这个 if 条件利用了一个事实：所有 JavaScript 对象都是[真值（truthy）](https://developer.mozilla.org/en-US/docs/Glossary/Truthy)，即在比较运算中求值为 true。而 _undefined_ 是[假值（falsy）](https://developer.mozilla.org/en-US/docs/Glossary/Falsy)，求值为 false。

现在应用能正常工作了，找不到笔记时会返回错误状态码。不过，应用并没有返回任何可以展示给用户的内容，而普通的 Web 应用在我们访问不存在的页面时通常会显示点什么。我们并不需要在浏览器里显示任何东西，因为 REST API 是供程序调用的接口，有错误状态码就足够了。

当然，也可以通过[覆盖默认的 NOT FOUND 消息](https://stackoverflow.com/questions/14154337/how-to-send-a-custom-http-status-message-in-node-express/36507614#36507614)，来提示返回 404 错误的原因。

### 删除资源（Deleting resources）

接下来，我们实现删除资源的路由。删除操作通过向资源的 URL 发送 HTTP DELETE 请求来完成：

```js
app.delete('/api/notes/:id', (request, response) => {
  const id = request.params.id
  notes = notes.filter(note => note.id !== id)

  response.status(204).end()
})
```

如果删除成功，即笔记存在并且已被移除，我们就用状态码 [204 no content](https://www.rfc-editor.org/rfc/rfc9110.html#name-204-no-content) 响应请求，响应中不返回任何数据。

如果资源不存在，DELETE 请求应该返回什么状态码，目前并没有共识。可选的只有 204 和 404 两个。为了简单起见，我们的应用在两种情况下都返回 204。

### Postman

那么该怎么测试删除操作呢？HTTP GET 请求在浏览器里很容易发出。我们可以写点 JavaScript 来测试删除，但并不是任何情况下写测试代码都是最好的办法。

有很多工具可以让后端测试变得更容易。其中之一是命令行程序 [curl](https://curl.haxx.se)。不过我们不用 curl，而是看看如何用 [Postman](https://www.postman.com) 来测试应用。

[从这里](https://www.postman.com/downloads/)安装 Postman 桌面客户端，试一试：

![Postman 访问 api/notes/2 的截图](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/3/11x.png)
注意：Postman 在 VS Code 上也可以使用，安装方法是：左侧的 Extension 标签页 -> 搜索 Postman -> 第一个结果（Verified Publisher）-> Install
安装后，活动栏中扩展标签页下方会多出一个图标。登录后，就可以按照下面的步骤操作

这种情况下用 Postman 非常简单。只要填入 URL，再选择正确的请求类型（DELETE）就行了。

后端服务器看起来响应正确。向 <http://localhost:3001/api/notes> 发送 HTTP GET 请求，可以看到 id 为 2 的笔记已经不在列表中，说明删除成功。

目前应用中的笔记是写死的，还没有存进数据库，所以重启应用后，笔记列表会恢复到初始状态。

### Visual Studio Code REST 客户端（The Visual Studio Code REST client）

如果你用的是 Visual Studio Code，可以用 VS Code 的 [REST client](https://marketplace.visualstudio.com/items?itemName=humao.rest-client) 插件代替 Postman。

插件装好后用起来很简单。在应用根目录下建一个名为 <i>requests</i> 的目录，把所有 REST client 请求保存为其中以 <i>.rest</i> 为扩展名的文件。

我们新建一个 <i>get\_all\_notes.rest</i> 文件，定义获取所有笔记的请求。

![get all notes 的 rest 文件，包含对 notes 的 get 请求](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/3/12ea.png)

点击 <i>Send Request</i> 文字，REST client 就会执行这个 HTTP 请求，并在编辑器中打开服务器的响应。

![VS Code 中 get 请求的响应](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/3/13new.png)

### WebStorm HTTP 客户端（The WebStorm HTTP Client）

如果你用的是 *IntelliJ WebStorm*，可以用它内置的 HTTP Client 做类似的操作。新建一个扩展名为 `.rest` 的文件，编辑器会显示创建和运行请求的各种选项。想了解更多，可以参考[这份指南](https://www.jetbrains.com/help/webstorm/http-client-in-product-code-editor.html)。

### 接收数据（Receiving data）

接下来，我们让服务器能够添加新笔记。添加笔记的方式是向地址 <http://localhost:3001/api/notes> 发送 HTTP POST 请求，并把新笔记的全部信息以 JSON 格式放在请求[体（body）](https://www.rfc-editor.org/rfc/rfc9112#name-message-body)中发送。

为了方便地访问数据，我们需要借助 Express 的 [json-parser](https://expressjs.com/en/5x/api/express/#expressjsonoptions)，用 _app.use(express.json())_ 命令即可启用。

我们启用 json-parser，并实现一个初步的处理函数来处理 HTTP POST 请求：

```js
const express = require('express')
const app = express()

app.use(express.json())  // highlight-line

//...

// highlight-start
app.post('/api/notes', (request, response) => {
  const note = request.body
  console.log(note)

  response.json(note)
})
// highlight-end
```

事件处理函数可以通过 _request_ 对象的 <i>body</i> 属性访问数据。

如果没有 json-parser，<i>body</i> 属性会是 undefined。json-parser 取出请求中的 JSON 数据，将其转换成 JavaScript 对象，然后在路由处理函数被调用之前，把它挂到 _request_ 对象的 <i>body</i> 属性上。

目前，应用除了把收到的数据打印到控制台并在响应中发回去之外，什么也不做。

在实现应用的其余逻辑之前，先用 Postman 确认服务器确实收到了数据。在 Postman 中，除了定义 URL 和请求类型外，还要定义 <i>body</i> 中发送的数据：

![Postman 向 api/notes 发送带内容的 post 请求](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/3/14new.png)

应用把我们在请求中发送的数据打印到控制台：

![终端打印出 Postman 中提供的内容](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/3/15c.png)

**注意**：编写后端时，<i>要让运行应用的控制台始终保持可见</i>。代码一有改动，开发服务器就会重启，所以只要盯着控制台，应用代码一出错你就能立刻发现：

![控制台中关于 SyntaxError 的错误](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/3/16_25.png)

同样，查看控制台也有助于确认后端在不同情况下的行为符合预期，比如用 HTTP POST 请求发送数据的时候。开发阶段在代码里多加一些 <em>console.log</em> 命令当然是个好主意。

请求中的 <i>Content-Type</i> 头设置错误是一个可能的问题来源。在 Postman 中，如果 body 的类型没有定义正确，就会出现这种情况：

![Postman 的 content-type 为 text](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/3/17new.png)

<i>Content-Type</i> 头被设成了 <i>text/plain</i>：

![Postman 显示请求头，content-type 为 text/plain](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/3/18new.png)

服务器收到的看起来只是一个空对象：

![控制台输出显示空的花括号](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/3/19_25.png)

如果请求头中没有正确的值，服务器就无法正确解析数据。它甚至不会尝试猜测数据格式，因为可能的 <i>Content-Type</i> [多得很](https://developer.mozilla.org/en-US/docs/Web/HTTP/Basics_of_HTTP/MIME_types)。

如果你用的是 VS Code，<i>而且还没装 REST client</i>，现在就应该装上上一节提到的这个插件。用 REST client 发送 POST 请求的方式如下：

![VS Code 中带 JSON 数据的 post 请求示例](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/3/20new.png)

我们为这个请求新建了一个 <i>create\_note.rest</i> 文件。请求按照[文档中的说明](https://github.com/Huachao/vscode-restclient/blob/master/README.md#usage)编写。

REST client 相比 Postman 的一个优势是：请求就放在项目仓库的根目录下，取用方便，还能分发给开发团队的每个人。你还可以用 `###` 分隔符在同一个文件里写多个请求：

```text
GET http://localhost:3001/api/notes/

###
POST http://localhost:3001/api/notes/ HTTP/1.1
content-type: application/json

{
    "name": "sample",
    "time": "Wed, 21 Oct 2015 18:27:50 GMT"
}
```

Postman 也允许用户保存请求，但情况可能会变得相当混乱，尤其是当你同时做多个互不相关的项目时。

> **重要提示**
>
> 调试时，有时你可能想知道 HTTP 请求中设置了哪些请求头。一种办法是使用 _request_ 对象的 [get](https://expressjs.com/en/5x/api/request/#reqgetfield) 方法，它可以获取单个请求头的值。_request_ 对象还有一个 <i>headers</i> 属性，包含某个请求的所有请求头。
>
> 使用 VS REST client 时，如果你不小心在首行和指定 HTTP 头的行之间加了一个空行，就可能出问题。这时 REST client 会认为所有请求头都是空的，后端服务器也就不知道收到的数据是 JSON 格式的。
>
>
> 如果你在代码的某处用 _console.log(request.headers)_ 命令打印出请求的所有头，就能发现缺少了 <i>Content-Type</i> 头。

回到应用。既然已经知道应用能正确接收数据，现在该把请求处理写完整了：

```js
app.post('/api/notes', (request, response) => {
  const maxId = notes.length > 0
    ? Math.max(...notes.map(n => Number(n.id))) 
    : 0

  const note = request.body
  note.id = String(maxId + 1)

  notes = notes.concat(note)

  response.json(note)
})
```

我们需要给笔记一个唯一的 id。先找出当前列表中最大的 id 数字，赋给 _maxId_ 变量。新笔记的 id 就定义为字符串形式的 _maxId + 1_。这种方法并不推荐，不过很快就会被替换掉，暂且先用着。

当前版本还有一个问题：HTTP POST 请求可以用来添加带有任意属性的对象。我们来改进应用，规定 <i>content</i> 属性不能为空，<i>important</i> 属性默认值为 false，其他属性一律丢弃：

```js
const generateId = () => {
  const maxId = notes.length > 0
    ? Math.max(...notes.map(n => Number(n.id)))
    : 0
  return String(maxId + 1)
}

app.post('/api/notes', (request, response) => {
  const body = request.body

  if (!body.content) {
    return response.status(400).json({ 
      error: 'content missing' 
    })
  }

  const note = {
    content: body.content,
    important: body.important || false,
    id: generateId(),
  }

  notes = notes.concat(note)

  response.json(note)
})
```

为笔记生成新 id 的逻辑被提取到了单独的 _generateId_ 函数中。

如果收到的数据缺少 <i>content</i> 属性的值，服务器会用状态码 [400 bad request](https://www.rfc-editor.org/rfc/rfc9110.html#name-400-bad-request) 响应请求：

```js
if (!body.content) {
  return response.status(400).json({ 
    error: 'content missing' 
  })
}
```

注意，这里的 return 至关重要，否则代码会一直执行到末尾，格式错误的笔记照样会被保存进应用。

如果 content 属性有值，笔记就基于收到的数据创建。
如果缺少 <i>important</i> 属性，默认值为 <i>false</i>。目前默认值的生成方式看上去有点奇怪：

```js
important: body.important || false,
```

如果保存在 _body_ 变量中的数据有 <i>important</i> 属性，且它的值是[真值](https://developer.mozilla.org/en-US/docs/Glossary/Truthy)，表达式就求值为该值。如果这个属性不存在，它的值就是 <i>undefined</i>，属于[假值](https://developer.mozilla.org/en-US/docs/Glossary/Falsy)，表达式因此求值为竖线右侧定义的 false。

> 准确地说，当 <i>important</i> 属性为 <i>false</i> 时，<em>body.important || false</em> 表达式返回的其实是右侧的 <i>false</i>。如果该属性是任意真值，则返回这个值本身。

当前应用的完整代码可以在[这个 GitHub 仓库](https://github.com/fullstack-hy2020/part3-notes-backend/tree/part3-1)的 <i>part3-1</i> 分支中找到。

![GitHub 上 3-1 分支的截图](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/3/21.png)

如果你克隆了这个项目，请先运行 _npm install_ 命令，再用 _npm start_ 或 _npm run dev_ 启动应用。

做练习之前还有一件事。目前生成 ID 的函数是这样的：

```js
const generateId = () => {
  const maxId = notes.length > 0
    ? Math.max(...notes.map(n => Number(n.id)))
    : 0
  return String(maxId + 1)
}
```

函数体中有一行看起来有点耐人寻味：

```js
Math.max(...notes.map(n => Number(n.id)))
```

这行代码到底做了什么？<em>notes.map(n => Number(n.id))</em> 创建一个新数组，包含所有笔记的数字形式的 id。[Math.max](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference/Global_Objects/Math/max) 返回传给它的数字中的最大值。但 <em>notes.map(n => Number(n.id))</em> 是一个<i>数组</i>，不能直接作为参数传给 _Math.max_。可以用「三个点」的[展开](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference/Operators/Spread_syntax)语法 <em>...</em> 把数组拆成一个个单独的数字。

<div class="tasks">

### 练习 3.1.-3.6.（Exercises 3.1.-3.6.）

**注意**：由于这里不涉及前端和 React，应用<strong>不是</strong>用 Vite 创建的，而是像本部分前面所述，用 <em>npm init</em> 命令创建。

不要把 *node_modules* 目录加入版本控制。_npm init_ 命令不会自动生成 <i>.gitignore</i> 文件，所以请在项目根目录下创建一个，并添加一行 *node_modules*。这样 Git 就不会再在版本控制中跟踪这个目录了。

**强烈建议：** 编写后端代码时，始终留意运行应用的终端中的动静。

#### 3.1：电话簿后端，第 1 步（Phonebook backend step 1）

实现一个 Node 应用，在地址 <http://localhost:3001/api/persons> 返回一个写死的电话簿条目列表。

数据：

```js
[
    { 
      "id": "1",
      "name": "Arto Hellas", 
      "number": "040-123456"
    },
    { 
      "id": "2",
      "name": "Ada Lovelace", 
      "number": "39-44-5323523"
    },
    { 
      "id": "3",
      "name": "Dan Abramov", 
      "number": "12-43-234345"
    },
    { 
      "id": "4",
      "name": "Mary Poppendieck", 
      "number": "39-23-6423122"
    }
]
```

发送 GET 请求后浏览器中的输出：

![浏览器中 api/persons 返回的 4 个人的 JSON 数据](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/3/22e.png)

注意，路由 <i>api/persons</i> 中的斜杠不是特殊字符，和字符串中的其他字符一样。

应用必须能用 _npm start_ 命令启动。

应用还必须提供 _npm run dev_ 命令，它运行应用，并在源代码文件有改动并保存时重启服务器。

#### 3.2：电话簿后端，第 2 步（Phonebook backend step 2）

在地址 <http://localhost:3001/info> 实现一个页面，大致如下：

![3.2 的截图](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/3/23x.png)

页面要显示收到请求的时间，以及处理请求时电话簿中的条目数。

#### 3.3：电话簿后端，第 3 步（Phonebook backend step 3）

实现显示单个电话簿条目信息的功能。获取 id 为 5 的人员数据的 url 应为 <http://localhost:3001/api/persons/5>

如果找不到给定 id 对应的条目，服务器必须返回恰当的状态码。

#### 3.4：电话簿后端，第 4 步（Phonebook backend step 4）

实现删除单个电话簿条目的功能：向该条目的唯一 URL 发送 HTTP DELETE 请求即可删除。

用 Postman 或 Visual Studio Code REST client 测试你的功能是否正常。

#### 3.5：电话簿后端，第 5 步（Phonebook backend step 5）

扩展后端，使得可以通过向地址 <http://localhost:3001/api/persons> 发送 HTTP POST 请求来添加新的电话簿条目。

用 [Math.random](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference/Global_Objects/Math/random) 函数为电话簿条目生成新 id。随机数的取值范围要足够大，让生成重复 id 的可能性很小。

#### 3.6：电话簿后端，第 6 步（Phonebook backend step 6）

为创建新条目实现错误处理。出现以下情况时，请求不能成功：

- 缺少姓名或号码
- 该姓名在电话簿中已经存在

用恰当的状态码响应这类请求，同时返回解释错误原因的信息，例如：

```js
{ error: 'name must be unique' }
```

</div>

### 关于 HTTP 请求类型（About HTTP request types）

[HTTP 标准](https://www.rfc-editor.org/rfc/rfc9110.html#name-common-method-properties)提到了请求类型的两个性质：**安全（safety）**和**幂等（idempotency）**。

HTTP GET 请求应当是<i>安全</i>的：

> <i>特别是，已经确立了这样的约定：GET 和 HEAD 方法不应（SHOULD NOT）具有除检索之外的其他动作含义。这些方法应当被认为是「安全的」。</i>

安全意味着执行请求不能在服务器上引起任何<i>副作用</i>。所谓副作用，是指数据库的状态不能因为请求而改变，响应只能返回服务器上已经存在的数据。

没有任何办法能保证 GET 请求一定是<i>安全</i>的，这只是 HTTP 标准中定义的一条建议。只要我们的 API 遵循 RESTful 原则，GET 请求就总是以<i>安全</i>的方式使用。

HTTP 标准还定义了请求类型 [HEAD](https://www.rfc-editor.org/rfc/rfc9110.html#name-head)，它也应当是安全的。实践中，HEAD 应该和 GET 完全一样工作，只是除状态码和响应头外不返回任何内容。发送 HEAD 请求时不会返回响应体。

除 POST 外的所有 HTTP 请求都应当是<i>幂等</i>的：

> <i>方法还可以具有「幂等」性质，即（除错误或过期问题外）N > 0 个相同请求产生的副作用与单个请求相同。GET、HEAD、PUT 和 DELETE 方法都具有这一性质</i>

也就是说，如果一个请求确实会产生副作用，那么无论这个请求发送多少次，结果都应该相同。

如果向 URL <i>/api/notes/10</i> 发送 HTTP PUT 请求，并随请求发送数据 <em>{ content: "no side effects!", important: true }</em>，那么无论请求发送多少次，结果都一样。

和 GET 请求的<i>安全</i>性一样，<i>幂等</i>性也只是 HTTP 标准中的建议，不能单凭请求类型就得到保证。不过，当我们的 API 遵循 RESTful 原则时，GET、HEAD、PUT 和 DELETE 请求都是以幂等的方式使用的。

POST 是唯一既不<i>安全</i>也不<i>幂等</i>的 HTTP 请求类型。如果我们向 <i>/api/notes</i> 发送 5 个不同的 HTTP POST 请求，请求体都是 <em>{content: "many same", important: true}</em>，服务器上就会生成 5 条内容完全相同的笔记。

### 中间件（Middleware）

之前用过的 Express [json-parser](https://expressjs.com/en/5x/api/express/#expressjsonoptions) 就是一个[中间件](https://expressjs.com/en/resources/middleware/body-parser/)。

中间件是可以用来处理 _request_ 和 _response_ 对象的函数。

之前用的 json-parser 从存放在 _request_ 对象中的请求里取出原始数据，解析成 JavaScript 对象，再作为新属性 <i>body</i> 赋给 _request_ 对象。

实践中，可以同时使用多个中间件。当有多个中间件时，它们会按照在应用代码中列出的顺序逐个执行。

我们来实现一个自己的中间件，打印发到服务器的每个请求的信息。

中间件是一个接收三个参数的函数：

```js
const requestLogger = (request, response, next) => {
  console.log('Method:', request.method)
  console.log('Path:  ', request.path)
  console.log('Body:  ', request.body)
  console.log('---')
  next()
}
```

函数体末尾调用了作为参数传入的 _next_ 函数。_next_ 函数把控制权交给下一个中间件。

中间件这样使用：

```js
app.use(express.json())
app.use(requestLogger)
```

记住，中间件函数按照 JavaScript 引擎遇到它们的顺序调用。注意 _json-parser_ 写在 _requestLogger_ 之前，否则记录器执行时 <i>request.body</i> 还没有初始化！

如果希望中间件函数能在路由事件处理函数之前执行，就必须在路由之前使用它们。有时我们又想在路由之后使用中间件，这种中间件只有在没有任何路由处理函数处理该 HTTP 请求时才会被调用。

我们在路由之后添加下面这个中间件。它用来捕获发往不存在的路由的请求。对于这类请求，中间件会返回一条 JSON 格式的错误消息。

```js
const unknownEndpoint = (request, response) => {
  response.status(404).send({ error: 'unknown endpoint' })
}

app.use(unknownEndpoint)
```

当前应用的完整代码可以在[这个 GitHub 仓库](https://github.com/fullstack-hy2020/part3-notes-backend/tree/part3-2)的 <i>part3-2</i> 分支中找到。

<div class="tasks">

### 练习 3.7.-3.8.（Exercises 3.7.-3.8.）

#### 3.7：电话簿后端，第 7 步（Phonebook backend step 7）

给你的应用添加 [morgan](https://github.com/expressjs/morgan) 中间件来记录日志。把它配置为按 <i>tiny</i> 配置向控制台输出消息。

Morgan 的文档写得不算好，你可能得花些时间才能弄清怎么正确配置。不过世界上大多数文档都属于这一类，所以学会解读晦涩的文档总归是件好事。

Morgan 和其他库一样，用 _npm install_ 命令安装。启用 morgan 的方法和配置其他中间件一样，使用 _app.use_ 命令。

#### 3.8*：电话簿后端，第 8 步（Phonebook backend step 8）

配置 morgan，让它同时显示 HTTP POST 请求中发送的数据：

![终端显示正在发送的 post 数据](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/3/24.png)

注意，即使只是在控制台记录数据也可能有风险，因为其中可能包含敏感数据，并可能违反当地的隐私法律（例如欧盟的 GDPR）或行业规范。在本练习中你不必担心隐私问题，但在实际工作中，尽量不要记录任何敏感数据。

这道练习可能相当有挑战性，不过解法并不需要很多代码。

这道练习有几种不同的完成方式。其中一种解法用到了下面两个技巧：

- [creating new tokens](https://github.com/expressjs/morgan#creating-new-tokens)
- [JSON.stringify](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference/Global_Objects/JSON/stringify)

</div>
