> 来源：Full Stack Open 官方英文教材（© University of Helsinki，CC BY-NC-SA 3.0）。中文为海纳协会机器辅助翻译的非官方译文，仅抽查校对，按同一协议共享，仅供非商业学习；版权归原作者所有。

开始新的部分之前，先回顾几个去年大家觉得比较难的主题。

### console.log

***老练的 JavaScript 程序员和新手有什么区别？老手用 console.log 的次数多 10 到 100 倍。***

说来矛盾，事实似乎确实如此，尽管新手程序员比老手更需要 <i>console.log</i>（或任何其他调试手段）。

某个东西不工作时，别光靠猜哪里出了问题，要打印日志，或者用别的办法调试。

**注意** 第 1 部分讲过，用 _console.log_ 调试时，不要像写 Java 那样用加号拼接内容。不要写：

```js
console.log('props value is ' + props)
```

而要用逗号分隔要打印的内容：

```js
console.log('props value is', props)
```

如果把对象和字符串拼接起来打印到控制台（就像第一个例子那样），结果几乎毫无用处：

```js
props value is [object Object]
```

相反，像上面第二个例子那样，把对象作为单独的参数、用逗号分隔传给 _console.log_，对象的内容就会以清晰可读的形式打印到开发者控制台。必要时可以再读一读[调试 React 应用](https://fullstackopen.com/en/part1/a_more_complex_state_debugging_react_apps#debugging-react-applications)。

### 小技巧：Visual Studio Code 代码片段

在 Visual Studio Code 中创建「代码片段（snippets）」很容易，也就是用来快速生成常用代码的快捷方式，很像 Netbeans 里的「sout」。

创建代码片段的说明见[这里](https://code.visualstudio.com/docs/editor/userdefinedsnippets#_creating-your-own-snippets)。

现成好用的代码片段也能以 VS Code 插件的形式在[插件市场](https://marketplace.visualstudio.com/items?itemName=dsznajder.es7-react-js-snippets)里找到。

最重要的代码片段是给 <em>console.log()</em> 命令用的，比如命名为 <em>clog</em>。可以这样创建：

```js
{
  "console.log": {
    "prefix": "clog",
    "body": [
      "console.log('$1')",
    ],
    "description": "Log output to console"
  }
}
```

用 _console.log()_ 调试代码太常见了，所以 Visual Studio Code 内置了这个代码片段。使用时输入 _log_，然后按 Tab 自动补全。功能更丰富的 _console.log()_ 代码片段扩展可以在[插件市场](https://marketplace.visualstudio.com/search?term=console.log&target=VSCode&category=All%20categories&sortBy=Relevance)中找到。

### JavaScript 数组

从现在起，我们会一直使用 JavaScript [数组](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference/Global_Objects/Array)的函数式编程方法，例如 _find_、_filter_ 和 _map_。

如果用函数式方法操作数组让你觉得陌生，那么很值得看一看 YouTube 视频系列 [Functional Programming in JavaScript](https://www.youtube.com/playlist?list=PL0zVEGEvSaeEd9hlmCXrk5yUyqUag-n84)，至少看前三集：

- [高阶函数](https://www.youtube.com/watch?v=BMUiFMZr7vk&list=PL0zVEGEvSaeEd9hlmCXrk5yUyqUag-n84)
- [Map](https://www.youtube.com/watch?v=bCqtb-Z5YGQ&list=PL0zVEGEvSaeEd9hlmCXrk5yUyqUag-n84&index=2)
- [Reduce 基础](https://www.youtube.com/watch?v=Wl98eZpkp-c&t=31s)

### 再谈事件处理函数

从去年的课程来看，事件处理是个难点。

如果你觉得自己在这个主题上的知识需要温习一下，值得读一读上一部分末尾的复习章节[再谈事件处理](https://fullstackopen.com/en/part1/a_more_complex_state_debugging_react_apps#event-handling-revisited)。

把事件处理函数传给 <i>App</i> 组件的子组件，也引出了一些疑问。关于这个话题的简短复习见[这里](https://fullstackopen.com/en/part1/a_more_complex_state_debugging_react_apps#passing-event-handlers-to-child-components)。

### 渲染集合

现在我们来用 React 构建前端，也就是用户界面（用户在浏览器里看到的部分），做法和[第 0 部分](https://fullstackopen.com/en/part0)的示例应用类似。

先从下面的代码开始（文件 <i>App.jsx</i>）：

```js
const App = (props) => {
  const { notes } = props

  return (
    <div>
      <h1>Notes</h1>
      <ul>
        <li>{notes[0].content}</li>
        <li>{notes[1].content}</li>
        <li>{notes[2].content}</li>
      </ul>
    </div>
  )
}

export default App
```

文件 <i>main.jsx</i> 内容如下：

```js
import ReactDOM from 'react-dom/client'
import App from './App'

const notes = [
  {
    id: 1,
    content: 'HTML is easy',
    important: true
  },
  {
    id: 2,
    content: 'Browser can execute only JavaScript',
    important: false
  },
  {
    id: 3,
    content: 'GET and POST are the most important methods of HTTP protocol',
    important: true
  }
]

ReactDOM.createRoot(document.getElementById('root')).render(
  <App notes={notes} />
)
```

每条笔记都包含文本内容、一个标记该笔记是否重要的 _布尔_ 值，以及唯一的 <i>id</i>。

上面的例子之所以能运行，是因为数组里恰好有三条笔记。

每条笔记是通过硬编码的下标访问数组中的对象来渲染的：

```js
<li>{notes[1].content}</li>
```

这当然不实用。我们可以改进一下，用 [map](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference/Global_Objects/Array/map) 函数根据数组中的对象生成 React 元素。

```js
notes.map(note => <li>{note.content}</li>)
```

结果是一个由 <i>li</i> 元素组成的数组。

```js
[
  <li>HTML is easy</li>,
  <li>Browser can execute only JavaScript</li>,
  <li>GET and POST are the most important methods of HTTP protocol</li>,
]
```

然后就可以把它放进 <i>ul</i> 标签里：

```js
const App = (props) => {
  const { notes } = props

  return (
    <div>
      <h1>Notes</h1>
// highlight-start
      <ul>
        {notes.map(note => <li>{note.content}</li>)}
      </ul>
// highlight-end      
    </div>
  )
}
```

生成 <i>li</i> 标签的代码是 JavaScript，所以和其他 JavaScript 代码一样，在 JSX 模板里必须用花括号包起来。

我们还可以把箭头函数的声明拆成多行，让代码更易读：

```js
const App = (props) => {
  const { notes } = props

  return (
    <div>
      <h1>Notes</h1>
      <ul>
        {notes.map(note => 
        // highlight-start
          <li>
            {note.content}
          </li>
        // highlight-end   
        )}
      </ul>
    </div>
  )
}
```

### key 属性

应用看上去能正常运行，但控制台里有一条烦人的警告：

![key 属性必须唯一的控制台错误](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/2/1a.png)

错误信息里链接的 [React 页面](https://react.dev/learn/rendering-lists#keeping-list-items-in-order-with-key)指出：列表项，也就是 _map_ 方法生成的元素，每一个都必须有唯一的键值，即一个名为 <i>key</i> 的属性。

把 key 加上：

```js
const App = (props) => {
  const { notes } = props

  return (
    <div>
      <h1>Notes</h1>
      <ul>
        {notes.map(note => 
          <li key={note.id}> // highlight-line
            {note.content}
          </li>
        )}
      </ul>
    </div>
  )
}
```

错误信息就消失了。

React 利用数组中对象的 key 属性来判断组件重新渲染时该如何更新它生成的视图。更多内容见 [React 文档](https://react.dev/learn/preserving-and-resetting-state#option-2-resetting-state-with-a-key)。

### Map

弄懂数组方法 [`map`](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference/Global_Objects/Array/map) 的工作原理，对后面的课程至关重要。

应用里有一个名为 _notes_ 的数组：

```js
const notes = [
  {
    id: 1,
    content: 'HTML is easy',
    important: true
  },
  {
    id: 2,
    content: 'Browser can execute only JavaScript',
    important: false
  },
  {
    id: 3,
    content: 'GET and POST are the most important methods of HTTP protocol',
    important: true
  }
]
```

我们停下来看看 _map_ 是怎么工作的。

假如在文件末尾加上下面的代码：

```js
const result = notes.map(note => note.id)
console.log(result)
```

控制台会打印出 <i>[1, 2, 3]</i>。_map_ 总是创建一个新数组，新数组的元素由原数组的元素经<i>映射（mapping）</i>得到，映射时使用的就是作为参数传给 _map_ 方法的函数。

这个函数是

```js
note => note.id
```

它是一个写成简洁形式的箭头函数。完整写法是：

```js
(note) => {
  return note.id
}
```

该函数接收一个笔记对象作为参数，<i>返回</i>它的 <i>id</i> 字段的值。

把命令改成：

```js
const result = notes.map(note => note.content)
```

就会得到一个包含各条笔记内容的数组。

这已经很接近我们用过的 React 代码了：

```js
notes.map(note =>
  <li key={note.id}>
    {note.content}
  </li>
)
```

它根据每个笔记对象生成一个包含该笔记内容的 <i>li</i> 标签。

由于传给 _map_ 方法的函数参数

```js
note => <li key={note.id}>{note.content}</li>
```

&nbsp;是用来创建视图元素的，变量的值必须写在花括号里才会渲染。试试去掉花括号会发生什么。

刚开始用花括号会有点别扭，但很快就会习惯。React 给出的视觉反馈是即时的。

### 反模式：用数组下标作 key

我们也可以用数组下标作 key，让控制台里的错误信息消失。下标可以通过给 _map_ 方法的回调函数传第二个参数来获得：

```js
notes.map((note, i) => ...)
```

这样调用时，_i_ 会被赋值为这条笔记在数组中所处位置的下标。

因此，下面这种生成各行的写法也不会报错：

```js
<ul>
  {notes.map((note, i) => 
    <li key={i}>
      {note.content}
    </li>
  )}
</ul>
```

但是，**不推荐这样做**，即使看起来运行得很好，它也可能带来意料之外的问题。

更多内容见[这篇文章](https://robinpokorny.com/blog/index-as-a-key-is-an-anti-pattern/)。

### 重构模块

我们把代码稍微整理一下。props 中我们只关心 _notes_ 字段，所以直接用[解构](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference/Operators/Destructuring_assignment)把它取出来：

```js
const App = ({ notes }) => { //highlight-line
  return (
    <div>
      <h1>Notes</h1>
      <ul>
        {notes.map(note => 
          <li key={note.id}>
            {note.content}
          </li>
        )}
      </ul>
    </div>
  )
}
```

如果你忘了解构是什么、怎么用，请复习[关于解构的小节](https://fullstackopen.com/en/part1/component_state_event_handlers#destructuring)。

我们把单条笔记的显示拆分成独立的组件 <i>Note</i>：

```js
// highlight-start
const Note = ({ note }) => {
  return (
    <li>{note.content}</li>
  )
}
// highlight-end

const App = ({ notes }) => {
  return (
    <div>
      <h1>Notes</h1>
      <ul>
        // highlight-start
        {notes.map(note => 
          <Note key={note.id} note={note} />
        )}
         // highlight-end
      </ul>
    </div>
  )
}
```

注意，现在 <i>key</i> 属性必须定义在 <i>Note</i> 组件上，而不是像之前那样定义在 <i>li</i> 标签上。

整个 React 应用可以写在一个文件里，当然这样很不实用。通常的做法是把每个组件作为一个 <i>ES6 模块</i>声明在单独的文件中。

其实我们一直在用模块。文件 <i>main.jsx</i> 的开头几行：

```js
import ReactDOM from "react-dom/client"
import App from "./App"
```

[import](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference/Statements/import) 导入了两个模块，让它们能在该文件中使用。模块 <i>react-dom/client</i> 放进变量 _ReactDOM_，定义应用主组件的模块放进变量 _App_。

我们把 <i>Note</i> 组件移到它自己的模块里。

在小型应用中，组件通常放在 <i>src</i> 目录下名为 <i>components</i> 的目录里。按惯例，文件以组件名命名。一个包含多个组件的项目，目录结构可以是这样：

```shell
src/
├── main.jsx
├── App.jsx
└── components/           # Folder for reusable components
    ├── Footer.jsx        # File named after the component
    ├── Note.jsx
    └── Notification.jsx
```

现在给应用创建 <i>components</i> 目录，并在里面放一个名为 <i>Note.jsx</i> 的文件。文件内容如下：

```js
const Note = ({ note }) => {
  return <li>{note.content}</li>
}

export default Note
```

模块的最后一行[导出（export）](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference/Statements/export)了所声明的模块，即变量 <i>Note</i>。

现在使用该组件的文件 <i>App.jsx</i> 就可以[导入（import）](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference/Statements/import)这个模块：

```js
import Note from './components/Note' // highlight-line

const App = ({ notes }) => {
  // ...
}
```

模块导出的组件现在可以通过变量 <i>Note</i> 使用，和之前一样。

注意，导入自己写的组件时，必须给出它们<i>相对于导入方文件</i>的位置：

```js
'./components/Note'
```

开头的点号 <i>.</i> 指当前目录，所以这个模块的位置是当前目录下 <i>components</i> 子目录里名为 <i>Note.jsx</i> 的文件。扩展名 _.jsx_ 可以省略。

除了把组件声明拆到单独的文件里，模块还有很多其他用途。本课程后面还会讲到。

应用当前的代码见 [GitHub](https://github.com/fullstack-hy2020/part2-notes-frontend/tree/part2-1)。

注意，仓库的 <i>main</i> 分支存放的是应用后续版本的代码。当前的代码在分支 [part2-1](https://github.com/fullstack-hy2020/part2-notes-frontend/tree/part2-1) 中：

![GitHub 分支截图](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/2/2e.png)

如果你克隆了项目，请先运行 _npm install_ 命令，再用 _npm run dev_ 启动应用。

### 当应用崩溃时

在编程生涯的早期（甚至像在下这样写了 30 年代码之后），经常遇到的情况是应用彻底崩掉。对于 JavaScript 这类动态类型语言更是如此，因为没有编译器检查数据类型，比如函数的变量或返回值。

「React 爆炸」可能是这个样子：

![React 错误示例](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/2/3-vite.png)

遇到这种情况，最好的办法就是用 <em>console.log</em> 方法。

导致爆炸的代码是这段：

```js
const Course = ({ course }) => (
  <div>
    <Header course={course} />
  </div>
)

const App = () => {
  const course = {
    // ...
  }

  return (
    <div>
      <Course course={course} />
    </div>
  )
}
```

我们在代码里添加 <em>console.log</em> 命令，逐步定位崩溃原因。首先渲染的是 <i>App</i> 组件，所以第一个 <em>console.log</em> 值得放在那里：

```js
const App = () => {
  const course = {
    // ...
  }

  console.log('App works...') // highlight-line

  return (
    // ..
  )
}
```

要在控制台里看到打印内容，得向上滚动，越过长长一面红色错误墙。

![控制台中最初的打印内容](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/2/4b.png)

确认某一处没问题之后，就该往更深处打日志了。如果组件被声明成单条语句，或者是没有 return 的函数，往控制台打印就会麻烦一些。

```js
const Course = ({ course }) => (
  <div>
    <Header course={course} />
  </div>
)
```

为了添加打印语句，应把组件改成较长的写法：

```js
const Course = ({ course }) => { 
  console.log(course) // highlight-line
  return (
    <div>
      <Header course={course} />
    </div>
  )
}
```

问题的根源常常是：以为 props 是某种类型，实际是另一种；或者调用时用的名称和实际的不一样，结果解构失败。去掉解构、看看 <em>props</em> 里到底有什么之后，问题往往就开始迎刃而解。

```js
const Course = (props) => { // highlight-line
  console.log(props)  // highlight-line
  const { course } = props
  return (
    <div>
      <Header course={course} />
    </div>
  )
}
```

如果问题仍未解决，很遗憾，除了在代码里多撒一些 _console.log_ 语句、继续找 bug 之外，没有太多别的办法。

下一道题的参考答案曾经彻底爆炸（原因是 props 类型不对），我不得不用 <em>console.log</em> 来调试，之后就把这一节加进了教材。

### Web 开发者誓言

做练习之前，让我提醒你在上一部分结尾许下的承诺。

编程很难，所以我会用一切可能的办法让它变得容易

- 我会一直开着浏览器的开发者控制台
- 我会小步前进
- 我会写大量 _console.log_ 语句，确保自己理解代码的行为，并帮助定位问题
- 如果代码不工作，我不会继续写更多代码，而是开始删代码直到它能工作，或者直接退回到一切还正常的状态
- 在课程 Discord 频道或其他地方求助时，我会把问题表述清楚，提问方法见[这里](https://fullstackopen.com/en/part0/general_info#how-to-get-help-in-discord)

<div class="tasks">

<h3>练习 2.1.-2.5.</h3>

练习通过 GitHub 提交，并在[提交系统](https://studies.cs.helsinki.fi/stats/courses/fullstackopen)中把做完的练习标记为已完成。

你可以把所有练习都提交到同一个仓库，也可以使用多个不同的仓库。如果把不同部分的练习提交到同一个仓库，请给目录起好名字。

练习**一次提交一个部分**。某个部分的练习一旦提交，就不能再补交该部分遗漏的练习了。

注意，这一部分的练习比之前多，所以在做完本部分所有想提交的练习之前，<i>不要提交</i>。

<h4>2.1: 课程信息，第 6 步</h4>

我们来完成练习 1.1 - 1.5 中渲染课程内容的代码。可以从参考答案的代码开始。第 1 部分的参考答案可以这样找到：进入[提交系统](https://studies.cs.helsinki.fi/stats/courses/fullstackopen)，点击顶部的 <i>my submissions</i>，在第 1 部分对应的那一行、<i>solutions</i> 列下点击 <i>show</i>。要查看 <i>course info</i> 练习的答案，点击 <i>courseinfo</i> 下的 _App.jsx_。

**注意，如果你把项目从一个地方复制到另一个地方，可能需要先删掉 <i>node\_modules</i> 目录，再用 _npm install_ 命令重新安装依赖，然后才能启动应用。**

一般来说，不建议复制项目的全部内容，也不建议把 <i>node\_modules</i> 目录加入版本控制系统。

把 <i>App</i> 组件改成这样：

```js
const App = () => {
  const course = {
    id: 1,
    name: 'Half Stack application development',
    parts: [
      {
        name: 'Fundamentals of React',
        exercises: 10,
        id: 1
      },
      {
        name: 'Using props to pass data',
        exercises: 7,
        id: 2
      },
      {
        name: 'State of a component',
        exercises: 14,
        id: 3
      }
    ]
  }

  return <Course course={course} />
}

export default App
```

定义一个名为 <i>Course</i> 的组件，负责格式化单门课程。

应用的组件结构可以是这样：

```
App
  Course
    Header
    Content
      Part
      Part
      ...
```

也就是说，<i>Course</i> 组件包含上一部分定义的那些组件，它们负责渲染课程名称和课程的各个部分。

渲染出的页面可以是这样：

![half stack 应用截图](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/teht/8e.png)

现在还不需要显示练习总数。

<i>无论课程有多少个部分</i>，应用都必须能正常工作，所以请确认增加或删除课程的部分时应用照样能运行。

确保控制台没有任何错误！

<h4>2.2: 课程信息，第 7 步</h4>

同时显示该课程的练习总数。

![新增的练习总数功能](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/teht/9e.png)

<h4>2.3*: 课程信息，第 8 步</h4>

如果你还没这么做，请用数组方法 [reduce](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference/Global_Objects/Array/Reduce) 计算练习总数。

**专业提示：**当你的代码长这样：

```js
const total = 
  parts.reduce((s, p) => someMagicHere)
```

却不起作用时，值得用一下 <i>console.log</i>，这就要求把箭头函数写成较长的形式：

```js
const total = parts.reduce((s, p) => {
  console.log('what is happening', s, p)
  return someMagicHere 
})
```

**还是不行？：**用搜索引擎查一下 _reduce_ 在**对象数组**上是怎么用的。

<h4>2.4: 课程信息，第 9 步</h4>

我们来扩展应用，让它支持<i>任意数量</i>的课程：

```js
const App = () => {
  const courses = [
    {
      name: 'Half Stack application development',
      id: 1,
      parts: [
        {
          name: 'Fundamentals of React',
          exercises: 10,
          id: 1
        },
        {
          name: 'Using props to pass data',
          exercises: 7,
          id: 2
        },
        {
          name: 'State of a component',
          exercises: 14,
          id: 3
        },
        {
          name: 'Redux',
          exercises: 11,
          id: 4
        }
      ]
    }, 
    {
      name: 'Node.js',
      id: 2,
      parts: [
        {
          name: 'Routing',
          exercises: 3,
          id: 1
        },
        {
          name: 'Middlewares',
          exercises: 7,
          id: 2
        }
      ]
    }
  ]

  return (
    <div>
      // ...
    </div>
  )
}
```

应用可以是这个样子：

![支持任意数量课程的扩展功能](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/teht/10e.png)

<h4>2.5: 独立模块，第 10 步</h4>

把 <i>Course</i> 组件声明为单独的模块，由 <i>App</i> 组件导入。课程的所有子组件可以放在同一个模块里。

</div>
