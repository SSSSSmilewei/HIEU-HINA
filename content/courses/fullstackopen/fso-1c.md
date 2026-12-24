> 来源：Full Stack Open 官方英文教材（© University of Helsinki，CC BY-NC-SA 3.0）。中文为海纳协会机器辅助翻译的非官方译文，仅抽查校对，按同一协议共享，仅供非商业学习；版权归原作者所有。

我们回到 React 上。

先从一个新例子开始：

```js
const Hello = (props) => {
  return (
    <div>
      <p>
        Hello {props.name}, you are {props.age} years old
      </p>
    </div>
  )
}

const App = () => {
  const name = 'Peter'
  const age = 10

  return (
    <div>
      <h1>Greetings</h1>
      <Hello name="Maya" age={26 + 10} />
      <Hello name={name} age={age} />
    </div>
  )
}
```

### 组件辅助函数

我们来扩展 <i>Hello</i> 组件，让它猜一猜被问候者的出生年份：

```js
const Hello = (props) => {
  // highlight-start
  const bornYear = () => {
    const yearNow = new Date().getFullYear()
    return yearNow - props.age
  }
  // highlight-end

  return (
    <div>
      <p>
        Hello {props.name}, you are {props.age} years old
      </p>
      <p>So you were probably born in {bornYear()}</p> // highlight-line
    </div>
  )
}
```

猜出生年份的逻辑封装在单独的函数里，组件渲染时调用它。

这个人的年龄不需要显式地作为参数传给这个函数，因为函数可以直接访问提供给组件的所有 props。

检查当前代码会发现，这个辅助函数定义在另一个决定组件行为的函数内部。在 Java 编程中，在函数里定义函数可能很复杂，也不常见。而在 JavaScript 中，在函数内定义函数是常见且高效的做法。

### 解构

继续之前，我们看看 ES6 规范给 JavaScript 语言添加的一个小而实用的特性：赋值时可以从对象和数组中[解构（destructure）](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference/Operators/Destructuring_assignment)出值。

在前面的代码里，我们只能用 _props.name_ 和 _props.age_ 来引用传给组件的数据。这两个表达式中，_props.age_ 在代码里不得不重复写了两次。

由于 <i>props</i> 是一个对象

```js
props = {
  name: 'Arto Hellas',
  age: 35,
}
```

我们可以把属性值直接赋给两个变量 _name_ 和 _age_，然后在代码里使用它们，让组件更简洁：

```js
const Hello = (props) => {
  // highlight-start
  const name = props.name
  const age = props.age
  // highlight-end

  const bornYear = () => new Date().getFullYear() - age // highlight-line

  return (
    <div>
      <p>Hello {name}, you are {age} years old</p> // highlight-line
      <p>So you were probably born in {bornYear()}</p>
    </div>
  )
}
```

注意，定义 _bornYear_ 函数时我们还用了更紧凑的箭头函数语法。前面说过，如果箭头函数只由一个表达式组成，函数体就不必写在花括号里。在这种更紧凑的形式中，函数直接返回这个表达式的结果。

回顾一下，下面这两种函数定义是等价的：

```js
const bornYear = () => new Date().getFullYear() - age

const bornYear = () => {
  return new Date().getFullYear() - age
}
```

解构让变量赋值更加容易，因为可以用它把对象属性的值提取出来，收集到各个单独的变量里：

```js
const Hello = (props) => {
    // highlight-start
  const { name, age } = props
    // highlight-end
  const bornYear = () => new Date().getFullYear() - age

  return (
    <div>
      <p>Hello {name}, you are {age} years old</p>
      <p>So you were probably born in {bornYear()}</p>
    </div>
  )
}
```

当我们要解构的对象是下面这些值时

```js
props = {
  name: 'Arto Hellas',
  age: 35,
}
```

表达式 <em>const { name, age } = props</em> 把值 'Arto Hellas' 赋给 _name_，把 35 赋给 _age_。

解构还可以更进一步：

```js
const Hello = ({ name, age }) => { // highlight-line
  const bornYear = () => new Date().getFullYear() - age

  return (
    <div>
      <p>
        Hello {name}, you are {age} years old
      </p>
      <p>So you were probably born in {bornYear()}</p>
    </div>
  )
}
```

