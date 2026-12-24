> 来源：Full Stack Open 官方英文教材（© University of Helsinki，CC BY-NC-SA 3.0）。中文为海纳协会机器辅助翻译的非官方译文，仅抽查校对，按同一协议共享，仅供非商业学习；版权归原作者所有。

现在我们开始熟悉本课程大概最重要的主题：[React](https://react.dev/) 库。我们先写一个简单的 React 应用，同时认识 React 的核心概念。

目前最简单的上手方式，是使用一个叫 [Vite](https://vitejs.dev/) 的工具。

我们用 <i>create-vite</i> 工具创建一个新应用：

```bash
npm create vite@latest
```

按下面的方式回答工具提出的问题：

![create-vite 工具的选择界面：项目名为 part1，框架选 React，变体选 JavaScript，其余问题都回答 No](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/1/1-create-vite.png)

现在我们创建了一个名为 <i>part1</i> 的应用。如果在 "Install with npm and start now?" 这个问题上回答 "Yes"，工具本来还能帮我们安装所需的依赖并自动启动应用。不过我们打算手动执行这些步骤，好看看它们是怎么做的。

接着进入应用目录，安装所需的库：

```bash
cd part1
npm install
```

用下面的方式启动应用：

```bash
npm run dev
```

控制台显示应用已在 localhost 的 5173 端口启动，也就是地址 <http://localhost:5173/>：

![控制台中 vite 运行在 localhost 5173 上的截图](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/1/1-vite1.png)

Vite [默认](https://vitejs.dev/config/server-options.html#server-port)在 5173 端口启动应用。如果该端口被占用，Vite 会使用下一个空闲的端口号。

打开浏览器和文本编辑器，让代码和网页同时显示在屏幕上：

![vite 初始网页和 vs code 中文件结构的截图](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/1/1-vite4.png)

应用的代码位于 <i>src</i> 目录。我们来简化默认代码，让文件 main.jsx 的内容变成这样：

```js
import ReactDOM from 'react-dom/client'

import App from './App'

ReactDOM.createRoot(document.getElementById('root')).render(<App />)
```

文件 <i>App.jsx</i> 变成这样

```js
const App = () => {
  return (
    <div>
      <p>Hello world</p>
    </div>
  )
}

export default App
```

文件 <i>App.css</i>、<i>index.css</i> 和目录 <i>assets</i> 现在应用里用不到，可以删掉。

### 组件

现在文件 <i>App.jsx</i> 定义了一个名为 <i>App</i> 的 [React 组件（component）](https://react.dev/learn/your-first-component)。文件 <i>main.jsx</i> 最后一行的命令

```js
ReactDOM.createRoot(document.getElementById('root')).render(<App />)
```

把组件的内容渲染（render）到 <i>div</i> 元素中。这个元素定义在文件 <i>index.html</i> 里，它的 <i>id</i> 值为 'root'。

默认情况下，文件 <i>index.html</i> 里并没有任何能在浏览器中看到的 HTML 标记：

```html
<!doctype html>
<html lang="en">
  <head>
    <meta charset="UTF-8" />
    <link rel="icon" type="image/svg+xml" href="/vite.svg" />
    <meta name="viewport" content="width=device-width, initial-scale=1.0" />
    <title>part1</title>
  </head>
  <body>
    <div id="root"></div>
    <script type="module" src="/src/main.jsx"></script>
  </body>
</html>
```

你可以试着往文件里添加一些 HTML。不过使用 React 时，需要渲染的内容通常都定义为 React 组件。

仔细看看定义组件的代码：

```js
const App = () => (
  <div>
    <p>Hello world</p>
  </div>
)
```

你大概猜到了，这个组件会渲染成一个 <i>div</i> 标签，里面包着一个含有文本 <i>Hello world</i> 的 <i>p</i> 标签。

从技术上讲，组件定义为一个 JavaScript 函数。下面就是一个函数（它不接收任何参数）：

```js
() => (
  <div>
    <p>Hello world</p>
  </div>
)
```

然后把这个函数赋给常量 <i>App</i>：

```js
const App = ...
```

在 JavaScript 里定义函数有几种方式。这里用的是[箭头函数（arrow function）](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference/Functions/Arrow_functions)，它是 [ECMAScript 6](https://262.ecma-international.org/6.0/index.html?_gl=1*xxe99l*_ga*MjA1MjAzOTEwMC4xNzc0MjU2OTkx*_ga_TDCK4DWEPP*czE3NzQyNTY5OTEkbzEkZzEkdDE3NzQyNTczNzUkajYwJGwwJGgw)（也叫 ES6）这一版 JavaScript 引入的。

因为函数体只有一个表达式，我们用了简写形式，它等同于下面这段代码：

```js
const App = () => {
  return (
    <div>
      <p>Hello world</p>
    </div>
  )
}
```

换句话说，函数返回这个表达式的值。

定义组件的函数里可以放任意 JavaScript 代码。把你的组件改成这样：

```js
const App = () => {
  console.log('Hello from component')
  return (
    <div>
      <p>Hello world</p>
    </div>
  )
}

export default App
```

观察浏览器控制台里发生了什么

![浏览器控制台显示日志，箭头指向 "Hello from component"](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/1/30.png)

前端 Web 开发第一法则：

> <i>控制台要一直开着</i>

让我们一起复述一遍：在本课程期间，以及今后我做 Web 开发的每一天，<i>我保证让控制台一直开着</i>。

组件里还可以渲染动态内容。

把组件改成这样：

```js
const App = () => {
  const now = new Date()
  const a = 10
  const b = 20
  console.log(now, a+b)

  return (
    <div>
      <p>Hello world, it is {now.toString()}</p>
      <p>
        {a} plus {b} is {a + b}
      </p>
    </div>
  )
}
```

花括号里的任何 JavaScript 代码都会被求值，求值结果会嵌入到组件生成的 HTML 中相应的位置。

注意不要删掉组件末尾的这一行

```js
export default App
```

课程教材的大部分示例里都没有写出 export。少了它，组件和整个应用都会崩掉。

你还记得让控制台开着的承诺吗？那里打印出了什么？

### JSX

React 组件看上去是在返回 HTML 标记，其实并不是。React 组件的布局大多用 [JSX](https://react.dev/learn/writing-markup-with-jsx) 编写。虽然 JSX 看起来像 HTML，但它其实是一种编写 JavaScript 的方式。在底层，React 组件返回的 JSX 会编译成 JavaScript。

编译之后，我们的应用是这样的：

```js
const App = () => {
  const now = new Date()
  const a = 10
  const b = 20
  return React.createElement(
    'div',
    null,
    React.createElement(
      'p', null, 'Hello world, it is ', now.toString()
    ),
    React.createElement(
      'p', null, a, ' plus ', b, ' is ', a + b
    )
  )
}
```

编译工作由 [Babel](https://babeljs.io/repl/) 完成。用 *Vite* 创建的项目已经配置好自动编译。我们会在本课程的[第 7 部分](https://fullstackopen.com/en/part7)进一步了解这个话题。

也可以不用 JSX，用「纯 JavaScript」来写 React。不过脑子正常的人都不会这么干。

实际使用中，JSX 很像 HTML，区别在于用 JSX 时，只要在花括号里写合适的 JavaScript，就能轻松嵌入动态内容。JSX 的思路和很多模板语言很相似，比如服务器端与 Java Spring 搭配使用的 Thymeleaf。

JSX 是「类 [XML](https://developer.mozilla.org/en-US/docs/Web/XML/XML_introduction)」的，也就是说每个标签都必须闭合。比如换行是一个空元素，在 HTML 里可以这样写：

```html
<br>
```

但在 JSX 里，这个标签必须闭合：

```html
<br />
```

### 多个组件

我们把文件 <i>App.jsx</i> 改成这样：

```js
// highlight-start
const Hello = () => {
  return (
    <div>
      <p>Hello world</p>
    </div>
  )
}
// highlight-end

const App = () => {
  return (
    <div>
      <h1>Greetings</h1>
      <Hello /> // highlight-line
    </div>
  )
}
```

我们定义了一个新组件 <i>Hello</i>，并在组件 <i>App</i> 里使用它。当然，一个组件可以使用多次：

```js
const App = () => {
  return (
    <div>
      <h1>Greetings</h1>
      <Hello />
      // highlight-start
      <Hello />
      <Hello />
      // highlight-end
    </div>
  )
}
```

**注意**：从现在起，这些<i>示例</i>会省略末尾的 <em>export</em>。要让代码运行，仍然需要它

用 React 写组件很容易，通过组合组件，即使是更复杂的应用也能保持相当好的可维护性。实际上，React 的一个核心理念就是用许多专门化的、可复用的组件来组装应用。

另一个强约定是：应用组件树的顶端有一个叫 <i>App</i> 的<i>根组件</i>。不过我们会在[第 6 部分](https://fullstackopen.com/en/part6)看到，有些情况下组件 <i>App</i> 并不完全是根，它外面还包着某个合适的工具组件。

### props：向组件传递数据

可以用所谓的 [props](https://react.dev/learn/passing-props-to-a-component) 向组件传递数据。

把组件 <i>Hello</i> 改成这样：

```js
const Hello = (props) => { // highlight-line
  return (
    <div>
      <p>Hello {props.name}</p> // highlight-line
    </div>
  )
}
```

现在定义组件的函数有了一个参数 props。这个参数接收一个对象作为实参，对象的字段对应组件使用者定义的所有「props」。

props 这样定义：

```js
const App = () => {
  return (
    <div>
      <h1>Greetings</h1>
      <Hello name='George' /> // highlight-line
      <Hello name='Daisy' /> // highlight-line
    </div>
  )
}
```

props 的数量不限，它们的值可以是「写死」的字符串，也可以是 JavaScript 表达式的结果。如果 prop 的值是用 JavaScript 得到的，就必须用花括号括起来。

我们修改代码，让组件 <i>Hello</i> 使用两个 prop：

```js
const Hello = (props) => {
  console.log(props) // highlight-line
  return (
    <div>
      <p>
        Hello {props.name}, you are {props.age} years old // highlight-line
      </p>
    </div>
  )
}

const App = () => {
  const name = 'Peter' // highlight-line
  const age = 10       // highlight-line

  return (
    <div>
      <h1>Greetings</h1>
      <Hello name='Maya' age={26 + 10} /> // highlight-line
      <Hello name={name} age={age} />     // highlight-line
    </div>
  )
}
```

组件 <i>App</i> 传出的 props 是变量的值、求和表达式的计算结果和一个普通字符串。

组件 <i>Hello</i> 还把对象 props 的值打印到控制台。

我真心希望你的控制台是开着的。如果不是，想想你的承诺：

> <i>在本课程期间，以及今后我做 Web 开发的每一天，我保证让控制台一直开着</i>

软件开发很难。如果不用上一切可用的工具（比如网页控制台和用 _console.log_ 打印调试），那就更难。专业开发者<i>时时刻刻</i>都在用这两样，初学者没有任何理由不用这些能让生活轻松许多的好帮手。

### 可能出现的错误信息

如果你的项目安装的是 React 18 或更早版本，这时可能会看到下面的错误信息：

![vs code 截图显示 eslint 错误："name is missing in props validation"](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/1/1-vite5.png)

这并不是真正的错误，而是 [ESLint](https://eslint.org/) 工具发出的警告。在文件 <i>eslint.config.js</i> 里添加下面这一行，就可以关掉 [react/prop-types](https://github.com/jsx-eslint/eslint-plugin-react/blob/master/docs/rules/prop-types.md) 警告

```js
export default [
  { ignores: ['dist'] },
  {
    files: ['**/*.{js,jsx}'],
    languageOptions: {
      ecmaVersion: 2020,
      globals: globals.browser,
      parserOptions: {
        ecmaVersion: 'latest',
        ecmaFeatures: { jsx: true },
        sourceType: 'module',
      },
    },
    settings: { react: { version: '18.3' } },
    plugins: {
      react,
      'react-hooks': reactHooks,
      'react-refresh': reactRefresh,
    },
    rules: {
      ...js.configs.recommended.rules,
      ...react.configs.recommended.rules,
      ...react.configs['jsx-runtime'].rules,
      ...reactHooks.configs.recommended.rules,
      'react/jsx-no-target-blank': 'off',
      'react-refresh/only-export-components': [
        'warn',
        { allowConstantExport: true },
      ],
      'react/prop-types': 0, // highlight-line
    },
  },
]
```

我们会在[第 3 部分](https://fullstackopen.com/en/part3/validation_and_es_lint#lint)更详细地认识 ESLint。

### 几点说明

React 配置成会生成相当清楚的错误信息。即便如此，至少在开始阶段，你应该**迈非常小的步子**前进，确保每一处改动都按预期工作。

**控制台应该一直开着**。如果浏览器报错，就不要指望出现奇迹而继续往下写代码。你应该设法弄清出错的原因，比如退回到上一个能正常工作的状态：

![undefined prop 错误的截图](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/1/1-vite6.png)

前面说过，用 React 编程时，可以而且值得在代码里写 <em>console.log()</em> 命令（它会打印到控制台）。

另外要记住，**React 组件名的首字母必须大写**。如果你试着这样定义组件：

```js
const footer = () => {
  return (
    <div>
      greeting app created by <a href='https://github.com/mluukkai'>mluukkai</a>
    </div>
  )
}
```

并这样使用它

```js
const App = () => {
  return (
    <div>
      <h1>Greetings</h1>
      <Hello name='Maya' age={26 + 10} />
      <footer /> // highlight-line
    </div>
  )
}
```

页面不会显示 footer 组件里定义的内容，React 只会创建一个空的 [footer](https://developer.mozilla.org/en-US/docs/Web/HTML/Element/footer) 元素，也就是内置的 HTML 元素，而不是同名的自定义 React 元素。如果把组件名的首字母改成大写，React 就会创建 Footer 组件里定义的 <i>div</i> 元素，并渲染到页面上。

注意，React 组件的内容（通常）需要包含**一个根元素**。比如，如果我们试图不用最外层的 <i>div</i> 元素来定义组件 <i>App</i>：

```js
const App = () => {
  return (
    <h1>Greetings</h1>
    <Hello name='Maya' age={26 + 10} />
    <Footer />
  )
}
```

结果是一条错误信息。

![多个根元素错误的截图](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/1/1-vite7.png)

使用根元素并不是唯一可行的办法。组件<i>数组</i>也是一种有效的写法：

```js
const App = () => {
  return [
    <h1>Greetings</h1>,
    <Hello name='Maya' age={26 + 10} />,
    <Footer />
  ]
}
```

不过在定义应用的根组件时，这样做不太明智，而且代码看起来有点丑。

由于必须有根元素，DOM 树里会出现「多余的」div 元素。使用[片段（fragment）](https://react.dev/reference/react/Fragment)可以避免这一点，也就是用一个空元素把组件要返回的元素包起来：

```js
const App = () => {
  const name = 'Peter'
  const age = 10

  return (
    <>
      <h1>Greetings</h1>
      <Hello name='Maya' age={26 + 10} />
      <Hello name={name} age={age} />
      <Footer />
    </>
  )
}
```

现在它能成功编译，React 生成的 DOM 里也不再有多余的 div 元素。

### 不要渲染对象

设想一个应用，要把朋友们的名字和年龄打印到屏幕上：

```js
const App = () => {
  const friends = [
    { name: 'Peter', age: 4 },
    { name: 'Maya', age: 10 },
  ]

  return (
    <div>
      <p>{friends[0]}</p>
      <p>{friends[1]}</p>
    </div>
  )
}

export default App
```

然而屏幕上什么都没出现。我在代码里找问题找了 15 分钟，就是想不出问题可能出在哪里。

我终于想起了我们的承诺

> <i>在本课程期间，以及今后我做 Web 开发的每一天，我保证让控制台一直开着</i>

控制台正用红字尖叫：

![开发者工具显示错误，高亮标出 "Objects are not valid as a React child"](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/1/34new.png)

问题的核心是 <i>Objects are not valid as a React child</i>，也就是应用试图渲染<i>对象</i>，又一次失败了。

代码试图这样渲染一位朋友的信息

```js
<p>{friends[0]}</p>
```

这会引发问题，因为花括号里要渲染的东西是一个对象。

```js
{ name: 'Peter', age: 4 }
```

在 React 里，花括号中渲染的每一项都必须是原始值（primitive value），比如数字或字符串。

修复方法如下

```js
const App = () => {
  const friends = [
    { name: 'Peter', age: 4 },
    { name: 'Maya', age: 10 },
  ]

  return (
    <div>
      <p>{friends[0].name} {friends[0].age}</p>
      <p>{friends[1].name} {friends[1].age}</p>
    </div>
  )
}

export default App
```

现在朋友的名字在花括号里单独渲染

```js
{friends[0].name}
```

年龄也是

```js
{friends[0].age}
```

改正错误后，应该点 🚫 清掉控制台里的错误信息，然后重新加载页面，确认不再出现任何错误信息。

对上一点再做一个小补充。React 也允许渲染数组，<i>前提是</i>数组里的值可以渲染（比如数字或字符串）。所以下面的程序是能运行的，虽然结果可能不是我们想要的：

```js
const App = () => {
  const friends = [ 'Peter', 'Maya']

  return (
    <div>
      <p>{friends}</p>
    </div>
  )
}
```

在本部分，甚至不值得尝试直接渲染表格的做法，下一部分我们会回过头来讲。

<div class="tasks">
  <h3>练习 1.1.-1.2.</h3>

练习通过 GitHub 提交，并在[提交应用](https://studies.cs.helsinki.fi/stats/courses/fullstackopen)的「my submissions」标签页中把练习标记为已完成。

练习**一次提交一个部分**。课程某个部分的练习一旦提交，就不能再补交该部分没做的练习。

注意，本部分除了下面这些以外，还有[更多练习](https://fullstackopen.com/en/part1/a_more_complex_state_debugging_react_apps#exercises-1-6-1-14)。在做完本部分所有打算提交的练习之前，<i>不要提交</i>。

你可以把本课程的所有练习提交到同一个仓库，也可以用多个仓库。如果把不同部分的练习提交到同一个仓库，请用合理的方式给目录命名。

提交仓库的一种很实用的文件结构如下：

```text
part0
part1
  courseinfo
  unicafe
  anecdotes
part2
  phonebook
  countries
```

参见这个[示例提交仓库](https://github.com/fullstack-hy2020/example-submission-repository)！

课程的每个部分各有一个目录，目录下再按练习系列分成子目录，比如第 1 部分的 "unicafe"。

课程的大多数练习是一点一点地搭出一个较大的应用，比如本部分的 courseinfo、unicafe 和 anecdotes。提交完成后的应用就够了。你可以每做完一道练习提交一次 commit，但这不是强制的。例如课程信息应用是在练习 1.1.-1.5 中搭起来的，你只需要提交 1.5 做完后的最终结果！

对于每组练习对应的 Web 应用，建议提交该应用相关的所有文件，但目录 <i>node\_modules</i> 除外。

<h4>1.1: 课程信息，第 1 步</h4>

<i>本练习开始构建的应用，会在后面几道练习中继续开发。在本组以及本课程后续的练习组中，只提交应用的最终状态就够了。如果愿意，也可以为系列中的每道练习各做一次 commit，但这完全是可选的。</i>

用 Vite 初始化一个新应用。把 <i>main.jsx</i> 改成下面这样

```js
import ReactDOM from 'react-dom/client'

import App from './App'

ReactDOM.createRoot(document.getElementById('root')).render(<App />)
```

把 <i>App.jsx</i> 改成下面这样

```js
const App = () => {
  const course = 'Half Stack application development'
  const part1 = 'Fundamentals of React'
  const exercises1 = 10
  const part2 = 'Using props to pass data'
  const exercises2 = 7
  const part3 = 'State of a component'
  const exercises3 = 14

  return (
    <div>
      <h1>{course}</h1>
      <p>
        {part1} {exercises1}
      </p>
      <p>
        {part2} {exercises2}
      </p>
      <p>
        {part3} {exercises3}
      </p>
      <p>Number of exercises {exercises1 + exercises2 + exercises3}</p>
    </div>
  )
}

export default App
```

并删除多余的文件 <i>App.css</i> 和 <i>index.css</i>，同时删除目录 <i>assets</i>。

可惜，整个应用都写在同一个组件里。请重构代码，让它由三个新组件构成：<i>Header</i>、<i>Content</i> 和 <i>Total</i>。所有数据仍然放在 <i>App</i> 组件里，由它用 <i>props</i> 把必要的数据传给各个组件。<i>Header</i> 负责渲染课程名称，<i>Content</i> 渲染各个部分及其练习数量，<i>Total</i> 渲染练习总数。

在文件 <i>App.jsx</i> 中定义这些新组件。

<i>App</i> 组件的主体大致如下：

```js
const App = () => {
  // const-definitions

  return (
    <div>
      <Header course={course} />
      <Content ... />
      <Total ... />
    </div>
  )
}
```

**警告** 不要试图同时编写所有组件，那样几乎肯定会让整个应用崩掉。小步前进，比如先写组件 <i>Header</i>，确定它能正常工作后，才能继续写下一个组件。

小心翼翼地一小步一小步走看起来很慢，实际上却是<i>迄今最快的</i>前进方式。著名软件开发者 Robert "Uncle Bob" Martin 说过

> <i>「走得快的唯一办法，就是走得好」</i>

也就是说，按 Martin 的看法，小步谨慎前进甚至是求快的唯一途径。

<h4>1.2: 课程信息，第 2 步</h4>

重构 <i>Content</i> 组件，让它自己不再渲染任何部分名称或练习数量，而只渲染三个 <i>Part</i> 组件，每个 <i>Part</i> 渲染一个部分的名称和练习数量。

```js
const Content = ... {
  return (
    <div>
      <Part .../>
      <Part .../>
      <Part .../>
    </div>
  )
}
```

目前我们的应用传递信息的方式相当原始，因为它基于一个个单独的变量。这一点我们会在[第 2 部分](https://fullstackopen.com/en/part2)解决，在那之前，先去 part1b 学习 JavaScript。

</div>
