> 本页是 Full Stack Open 官方教材（© University of Helsinki，CC BY-NC-SA 3.0）对应章节的官方中文翻译，按原样收录，仅供本校内部非商业学习交流；右侧/下方英文为同一章节的官方英文原文。

让我们回到使用React的工作上来。

我们从一个新的例子开始：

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

### 组件的辅助函数

让我们扩展我们的<i>Hello</i>组件，让它猜测被问候者的出生年份：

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

猜测出生年份的逻辑被包裹在自己的函数中，并在组件渲染时被调用。

人的年龄无需显式作为参数传给函数，因为函数可以直接访问传给组件的所有props。

如果我们仔细检查我们当前的代码，我们会注意到这个辅助函数实际上是定义在另一个定义我们组件行为的函数里面。在Java编程中，在一个函数中定义另一个函数比较复杂，所以不是那么常见。然而，在JavaScript中，在函数中定义函数是一种常规操作。

### 解构

在我们继续前进之前，我们将看一下JavaScript语言在ES6规范中添加的一个微小但有用的功能，它允许我们在赋值时从对象和数组中[解构](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference/Operators/Destructuring_assignment)取值。

在我们之前的代码中，我们必须将传递给我们组件的数据引用为_props.name_和_props.age_。在这两个表达式中，我们不得不在代码中重复_props.age_两次。

由于<i>props</i>是一个对象

```js
props = {
  name: 'Arto Hellas',
  age: 35,
}
```

我们可以通过将属性值直接赋值给两个变量_name_和_age_来简化我们的组件，从而我们可以在代码中使用这两个变量：

```js
const Hello = (props) => {
  // highlight-start
  const name = props.name
  const age = props.age
  // highlight-end

  const bornYear = () => new Date().getFullYear() - age

  return (
    <div>
      <p>Hello {name}, you are {age} years old</p> // highlight-line
      <p>So you were probably born in {bornYear()}</p>
    </div>
  )
}
```

注意，在定义_bornYear_函数时，我们也利用了箭头函数的更紧凑的语法。如前所述，如果一个箭头函数由单个表达式组成，那么函数体就不需要写在大括号里。在这种更紧凑的形式下，函数只是返回单个表达式的结果。

简而言之，下面显示的两个函数定义是等价的。
```js
const bornYear = () => new Date().getFullYear() - age

const bornYear = () => {
  return new Date().getFullYear() - age
}
```

解构使得变量的赋值更加容易，因为我们可以用它来提取和收集一个对象的属性值到专门的变量中。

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

当我们要解构的对象有以下值时
```js
props = {
  name: 'Arto Hellas',
  age: 35,
}
```

表达式<em>const { name, age } = props</em>将值'Arto Hellas'赋给_name_，将35赋给_age_。

我们可以进一步解构：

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

传递给组件的props现在被直接解构为变量_name_和_age_。

这意味着我们不是把整个props对象赋值给一个叫做<i>props</i>的变量中，然后再把它的属性赋值给变量_name_和_age_

```js
const Hello = (props) => {
  const { name, age } = props
```

而是通过对作为参数传递给组件函数的props对象进行解构，直接将属性值赋值给变量：

```js
const Hello = ({ name, age }) => {
```

### 页面的重新渲染

到目前为止，我们所有的应用都是静态的——在最初的渲染之后，其外观保持不变。如果我们想创建一个计数器，其值随着时间的推移或点击按钮而增加呢？

让我们从将文件<i>App.jsx</i>变成下面的样子开始：

```js
const App = (props) => {
  const {counter} = props
  return (
    <div>{counter}</div>
  )
}

export default App
```

将文件<i>main.jsx</i>改成：

```js
import ReactDOM from 'react-dom/client'

import App from './App'

let counter = 1

ReactDOM.createRoot(document.getElementById('root')).render(
  <App counter={counter} />
)
```

App组件通过_counter_ props得到了计数器的值。这个组件将该值渲染到屏幕上。当_counter_的值改变时，会发生什么？即使我们加入以下内容

```js
counter += 1
```

组件也不会重新渲染。我们可以通过再次调用_render_方法来重新渲染组件，例如：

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

重新渲染的命令已经被包裹在_refresh_函数中，以减少复制粘贴的代码量。

现在这个组件<i>渲染了三次</i>，首先是数值1，然后是2，最后是3。 然而，数值1和2在屏幕上显示的时间非常短，以至于它们无法被注意到。

