> 来源：Full Stack Open 官方英文教材（© University of Helsinki，CC BY-NC-SA 3.0）。中文为海纳协会机器辅助翻译的非官方译文，仅抽查校对，按同一协议共享，仅供非商业学习；版权归原作者所有。

到目前为止，我们一直只在做「前端」，也就是客户端（浏览器）的功能。本课程[第 3 部分](https://fullstackopen.com/en/part3)会开始做「后端」，即服务器端的功能。不过现在我们要朝这个方向先迈一步，了解浏览器中执行的代码是怎样与后端通信的。

我们用一个专为开发阶段准备的工具 [JSON Server](https://github.com/typicode/json-server) 来充当服务器。

在之前的 <i>notes</i> 项目根目录下创建名为 <i>db.json</i> 的文件，内容如下：

```json
{
  "notes": [
    {
      "id": "1",
      "content": "HTML is easy",
      "important": true
    },
    {
      "id": "2",
      "content": "Browser can execute only JavaScript",
      "important": false
    },
    {
      "id": "3",
      "content": "GET and POST are the most important methods of HTTP protocol",
      "important": true
    }
  ]
}
```

不用单独安装，在应用根目录运行下面这条 _npx_ 命令就能启动 JSON Server：

```js
npx json-server --port 3001 db.json
```

JSON Server 默认运行在 3000 端口，这里我们改用 3001 端口。在浏览器中访问 <http://localhost:3001/notes>，可以看到 JSON Server 以 JSON 格式返回了我们刚才写进文件的笔记：

![在浏览器中访问 localhost:3001/notes 看到的 JSON 格式笔记](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/2/14new.png)

如果你的浏览器不能格式化显示 JSON 数据，可以装一个合适的插件，例如 [JSONView](https://chromewebstore.google.com/detail/gmegofmjomhknnokphhckolhcffdaihd)，会方便很多。

接下来的目标是把笔记保存到服务器上，这里就是保存到 json-server。React 代码从服务器获取笔记并渲染到屏幕上。每当应用里添加了新笔记，React 代码也会把它发给服务器，让新笔记保存在「记忆」中。

json-server 把所有数据存放在服务器上的 <i>db.json</i> 文件里。现实中数据会存放在某种数据库里。不过 json-server 是个很方便的工具，让我们在开发阶段不用写任何服务器端代码就能用上服务器端功能。

本课程[第 3 部分](https://fullstackopen.com/en/part3)会更详细地介绍实现服务器端功能的原理。

### 浏览器作为运行环境

第一个任务是把 <http://localhost:3001/notes> 上已有的笔记获取到我们的 React 应用里。

在第 0 部分的[示例项目](https://fullstackopen.com/en/part0/fundamentals_of_web_apps#running-application-logic-on-the-browser)中，我们已经学过一种用 JavaScript 从服务器获取数据的方法。示例代码用 [XMLHttpRequest](https://developer.mozilla.org/en-US/docs/Web/API/XMLHttpRequest) 获取数据，也就是通过 XHR 对象发出 HTTP 请求。这项技术 1999 年问世，如今所有浏览器早已支持。

现在已经不推荐使用 XHR 了，浏览器普遍支持 [fetch](https://developer.mozilla.org/en-US/docs/Web/API/WindowOrWorkerGlobalScope/fetch) 方法。它基于所谓的 [Promise](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference/Global_Objects/Promise)，而不是 XHR 使用的事件驱动模型。

回顾一下第 0 部分（没有迫切理由的话，要<i>记得别去用它</i>），用 XHR 获取数据是这样写的：

```js
const xhttp = new XMLHttpRequest()

xhttp.onreadystatechange = function() {
  if (this.readyState == 4 && this.status == 200) {
    const data = JSON.parse(this.responseText)
    // handle the response that is saved in variable data
  }
}

xhttp.open('GET', '/data.json', true)
xhttp.send()
```

一开始，我们给代表 HTTP 请求的 <em>xhttp</em> 对象注册了一个<i>事件处理函数</i>，每当 <em>xhttp</em> 对象的状态发生变化，JavaScript 运行时就会调用它。如果状态变化意味着请求的响应已经到达，就对数据做相应处理。

值得注意的是，事件处理函数里的代码是在请求发往服务器之前定义的。尽管如此，它里面的代码要到之后某个时刻才执行。所以代码并不是「从上到下」同步执行的，而是<i>异步</i>执行的。JavaScript 会在某个时刻调用为该请求注册的事件处理函数。

而在 Java 编程中常见的同步请求方式，执行起来是下面这样（注意，这并不是真能运行的 Java 代码）：

```java
HTTPRequest request = new HTTPRequest();

String url = "https://studies.cs.helsinki.fi/exampleapp/data.json";
List<Note> notes = request.get(url);

notes.forEach(m => {
  System.out.println(m.content);
});
```

在 Java 里，代码逐行执行，遇到 HTTP 请求会停下来等待，也就是等 _request.get(...)_ 命令执行完。命令返回的数据（这里是笔记）随后存进变量，然后我们按需要处理这些数据。

JavaScript 引擎（或者说运行环境）则遵循[异步模型](https://developer.mozilla.org/en-US/docs/Web/JavaScript/EventLoop)。原则上，这要求所有 [IO 操作](https://en.wikipedia.org/wiki/Input/output)（有少数例外）都以非阻塞方式执行。也就是说，调用 IO 函数之后，代码立刻继续往下执行，不等它返回。

异步操作完成后，更准确地说是在它完成后的某个时刻，JavaScript 引擎会调用为该操作注册的事件处理函数。

目前 JavaScript 引擎是<i>单线程的</i>，也就是说无法并行执行代码。因此实践中必须用非阻塞模型来执行 IO 操作。否则，比如在从服务器获取数据时，浏览器就会「卡死」。

JavaScript 引擎是单线程的，带来的一个后果是：如果代码执行很久，浏览器在执行期间就会失去响应。假如在 <i>App</i> 组件开头加上下面的代码：

```js
const App = (props) => {
  const [notes, setNotes] = useState(props.notes)
  const [newNote, setNewNote] = useState('')
  const [showAll, setShowAll] = useState(true)

  // highlight-start
  setTimeout(() => {
    console.log('loop..')
    let i = 0
    while (i < 99999999999) {
      i++
    }
    console.log('end')
  }, 5000)
  // highlight-end

  // ...
}
```

前五秒一切正常。当作为 <em>setTimeout</em> 参数的那个函数执行时，在这个长循环期间浏览器页面会失去响应。页面彻底卡住，按钮点不动，其他功能也用不了。

要让浏览器保持<i>响应</i>，也就是能够足够快地持续回应用户操作，代码逻辑就要做到没有任何单次计算耗时过长。

网上有大量关于这个主题的资料。其中讲得特别清楚的是 Philip Roberts 的主题演讲 [What the heck is the event loop anyway?](https://www.youtube.com/watch?v=8aGhZQkoFbQ)

在如今的浏览器里，借助所谓的 [Web Worker](https://developer.mozilla.org/en-US/docs/Web/API/Web_Workers_API/Using_web_workers) 可以运行并行代码。不过单个浏览器窗口的事件循环仍然只由[一个线程](https://medium.com/techtrument/multithreading-javascript-46156179cf9a)处理。

### npm

回到从服务器获取数据这个话题。

我们可以用前面提到的基于 Promise 的 [fetch](https://developer.mozilla.org/en-US/docs/Web/API/WindowOrWorkerGlobalScope/fetch) 函数从服务器拉取数据。fetch 是很好的工具，它已经标准化，所有现代浏览器都支持（IE 除外）。

不过，浏览器和服务器之间的通信，我们将改用 [axios](https://github.com/axios/axios) 库。它的功能和 fetch 类似，但用起来稍微舒服一些。用 Axios 的另一个好理由是，它能帮我们熟悉怎样给 React 项目添加外部库，也就是 <i>npm 包</i>。

如今几乎所有 JavaScript 项目都是用 node 包管理器（即 [npm](https://docs.npmjs.com/about-npm)）定义的。用 Vite 创建的项目也遵循 npm 的格式。项目使用 npm 的明显标志，就是根目录下的 <i>package.json</i> 文件：

```json
{
  "name": "part2-notes-frontend",
  "private": true,
  "version": "0.0.0",
  "type": "module",
  "scripts": {
    "dev": "vite",
    "build": "vite build",
    "lint": "eslint .",
    "preview": "vite preview"
  },
  "dependencies": {
    "react": "^18.3.1",
    "react-dom": "^18.3.1"
  },
  "devDependencies": {
    "@eslint/js": "^9.17.0",
    "@types/react": "^18.3.18",
    "@types/react-dom": "^18.3.5",
    "@vitejs/plugin-react": "^4.3.4",
    "eslint": "^9.17.0",
    "eslint-plugin-react": "^7.37.2",
    "eslint-plugin-react-hooks": "^5.0.0",
    "eslint-plugin-react-refresh": "^0.4.16",
    "globals": "^15.14.0",
    "vite": "^6.0.5"
  }
}
```

现在我们最关心的是 <i>dependencies</i> 部分，它定义了项目有哪些<i>依赖</i>，也就是外部库。

现在我们想使用 axios。理论上可以直接在 <i>package.json</i> 文件里声明这个库，但更好的做法是从命令行安装。

```js
npm install axios
```

**注意：_npm_ 命令应当总是在项目根目录运行**，也就是能找到 <i>package.json</i> 文件的地方。

现在 Axios 已经和其他依赖列在一起了：

```json
{
  "name": "part2-notes-frontend",
  "private": true,
  "version": "0.0.0",
  "type": "module",
  "scripts": {
    "dev": "vite",
    "build": "vite build",
    "lint": "eslint .",
    "preview": "vite preview"
  },
  "dependencies": {
    "axios": "^1.7.9", // highlight-line
    "react": "^18.3.1",
    "react-dom": "^18.3.1"
  },
  // ...
}
```

除了把 axios 加进依赖列表，<em>npm install</em> 命令还<i>下载</i>了库的代码。和其他依赖一样，代码位于根目录的 <i>node\_modules</i> 目录中。你可能已经发现，<i>node\_modules</i> 里有不少有意思的东西。

再加一个包。执行下面的命令，把 <i>json-server</i> 安装为开发依赖（只在开发时使用）：

```js
npm install json-server --save-dev
```

并在 <i>package.json</i> 文件的 <i>scripts</i> 部分做一点小补充：

```json
{
  // ... 
  "scripts": {
    "dev": "vite",
    "build": "vite build",
    "lint": "eslint .",
    "preview": "vite preview",
    "server": "json-server -p 3001 db.json" // highlight-line
  },
}
```

现在可以方便地在项目根目录用一条不带参数定义的命令启动 json-server：

```js
npm run server
```

[课程第 3 部分](https://fullstackopen.com/en/part3)会让我们更熟悉 _npm_ 工具。

**注意** 启动新的 json-server 之前，必须先终止之前启动的那个，否则会出问题：

![无法绑定 3001 端口的错误](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/2/15b.png)

错误信息里的红字告诉我们问题所在：

<i>Cannot bind to port 3001. Please specify another port number either through --port argument or through the json-server.json configuration file</i>

可以看到，应用无法绑定到这个[端口](https://en.wikipedia.org/wiki/Port_(computer_networking))。原因是 3001 端口已经被之前启动的 json-server 占用了。

_npm install_ 命令我们用了两次，但略有不同：

```js
npm install axios
npm install json-server --save-dev
```

两者的参数有细微差别。<i>axios</i> 安装为应用的运行时依赖，因为程序运行需要这个库。而 <i>json-server</i> 安装为开发依赖（_--save-dev_），因为程序本身并不需要它，它只是在软件开发时提供帮助。课程下一部分会进一步介绍不同种类的依赖。

### Axios 与 Promise

现在可以使用 Axios 了。下文默认 json-server 运行在 3001 端口。

注意：要同时运行 json-server 和 React 应用，可能需要开两个终端窗口，一个让 json-server 保持运行，另一个运行 React 应用。

这个库的引入方式和其他库一样，即使用相应的 <em>import</em> 语句。

在文件 <i>main.jsx</i> 中添加以下内容：

```js
import axios from 'axios'

const promise = axios.get('http://localhost:3001/notes')
console.log(promise)

const promise2 = axios.get('http://localhost:3001/foobar')
console.log(promise2)
```

在浏览器中打开 <http://localhost:5173/>，控制台应该打印出这些内容

![控制台中打印出的 Promise](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/2/16new.png)

Axios 的 _get_ 方法返回一个 [Promise](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Guide/Using_promises)。

Mozilla 网站上的文档对 Promise 是这样说的：

> <i>Promise 是一个对象，代表一次异步操作最终的完成或失败。</i>

换句话说，Promise 是代表异步操作的对象。它有三种不同的状态：

- Promise 处于<i>待定（pending）</i>状态：对应的异步操作还没结束，最终的值还拿不到。
- Promise <i>已兑现（fulfilled）</i>：操作已经完成，最终的值可用，通常代表操作成功。
- Promise <i>已拒绝（rejected）</i>：某个错误导致无法得到最终的值，通常代表操作失败。

关于 Promise 还有很多细节，但目前理解这三种状态就够了。想深入了解可以读 [Mozilla 的文档](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference/Global_Objects/Promise)。

示例中的第一个 Promise <i>已兑现</i>，代表 _axios.get('http://localhost:3001/notes')_ 请求成功。第二个 Promise 则<i>已拒绝</i>，控制台告诉了我们原因：看起来是向一个不存在的地址发了 HTTP GET 请求。

当我们想访问 Promise 所代表的操作结果时（迟早会需要），必须给 Promise 注册一个事件处理函数。这通过 <em>then</em> 方法完成：

```js
const promise = axios.get('http://localhost:3001/notes')

promise.then(response => {
  console.log(response)
})
```

控制台打印出以下内容：

![控制台打印出的 JSON 对象数据](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/2/17new.png)

JavaScript 运行环境调用通过 <em>then</em> 方法注册的回调函数，并把一个 <em>response</em> 对象作为参数传给它。<em>response</em> 对象包含与 HTTP GET 请求的响应相关的全部重要数据，包括返回的<i>数据</i>、<i>状态码</i>和<i>响应头</i>。

通常没必要把 Promise 对象存进变量，常见写法是把 <em>then</em> 方法调用直接链在 axios 方法调用后面：

```js
axios.get('http://localhost:3001/notes').then(response => {
  const notes = response.data
  console.log(notes)
})
```

现在回调函数取出响应中的数据，存进变量，再把笔记打印到控制台。

<i>链式</i>方法调用更易读的排版方式是每个调用单独占一行：

```js
axios
  .get('http://localhost:3001/notes')
  .then(response => {
    const notes = response.data
    console.log(notes)
  })
```

服务器返回的数据是纯文本，基本上就是一个很长的字符串。axios 库仍然能把它解析成 JavaScript 数组，因为服务器通过 <i>content-type</i> 响应头指明了数据格式是 <i>application/json; charset=utf-8</i>（见上一张图）。

终于可以开始使用从服务器获取的数据了。

我们试着从本地服务器请求笔记并渲染出来，最开始先把它们交给 App 组件渲染。请注意，这种做法有很多问题，因为只有成功拿到响应后才会渲染整个 <i>App</i> 组件：

```js
import ReactDOM from 'react-dom/client'
import axios from 'axios'
import App from './App'

axios.get('http://localhost:3001/notes').then(response => {
  const notes = response.data
  ReactDOM.createRoot(document.getElementById('root')).render(<App notes={notes} />)
})
```

这种方法在某些场合可以接受，但多少有些问题。我们还是把数据获取移到 <i>App</i> 组件里。

不过有一点并非一目了然：<em>axios.get</em> 命令应该放在组件的什么位置。

### Effect Hook

我们已经用过随 React [16.8.0](https://www.npmjs.com/package/react/v/16.8.0) 版本引入的 [State Hook](https://react.dev/learn/state-a-components-memory)，它为以函数形式定义的 React 组件（即所谓的<i>函数组件</i>）提供 state。16.8.0 版本还引入了一个新特性：[Effect Hook](https://react.dev/reference/react/hooks#effect-hooks)。官方文档是这样说的：

> <i>Effect 让组件能够连接到外部系统并与之同步。</i>
> <i>这包括处理网络、浏览器 DOM、动画、用其他 UI 库编写的小部件以及其他非 React 代码。</i>

因此，从服务器获取数据时，Effect Hook 正是合适的工具。

我们把 <i>main.jsx</i> 里获取数据的代码删掉。既然要从服务器取笔记，就不需要再通过 props 把数据传给 <i>App</i> 组件了。<i>main.jsx</i> 可以简化为：

```js
import ReactDOM from "react-dom/client";
import App from "./App";

ReactDOM.createRoot(document.getElementById("root")).render(<App />);
```

<i>App</i> 组件改成这样：

```js
import { useState, useEffect } from 'react' // highlight-line
import axios from 'axios' // highlight-line
import Note from './components/Note'

const App = () => { // highlight-line
  const [notes, setNotes] = useState([]) // highlight-line
  const [newNote, setNewNote] = useState('')
  const [showAll, setShowAll] = useState(true)

// highlight-start
  useEffect(() => {
    console.log('effect')
    axios
      .get('http://localhost:3001/notes')
      .then(response => {
        console.log('promise fulfilled')
        setNotes(response.data)
      })
  }, [])

  console.log('render', notes.length, 'notes')
// highlight-end

  // ...
}
```

我们还添加了几条打印语句，帮助看清执行过程。

控制台打印出：

```
render 0 notes
effect
promise fulfilled
render 3 notes
```

首先，定义组件的函数体执行，组件第一次渲染。此时打印出 <i>render 0 notes</i>，说明还没从服务器取到数据。

下面这个函数（用 React 的说法叫 effect，即副作用函数）：

```js
() => {
  console.log('effect')
  axios
    .get('http://localhost:3001/notes')
    .then(response => {
      console.log('promise fulfilled')
      setNotes(response.data)
    })
}
```

会在渲染之后立刻执行。执行它时控制台打印出 <i>effect</i>，命令 <em>axios.get</em> 开始从服务器获取数据，并把下面这个函数注册为该操作的<i>事件处理函数</i>：

```js
response => {
  console.log('promise fulfilled')
  setNotes(response.data)
})
```

数据从服务器到达时，JavaScript 运行时调用这个注册好的事件处理函数。它向控制台打印 <i>promise fulfilled</i>，并用 <em>setNotes(response.data)</em> 把从服务器收到的笔记存进 state。

和往常一样，调用更新 state 的函数会触发组件重新渲染。于是控制台打印出 <i>render 3 notes</i>，从服务器获取的笔记被渲染到屏幕上。

最后，完整地看一下 Effect Hook 的定义：

```js
useEffect(() => {
  console.log('effect')
  axios
    .get('http://localhost:3001/notes').then(response => {
      console.log('promise fulfilled')
      setNotes(response.data)
    })
}, [])
```

我们换个写法重写一下这段代码。

```js
const hook = () => {
  console.log('effect')
  axios
    .get('http://localhost:3001/notes')
    .then(response => {
      console.log('promise fulfilled')
      setNotes(response.data)
    })
}

useEffect(hook, [])
```

现在能更清楚地看出，函数 [useEffect](https://react.dev/reference/react/useEffect) 接收<i>两个参数</i>。第一个是函数，即<i>副作用函数（effect）</i>本身。文档中说：

> <i>默认情况下，Effect 在每次渲染完成后运行，但你可以选择只在某些值发生变化时才触发它。</i>

所以默认情况下，组件渲染之后副作用函数<i>总是</i>会运行。而在我们的场景里，只想让它随第一次渲染执行一次。

<em>useEffect</em> 的第二个参数用来[指定副作用函数运行的频率](https://react.dev/reference/react/useEffect#parameters)。如果第二个参数是空数组 <em>[]</em>，副作用函数就只随组件的第一次渲染运行。

除了从服务器获取数据，Effect Hook 还有许多其他用途。不过对现在的我们来说，这一种用法就够了。

回想一下刚才讨论的事件顺序。代码的哪些部分会运行？按什么顺序？运行几次？理解事件发生的顺序至关重要！

注意，副作用函数的代码也可以这样写：

```js
useEffect(() => {
  console.log('effect')

  const eventHandler = response => {
    console.log('promise fulfilled')
    setNotes(response.data)
  }

  const promise = axios.get('http://localhost:3001/notes')
  promise.then(eventHandler)
}, [])
```

变量 <em>eventHandler</em> 被赋为一个事件处理函数的引用。Axios 的 <em>get</em> 方法返回的 Promise 存在变量 <em>promise</em> 中。注册回调的方式，是把指向事件处理函数的 <em>eventHandler</em> 变量作为参数传给 Promise 的 <em>then</em> 方法。通常没必要把函数和 Promise 赋给变量，像下面这样更紧凑的写法就够了。

```js
useEffect(() => {
  console.log('effect')
  axios
    .get('http://localhost:3001/notes')
    .then(response => {
      console.log('promise fulfilled')
      setNotes(response.data)
    })
}, [])
```

应用还有一个问题：添加新笔记时，它们并没有保存到服务器上。

到目前为止描述的应用完整代码见 [github](https://github.com/fullstack-hy2020/part2-notes-frontend/tree/part2-4) 的 <i>part2-4</i> 分支。

### 开发时的运行环境

整个应用的配置变得越来越复杂了。我们来回顾一下什么事情发生在哪里。下图描述了应用的组成

![React 应用组成示意图](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/2/18e.png)

构成 React 应用的 JavaScript 代码在浏览器中运行。浏览器从 <i>React 开发服务器</i>获取 JavaScript，这个开发服务器就是运行 <em>npm run dev</em> 命令后启动的程序。开发服务器把 JavaScript 转换成浏览器能理解的格式，其中一项工作是把不同文件里的 JavaScript 拼合成一个文件。课程第 7 部分会更详细地讨论开发服务器。

在浏览器中运行的 React 应用，从本机 3001 端口上运行的 <i>json-server</i> 获取 JSON 格式的数据。我们查询数据的这个服务器 <i>json-server</i>，从文件 <i>db.json</i> 中读取数据。

在现在这个开发阶段，应用的所有部分恰好都在开发者的机器上，也就是 localhost。应用部署到互联网上之后情况就不同了，我们会在第 3 部分做这件事。

<div class="tasks">

<h3>练习 2.11.</h3>

<h4>2.11: 电话簿，第 6 步</h4>

我们继续开发电话簿。把应用的初始状态存到 <i>db.json</i> 文件中，该文件应放在项目根目录下。

```json
{
  "persons":[
    { 
      "name": "Arto Hellas", 
      "number": "040-123456",
      "id": "1"
    },
    { 
      "name": "Ada Lovelace", 
      "number": "39-44-5323523",
      "id": "2"
    },
    { 
      "name": "Dan Abramov", 
      "number": "12-43-234345",
      "id": "3"
    },
    { 
      "name": "Mary Poppendieck", 
      "number": "39-23-6423122",
      "id": "4"
    }
  ]
}
```

在 3001 端口启动 json-server，在浏览器中访问 <http://localhost:3001/persons>，确认服务器返回联系人列表。

如果收到下面的错误信息：

```js
events.js:182
      throw er; // Unhandled 'error' event
      ^

Error: listen EADDRINUSE 0.0.0.0:3001
    at Object._errnoException (util.js:1019:11)
    at _exceptionWithHostPort (util.js:1041:20)
```

说明 3001 端口已经被另一个应用占用了，比如已经在运行的另一个 json-server。关掉那个应用；如果不行，就换个端口。

修改应用，让数据的初始状态用 <i>axios</i> 库从服务器获取。用 [Effect Hook](https://react.dev/reference/react/useEffect) 完成获取。

</div>
