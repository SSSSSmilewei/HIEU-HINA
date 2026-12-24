> 来源：Full Stack Open 官方英文教材（© University of Helsinki，CC BY-NC-SA 3.0）。中文为海纳协会机器辅助翻译的非官方译文，仅抽查校对，按同一协议共享，仅供非商业学习；版权归原作者所有。

### 类组件

本课程中我们只用过定义为 JavaScript 函数的 React 组件。没有 React 16.8 版带来的 [hook](https://reactjs.org/docs/hooks-intro.html) 功能，这是做不到的。在那之前，定义使用状态的组件必须用 JavaScript 的 [Class](https://reactjs.org/docs/state-and-lifecycle.html#converting-a-function-to-a-class) 语法。

至少对类组件有一定了解是有好处的，因为世界上存在大量旧的 React 代码，它们大概永远不会全部用新语法重写。

我们再做一个非常熟悉的名言应用，借此认识类组件的主要特性。名言用 <i>json-server</i> 存放在 <i>db.json</i> 文件中，文件内容取自[这里](https://github.com/fullstack-hy/misc/blob/master/anecdotes.json)。

类组件的最初版本如下：

```js
import React from 'react'

class App extends React.Component {
  constructor(props) {
    super(props)
  }

  render() {
    return (
      <div>
        <h1>anecdote of the day</h1>
      </div>
    )
  }
}

export default App
```

这个组件现在有一个[构造函数（constructor）](https://react.dev/reference/react/Component#constructor)（目前里面什么都没做），还包含方法 [render](https://react.dev/reference/react/Component#render)。顾名思义，render 定义怎样向屏幕渲染什么内容。

我们为名言列表和当前显示的名言定义状态。与使用 [useState](https://react.dev/reference/react/useState) hook 时不同，类组件只有一个状态。所以如果状态由多个「部分」组成，应当把它们存为状态的属性。状态在构造函数中初始化：

```js
class App extends React.Component {
  constructor(props) {
    super(props)

    // highlight-start
    this.state = {
      anecdotes: [],
      current: 0
    }
    // highlight-end
  }

  render() {
  // highlight-start
    if (this.state.anecdotes.length === 0) {
      return <div>no anecdotes...</div>
    }
  // highlight-end

    return (
      <div>
        <h1>anecdote of the day</h1>
        // highlight-start
        <div>
          {this.state.anecdotes[this.state.current].content}
        </div>
        <button>next</button>
        // highlight-end
      </div>
    )
  }
}
```

组件状态放在实例变量 <i>this.state</i> 中。状态是一个有两个属性的对象：<i>this.state.anecdotes</i> 是名言列表，<i>this.state.current</i> 是当前显示名言的索引。

在函数组件中，从服务器获取数据的合适位置是[副作用 hook（effect hook）](https://react.dev/reference/react/useEffect)内部，它在组件渲染时执行，需要时也可以执行得更少，例如只配合首次渲染。

类组件的[生命周期方法（lifecycle method）](https://react.dev/reference/react/Component#adding-lifecycle-methods-to-a-class-component)提供相应的功能。触发从服务器获取数据的正确位置是生命周期方法 [componentDidMount](https://react.dev/reference/react/Component#componentdidmount) 内部，它在组件首次渲染之后立即执行一次：

```js
class App extends React.Component {
  constructor(props) {
    super(props)

    this.state = {
      anecdotes: [],
      current: 0
    }
  }

  // highlight-start
  componentDidMount = () => {
    axios.get('http://localhost:3001/anecdotes').then(response => {
      this.setState({ anecdotes: response.data })
    })
  }
  // highlight-end

  // ...
}
```

HTTP 请求的回调函数用 [setState](https://react.dev/reference/react/Component#setstate) 方法更新组件状态。这个方法只改动传给它的实参对象中定义了的键，键 <i>current</i> 的值保持不变。

调用 setState 方法总会触发类组件重新渲染，也就是调用 <i>render</i> 方法。

最后给组件加上切换所显示名言的功能。下面是整个组件的代码，新增部分已高亮：

```js
class App extends React.Component {
  constructor(props) {
    super(props)

    this.state = {
      anecdotes: [],
      current: 0
    }
  }

  componentDidMount = () => {
    axios.get('http://localhost:3001/anecdotes').then(response => {
      this.setState({ anecdotes: response.data })
    })
  }

  // highlight-start
  handleClick = () => {
    const current = Math.floor(
      Math.random() * this.state.anecdotes.length
    )
    this.setState({ current })
  }
  // highlight-end

  render() {
    if (this.state.anecdotes.length === 0 ) {
      return <div>no anecdotes...</div>
    }

    return (
      <div>
        <h1>anecdote of the day</h1>
        <div>{this.state.anecdotes[this.state.current].content}</div>
        <button onClick={this.handleClick}>next</button> // highlight-line
      </div>
    )
  }
}
```

作为对比，下面是用函数组件写的同一个应用：

```js
const App = () => {
  const [anecdotes, setAnecdotes] = useState([])
  const [current, setCurrent] = useState(0)

  useEffect(() =>{
    axios.get('http://localhost:3001/anecdotes').then(response => {
      setAnecdotes(response.data)
    })
  },[])

  const handleClick = () => {
    setCurrent(Math.round(Math.random() * (anecdotes.length - 1)))
  }

  if (anecdotes.length === 0) {
    return <div>no anecdotes...</div>
  }

  return (
    <div>
      <h1>anecdote of the day</h1>
      <div>{anecdotes[current].content}</div>
      <button onClick={handleClick}>next</button>
    </div>
  )
}
```

在我们的例子里差别很小。函数组件和类组件最大的区别主要在于：类组件的状态是单个对象，用 <i>setState</i> 方法更新；而函数组件的状态可以由多个不同变量组成，每个都有自己的更新函数。

到了 2026 年，类组件基本上是历史遗物了。现代 React 开发全部使用带 hook 的函数组件，写新代码时没有任何合理的理由去用类组件。React 文档本身也把类组件当作遗留 API。

### 错误边界

虽然类组件基本过时了，但有一种情况仍然避不开它：[错误边界（error boundary）](https://react.dev/reference/react/Component#catching-rendering-errors-with-an-error-boundary)。错误边界是一个能捕获其子组件树中任何位置的 JavaScript 错误、并显示备用界面而不是让整个应用崩溃的组件。截至 2026 年，React 还没有为此提供基于 hook 的替代方案，所以错误边界仍然必须用类组件实现。

错误边界长这样：

```js
import React from 'react'

class ErrorBoundary extends React.Component {
  constructor(props) {
    super(props)
    this.state = { hasError: false, error: null }
  }

  static getDerivedStateFromError(error) {
    return { hasError: true, error }
  }

  componentDidCatch(error, info) {
    console.error('ErrorBoundary caught an error', error, info)
  }

  render() {
    if (this.state.hasError) {
      return (
        <div>
          <h2>Something went wrong.</h2>
          <p>{this.state.error.message}</p>
          <button onClick={() => this.setState({ hasError: false, error: null })}>
            try again
          </button>
        </div>
      )
    }

    return this.props.children
  }
}

export default ErrorBoundary
```

两个关键的生命周期方法是 <i>getDerivedStateFromError</i> 和 <i>componentDidCatch</i>：前者更新状态，让下一次渲染显示备用界面；后者适合把错误记录到错误报告服务。

可以用错误边界包住组件树的任意部分，把故障限制在该子树内：

```js
const App = () => {
  return (
    <div>
      <ErrorBoundary>
        <Notes />
      </ErrorBoundary>
      <ErrorBoundary>
        <Persons />
      </ErrorBoundary>
    </div>
  )
}
```

如果 <i>Notes</i> 抛出错误，只有那一块显示备用界面，<i>Persons</i> 继续正常工作。

由于这是类组件仅剩的用途，很多项目使用 [react-error-boundary](https://github.com/bvaughn/react-error-boundary) 库。它把基于类的机制包装成方便的函数组件 API，你就永远不用自己写类组件了。

### 前端和后端放在同一个仓库

本课程中我们把前端和后端建在不同的仓库里，这是很典型的做法。不过部署时我们是把打包好的前端代码[复制](https://fullstackopen.com/en/part3/deploying_app_to_internet#serving-static-files-from-the-backend)到后端仓库里的。单独部署前端代码或许是更好的做法。

有时整个应用放在一个仓库里。用现代技术栈时，一种常见且干净的做法是：Vite 前端放在 <i>client</i> 目录，Express 后端放在 <i>server</i> 目录，各自有自己的 <i>package.json</i>。仓库根目录再放第三个 <i>package.json</i>，作为便利的外层包装，用脚本把两者一起运行。

这样一个[仓库](https://github.com/fullstack-hy2020/monorepo)的最小布局如下：

```
app/
  package.json        (root, scripts only)
  client/
    package.json      (Vite + React)
    vite.config.js
    src/
      App.jsx
  server/
    package.json      (Express)
    index.js
```

<i>server/index.js</i> 中的 Express 服务器提供 API，在生产环境中还从 <i>client/dist</i> 目录提供构建好的前端：

```js
const express = require('express')
const path = require('path')

const app = express()

app.use(express.json())

app.get('/api/ping', (req, res) => {
  res.json({ message: 'pong', time: new Date().toISOString() })
})

// serve the built Vite frontend in production
if (process.env.NODE_ENV === 'production') {
  app.use(express.static(path.join(__dirname, '../client/dist')))
  app.get('/*splat', (req, res) => {
    res.sendFile(path.join(__dirname, '../client/dist/index.html'))
  })
}

const PORT = process.env.PORT || 3001
app.listen(PORT, () => console.log(`server running on port ${PORT}`))
```

开发时 Vite 开发服务器运行在自己的端口上，需要把 API 请求转发给 Express。这在 <i>client/vite.config.js</i> 中配置：

```js
import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'

export default defineConfig({
  plugins: [react()],
  server: {
    proxy: {
      '/api': 'http://localhost:3001',
    },
  },
})
```

有了代理，开发时前端对 <i>/api/ping</i> 的 fetch 请求会自动转发到 Express 服务器，永远不需要把后端 URL 写死。

根目录的 <i>package.json</i> 用几个脚本把一切串起来：

```json
{
  "scripts": {
    "dev": "concurrently \"npm run dev --prefix server\" \"npm run dev --prefix client\"",
    "build": "npm run build --prefix client",
    "start": "NODE_ENV=production npm start --prefix server"
  },
  "devDependencies": {
    "concurrently": "^8.0.0"
  }
}
```

这里有几处有意思的地方。

<i>dev</i> 脚本用了 [concurrently](https://github.com/open-cli-tools/concurrently)，这个小工具能同时运行多条命令，并把它们的输出合并到一个终端里。没有它，就得开两个终端，一个给后端，一个给前端。

<i>--prefix</i> 参数告诉 npm 把哪个子目录当作该命令的工作目录，所以 <i>npm run dev --prefix server</i> 等同于 <i>cd server && npm run dev</i>。

因此在根目录运行 <i>npm run dev</i>，一条命令就能并行启动 Vite 开发服务器和 Express。在这种模式下，Vite 以热模块替换的方式提供前端：编辑 React 组件时浏览器立即更新，不需要整页刷新。Express 服务器单独运行，Vite 代理把 <i>/api</i> 请求转发给它。

运行 <i>npm run build</i> 把前端编译到 <i>client/dist</i> 目录。之后 <i>npm start</i> 设置 <i>NODE_ENV=production</i> 并启动 Express，它读取 <i>client/dist</i> 中的静态文件，在一个端口上同时提供 API 和前端。部署到服务器时用的就是这种配置。

由于项目每个部分都有自己的 <i>package.json</i>，安装新包时需要明确指定装到哪一个。同样的 <i>--prefix</i> 参数也适用于 <i>npm install</i>：

```bash
npm install axios --prefix client     # add to the frontend
npm install mongoose --prefix server  # add to the backend
```

也可以直接 <i>cd</i> 进那个目录，像平常一样运行 <i>npm install</i>。

### React 应用的代码组织

本课程的大多数应用里，我们遵循的约定是：组件放在 <i>components</i> 目录，hook 放在 <i>hooks</i>，服务器通信代码放在 <i>services</i>。对 BlogList 应用来说大概是这样：

```
src/
  App.jsx
  components/
    Blog.jsx
    BlogList.jsx
    LoginForm.jsx
    Notification.jsx
  hooks/
    useField.js
  services/
    blogs.js
    users.js
  stores/
    blogStore.js
    notificationStore.js
```

这种扁平的、按类型分组的方式适合小型应用。

当应用使用路由时，常见做法是增加一个 <i>pages</i> 目录（有时叫 <i>views</i>）放顶层路由组件，可复用的界面组件仍放在 <i>components</i>。[Next.js](https://nextjs.org/docs/pages/building-your-application/routing) 等框架采用这个约定，[React 关于文件结构的 FAQ](https://legacy.reactjs.org/docs/faq-structure.html) 中也有介绍：

```
src/
  App.jsx
  pages/
    HomePage.jsx
    BlogPage.jsx
    UserPage.jsx
  components/
    Blog.jsx
    BlogList.jsx
    LoginForm.jsx
    Notification.jsx
  hooks/
    useField.js
  services/
    blogs.js
    users.js
  stores/
    blogStore.js
    notificationStore.js
```

不过随着代码库继续增长，改一个功能仍可能要动散落在各个目录里的文件，<i>components</i> 和 <i>pages</i> 都会变得难以查找。

常见的应对办法是改为按<i>功能（feature）</i>分组。[Feature-Sliced Design](https://feature-sliced.design/) 方法论把这个思路规范化了，[bulletproof-react](https://github.com/alan2207/bulletproof-react) 项目则是被广泛引用的实践范例：

```
src/
  App.jsx
  features/
    blogs/
      Blog.jsx
      BlogList.jsx
      blogService.js
      blogStore.js
    users/
      UserList.jsx
      userService.js
    notifications/
      Notification.jsx
      notificationStore.js
  hooks/
    useField.js
```

与博客有关的一切放在一起，添加或修改一个功能时只需在一处工作，而不是好几处。大型项目没有唯一正确的组织方式，合适的选择取决于应用的规模和性质。

### 服务器上的变化

本课程构建的应用在页面加载时和用户操作之后从服务器获取数据，但它们无法得知其他用户做的改动。如果另一个用户添加了一篇新博客，在页面刷新之前我们的前端根本不知道。服务器独立变化时，怎样让界面与它保持同步？

最简单的办法是[轮询（polling）](https://en.wikipedia.org/wiki/Polling_(computer_science))：前端按固定间隔反复向服务器要最新数据，例如用 [setInterval](https://developer.mozilla.org/en-US/docs/Web/API/WindowOrWorkerGlobalScope/setInterval)。轮询容易实现但很浪费，因为大多数请求拿不到任何新东西。

更干净的方案是 [WebSocket](https://developer.mozilla.org/en-US/docs/Web/API/WebSockets_API)，它在浏览器和服务器之间建立一条持久的双向连接。服务器可以在有变化的瞬间把更新推送给已连接的客户端，客户端无需询问。现在所有现代浏览器都支持 WebSocket。

直接使用 WebSocket API 可能比较繁琐。[Socket.io](https://socket.io/) 库用更高层的 API 封装了它，并加上自动重连等便利功能。

在[第 8 部分](https://fullstackopen.com/en/part8)我们会学习 GraphQL，它有一套订阅（subscription）机制，让服务器以结构化的方式通知客户端数据变化。

### React / Node 应用的安全

到目前为止，课程没怎么涉及信息安全。现在也没有多少时间讲，幸好赫尔辛基大学为这个重要话题开设了 MOOC 课程 [Securing Software](https://cybersecuritybase.mooc.fi/module-2.1)。

不过我们会看几个与本课程相关的要点。

开放 Web 应用安全项目（Open Web Application Security Project），即 [OWASP](https://www.owasp.org)，每年发布一份 Web 应用中最常见安全风险的清单。最新清单见[这里](https://owasp.org/Top10/)。年复一年，上榜的总是那些风险。

排在榜首的是<i>注入（injection）</i>，意思是例如通过应用表单发送的文本，被解释成与软件开发者本意完全不同的东西。最著名的一类注入大概是 [SQL 注入](https://stackoverflow.com/questions/332365/how-does-the-sql-injection-from-the-bobby-tables-xkcd-comic-work)。

例如，设想一个有漏洞的应用执行下面的 SQL 查询：

```js
let query = "SELECT * FROM Users WHERE name = '" + userName + "';"
```

现在假设恶意用户 <i>Arto Hellas</i> 把自己的名字定义为

```
Arto Hell-as'; DROP TABLE Users; --
```

这样名字里就包含一个单引号 <code>'</code>，它是 SQL 字符串的开始和结束字符。结果会执行两个 SQL 操作，其中第二个会毁掉数据库表 <i>Users</i>：

```sql
SELECT * FROM Users WHERE name = 'Arto Hell-as'; DROP TABLE Users; --'
```

防止 SQL 注入要用[参数化查询](https://security.stackexchange.com/questions/230211/why-are-stored-procedures-and-prepared-statements-the-preferred-modern-methods-f)。使用它时，用户输入不会和 SQL 查询混在一起，而是由数据库自己把输入值填到查询的占位符处（通常是 <code>?</code>）：

```js
execute("SELECT * FROM Users WHERE name = ?", [userName])
```

NoSQL 数据库中也可能发生注入攻击。不过 mongoose 通过[净化（sanitize）](https://zanon.io/posts/nosql-injection-in-mongodb)查询来阻止它。关于这个话题可以看例如[这里](https://web.archive.org/web/20220901024441/https://blog.websecurify.com/2014/08/hacking-nodejs-and-mongodb.html)。

<i>跨站脚本（Cross-site scripting，XSS）</i>是一种能把恶意 JavaScript 代码注入正规 Web 应用的攻击。恶意代码随后会在受害者的浏览器中执行。如果我们试着往例如笔记应用中注入下面的内容：

```html
<script>
  alert('Evil XSS attack')
</script>
```

代码并不会执行，只是作为「文本」渲染在页面上：

![浏览器中显示带有 XSS 尝试的笔记](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/7/32e.png)

这是因为 React [会负责净化变量中的数据](https://legacy.reactjs.org/docs/introducing-jsx.html#jsx-prevents-injection-attacks)。某些版本的 React [曾经受 XSS 攻击影响](https://medium.com/dailyjs/exploiting-script-injection-flaws-in-reactjs-883fb1fe36c1)。这些安全漏洞当然已经修补，但无法保证不会再有。

使用库时需要保持警惕；如果这些库有安全更新，建议在自己的应用里更新它们。Express 的安全更新见[该库的文档](https://expressjs.com/en/advanced/security-updates.html)，Node 的安全更新见[这个博客](https://nodejs.org/en/blog/vulnerability/)。

可以用下面的命令检查依赖有多新：

```bash
npm outdated --depth 0
```

本课程[第 9 部分](https://fullstackopen.com/en/part9)使用的那个已有一年历史的项目，已经有不少过时的依赖：

![patientor 的 npm outdated 输出](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/7/33x.png)

更新 <i>package.json</i> 文件即可把依赖升到最新。最好的办法是用一个叫 <i>npm-check-updates</i> 的工具，可以用下面的命令全局安装：

```bash
npm install -g npm-check-updates
```

用这个工具像下面这样检查依赖是否最新：

```bash
$ npm-check-updates
Checking ...\my-app\package.json
[====================] 11/11 100%

 @testing-library/react       ^14.0.0  →  ^15.0.0
 @testing-library/user-event  ^14.4.3  →  ^14.5.2
 react                        ^18.2.0  →  ^19.0.0
 vite                          ^5.0.0  →   ^6.0.0

Run ncu -u to upgrade package.json
```

运行命令 <i>ncu -u</i> 把 <i>package.json</i> 文件更新到最新。

```bash
$ ncu -u
Upgrading ...\my-app\package.json
[====================] 11/11 100%

 @testing-library/react       ^14.0.0  →  ^15.0.0
 @testing-library/user-event  ^14.4.3  →  ^14.5.2
 react                        ^18.2.0  →  ^19.0.0
 vite                          ^5.0.0  →   ^6.0.0

Run npm install to install new versions.
```

然后运行 <i>npm install</i> 更新依赖。不过依赖版本旧并不一定意味着有安全风险。

npm 的 [audit](https://docs.npmjs.com/cli/audit) 命令可以用来检查依赖的安全性。它把应用中依赖的版本号，与一个集中式错误数据库里已知含安全威胁的依赖版本号列表做比较。

在同一个项目上运行 <i>npm audit</i>，会打印出一长串问题和建议的修复方法。
下面是报告的一部分：

```js
$ patientor npm audit

... many lines removed ...

url-parse  <1.5.2
Severity: moderate
Open redirect in url-parse - https://github.com/advisories/GHSA-hh27-ffr2-f2jc
fix available via `npm audit fix`
node_modules/url-parse

ws  6.0.0 - 6.2.1 || 7.0.0 - 7.4.5
Severity: moderate
ReDoS in Sec-Websocket-Protocol header - https://github.com/advisories/GHSA-6fc8-4gx4-v693
ReDoS in Sec-Websocket-Protocol header - https://github.com/advisories/GHSA-6fc8-4gx4-v693
fix available via `npm audit fix`
node_modules/webpack-dev-server/node_modules/ws
node_modules/ws

120 vulnerabilities (102 moderate, 16 high, 2 critical)

To address issues that do not require attention, run:
  npm audit fix

To address all issues (including breaking changes), run:
  npm audit fix --force
```

仅仅过了一年，代码里就满是小的安全威胁。幸好只有 2 个严重威胁。按报告的建议运行 <i>npm audit fix</i>：

```js
$ npm audit fix

+ mongoose@5.9.1
added 19 packages from 8 contributors, removed 8 packages and updated 15 packages in 7.325s
fixed 354 of 416 vulnerabilities in 20047 scanned packages
  1 package update for 62 vulns involved breaking changes
  (use `npm audit fix --force` to install breaking changes; or refer to `npm audit` for steps to fix these manually)
```

还剩 62 个威胁，因为默认情况下，如果依赖的<i>主版本号（major）</i>提高了，<i>audit fix</i> 就不会更新它。更新这些依赖可能导致整个应用崩溃。

那个严重 bug 的来源是 [immer](https://github.com/immerjs/immer) 库：

```js
immer  <9.0.6
Severity: critical
Prototype Pollution in immer - https://github.com/advisories/GHSA-33f9-j839-rf8h
fix available via `npm audit fix --force`
Will install react-scripts@5.0.0, which is a breaking change
```

运行 <i>npm audit fix --force</i> 会升级该库的版本，但也会升级 <i>react-scripts</i> 库，可能弄坏开发环境。所以库的升级我们留到以后再说……

现代 Node / React 项目很容易直接和间接地依赖数百甚至数千个由开发者素不相识的人发布的包。正是这一点让<i>供应链攻击（supply chain attack）</i>成为可能：攻击者不直接攻击应用，而是攻陷它依赖的某个包，恶意代码随即进入每一个安装该依赖的项目。

常见的发生方式有几种：

- 维护者的 npm 账号被劫持（例如通过钓鱼邮件，或泄露的、未受保护的访问 token），一个本来可信的包被发布了恶意版本，
- 包的 <i>postinstall</i> 脚本或代码本身被改动，在 <i>npm install</i> 时悄悄窃取环境变量、token 或 SSH 密钥，
- 恶意包用一个与热门包极为相似的名字发布（<i>仿冒拼写，typosquatting</i>），指望开发者敲错命令而误装，
- 项目依赖一个无人维护的包，其所有权被转交给一个新的恶意维护者。

由于被攻陷依赖的代码以与应用其余部分相同的权限运行（安装时往往还带着开发者本机或 CI 流水线的权限），后果可能很严重：凭据被盗、生产构建被植入后门，或用户数据被窃取外传。

降低风险的几种实用办法：

- 在合理范围内让依赖数量尽量少；每多一个包就多一分攻击面。
- 提交锁文件（<i>package-lock.json</i>），在 CI / 生产环境中用 <i>npm ci</i> 而不是 <i>npm install</i>，这样使用的正是之前验证过的确切依赖版本及其完整性哈希。
- 定期运行 <i>npm audit</i>（或同类工具，例如 [Socket](https://socket.dev) 或 [Snyk](https://snyk.io)），并让 [Dependabot](https://docs.github.com/en/code-security/dependabot) 或 [Renovate](https://docs.renovatebot.com) 之类的工具在新版本发布时自动开 pull request。
- 添加全新依赖时格外小心：看它维护得是否活跃、有多少其他项目依赖它，以及包名是否正是你想要的那个。
- 对不完全信任的依赖，考虑禁止执行其安装脚本，例如用 <i>npm install --ignore-scripts</i>。
- 不要在某个包版本刚发布时就安装。大多数恶意版本在最初几小时或几天内就会被发现并下架，稍等一下就能过滤掉其中很大一部分。从 npm 11.10.0 版起，可以用 [min-release-age](https://docs.npmjs.com/cli/v11/using-npm/config/#min-release-age) 这个 <code>.npmrc</code> 设置（以天为单位）强制做到这一点，它让 npm 忽略任何发布时间还不够久的版本。

这些措施都无法让应用对供应链攻击免疫，但合在一起能显著缩短被攻陷的依赖在被发现前造成破坏的时间窗口。

OWASP 清单中提到的威胁之一是<i>身份认证失效（Broken Authentication）</i>以及相关的<i>访问控制失效（Broken Access Control）</i>。如果应用运行在对流量加密的 HTTPS 协议上，我们一直使用的基于 token 的认证是相当可靠的。实现访问控制时，应当记得例如不仅在浏览器里检查用户身份，也要在服务器上检查。只靠在浏览器代码中隐藏执行入口来阻止某些操作，是很糟糕的安全做法。

Mozilla 的 MDN 上有一份很好的[网站安全指南](https://developer.mozilla.org/en-US/docs/Learn/Server-side/First_steps/Website_security)，里面谈到了这个非常重要的话题：

![MDN 网站安全页面截图](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/7/34.png)

Express 的文档中有一节讲安全：[生产环境最佳实践：安全](https://expressjs.com/en/advanced/best-practice-security.html)，值得一读。还建议给后端加上一个叫 [Helmet](https://helmetjs.github.io/) 的库，它包含一组中间件，可以消除 Express 应用中的一些安全漏洞。

使用 ESlint 的 [security-plugin](https://github.com/nodesecurity/eslint-plugin-security) 也值得一做。

### 当前趋势

最后看一看一些明天的（其实今天已经有的）技术，以及 Web 开发的走向。

#### 带类型的 JavaScript

JavaScript 的[动态类型](https://developer.mozilla.org/en-US/docs/Glossary/Dynamic_typing)可能带来运行时才发现的隐蔽 bug。在第 5 部分我们提到过 [PropTypes](https://fullstackopen.com/en/part5/props_children_and_proptypes#prop-types)，它可以给组件 props 加运行时类型检查，但随着生态转向[静态类型检查](https://en.wikipedia.org/wiki/Type_system#Static_type_checking)，PropTypes 基本上已经不用了。

微软开发的 [TypeScript](https://www.typescriptlang.org/) 已经成为带类型 JavaScript 的事实标准。它在编译时而不是运行时捕获类型错误，提供出色的编辑器支持，现在大多数新的 React 项目都在用它。[第 9 部分](https://fullstackopen.com/en/part9)讲 TypeScript。

#### 服务端渲染与 React Server Components

React 组件不一定要在浏览器中运行，也可以在[服务器](https://react.dev/reference/react-dom/server)上渲染，服务器给客户端发送现成的 HTML，而不是一个需要 JavaScript 去填充的空白页。这种<i>服务端渲染（server-side rendering，SSR）</i>改善了感知加载时间，对搜索引擎优化（SEO）也很重要，因为搜索引擎爬虫无需执行 JavaScript 就能看到完整渲染的内容。

更新近、也更重要的进展是 [React Server Components](https://react.dev/blog/2023/03/22/react-labs-what-we-have-been-working-on-march-2023#react-server-components)（RSC），它在 React 18 中引入，如今已是 React 架构的核心部分。服务端组件（Server Component）只在服务器上运行，永远不会作为 JavaScript 发送到浏览器。它可以直接读取数据库或文件系统，让密钥不进入客户端打包产物，并把输出以流的方式发给浏览器。浏览器收到的是渲染好的数据，而不是可执行代码。用 <code>'use client'</code> 标注的<i>客户端组件（Client Component）</i>仍在浏览器中运行，照旧处理交互。在 RSC 应用中，大多数组件默认是服务端组件，只在需要用户交互的地方使用客户端组件。

[Next.js](https://nextjs.org/) 已经成为构建需要服务端行为的 React 应用的标准框架。它的 App Router（在 Next.js 13 引入）围绕 React Server Components 构建，提供基于文件的路由、嵌套布局、用于修改数据的 server action，以及对静态生成和增量静态再生成的内置支持。在 2026 年，凡是 SSR、SEO 或全栈能力重要的 React 项目，首选都是 Next.js。

#### 微服务架构

本课程对服务器端只触及了皮毛。我们的应用有一个<i>单体（monolithic）</i>后端，也就是一个自成整体、运行在单台服务器上的应用，只提供少数几个 API 接口地址。

随着应用变大，单体后端的做法在性能和可维护性上都开始出问题。

[微服务架构](https://martinfowler.com/articles/microservices.html)（microservices）是用许多相互独立的单独服务组成应用后端的方式，这些服务通过网络相互通信。单个微服务的目的是负责某一个特定的逻辑功能整体。在纯粹的微服务架构中，各服务不使用共享数据库。

例如 bloglist 应用可以由两个服务组成：一个处理用户，另一个负责博客。用户服务负责用户注册和身份认证，博客服务负责与博客相关的操作。

下图直观展示了基于微服务架构的应用与基于更传统单体结构的应用之间的结构差异：

![微服务与传统方式对比示意图](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/7/36.png)

前端（图中用方框圈出）的角色在两种模型中差别不大。微服务和前端之间常常有一个所谓的 [API 网关](http://microservices.io/patterns/apigateway)，它制造出一种更传统的「一切都在同一台服务器上」的 API 假象。[Netflix](https://medium.com/netflix-techblog/optimizing-the-netflix-api-5c9ac715cf19) 等公司就采用这类做法。

微服务架构是为互联网规模的大型应用的需要而出现和演进的。早在微服务这个词出现之前很久，亚马逊就开了这个风气。关键的起点是 2002 年亚马逊 CEO Jeff Bezos 发给全体员工的一封邮件：

> 从今往后，所有团队都要通过服务接口公开自己的数据和功能。
>
> 团队之间必须通过这些接口通信。
>
> 不允许任何其他形式的进程间通信：不许直接链接，不许直接读取另一个团队的数据存储，不许共享内存模型，不许任何后门。唯一允许的通信方式是经由网络调用服务接口。
>
> 用什么技术无所谓。
>
> 所有服务接口无一例外，必须从一开始就按可对外开放来设计。也就是说，团队必须规划和设计成能够把接口开放给外部世界的开发者。
>
> 没有例外。
>
> 不这么做的人会被解雇。谢谢，祝你今天愉快！

如今使用微服务的最大先行者之一是 [Netflix](https://www.infoq.com/presentations/netflix-chaos-microservices)。

微服务的使用热度稳步上升，成了当今某种[银弹](https://en.wikipedia.org/wiki/No_Silver_Bullet)，几乎什么问题都拿它当解决方案。然而应用微服务架构有若干挑战，先做传统的大一统后端、走[单体优先](https://martinfowler.com/bliki/MonolithFirst.html)的路线可能更合理。也可能[并非如此](https://martinfowler.com/articles/dont-start-monolith.html)。关于这个话题有各种不同的看法。两个链接都指向 Martin Fowler 的网站；可见即使是智者也不完全确定哪条正确的路更正确。

遗憾的是本课程无法深入探讨这个重要话题。哪怕只是粗略看一遍，也至少还需要 5 周。

#### 无服务器

2014 年底亚马逊发布 [lambda](https://aws.amazon.com/lambda/) 服务之后，Web 应用开发中开始出现一个新趋势：[无服务器（serverless）](https://serverless.com/)。

lambda 的要点（如今 Google 的 [Cloud functions](https://cloud.google.com/functions/) 和 [Azure 中的类似功能](https://azure.microsoft.com/en-us/services/functions/)也一样）在于它能<i>在云端执行单个函数</i>。以前云端最小的可执行单位是一个<i>进程</i>，例如运行 Node 后端的运行时环境。

例如用亚马逊的 [API gateway](https://aws.amazon.com/api-gateway/) 可以做出无服务器应用：对所定义 HTTP API 的请求直接由云函数给出响应。通常这些函数已经在用云服务数据库中存放的数据运作。

无服务器并不是说应用里没有服务器，而是关乎服务器如何定义。软件开发者可以把编程精力转到更高的抽象层级上，因为不再需要用代码定义 HTTP 请求的路由、数据库关系等，云基础设施提供了这一切。云函数也很适合构建扩展性好的系统，例如亚马逊的 Lambda 每秒可以执行海量云函数。这一切都由基础设施自动完成，无需启动新服务器等。

### 实用的库与延伸阅读

JavaScript 开发者社区产出了大量实用的库。从零开始写某个东西之前，总值得先看看是否已经有维护良好的方案。

开发移动应用时可以借助 [React Native](https://reactnative.dev/) 发挥你的 React 功底，这是课程[第 10 部分](https://fullstackopen.com/en/part10)的主题。

课程本身在第 7 部分之后还有内容：[第 8 部分](https://fullstackopen.com/en/part8)讲 GraphQL，[第 9 部分](https://fullstackopen.com/en/part9)讲 TypeScript，[第 10 部分](https://fullstackopen.com/en/part10)讲 React Native，[第 11 部分](https://fullstackopen.com/en/part11)讲 CI/CD，[第 12 部分](https://fullstackopen.com/en/part12)讲容器。完整的课程目录见[课程页面](https://fullstackopen.com/en/#course-contents)。

下面这些外部资源适合深入学习 React 模式、代码质量和更广阔的生态：

- [Patterns.dev](https://www.patterns.dev/) 深入介绍现代 React 和 JavaScript 模式。想要一份精选的 React 专属技巧合集，[React bits](https://vasanthk.gitbooks.io/react-bits/) 是个好搭档。
- [Overreacted](https://overreacted.io/) 是 React 核心团队早期成员之一 Dan Abramov 的博客。文章深入探讨 React 的设计决策和思维模型，即使是几年前的旧文也值得一读。
- [Kent C. Dodds](https://kentcdodds.com/blog) 就 React 最佳实践、测试和组件设计写了大量文章。尤其是他关于测试理念的文章，影响了社区看待前端测试的方式。
- [Tao of React](https://alexkondov.com/tao-of-react/) 是一份简短而观点鲜明的 React 应用结构指南，以务实的方式讲组件、状态、props 和项目布局。
- [Reactiflux](https://www.reactiflux.com/) 是 Discord 上一个大型 React 开发者社区，课程结束后是提问的好去处。很多开源库在那里设有自己的频道。
