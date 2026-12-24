> 来源：Full Stack Open 官方英文教材（© University of Helsinki，CC BY-NC-SA 3.0）。中文为海纳协会机器辅助翻译的非官方译文，仅抽查校对，按同一协议共享，仅供非商业学习；版权归原作者所有。

接下来，我们把[第 2 部分](https://fullstackopen.com/en/part2)做的前端和第 3a 部分构建的 Express 后端连接起来。

在第 2 部分中，前端从 http://localhost:3001/notes 上的 json-server 获取笔记。本部分构建的 Express 后端 URL 结构略有不同，笔记现在位于 http://localhost:3001/api/notes。我们把前端笔记应用 <i>src/services/notes.js</i> 中的 __baseUrl__ 属性改成这样：

```js
import axios from 'axios'
const baseUrl = 'http://localhost:3001/api/notes' //highlight-line

const getAll = () => {
  const request = axios.get(baseUrl)
  return request.then(response => response.data)
}

// ...

export default { getAll, create, update }
```

现在前端向 <http://localhost:3001/api/notes> 发送的 GET 请求由于某种原因不起作用：

![开发者工具中显示 GET 请求出错](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/3/3ae.png)

这是怎么回事？从浏览器和 Postman 访问后端明明一点问题都没有。

### 同源策略与 CORS

问题出在一个叫做_同源策略（same origin policy）_的东西上。URL 的源（origin）由协议（也叫 scheme）、主机名和端口的组合来确定。

```text
http://example.com:80/index.html
  
protocol: http
host: example.com
port: 80
```

当你访问一个网站（例如 <http://example.com>）时，浏览器向托管该网站（example.com）的服务器发出请求。服务器返回的响应是一个 HTML 文件，其中可能包含一个或多个对外部资源的引用，这些资源可能托管在 <i>example.com</i> 所在的同一台服务器上，也可能在别的网站上。浏览器在 HTML 源码中看到对某个 URL 的引用时，会发出请求。如果请求用的 URL 与获取该 HTML 源码时的 URL 一致，浏览器会毫无问题地处理响应。但如果获取资源所用的 URL 与 HTML 源码不同源（协议、主机、端口），浏览器就必须检查 _Access-Control-Allow-origin_ 响应头。如果它对 HTML 源码的 URL 包含 _*_，浏览器就处理该响应；否则浏览器拒绝处理并抛出错误。

<strong>同源策略</strong>是浏览器实现的一种安全机制，用来防止会话劫持以及其他安全漏洞。

为了让合法的跨源请求（请求不同源的 URL）成为可能，W3C 制定了一种叫做 <strong>CORS</strong>（跨源资源共享，Cross-Origin Resource Sharing）的机制。[维基百科](https://en.wikipedia.org/wiki/Cross-origin_resource_sharing)是这样说的：

> <i>跨源资源共享（CORS）是一种机制，它允许网页上的受限资源（例如字体）从提供第一个资源的域之外的另一个域请求。网页可以自由嵌入跨源的图片、样式表、脚本、iframe 和视频。某些「跨域」请求，尤其是 Ajax 请求，默认被同源安全策略禁止。</i>

问题在于，默认情况下，在浏览器中运行的应用的 JavaScript 代码只能与同一个[源](https://developer.mozilla.org/en-US/docs/Web/Security/Same-origin_policy)的服务器通信。我们的服务器在 localhost 的 3001 端口，前端在 localhost 的 5173 端口，所以它们不同源。

请记住，[同源策略](https://developer.mozilla.org/en-US/docs/Web/Security/Same-origin_policy)和 CORS 并不是 React 或 Node 特有的，它们是关于 Web 应用安全运行的通用原则。

我们可以用 Node 的 [cors](https://github.com/expressjs/cors) 中间件允许来自其他<i>源</i>的请求。

在后端仓库中，用下面的命令安装 <i>cors</i>

```bash
npm install cors
```

引入并使用这个中间件，允许来自所有源的请求：

```js
const cors = require('cors')

app.use(cors())
```

**注意：**启用 cors 时，应当考虑怎样配置它。就我们的应用而言，由于生产环境中后端不打算对公众可见，只对特定的源（例如前端）启用 cors 可能更合理。

现在前端的大部分功能都能用了！修改笔记重要性的功能后端还没有实现，所以前端里这个功能自然还不能用。以后再来修。

关于 CORS 的更多内容见 [Mozilla 的页面](https://developer.mozilla.org/en-US/docs/Web/HTTP/CORS)。

现在应用的配置是这样的：

![React 应用与浏览器的示意图](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/3/100_25.png)

在浏览器中运行的 React 应用现在从运行在 localhost:3001 的 node/express 服务器获取数据。

### 把应用发布到互联网

整个技术栈已经就绪，我们把应用搬到互联网上。

可以用来在互联网上托管应用的服务越来越多。PaaS（平台即服务，Platform as a Service）这类对开发者友好的服务会负责安装运行环境（例如 Node.js），还可能提供数据库等各种服务。

十年间 [Heroku](http://heroku.com) 一直是 PaaS 领域的霸主。可惜 Heroku 的免费套餐已于 2022 年 11 月 27 日终止。这对许多开发者尤其是学生来说很遗憾。如果你愿意花点钱，Heroku 仍然是很可行的选择。他们还有一个提供部分免费额度的[学生计划](https://www.heroku.com/students)。

这里介绍两个服务：[Fly.io](https://fly.io/) 和 [Render](https://render.com/)。Fly.io 作为服务灵活性更高，但最近也变成付费的了。Render 提供一些免费计算时间，所以如果想不花钱完成课程，请选 Render。某些情况下设置 Render 可能也更容易，因为 Render 不需要在你自己的机器上安装任何东西。

还有一些其他免费托管方案也很适合本课程，至少适用于第 11 部分（CI/CD）以外的所有部分，第 11 部分里可能有一道练习在其他平台上比较棘手。

有些课程参与者还用过以下服务：

- [Replit](https://replit.com)
- [Railway](https://railway.app)
- [CodeSandBox](https://codesandbox.io)

如果你知道好用又免费的 NodeJS 托管服务，请告诉我们！

无论用 Fly.io 还是 Render，都需要把后端 <i>index.js</i> 文件底部应用所用端口的定义改成这样：

```js
const PORT = process.env.PORT || 3001  // highlight-line
app.listen(PORT, () => {
  console.log(`Server running on port ${PORT}`)
})
```

现在我们使用[环境变量](https://en.wikipedia.org/wiki/Environment_variable) _PORT_ 中定义的端口；如果环境变量 _PORT_ 未定义，则使用 3001 端口。Fly.io 和 Render 都支持通过环境变量配置应用端口。

#### Fly.io

<i>注意，你可能需要向 Fly.io 提供信用卡号！</i>

如果决定使用 [Fly.io](https://fly.io/)，先按照[这份指南](https://fly.io/docs/hands-on/install-flyctl/)安装它的 flyctl 可执行程序。然后[创建一个 Fly.io 账号](https://fly.io/docs/hands-on/sign-up/)。

首先通过命令行用下面的命令[进行身份认证](https://fly.io/docs/hands-on/sign-in/)

```bash
fly auth login
```

注意，如果 _fly_ 命令在你的机器上不能用，可以试试较长的 _flyctl_。例如在 MacOS 上两种写法都可以。

<i>如果 flyctl 在你的机器上用不了，可以试试 Render（见下一节），它不需要在机器上安装任何东西。</i>

在应用根目录运行下面的命令来初始化应用

```bash
fly launch --no-deploy
```

给应用起个名字，或者让 Fly.io 自动生成一个。选择运行应用的区域。不要为应用创建 Postgres 数据库，也不要创建 Upstash Redis 数据库，因为用不到。

Fly.io 会在应用根目录创建 <i>fly.toml</i> 文件，可以在里面配置应用。要让应用正常运行起来，<i>可能</i>需要在配置中做一点小补充：

```bash
[build]

[env]
  PORT = "3001" # add this

[http_service]
  internal_port = 3001 # ensure that this is same as PORT
  force_https = true
  auto_stop_machines = true
  auto_start_machines = true
  min_machines_running = 0
  processes = ["app"]
```

现在我们在 [env] 部分定义了环境变量 PORT，让它取得应用应当在其上创建服务器的正确端口（在 [http_service] 部分定义）。

现在可以把应用部署到 Fly.io 服务器了。用下面的命令完成：

```bash
fly deploy
```

如果一切顺利，应用现在应该已经运行起来。可以用下面的命令在浏览器中打开它

```bash
fly apps open
```

一个特别重要的命令是 _fly logs_，它可以查看服务器日志。最好让日志一直开着看得见！

**注意：**Fly 可能为你的应用创建 2 台机器，如果这样，应用中的数据状态在不同请求之间就会不一致。也就是说，两台机器各有自己的 notes 变量，你 POST 到一台机器，下一次 GET 可能落到另一台。可以用命令「$ fly scale show」查看机器数量，如果 COUNT 大于 1，可以用命令「$ fly scale count 1」强制改为 1。机器数量也可以在控制面板上查看。

**注意：**在某些情况下（原因目前未知），运行 Fly.io 命令会出问题，尤其是在 Windows WSL（Windows Subsystem for Linux）上。如果下面的命令直接卡住

```bash
flyctl ping -o personal
```

说明你的电脑由于某种原因连不上 Fly.io。如果遇到这种情况，[这里](https://github.com/fullstack-hy2020/misc/blob/master/fly_io_problem.md)介绍了一种可能的解决办法。

如果下面命令的输出是这样的：

```bash
$ flyctl ping -o personal
35 bytes from fdaa:0:8a3d::3 (gateway), seq=0 time=65.1ms
35 bytes from fdaa:0:8a3d::3 (gateway), seq=1 time=28.5ms
35 bytes from fdaa:0:8a3d::3 (gateway), seq=2 time=29.3ms
...
```

那就说明连接没有问题！

每当应用有改动，都可以用下面的命令把新版本发布到生产环境

```bash
fly deploy
```

#### Render

<i>注意，你可能需要向 Render 提供信用卡号！</i>

下面假设你已经用 GitHub 账号[登录](https://dashboard.render.com/)。

登录后，创建一个新的「web service」：

![显示创建新 Web Service 选项的图片](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/3/r1.png)

然后把应用仓库连接到 Render：

![显示 Render 上应用仓库的图片](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/3/r2.png)

连接似乎要求应用仓库是公开的。

接下来定义基本配置。如果应用<i>不</i>在仓库根目录，就需要给 <i>Root directory</i> 填上合适的值：

![显示 Root Directory 字段为可选项的图片](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/3/r3.png)

之后应用就在 Render 上启动了。控制面板会显示应用状态和应用运行的 URL：

![图片左上角显示应用状态和 URL](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/3/r4.png)

根据[文档](https://render.com/docs/deploys)，每次向 GitHub 提交 commit 应该都会重新部署应用。由于某种原因，这并不总是生效。

好在也可以手动重新部署应用：

![菜单中高亮显示部署最新 commit 的选项](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/3/r5.png)

另外，应用日志可以在控制面板中查看：

![图片左侧高亮 logs 标签页，右侧是应用日志](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/3/r7.png)

从日志中可以看到应用在 10000 端口启动。应用代码通过环境变量 PORT 获得正确的端口，所以后端的 <i>index.js</i> 文件务必已经改成下面这样：

```js
const PORT = process.env.PORT || 3001  // highlight-line
app.listen(PORT, () => {
  console.log(`Server running on port ${PORT}`)
})
```

### 前端生产构建

到目前为止，我们一直在<i>开发模式</i>下运行 React 代码。开发模式下，应用会配置成给出清晰的错误信息、代码一改立即在浏览器中渲染等等。

部署应用时，必须创建一个[生产构建](https://vitejs.dev/guide/build.html)，也就是针对生产环境优化过的应用版本。

用 Vite 创建的应用，可以用命令 [npm run build](https://vitejs.dev/guide/build.html) 做生产构建。

我们在[第 2 部分](https://fullstackopen.com/en/part2)开发的<i>笔记前端项目的根目录</i>中运行这条命令。

它会创建一个名为 <i>dist</i> 的目录，里面包含应用唯一的 HTML 文件（<i>index.html</i>）和目录 <i>assets</i>。应用 JavaScript 代码的[压缩（minified）](<https://en.wikipedia.org/wiki/Minification_(programming)>)版本会生成在 <i>dist</i> 目录中。虽然应用代码分散在多个文件里，所有 JavaScript 都会被压缩成一个文件。应用所有依赖的全部代码也会压缩进这同一个文件。

压缩后的代码可读性很差。代码开头是这样的：

```js
!function(e){function r(r){for(var n,f,i=r[0],l=r[1],a=r[2],c=0,s=[];c<i.length;c++)f=i[c],o[f]&&s.push(o[f][0]),o[f]=0;for(n in l)Object.prototype.hasOwnProperty.call(l,n)&&(e[n]=l[n]);for(p&&p(r);s.length;)s.shift()();return u.push.apply(u,a||[]),t()}function t(){for(var e,r=0;r<u.length;r++){for(var t=u[r],n=!0,i=1;i<t.length;i++){var l=t[i];0!==o[l]&&(n=!1)}n&&(u.splice(r--,1),e=f(f.s=t[0]))}return e}var n={},o={2:0},u=[];function f(r){if(n[r])return n[r].exports;var t=n[r]={i:r,l:!1,exports:{}};return e[r].call(t.exports,t,t.exports,f),t.l=!0,t.exports}f.m=e,f.c=n,f.d=function(e,r,t){f.o(e,r)||Object.defineProperty(e,r,{enumerable:!0,get:t})},f.r=function(e){"undefined"!==typeof Symbol&&Symbol.toStringTag&&Object.defineProperty(e,Symbol.toStringTag,{value:"Module"})
```

### 由后端提供静态文件

部署前端的一种办法是：把生产构建（<i>dist</i> 目录）复制到后端目录的根目录下，并配置后端把前端的<i>主页面</i>（文件 <i>dist/index.html</i>）作为自己的主页面显示。

首先把前端的生产构建复制到后端根目录。在 Mac 或 Linux 电脑上，可以在前端目录中用下面的命令复制

```bash
cp -r dist ../backend
```

如果用的是 Windows 电脑，可以改用 [copy](https://www.windows-commandline.com/windows-copy-command-syntax-examples/) 或 [xcopy](https://www.windows-commandline.com/xcopy-command-syntax-examples/) 命令。否则直接复制粘贴即可。

现在后端目录应该是这样的：

![bash 中执行 ls 显示 dist 目录的截图](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/3/27v.png)

要让 Express 显示<i>静态内容</i>，即页面 <i>index.html</i> 以及它获取的 JavaScript 等，需要用到 Express 内置的一个叫做 [static](http://expressjs.com/en/starter/static-files.html) 的中间件。

当我们在中间件声明中加上下面这行时

```js
app.use(express.static('dist'))
```

每当 Express 收到 HTTP GET 请求，它会先检查 <i>dist</i> 目录中是否有与请求地址对应的文件。如果找到对应的文件，Express 就返回它。

现在，向 <i>www.serversaddress.com/index.html</i> 或 <i>www.serversaddress.com</i> 发送的 HTTP GET 请求会显示 React 前端；向 <i>www.serversaddress.com/api/notes</i> 发送的 GET 请求则由后端代码处理。

在我们的情况下，前端和后端位于同一个地址，所以可以把 _baseUrl_ 声明为[相对](https://www.w3.org/TR/WD-html40-970917/htmlweb.html#h-5.1.2) URL，也就是省掉声明服务器的部分。

```js
import axios from 'axios'
const baseUrl = '/api/notes' // highlight-line

const getAll = () => {
  const request = axios.get(baseUrl)
  return request.then(response => response.data)
}

// ...
```

改完之后，必须重新做一次前端生产构建，并复制到后端根目录。

现在可以从<i>后端</i>地址 <http://localhost:3001> 使用这个应用了：

![localhost:3001 上的笔记应用](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/3/28new.png)

现在我们的应用工作方式和第 0 部分学过的[单页应用](https://fullstackopen.com/en/part0/fundamentals_of_web_apps#single-page-app)示例完全一样。

当浏览器访问地址 <http://localhost:3001> 时，服务器返回 <i>dist</i> 目录中的 <i>index.html</i> 文件。文件内容如下：

```html
<!doctype html>
<html lang="en">
  <head>
    <meta charset="UTF-8" />
    <link rel="icon" type="image/svg+xml" href="/vite.svg" />
    <meta name="viewport" content="width=device-width, initial-scale=1.0" />
    <title>Vite + React</title>
    <script type="module" crossorigin src="/assets/index-5f6faa37.js"></script>
    <link rel="stylesheet" href="/assets/index-198af077.css">
  </head>
  <body>
    <div id="root"></div>
    
  </body>
</html>

```

该文件包含指令：获取定义应用样式的 CSS 样式表，以及一个 <i>script</i> 标签，让浏览器获取应用的 JavaScript 代码，也就是真正的 React 应用。

React 代码从服务器地址 <http://localhost:3001/api/notes> 获取笔记并渲染到屏幕上。在开发者控制台的 <i>Network</i> 标签页中可以看到服务器和浏览器之间的通信：

![后端上笔记应用的 Network 标签页](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/3/29new.png)

为产品部署准备好的配置如下：

![可部署的 React 应用示意图](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/3/101.png)

和在开发环境中运行应用不同，现在一切都在运行于 localhost:3001 的同一个 node/express 后端里。浏览器访问页面时，渲染文件 <i>index.html</i>，它让浏览器去获取生产版本的 React 应用。React 应用开始运行后，从地址 localhost:3001/api/notes 获取 json 数据。

### 把整个应用发布到互联网

确认应用的生产版本在本地能正常工作后，就可以把整个应用搬到选定的托管服务上了。

<strong>如果使用 Fly.io</strong>，用下面的命令重新部署

```bash
fly deploy
```

<strong>注意：</strong>项目目录中的 _.dockerignore_ 文件列出了部署时不上传的文件。dist 目录可能默认就在其中。如果是这样，请从 .dockerignore 文件中删掉对它的引用，保证应用能正确部署。

<strong>如果使用 Render</strong>，提交改动（commit），并再次把代码推送到 GitHub。确认后端的 git 没有忽略 <i>dist</i> 目录。推送到 GitHub <i>可能</i>就够了。如果自动部署不起作用，在 Render 控制面板中选择「manual deploy」。

应用运行得很完美，只是我们还没有在后端添加修改笔记重要性的功能。

![笔记应用截图](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/3/30new.png)

<i>**注意：**修改重要性的功能目前还**不能**用，因为后端还没有实现它。</i>

我们的应用把笔记保存在一个变量里。如果应用崩溃或重启，所有数据都会消失。

应用需要一个数据库。在引入数据库之前，先过几件事。

现在的配置如下：

![部署在 fly.io 上的 React 应用示意图](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/3/102.png)

node/express 后端现在位于 Fly.io/Render 服务器上。访问根地址时，浏览器加载并执行 React 应用，该应用从 Fly.io/Render 服务器获取 json 数据。

### 简化前端部署

为了不用额外手工操作就能生成前端的新生产构建，我们在后端仓库的 <i>package.json</i> 中添加一些 npm 脚本。

#### Fly.io 脚本

脚本是这样的：

```json
{
  "scripts": {
    // ...
    "build:ui": "rm -rf dist && cd ../notes-frontend/ && npm run build && cp -r dist ../notes-backend",
    "deploy": "fly deploy",
    "deploy:full": "npm run build:ui && npm run deploy",    
    "logs:prod": "fly logs"
  }
}
```

脚本 _npm run build:ui_ 构建前端，并把生产版本复制到后端仓库下。脚本 _npm run deploy_ 把当前后端发布到 Fly.io。

_npm run deploy:full_ 把这两个脚本组合起来，即 _npm run build:ui_ 和 _npm run deploy_。

另外还有脚本 _npm run logs:prod_，用来查看 Fly.io 日志。

注意，脚本 <i>build:ui</i> 中的目录路径取决于前端和后端目录在文件系统中的位置。

##### Windows 用户注意

注意，`build:ui` 中的标准 shell 命令在 Windows 上无法直接使用。Windows 的 Powershell 工作方式不同，这种情况下脚本可以写成

```json
"build:ui": "@powershell Remove-Item -Recurse -Force dist && cd ../frontend && npm run build && @powershell Copy-Item dist -Recurse ../backend",
```

如果脚本在 Windows 上不起作用，请确认你用的是 Powershell 而不是命令提示符。如果安装了 Git Bash 或其他类 Linux 终端，在 Windows 上或许也能运行类 Linux 命令。

#### Render

注意：尝试把后端部署到 Render 时，请确保后端有一个单独的仓库，并通过 Render 部署这个 github 仓库。试图通过 Fullstackopen 仓库部署常常会抛出「ERR path ....package.json」。

使用 Render 时，脚本如下

```json
{
  "scripts": {
    //...
    "build:ui": "rm -rf dist && cd ../frontend && npm run build && cp -r dist ../backend",
    "deploy:full": "npm run build:ui && git add . && git commit -m uibuild && git push"
  }
}
```

脚本 _npm run build:ui_ 构建前端，并把生产版本复制到后端仓库下。_npm run deploy:full_ 还包含更新后端仓库所需的 <i>git</i> 命令。

注意，脚本 <i>build:ui</i> 中的目录路径取决于前端和后端目录在文件系统中的位置。

>**注意**  在 Windows 上，npm 脚本默认在 cmd.exe 这个 shell 中执行，它不支持 bash 命令。要让上面的 bash 命令能用，可以把默认 shell 改成 Bash（默认的 Git for Windows 安装中），方法如下：

```md
npm config set script-shell "C:\\Program Files\\git\\bin\\bash.exe"
```

另一个选择是使用 [shx](https://www.npmjs.com/package/shx)。

### 代理

前端的改动导致它在开发模式下（用命令 _npm run dev_ 启动时）不能用了，因为与后端的连接不通。

![开发者工具 Network 中获取笔记返回 404](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/3/32new.png)

原因是后端地址改成了相对 URL：

```js
const baseUrl = '/api/notes'
```

由于开发模式下前端位于地址 <i>localhost:5173</i>，发给后端的请求就发到了错误的地址 <i>localhost:5173/api/notes</i>。后端在 <i>localhost:3001</i>。

如果项目是用 Vite 创建的，这个问题很容易解决。只需在前端目录的 <i>vite.config.js</i> 文件中加上下面的声明就够了。

```js
import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'

// https://vitejs.dev/config/
export default defineConfig({
  plugins: [react()],
  // highlight-start
  server: {
    proxy: {
      '/api': {
        target: 'http://localhost:3001',
        changeOrigin: true,
      },
    }
  },
  // highlight-end
})

```

重启后，React 开发环境会充当[代理](https://vitejs.dev/config/server-options.html#server-proxy)。如果 React 代码向以 <i>http://localhost:5173/api</i> 开头的路径发送 HTTP 请求，请求会被转发到位于 <i>http://localhost:3001</i> 的服务器。发往其他路径的请求由开发服务器照常处理。

现在前端也能正常工作了。它与服务器配合，在开发模式和生产模式下都能运行。由于从前端的角度看，所有请求都发往 http://localhost:5173 这一个源，后端就不再需要 cors 中间件了。因此可以从后端的 <i>index.js</i> 文件中删掉对 cors 库的引用，并从项目依赖中移除 <i>cors</i>：

```bash
npm remove cors
```

现在我们已经成功把整个应用部署到了互联网上。实现部署还有很多其他方式。例如，某些场合把前端代码作为单独的应用部署可能更合理，因为这样便于实现自动化的[部署流水线](https://martinfowler.com/bliki/DeploymentPipeline.html)。部署流水线是指一种自动化、受控的方式，让代码从开发者的机器经过各种测试和质量控制阶段进入生产环境。课程[第 11 部分](https://fullstackopen.com/en/part11)会讲这个主题。

当前的后端代码见 [Github](https://github.com/fullstack-hy2020/part3-notes-backend/tree/part3-3) 的 <i>part3-3</i> 分支。前端代码的改动在[前端仓库](https://github.com/fullstack-hy2020/part2-notes-frontend/tree/part3-1)的 <i>part3-1</i> 分支中。

<div class="tasks">

### 练习 3.9.-3.11

下面的练习不需要写很多代码。但它们可能有难度，因为你必须确切理解什么事发生在哪里，而且配置必须丝毫不差。

#### 3.9 电话簿后端，第 9 步

让后端与上一部分练习中的电话簿前端配合工作。先不要实现修改电话号码的功能，那会在练习 3.17 中实现。

你大概需要对前端做一些小改动，至少要改指向后端的 URL。记得让浏览器的开发者控制台保持打开。如果有 HTTP 请求失败，应该在 <i>Network</i> 标签页中查看发生了什么。同时也要留意后端的控制台。如果你没有做前面那道练习，那么值得在处理 POST 请求的事件处理函数里把请求数据或 <i>request.body</i> 打印到控制台。

#### 3.10 电话簿后端，第 10 步

把后端部署到互联网上，例如 Fly.io 或 Render。如果用 Fly.io，命令应在后端根目录运行（即后端 package.json 所在的目录）。

**专业提示：**把应用部署到互联网后，至少在开始阶段，值得**时时刻刻**盯着应用的日志。

用浏览器和 Postman 或 VS Code REST client 测试部署好的后端，确保它正常工作。

在仓库根目录创建 README.md，并在里面加上你在线应用的链接。

#### 3.11 全栈电话簿

生成前端的生产构建，用本部分介绍的方法把它加到互联网上的应用中。

另外，确保前端在本地仍然能工作（用命令 _npm run dev_ 启动的开发模式下）。

如果使用 Render，确保后端的 git 没有忽略 <i>dist</i> 目录。

**注意：**在本部分的任何阶段都**不要**直接部署前端。整个部分自始至终只部署后端仓库。前端生产构建添加到后端仓库中，由后端按[由后端提供静态文件](https://fullstackopen.com/en/part3/deploying_app_to_internet#serving-static-files-from-the-backend)一节描述的方式提供。

</div>