现在传给组件的 props 直接解构到变量 _name_ 和 _age_ 中。

也就是说，原本要把整个 props 对象赋给名为 <i>props</i> 的变量，再把它的属性赋给变量 _name_ 和 _age_

```js
const Hello = (props) => {
  const { name, age } = props
```

现在则是解构作为参数传给组件函数的 props 对象，把属性值直接赋给变量：

```js
const Hello = ({ name, age }) => {
```

### 页面重新渲染

到目前为止，我们的应用都是静态的：初次渲染之后，外观就不再变化。但如果我们想做一个计数器，让数值随时间推移或点击按钮而增加呢？

从下面的代码开始。文件 <i>App.jsx</i> 变成：

```js
const App = (props) => {
  const {counter} = props
  return (
    <div>{counter}</div>
  )
}

export default App
```

文件 <i>main.jsx</i> 变成：

```js
import ReactDOM from 'react-dom/client'

import App from './App'

let counter = 1

ReactDOM.createRoot(document.getElementById('root')).render(
  <App counter={counter} />
)
```

App 组件通过 _counter_ prop 得到计数器的值。组件把这个值渲染到屏幕上。当 _counter_ 的值改变时会发生什么？即使加上下面这行

```js
counter += 1
```

组件也不会重新渲染（re-render）。我们可以再调用一次 _render_ 方法让组件重新渲染，比如这样：

```js
let counter = 1

const root = ReactDOM.createRoot(document.getElementById('root'))

const refresh = () => {
  root.render(
    <App counter={counter} />
  )
}

refresh()
counter += 1
refresh()
counter += 1
refresh()
```

为了减少复制粘贴的代码，重新渲染的命令包进了 _refresh_ 函数里。

现在组件<i>渲染了三次</i>，先是值 1，然后是 2，最后是 3。不过值 1 和 2 在屏幕上停留的时间太短，根本注意不到。