我们可以通过使用[setInterval](https://developer.mozilla.org/en-US/docs/Web/API/WindowOrWorkerGlobalScope/setInterval)来实现更有趣的功能，每秒钟重新渲染并增加计数器。

```js
setInterval(() => {
  refresh()
  counter += 1
}, 1000)
```

重复调用_render_方法并不是重新渲染组件的推荐方式。接下来，我们将介绍实现这一效果的更好的方法。

### 带状态的组件

到目前为止，我们所有的组件都是简单的，它们所有的状态在组件生命周期中都不会发生变化。

接下来，让我们借助React的[状态hook](https://react.dev/learn/state-a-components-memory)来给我们的应用的<i>App</i>组件添加状态。

我们将改变应用的内容如下。<i>main.jsx</i>回到：

```js
import ReactDOM from 'react-dom/client'

import App from './App'

ReactDOM.createRoot(document.getElementById('root')).render(<App />)
```

而<i>App.jsx</i>则改为：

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

在第一行，文件导入了_useState_函数。

```js
import { useState } from 'react'
```

该组件的函数体以函数调用开始：

```js
const [ counter, setCounter ] = useState(0)
```

该函数调用将<i>状态</i>添加到组件中，并将其初始化为0。该函数返回一个包含两个项目的数组。我们通过使用之前提到过的解构赋值语法将这些项赋值给变量_counter_和_setCounter_。

_counter_变量被赋了<i>状态</i>的初始值，即0。变量_setCounter_被赋了一个用来<i>修改状态</i>的函数。

应用调用[setTimeout](https://developer.mozilla.org/en-US/docs/Web/API/WindowOrWorkerGlobalScope/setTimeout)函数并传递给它两个参数：一个用于增加计数器的状态的函数，和一个一秒钟的定时。

```js
setTimeout(
  () => setCounter(counter + 1),
  1000
)
```

作为第一个参数传递给_setTimeout_函数的函数在调用_setTimeout_函数一秒钟后被调用

```js
() => setCounter(counter + 1)
```

当修改状态的函数_setCounter_被调用时，<i>React重新渲染组件</i>，这意味着重新执行组件函数的函数体：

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

第二次执行组件函数时，它会调用_useState_函数并返回状态的新值：1。再次执行函数体的时候，也会再一次调用_setTimeout_，等待一秒钟后再次增加状态_counter_的值。因为变量_counter_的值是1，将值增加1等价于将_counter_的值设为2。

```js
() => setCounter(2)
```

同时，_counter_的旧值——“1”——被渲染在屏幕上。

每次_setCounter_修改状态都会导致组件被重新渲染。一秒钟后，状态的值将被再次增加，只要应用在运行，这个过程就会一直重复下去。

如果组件在你认为应该渲染的时候没有渲染，或者在“错误的时间”渲染，你可以通过将组件的变量值记录到控制台来调试应用。如果我们对我们的代码做如下补充：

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

就能轻易跟踪对<i>App</i>组件的渲染函数的调用：

![](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/1/4e.png)

浏览器的控制台开了吗？如果没开，保证这是你最后一次需要提醒了。

### 事件处理

我们在[第0章节](https://fullstackopen.com/zh/part0)中已经提到了<i>事件处理函数</i>，也就是注册到程序中，让程序在特定事件发生时调用的函数。例如，用户与网页中不同元素的交互会触发一系列不同类型的事件。

让我们改变应用，让计数器在用户点击按钮时增加，这是用[button](https://developer.mozilla.org/en-US/docs/Web/HTML/Element/button)元素实现的。

button元素支持所谓的[鼠标事件](https://developer.mozilla.org/en-US/docs/Web/API/MouseEvent)，其中[点击](https://developer.mozilla.org/en-US/docs/Web/Events/click)是最常见的一种。尽管名字叫<i>鼠标事件</i>，它也可以通过键盘或触摸屏来触发。

在React中，为<i>点击</i>事件[注册一个事件处理函数](https://react.dev/learn/responding-to-events)是这样的：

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

我们将按钮的<i>onClick</i>属性的值设为对代码中定义的_handleClick_函数的引用。

现在每次点击<i>plus</i>按钮都会调用_handleClick_函数，这意味着每次点击事件都会向浏览器控制台记录一条<i>clicked</i>消息。

事件处理函数也可以直接在onClick属性的赋值中定义：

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

通过改变事件处理函数为以下形式

```js
<button onClick={() => setCounter(counter + 1)}>
  plus
</button>
```

我们实现了期望的行为，也就是说，_counter_的值增加了1<i>并且</i>组件被重新渲染了。

我们还可以添加一个按钮来重置计数器：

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

我们的应用现在已经准备好了！

### 事件处理函数是一个函数

我们为在声明我们的按钮的<i>onClick</i>属性的地方定义事件处理函数：

```js
<button onClick={() => setCounter(counter + 1)}>
  plus
</button>
```

如果我们试图以更简单的形式来定义事件处理函数呢？

```js
<button onClick={setCounter(counter + 1)}>
  plus
</button>
```

这将完全破坏我们的应用：

![](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/1/5c.png)

这是怎么回事？一个事件处理函数应该是一个<i>函数</i>或者一个<i>函数引用</i>，而当我们写：

```js
<button onClick={setCounter(counter + 1)}>
```

事件处理函数实际上是一个<i>函数调用</i>。在很多情况下这是可以的，但在这种特殊情况下就不行了。在一开始，<i>counter</i>变量的值是0。当React第一次渲染组件时，它执行了函数调用<em>setCounter(0+1)</em>，并将组件的状态值改为1。

这将导致该组件被重新渲染，React将再次执行setCounter函数调用，然后状态将改变，导致再次重新渲染……

让我们像之前那样定义事件处理函数：

```js
<button onClick={() => setCounter(counter + 1)}>
  plus
</button>
```

现在按钮的属性定义了当按钮被点击时发生的事情 —— <i>onClick</i> —— 其值为 _() => setCounter(counter + 1)_。

只有当用户点击按钮时，才会调用setCounter函数。

通常在JSX模板中定义事件处理函数并不是一个好主意。

这里可以，因为我们的事件处理函数非常简单。

无论如何，让我们把事件处理函数分离成专门的函数：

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

在这里，事件处理函数已经被正确定义。<i>onClick</i>属性的值是一个包含对一个函数的引用的变量：

```js
<button onClick={increaseByOne}>
  plus
</button>
```

### 向子组件传递状态

建议编写的React组件要小，并且可以在整个应用甚至项目中重用。让我们重构我们的应用，使其由三个小的组件组成，一个组件用于显示计数器，两个组件用于按钮。

让我们首先实现一个<i>Display</i>组件，负责显示计数器的值。

React的一个最佳做法是在组件结构中[提升状态](https://react.dev/learn/sharing-state-between-components)。文档中说：

> <i>通常，几个组件需要反映相同的变化数据。我们建议将共享状态提升到它们最接近的共同祖先。</i>

所以让我们把应用的状态放在<i>App</i>组件中，并通过<i>props</i>把它传递给<i>Display</i>组件：

```js
const Display = (props) => {
  return (
    <div>{props.counter}</div>
  )
}
```

组件的使用很简单，因为我们只需要将_counter_的状态传递给它：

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

一切仍在运作。当按钮被点击，<i>App</i>被重新渲染时，它所有的子节点包括<i>Display</i>组件也被重新渲染。

接下来，让我们为我们应用的按钮制作一个<i>Button</i>组件。我们必须通过组件的props来传递事件处理函数以及按钮的标题。

```js
const Button = (props) => {
  return (
    <button onClick={props.onClick}>
      {props.text}
    </button>
  )
}
```

我们的<i>App</i>组件现在是这样：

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

既然我们现在有了一个易于重用的<i>按钮</i>组件，我们也在我们的应用中实现了新的功能，增加了一个可以用来减少计数器值的按钮。

事件处理函数是通过_onClick_ props传递给<i>Button</i>组件的。在构建自己的组件时，理论上你可以随意命名props的名称。但我们为事件处理函数的命名并不是随便选的。

React的官方[教程](https://react.dev/learn/tutorial-tic-tac-toe)是这样建议的：

“在React中，通常使用_onSomething_命名代表事件的props，使用_handleSomething_命名处理这些事件的函数。”

### 状态的改变会导致重新渲染

让我们再次回顾一下应用运行的主要原理。

当应用启动时，_App_中的代码被执行。这段代码使用一个[useState](https://react.dev/reference/react/useState) hook来创建应用的状态，设置变量_counter_的初始值。

这个组件包含_Display_组件——用来显示计数器的值，0——和三个_Button_组件。所有按钮都有事件处理函数，用来改变计数器的状态。

当其中一个按钮被点击时，事件处理函数被执行。该事件处理函数通过_setCounter_函数改变_App_组件的状态。

**调用一个改变状态的函数会导致组件重新渲染。**

所以，如果用户点击了<i>plus</i>按钮，按钮的事件处理函数将_counter_的值改为1，然后_App_组件被重新渲染。

这会导致其子组件_Display_和_Button_也被重新渲染。

_Display_接收计数器的新值，1，作为props。_Button_组件接收事件处理函数，用来改变计数器的状态。

为了更好地理解程序是怎么运行的，让我们向其中添加一些_console.log_语句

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

让我们看看，当按下plus、zero和minus按钮时，控制台里显示了什么：

![](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/1/31.png)

永远不要去猜你的代码做了什么。用_console.log_，然后<i>用你自己的眼睛去看</i>它做了些什么总是更好。

### 重构组件

显示计数器值的组件如下：

```js
const Display = (props) => {
  return (
    <div>{props.counter}</div>
  )
}
```

该组件只使用其<i>props</i>的_counter_字段。

这意味着我们可以通过使用[解构](https://fullstackopen.com/zh/part1/组件状态，事件处理#解构)来简化组件，像这样：

```js
const Display = ({ counter }) => {
  return (
    <div>{counter}</div>
  )
}
```

定义该组件的函数只包含返回语句，所以我们可以用箭头函数更紧凑的形式来定义这个函数：

```js
const Display = ({ counter }) => <div>{counter}</div>
```

我们也可以简化Button组件。

```js
const Button = (props) => {
  return (
    <button onClick={props.onClick}>
      {props.text}
    </button>
  )
}
```

我们可以使用解构来只取<i>props</i>中所需的字段，并使用更紧凑的箭头函数形式：

```js
const Button = ({ onClick, text }) => <button onClick={onClick}>{text}</button>
```

这样处理也能运行，因为组件只包含一条return语句，所以可以使用更简洁的箭头函数语法。