用 [setInterval](https://developer.mozilla.org/en-US/docs/Web/API/WindowOrWorkerGlobalScope/setInterval) 每秒让计数器加一并重新渲染，可以实现稍微有意思一点的功能：

```js
setInterval(() => {
  refresh()
  counter += 1
}, 1000)
```

反复调用 _render_ 方法并不是推荐的组件重新渲染方式。接下来我们介绍一种更好的实现方法。

### 有状态的组件

到现在为止，我们的组件都很简单：它们不包含任何会在组件生命周期中改变的状态（state）。

接下来，我们借助 React 的 [state hook](https://react.dev/learn/state-a-components-memory) 给应用的 <i>App</i> 组件添加状态。

把应用改成下面这样。<i>main.jsx</i> 改回：

```js
import ReactDOM from 'react-dom/client'

import App from './App'

ReactDOM.createRoot(document.getElementById('root')).render(<App />)
```

<i>App.jsx</i> 改成下面这样：

```js
import { useState } from 'react' // highlight-line

const App = () => {
  const [ counter, setCounter ] = useState(0) // highlight-line

// highlight-start
  setTimeout(
    () => setCounter(counter + 1),
    1000
  )
  // highlight-end

  return (
    <div>{counter}</div>
  )
}

export default App
```

第一行，文件导入了 _useState_ 函数：

```js
import { useState } from 'react'
```

定义组件的函数体以这个函数调用开头：

```js
const [ counter, setCounter ] = useState(0)
```

这个函数调用给组件添加了<i>状态</i>，并以值零初始化后渲染它。函数返回一个包含两项的数组。我们用前面介绍的解构赋值语法把这两项分别赋给变量 _counter_ 和 _setCounter_。

变量 _counter_ 得到<i>状态</i>的初始值，也就是零。变量 _setCounter_ 得到一个函数，用来<i>修改状态</i>。

应用调用 [setTimeout](https://developer.mozilla.org/en-US/docs/Web/API/WindowOrWorkerGlobalScope/setTimeout) 函数，并传给它两个参数：一个让 counter 状态加一的函数，以及一秒的延时：

```js
setTimeout(
  () => setCounter(counter + 1),
  1000
)
```

作为第一个参数传给 _setTimeout_ 的函数，会在调用 _setTimeout_ 一秒后执行

```js
() => setCounter(counter + 1)
```

当调用修改状态的函数 _setCounter_ 时，<i>React 会重新渲染组件</i>，也就是说组件函数的函数体会重新执行一遍：

```js
() => {
  const [ counter, setCounter ] = useState(0)

  setTimeout(
    () => setCounter(counter + 1),
    1000
  )

  return (
    <div>{counter}</div>
  )
}
```

组件函数第二次执行时，调用 _useState_ 函数并返回状态的新值 1。再次执行函数体也会重新调用 _setTimeout_，它执行一秒延时，然后再次让 _counter_ 状态加一。由于变量 _counter_ 的值是 1，给它加 1 本质上等同于一个把 _counter_ 的值设为 2 的表达式。

```js
() => setCounter(2)
```

与此同时，_counter_ 的旧值「1」渲染在屏幕上。

每次 _setCounter_ 修改状态，都会让组件重新渲染。一秒后状态的值又会加一，只要应用还在运行，这个过程就会一直重复。

如果组件没有在你以为该渲染的时候渲染，或者在「错误的时间」渲染了，可以把组件变量的值打印到控制台来调试应用。如果给代码添加如下内容：

```js
const App = () => {
  const [ counter, setCounter ] = useState(0)

  setTimeout(
    () => setCounter(counter + 1),
    1000
  )

  console.log('rendering...', counter) // highlight-line

  return (
    <div>{counter}</div>
  )
}
```

这样就很容易跟踪 <i>App</i> 组件渲染函数的调用：

![开发者工具中渲染日志的截图](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/1/4e.png)

你的浏览器控制台开着吗？如果没有，请保证这是最后一次需要别人提醒你。

### 事件处理

在[第 0 部分](https://fullstackopen.com/en/part0)里，我们已经几次提到<i>事件处理函数</i>（event handler），它们注册之后会在特定事件发生时被调用。用户与网页上不同元素的交互，会触发各种各样的一系列事件。

我们来修改应用，让用户点击按钮时计数器才增加，按钮用 [button](https://developer.mozilla.org/en-US/docs/Web/HTML/Element/button) 元素实现。

按钮元素支持所谓的[鼠标事件（mouse event）](https://developer.mozilla.org/en-US/docs/Web/API/MouseEvent)，其中最常见的是[点击（click）](https://developer.mozilla.org/en-US/docs/Web/Events/click)。虽然叫<i>鼠标事件</i>，按钮的点击事件也可以用键盘或触摸屏触发。

在 React 里，给 <i>click</i> 事件[注册事件处理函数](https://react.dev/learn/responding-to-events)是这样做的：

```js
const App = () => {
  const [ counter, setCounter ] = useState(0)

  // highlight-start
  const handleClick = () => {
    console.log('clicked')
  }
  // highlight-end

  return (
    <div>
      <div>{counter}</div>
      // highlight-start
      <button onClick={handleClick}>
        plus
      </button>
      // highlight-end
    </div>
  )
}
```

我们把按钮的 <i>onClick</i> 属性值设为对代码中定义的 _handleClick_ 函数的引用。

现在每点一次 <i>plus</i> 按钮都会调用 _handleClick_ 函数，也就是说每个点击事件都会向浏览器控制台打印一条 <i>clicked</i> 消息。

事件处理函数也可以直接定义在 onClick 属性的赋值里：

```js
const App = () => {
  const [ counter, setCounter ] = useState(0)

  return (
    <div>
      <div>{counter}</div>
      <button onClick={() => console.log('clicked')}> // highlight-line
        plus
      </button>
    </div>
  )
}
```

把事件处理函数改成下面的形式

```js
<button onClick={() => setCounter(counter + 1)}>
  plus
</button>
```

就能实现想要的行为：_counter_ 的值加一，<i>并且</i>组件重新渲染。

我们再加一个重置计数器的按钮：

```js
const App = () => {
  const [ counter, setCounter ] = useState(0)

  return (
    <div>
      <div>{counter}</div>
      <button onClick={() => setCounter(counter + 1)}>
        plus
      </button>
      // highlight-start
      <button onClick={() => setCounter(0)}> 
        zero
      </button>
      // highlight-end
    </div>
  )
}
```

应用现在完成了！

### 事件处理函数是函数

我们在声明按钮的 <i>onClick</i> 属性处定义它们的事件处理函数：

```js
<button onClick={() => setCounter(counter + 1)}> 
  plus
</button>
```

如果试着用更简单的形式定义事件处理函数呢？

```js
<button onClick={setCounter(counter + 1)}> 
  plus
</button>
```

这会让应用彻底坏掉：

![重复渲染错误的截图](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/1/5c.png)

这是怎么回事？事件处理函数应该是一个<i>函数</i>或<i>函数引用</i>，而当我们写：

```js
<button onClick={setCounter(counter + 1)}>
```

事件处理函数实际上是一个<i>函数调用</i>。很多情况下这没问题，但在这个特定场合不行。一开始变量 <i>counter</i> 的值是 0。React 第一次渲染组件时执行函数调用 <em>setCounter(0+1)</em>，把组件状态的值改为 1。
这会让组件重新渲染，React 会再次执行 setCounter 函数调用，状态改变又引发下一次重新渲染……

我们还是像之前那样定义事件处理函数：

```js
<button onClick={() => setCounter(counter + 1)}> 
  plus
</button>
```

现在按钮上规定点击时发生什么的属性 <i>onClick</i>，值是 _() => setCounter(counter + 1)_。
只有用户点击按钮时才会调用 setCounter 函数。

通常在 JSX 模板里定义事件处理函数不是好主意。
这里没问题，因为我们的事件处理函数非常简单。

不过我们还是把事件处理函数拆成单独的函数：

```js
const App = () => {
  const [ counter, setCounter ] = useState(0)

// highlight-start
  const increaseByOne = () => setCounter(counter + 1)
  
  const setToZero = () => setCounter(0)
  // highlight-end

  return (
    <div>
      <div>{counter}</div>
      <button onClick={increaseByOne}> // highlight-line
        plus
      </button>
      <button onClick={setToZero}> // highlight-line
        zero
      </button>
    </div>
  )
}
```

这里事件处理函数定义得是正确的。<i>onClick</i> 属性的值是一个包含函数引用的变量：

```js
<button onClick={increaseByOne}> 
  plus
</button>
```

### 把状态传给子组件

建议编写小型的、能在整个应用甚至跨项目复用的 React 组件。我们来重构应用，让它由三个更小的组件组成：一个显示计数器的组件和两个按钮组件。

先实现一个 <i>Display</i> 组件，它负责显示计数器的值。

React 的一个最佳实践是在组件层级中[提升状态（lift the state up）](https://react.dev/learn/sharing-state-between-components)。文档是这么说的：

> <i>经常有几个组件需要反映同一份变化的数据。我们建议把共享状态提升到它们最近的公共祖先组件中。</i>

所以我们把应用的状态放在 <i>App</i> 组件里，再通过 <i>props</i> 传给 <i>Display</i> 组件：

```js
const Display = (props) => {
  return (
    <div>{props.counter}</div>
  )
}
```

使用这个组件很简单，只需把 _counter_ 状态传给它：

```js
const App = () => {
  const [ counter, setCounter ] = useState(0)

  const increaseByOne = () => setCounter(counter + 1)
  const setToZero = () => setCounter(0)

  return (
    <div>
      <Display counter={counter}/> // highlight-line
      <button onClick={increaseByOne}>
        plus
      </button>
      <button onClick={setToZero}> 
        zero
      </button>
    </div>
  )
}
```

一切照常工作。点击按钮使 <i>App</i> 重新渲染时，它的所有子组件（包括 <i>Display</i>）也会重新渲染。

接下来为应用里的按钮做一个 <i>Button</i> 组件。事件处理函数和按钮文字都要通过组件的 props 传入：

```js
const Button = (props) => {
  return (
    <button onClick={props.onClick}>
      {props.text}
    </button>
  )
}
```

现在 <i>App</i> 组件是这样的：

```js
const App = () => {
  const [ counter, setCounter ] = useState(0)

  const increaseByOne = () => setCounter(counter + 1)
  //highlight-start
  const decreaseByOne = () => setCounter(counter - 1)
  //highlight-end
  const setToZero = () => setCounter(0)

  return (
    <div>
      <Display counter={counter}/>
      // highlight-start
      <Button
        onClick={increaseByOne}
        text='plus'
      />
      <Button
        onClick={setToZero}
        text='zero'
      />     
      <Button
        onClick={decreaseByOne}
        text='minus'
      />           
      // highlight-end
    </div>
  )
}
```

既然有了易于复用的 <i>Button</i> 组件，我们顺便给应用加了新功能：一个让计数器减一的按钮。

事件处理函数通过 _onClick_ prop 传给 <i>Button</i> 组件。创建自己的组件时，理论上可以随意选择 prop 名称。不过我们给事件处理函数起的名字并不完全是随意的。

React 官方的[教程](https://react.dev/learn/tutorial-tic-tac-toe)建议：
「在 React 中，惯例是用 _onSomething_ 来命名接收事件处理函数的 props，用 _handleSomething_ 来命名实际处理这些事件的函数定义。」

### 状态改变引发重新渲染

我们再过一遍应用工作的主要原理。

应用启动时，执行 _App_ 里的代码。这段代码用 [useState](https://react.dev/reference/react/useState) hook 创建应用状态，给变量 _counter_ 设定初始值。
这个组件包含显示计数器值 0 的 _Display_ 组件，以及三个 _Button_ 组件。这些按钮都带有事件处理函数，用来改变计数器的状态。

点击某个按钮时，事件处理函数执行。它用 _setCounter_ 函数改变 _App_ 组件的状态。
**调用改变状态的函数会让组件重新渲染。**

因此，如果用户点击 <i>plus</i> 按钮，按钮的事件处理函数把 _counter_ 的值改为 1，_App_ 组件重新渲染。
这使它的子组件 _Display_ 和 _Button_ 也重新渲染。
_Display_ 通过 props 收到计数器的新值 1。_Button_ 组件收到可用来改变计数器状态的事件处理函数。

为了确保理解程序是怎么工作的，我们给它加一些 _console.log_ 语句

```js
const App = () => {
  const [counter, setCounter] = useState(0)
  console.log('rendering with counter value', counter) // highlight-line

  const increaseByOne = () => {
    console.log('increasing, value before', counter) // highlight-line
    setCounter(counter + 1)
  }

  const decreaseByOne = () => { 
    console.log('decreasing, value before', counter) // highlight-line
    setCounter(counter - 1)
  }

  const setToZero = () => {
    console.log('resetting to zero, value before', counter) // highlight-line
    setCounter(0)
  }

  return (
    <div>
      <Display counter={counter} />
      <Button onClick={increaseByOne} text="plus" />
      <Button onClick={setToZero} text="zero" />
      <Button onClick={decreaseByOne} text="minus" />
    </div>
  )
} 
```

现在看看按下 plus、zero 和 minus 按钮时控制台打印了什么：

![浏览器控制台，高亮显示渲染时的值](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/1/31.png)

永远不要去猜你的代码在做什么。用 _console.log_ <i>亲眼看看</i>它做了什么要好得多。

### 重构组件

显示计数器值的组件如下：

```js
const Display = (props) => {
  return (
    <div>{props.counter}</div>
  )
}
```

这个组件只用到 <i>props</i> 的 _counter_ 字段。
也就是说，我们可以用[解构](https://fullstackopen.com/en/part1/component_state_event_handlers#destructuring)来简化组件，像这样：

```js
const Display = ({ counter }) => {
  return (
    <div>{counter}</div>
  )
}
```

定义组件的函数只包含 return 语句，因此可以用更紧凑的箭头函数形式来定义：

```js
const Display = ({ counter }) => <div>{counter}</div>
```

Button 组件也可以简化。

```js
const Button = (props) => {
  return (
    <button onClick={props.onClick}>
      {props.text}
    </button>
  )
}
```

我们可以用解构从 <i>props</i> 中只取需要的字段，再使用更紧凑的箭头函数形式：

```js
const Button = ({ onClick, text }) => <button onClick={onClick}>{text}</button>
```

这种写法之所以可行，是因为组件只包含一条 return 语句，所以能用简洁的箭头函数语法。
