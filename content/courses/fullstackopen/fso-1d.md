> 来源：Full Stack Open 官方英文教材（© University of Helsinki，CC BY-NC-SA 3.0）。中文为海纳协会机器辅助翻译的非官方译文，仅抽查校对，按同一协议共享，仅供非商业学习；版权归原作者所有。

### 复杂状态

在前面的例子里，应用状态很简单，只是一个整数。如果应用需要更复杂的状态呢？

多数情况下，最简单也最好的办法是多次使用 _useState_ 函数，创建彼此独立的几「块」状态。

下面的代码为应用创建了两块状态，名为 _left_ 和 _right_，初始值都是 0：

```js
const App = () => {
  const [left, setLeft] = useState(0)
  const [right, setRight] = useState(0)

  return (
    <div>
      {left}
      <button onClick={() => setLeft(left + 1)}>
        left
      </button>
      <button onClick={() => setRight(right + 1)}>
        right
      </button>
      {right}
    </div>
  )
}
```

组件拿到了函数 _setLeft_ 和 _setRight_，可以用它们更新这两块状态。

组件的状态或其中一块状态可以是任意类型。我们也可以把 <i>left</i> 和 <i>right</i> 两个按钮的点击次数保存到同一个对象里，实现同样的功能：

```js
{
  left: 0,
  right: 0
}
```

这样一来，应用是这样的：

```js
const App = () => {
  const [clicks, setClicks] = useState({
    left: 0, right: 0
  })

  const handleLeftClick = () => {
    const newClicks = { 
      left: clicks.left + 1, 
      right: clicks.right 
    }
    setClicks(newClicks)
  }

  const handleRightClick = () => {
    const newClicks = { 
      left: clicks.left, 
      right: clicks.right + 1 
    }
    setClicks(newClicks)
  }

  return (
    <div>
      {clicks.left}
      <button onClick={handleLeftClick}>left</button>
      <button onClick={handleRightClick}>right</button>
      {clicks.right}
    </div>
  )
}
```

现在组件只有一块状态，事件处理函数必须负责改变<i>整个应用状态</i>。

事件处理函数看起来有点乱。点击左按钮时调用下面这个函数：

```js
const handleLeftClick = () => {
  const newClicks = { 
    left: clicks.left + 1, 
    right: clicks.right 
  }
  setClicks(newClicks)
}
```

下面这个对象设为应用的新状态：

```js
{
  left: clicks.left + 1,
  right: clicks.right
}
```

<i>left</i> 属性的新值就是上一个状态的 <i>left + 1</i>，<i>right</i> 属性的值与上一个状态的 <i>right</i> 属性值相同。

我们可以用 2018 年夏天加入语言规范的[对象展开（object spread）](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference/Operators/Spread_syntax)语法，把新状态对象定义得更简洁一些：

```js
const handleLeftClick = () => {
  const newClicks = { 
    ...clicks, 
    left: clicks.left + 1 
  }
  setClicks(newClicks)
}

const handleRightClick = () => {
  const newClicks = { 
    ...clicks, 
    right: clicks.right + 1 
  }
  setClicks(newClicks)
}
```

这个语法乍看可能有点奇怪。实际上，<em>{ ...clicks }</em> 创建一个新对象，它复制了 _clicks_ 对象的所有属性。当我们指定某个特定属性时，比如 <em>{ ...clicks, right: 1 }</em> 里的 <i>right</i>，新对象中 _right_ 属性的值就是 1。

在上面的例子里，这段代码：

```js
{ ...clicks, right: clicks.right + 1 }
```

创建了 _clicks_ 对象的一个副本，其中 _right_ 属性的值加一。

事件处理函数里没有必要把对象赋给变量，函数可以简化成下面的形式：

```js
const handleLeftClick = () =>
  setClicks({ ...clicks, left: clicks.left + 1 })

const handleRightClick = () =>
  setClicks({ ...clicks, right: clicks.right + 1 })
```

有些读者可能会问，为什么不直接更新状态，像这样：

```js
const handleLeftClick = () => {
  clicks.left++
  setClicks(clicks)
}
```

应用看起来能正常工作。然而，<i>React 禁止直接修改（mutate）状态</i>，因为[这可能导致意想不到的副作用](https://stackoverflow.com/a/40309023)。改变状态必须始终通过把状态设为一个新对象来完成。如果上一个状态对象里的某些属性没有变化，只需要复制它们，也就是把这些属性复制到一个新对象里，再把新对象设为新状态。

对这个应用来说，把全部状态存在一个状态对象里是个糟糕的选择：没有明显的好处，应用反而复杂得多。在这种情况下，把点击计数分别存进独立的状态块要合适得多。

有些情形下，用更复杂的数据结构保存某块应用状态是有好处的。[React 官方文档](https://react.dev/learn/choosing-the-state-structure)里有一些关于这个话题的实用指导。

### 处理数组

我们给应用添加一块状态：数组 _allClicks_，它记录应用中发生过的每一次点击。

```js
const App = () => {
  const [left, setLeft] = useState(0)
  const [right, setRight] = useState(0)
  const [allClicks, setAll] = useState([]) // highlight-line

// highlight-start
  const handleLeftClick = () => {
    setAll(allClicks.concat('L'))
    setLeft(left + 1)
  }
// highlight-end  

// highlight-start
  const handleRightClick = () => {
    setAll(allClicks.concat('R'))
    setRight(right + 1)
  }
// highlight-end  

  return (
    <div>
      {left}
      <button onClick={handleLeftClick}>left</button>
      <button onClick={handleRightClick}>right</button>
      {right}
      <p>{allClicks.join(' ')}</p> // highlight-line
    </div>
  )
}
```

每次点击都存进一块名为 _allClicks_ 的独立状态里，它初始化为空数组：

```js
const [allClicks, setAll] = useState([])
```

点击 <i>left</i> 按钮时，我们把字母 <i>L</i> 添加到 _allClicks_ 数组：

```js
const handleLeftClick = () => {
  setAll(allClicks.concat('L'))
  setLeft(left + 1)
}
```

现在 _allClicks_ 里存的状态块设为一个新数组，包含上一个状态数组的全部元素，外加字母 <i>L</i>。向数组添加新元素是用 [concat](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference/Global_Objects/Array/concat) 方法完成的，它不修改现有数组，而是返回一个添加了该元素的<i>数组新副本</i>。

前面提到过，在 JavaScript 中也可以用 [push](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference/Global_Objects/Array/push) 方法向数组添加元素。如果先把元素 push 进 _allClicks_ 数组，再更新状态，应用看起来仍然能工作：

```js
const handleLeftClick = () => {
  allClicks.push('L')
  setAll(allClicks)
  setLeft(left + 1)
}
```

但是，__不要__这么做。前面说过，React 组件的状态（比如 _allClicks_）绝不能直接修改。即使修改状态在某些情况下看似可行，也可能导致非常难调试的问题。

仔细看看点击记录是怎样渲染到页面上的：

```js
const App = () => {
  // ...

  return (
    <div>
      {left}
      <button onClick={handleLeftClick}>left</button>
      <button onClick={handleRightClick}>right</button>
      {right}
      <p>{allClicks.join(' ')}</p> // highlight-line
    </div>
  )
}
```

我们对 _allClicks_ 数组调用 [join](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference/Global_Objects/Array/join) 方法，它把所有元素连接成一个字符串，元素之间用传给函数的参数字符串分隔，这里是一个空格。

### 状态更新是异步的

我们来扩展应用，让它用状态 _total_ 记录按钮按下的总次数，每次按按钮时都更新它的值：

```js
const App = () => {
  const [left, setLeft] = useState(0)
  const [right, setRight] = useState(0)
  const [allClicks, setAll] = useState([])
  const [total, setTotal] = useState(0) // highlight-line

  const handleLeftClick = () => {
    setAll(allClicks.concat('L'))
    setLeft(left + 1)
    setTotal(left + right)  // highlight-line
  }

  const handleRightClick = () => {
    setAll(allClicks.concat('R'))
    setRight(right + 1)
    setTotal(left + right)  // highlight-line
  }

  return (
    <div>
      {left}
      <button onClick={handleLeftClick}>left</button>
      <button onClick={handleRightClick}>right</button>
      {right}
      <p>{allClicks.join(' ')}</p>
      <p>total {total}</p>  // highlight-line
    </div>
  )
}
```

这个方案不太对劲：

![浏览器显示 left 2，right 1，历史 RLL，total 2](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/1/33.png)

不知为何，按钮按下总次数总是比实际次数少一。

我们在事件处理函数里加几条 console.log 语句：

```js
const App = () => {
  // ...
  const handleLeftClick = () => {
    setAll(allClicks.concat('L'))
    console.log('left before', left)  // highlight-line
    setLeft(left + 1)
    console.log('left after', left)  // highlight-line
    setTotal(left + right) 
  }

  // ...
}
```

控制台揭示了问题所在

![开发者工具控制台显示 left before 4 和 left after 4](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/1/32.png)

虽然调用 _setLeft(left + 1)_ 给 _left_ 设了新值，但更新之后旧值依然保留着。结果，统计按钮按下次数得到的数偏小：

```js
setTotal(left + right) 
```

原因是 React 中的状态更新是[异步（asynchronously）](https://react.dev/learn/queueing-a-series-of-state-updates)发生的，也就是说不是立即发生，而是在当前组件函数执行完之后、组件再次渲染之前的「某个时刻」发生。

我们可以这样修复应用：

```js
const App = () => {
  // ...
  const handleLeftClick = () => {
    setAll(allClicks.concat('L'))
    const updatedLeft = left + 1
    setLeft(updatedLeft)
    setTotal(updatedLeft + right) 
  }

  // ...
}
```

现在按钮按下次数肯定是基于正确的左按钮按下次数算出来的。

右按钮的异步更新也可以同样处理：

```js
const App = () => {
  // ...
  const handleRightClick = () => {
    setAll(allClicks.concat('R'));
    const updatedRight = right + 1;
    setRight(updatedRight);
    setTotal(left + updatedRight);
  };

  // ...
}
```

### 条件渲染

我们来修改应用，让点击历史的渲染交给一个新的 <i>History</i> 组件处理：

```js
// highlight-start
const History = (props) => {
  if (props.allClicks.length === 0) {
    return (
      <div>
        the app is used by pressing the buttons
      </div>
    )
  }

  return (
    <div>
      button press history: {props.allClicks.join(' ')}
    </div>
  )
}
// highlight-end

const App = () => {
  // ...

  return (
    <div>
      {left}
      <button onClick={handleLeftClick}>left</button>
      <button onClick={handleRightClick}>right</button>
      {right}
      <History allClicks={allClicks} /> // highlight-line
    </div>
  )
}
```

现在组件的行为取决于是否点击过任何按钮。如果没有点过，也就是 <em>allClicks</em> 数组为空，组件就渲染一个带使用说明的 div 元素：

```js
<div>the app is used by pressing the buttons</div>
```

其他所有情况下，组件渲染点击历史：

```js
<div>
  button press history: {props.allClicks.join(' ')}
</div>
```

<i>History</i> 组件根据应用状态渲染完全不同的 React 元素。这叫做<i>条件渲染（conditional rendering）</i>。

React 还提供了许多其他的[条件渲染](https://react.dev/learn/conditional-rendering)方式。我们会在[第 2 部分](https://fullstackopen.com/en/part2)仔细研究。

我们对应用做最后一处修改，重构它，让它使用前面定义的 _Button_ 组件：

```js
const History = (props) => {
  if (props.allClicks.length === 0) {
    return (
      <div>
        the app is used by pressing the buttons
      </div>
    )
  }

  return (
    <div>
      button press history: {props.allClicks.join(' ')}
    </div>
  )
}

const Button = ({ onClick, text }) => <button onClick={onClick}>{text}</button> // highlight-line

const App = () => {
  const [left, setLeft] = useState(0)
  const [right, setRight] = useState(0)
  const [allClicks, setAll] = useState([])

  const handleLeftClick = () => {
    setAll(allClicks.concat('L'))
    setLeft(left + 1)
  }

  const handleRightClick = () => {
    setAll(allClicks.concat('R'))
    setRight(right + 1)
  }

  return (
    <div>
      {left}
      // highlight-start
      <Button onClick={handleLeftClick} text='left' />
      <Button onClick={handleRightClick} text='right' />
      // highlight-end
      {right}
      <History allClicks={allClicks} />
    </div>
  )
}
```

### 旧版 React

本课程使用 [state hook](https://react.dev/learn/state-a-components-memory) 给 React 组件添加状态。它属于较新版本的 React，从 [16.8.0](https://www.npmjs.com/package/react/v/16.8.0) 版本起可用。在 hook 加入之前，没有办法给函数式组件添加状态。需要状态的组件必须用 JavaScript 类语法定义为[类（class）](https://react.dev/reference/react/Component)组件。

本课程做了一个稍显激进的决定：从第一天起就只用 hook，以确保我们学的是 React 当下和未来的写法。虽然函数式组件是 React 的未来，学习类语法仍然很重要，因为世上有数十亿行遗留的 React 代码，说不定哪天就轮到你维护。你在互联网上偶然碰到的 React 文档和示例也一样。

课程后面我们会进一步学习 React 类组件。

### 调试 React 应用

普通开发者的很大一部分时间花在调试和阅读现有代码上。时不时我们确实能写上一两行新代码，但大部分时间都在试图弄清某个东西为什么坏了、或者它是怎么工作的。因此，良好的调试习惯和工具极其重要。

幸运的是，在调试方面，React 是一个对开发者极其友好的库。

继续之前，让我们重温一下 Web 开发最重要的法则之一。

<h4>Web 开发第一法则</h4>

> **浏览器的开发者控制台要一直开着。**
>
> 尤其是 <i>Console</i> 标签页应该始终打开，除非有特别的理由查看其他标签页。

代码和网页要**同时、一直**开着。

如果（其实是当）你的代码编译失败，浏览器像圣诞树一样亮起一片：

![错误截图，指向产生错误的代码行](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/1/6x.png)

不要再写更多代码，而是**立即**找到并修复问题。在编程史上，还从没有哪段编译不过的代码，在又写了大量代码之后奇迹般地开始工作。我也非常怀疑这种事会在本课程期间发生。

老派的、靠打印来调试的办法永远是个好主意。如果组件

```js
const Button = ({ onClick, text }) => <button onClick={onClick}>{text}</button>
```

没有按预期工作，开始把它的变量打印到控制台会很有用。要有效地做到这一点，必须把函数改成不那么紧凑的形式，接收整个 props 对象而不立即解构：

```js
const Button = (props) => { 
  console.log(props) // highlight-line
  const { onClick, text } = props
  return (
    <button onClick={onClick}>
      {text}
    </button>
  )
}
```

这样立刻就能看出问题，比如使用组件时某个属性名拼错了。

**注意** 用 _console.log_ 调试时，不要像 Java 那样用加号运算符拼接<i>对象</i>：

```js
console.log('props value is ' + props)
```

这么做的话，你会得到一条没什么信息量的日志：

```js
props value is [object Object]
```

应该用逗号把想打印到控制台的内容分开：

```js
console.log('props value is', props)
```

这样，分开的各项都能在浏览器控制台里进一步查看。

向控制台打印日志绝不是调试应用的唯一方法。在代码任意位置写上 [debugger](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference/Statements/debugger) 命令，就可以在 Chrome 开发者控制台的<i>调试器</i>里暂停应用代码的执行。

一旦执行到 _debugger_ 命令处，程序就会暂停：

![开发者工具中调试器处于暂停状态](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/1/7a.png)

切到 <i>Console</i> 标签页，很容易查看变量的当前状态：

![在控制台查看变量的截图](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/1/8a.png)

找到 bug 的原因后，可以删掉 _debugger_ 命令并刷新页面。

调试器还能让我们用 <i>Sources</i> 标签页右侧的控制按钮逐行执行代码。

不写 _debugger_ 命令也可以使用调试器：在 <i>Sources</i> 标签页里添加断点。组件变量的值可以在 _Scope_ 部分查看：

![开发者工具中的断点示例](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/1/9a.png)

强烈推荐给 Chrome 安装 [React developer tools](https://chrome.google.com/webstore/detail/react-developer-tools/fmkadmapgofadopljbjfkapdkoienihi) 扩展。它会给开发者工具添加一个新的 _Components_ 标签页。这个新标签页可以用来查看应用中的各个 React 元素，以及它们的状态和 props：

![react developer tools 扩展的截图](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/1/10ea.png)

_App_ 组件的状态是这样定义的：

```js
const [left, setLeft] = useState(0)
const [right, setRight] = useState(0)
const [allClicks, setAll] = useState([])
```

开发者工具按定义顺序显示各个 hook 的状态：

![react 开发者工具中 hook 的状态](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/1/11ea.png)

第一个 <i>State</i> 是 <i>left</i> 状态的值，下一个是 <i>right</i> 状态的值，最后一个是 <i>allClicks</i> 状态的值。

你还可以学习如何在 Chrome 里调试 JavaScript，比如看看 [Chrome DevTools 指南视频](https://developer.chrome.com/docs/devtools/javascript)。

### Hook 的规则

要保证应用正确使用基于 hook 的状态函数，有几项限制和[规则](https://react.dev/warnings/invalid-hook-call-warning#breaking-rules-of-hooks)必须遵守。

_useState_ 函数（以及课程后面介绍的 _useEffect_ 函数）<i>不得</i>在循环、条件表达式或任何不是组件定义函数的地方调用。这是为了保证各个 hook 总是按相同的顺序调用，否则应用的行为会错乱。

总结一下，hook 只能在定义 React 组件的函数体内部调用：

```js
const App = () => {
  // these are ok
  const [age, setAge] = useState(0)
  const [name, setName] = useState('Juha Tauriainen')

  if ( age > 10 ) {
    // this does not work!
    const [foobar, setFoobar] = useState(null)
  }

  for ( let i = 0; i < age; i++ ) {
    // also this is not good
    const [rightWay, setRightWay] = useState(false)
  }

  const notGood = () => {
    // and this is also illegal
    const [x, setX] = useState(-1000)
  }

  return (
    //...
  )
}
```

### 再谈事件处理

在本课程往期的教学中，事件处理已经证明是个难点。

因此，我们再回头讲一遍这个话题。

假设我们在开发这样一个简单应用，它有下面这个组件 <i>App</i>：

```js
const App = () => {
  const [value, setValue] = useState(10)

  return (
    <div>
      {value}
      <button>reset to zero</button>
    </div>
  )
}
```

我们希望点击按钮能重置存放在 _value_ 变量里的状态。

要让按钮对点击事件作出反应，必须给它添加一个<i>事件处理函数</i>。

事件处理函数必须始终是函数或函数引用。如果事件处理函数设成其他任何类型的变量，按钮就不会工作。

如果把事件处理函数定义成字符串：

```js
<button onClick="crap...">button</button>
```

React 会在控制台里警告我们：

```js
index.js:2178 Warning: Expected `onClick` listener to be a function, instead got a value of `string` type.
    in button (at index.js:20)
    in div (at index.js:18)
    in App (at index.js:27)
```

下面的尝试同样行不通：

```js
<button onClick={value + 1}>button</button>
```

我们试图把事件处理函数设为 _value + 1_，它只是返回运算结果。React 会好心地在控制台里警告我们：

```js
index.js:2178 Warning: Expected `onClick` listener to be a function, instead got a value of `number` type.
```

这个尝试也行不通：

```js
<button onClick={value = 0}>button</button>
```

这里的事件处理函数不是函数，而是一个变量赋值，React 又会向控制台发出警告。这个尝试还有一个毛病：在 React 里绝不能直接修改状态。

那下面这种呢：

```js
<button onClick={console.log('clicked the button')}>
  button
</button>
```

组件渲染时消息会向控制台打印一次，但点击按钮什么也不发生。事件处理函数里明明有函数 _console.log_，为什么不起作用？

问题在于，事件处理函数定义成了<i>函数调用</i>，也就是说赋给事件处理函数的是该函数的返回值，而 _console.log_ 的返回值是 <i>undefined</i>。

_console.log_ 函数调用在组件渲染时执行，所以控制台只打印了一次。

下面的尝试同样有问题：

```js
<button onClick={setValue(0)}>button</button>
```

我们又一次试图把函数调用设为事件处理函数。这行不通。这次尝试还引出另一个问题：组件渲染时执行 _setValue(0)_，它又使组件重新渲染。重新渲染又再次调用 _setValue(0)_，结果就是无限递归。

想在点击按钮时执行某个特定的函数调用，可以这样做：

```js
<button onClick={() => console.log('clicked the button')}>
  button
</button>
```

现在事件处理函数是一个用箭头函数语法定义的函数 _() => console.log('clicked the button')_。组件渲染时不会调用任何函数，只把箭头函数的引用设给事件处理函数。只有点击按钮时才会调用它。

在应用里重置状态也可以用同样的技巧实现：

```js
<button onClick={() => setValue(0)}>button</button>
```

现在事件处理函数是函数 _() => setValue(0)_。

直接在按钮属性里定义事件处理函数不一定是最好的做法。

你经常会看到事件处理函数定义在单独的地方。在应用的下面这个版本里，我们在组件函数体中定义一个函数，并把它赋给 _handleClick_ 变量：

```js
const App = () => {
  const [value, setValue] = useState(10)

  const handleClick = () =>
    console.log('clicked the button')

  return (
    <div>
      {value}
      <button onClick={handleClick}>button</button>
    </div>
  )
}
```

指向该函数定义的 _handleClick_ 变量，作为 <i>onClick</i> 属性传给按钮：

```js
<button onClick={handleClick}>button</button>
```

当然，事件处理函数可以由多条命令组成。这种情况下我们使用箭头函数较长的花括号语法：

```js
const App = () => {
  const [value, setValue] = useState(10)

  // highlight-start
  const handleClick = () => {
    console.log('clicked the button')
    setValue(0)
  }
   // highlight-end

  return (
    <div>
      {value}
      <button onClick={handleClick}>button</button>
    </div>
  )
}
```

### 返回函数的函数

定义事件处理函数的另一种方式，是使用<i>返回函数的函数</i>。

本课程的任何练习里，你大概都用不到返回函数的函数。如果觉得这个话题特别绕，可以暂时跳过本节，以后再回来看。

把代码做如下修改：

```js
const App = () => {
  const [value, setValue] = useState(10)

  // highlight-start
  const hello = () => {
    const handler = () => console.log('hello world')

    return handler
  }
  // highlight-end

  return (
    <div>
      {value}
      <button onClick={hello()}>button</button>
    </div>
  )
}
```

代码虽然看起来复杂，但能正确工作。

现在事件处理函数设成了一个函数调用：

```js
<button onClick={hello()}>button</button>
```

前面我们说过，事件处理函数不能是函数调用，而必须是函数定义或对函数的引用。那为什么这里用函数调用却行得通？

组件渲染时，执行下面这个函数：

```js
const hello = () => {
  const handler = () => console.log('hello world')

  return handler
}
```

这个函数的<i>返回值</i>是另一个函数，它赋给了 _handler_ 变量。

当 React 渲染这一行时：

```js
<button onClick={hello()}>button</button>
```

它把 _hello()_ 的返回值赋给 onClick 属性。这一行实质上变成了：

```js
<button onClick={() => console.log('hello world')}>
  button
</button>
```

由于 _hello_ 函数返回一个函数，现在事件处理函数就是一个函数。

这个概念有什么用？

我们把代码稍微改一下：

```js
const App = () => {
  const [value, setValue] = useState(10)

  // highlight-start
  const hello = (who) => {
    const handler = () => {
      console.log('hello', who)
    }

    return handler
  }
  // highlight-end  

  return (
    <div>
      {value}
  // highlight-start      
      <button onClick={hello('world')}>button</button>
      <button onClick={hello('react')}>button</button>
      <button onClick={hello('function')}>button</button>
  // highlight-end      
    </div>
  )
}
```

现在应用有三个按钮，它们的事件处理函数由接收一个参数的 _hello_ 函数定义。

第一个按钮定义为

```js
<button onClick={hello('world')}>button</button>
```

事件处理函数是通过<i>执行</i>函数调用 _hello('world')_ 创建的。这个函数调用返回函数：

```js
() => {
  console.log('hello', 'world')
}
```

第二个按钮定义为：

```js
<button onClick={hello('react')}>button</button>
```

创建事件处理函数的调用 _hello('react')_ 返回：

```js
() => {
  console.log('hello', 'react')
}
```

两个按钮各自得到专属的事件处理函数。

返回函数的函数可以用来定义能用参数定制的通用功能。创建事件处理函数的 _hello_ 函数，可以看作一个工厂，生产用来问候用户的定制事件处理函数。

当前的定义稍显啰嗦：

```js
const hello = (who) => {
  const handler = () => {
    console.log('hello', who)
  }

  return handler
}
```

去掉辅助变量，直接返回创建的函数：

```js
const hello = (who) => {
  return () => {
    console.log('hello', who)
  }
}
```

由于 _hello_ 函数只由一条 return 命令组成，可以省略花括号，使用更紧凑的箭头函数语法：

```js
const hello = (who) =>
  () => {
    console.log('hello', who)
  }
```

最后，把所有箭头写在同一行：

```js
const hello = (who) => () => {
  console.log('hello', who)
}
```

用同样的技巧，可以定义把组件状态设为给定值的事件处理函数。把代码做如下修改：

```js
const App = () => {
  const [value, setValue] = useState(10)
  
  // highlight-start
  const setToValue = (newValue) => () => {
    console.log('value now', newValue)  // print the new value to console
    setValue(newValue)
  }
  // highlight-end
  
  return (
    <div>
      {value}
      // highlight-start
      <button onClick={setToValue(1000)}>thousand</button>
      <button onClick={setToValue(0)}>reset</button>
      <button onClick={setToValue(value + 1)}>increment</button>
      // highlight-end
    </div>
  )
}
```

组件渲染时，创建 <i>thousand</i> 按钮：

```js
<button onClick={setToValue(1000)}>thousand</button>
```

事件处理函数设为 _setToValue(1000)_ 的返回值，也就是下面这个函数：

```js
() => {
  console.log('value now', 1000)
  setValue(1000)
}
```

加一按钮声明如下：

```js
<button onClick={setToValue(value + 1)}>increment</button>
```

事件处理函数由函数调用 _setToValue(value + 1)_ 创建，它接收的参数是状态变量 _value_ 的当前值加一。如果 _value_ 的值是 10，那么创建出的事件处理函数就是：

```js
() => {
  console.log('value now', 11)
  setValue(11)
}
```

实现这个功能并不一定要用返回函数的函数。我们把负责更新状态的 _setToValue_ 函数改回普通函数：

```js
const App = () => {
  const [value, setValue] = useState(10)

  const setToValue = (newValue) => {
    console.log('value now', newValue)
    setValue(newValue)
  }

  return (
    <div>
      {value}
      <button onClick={() => setToValue(1000)}>
        thousand
      </button>
      <button onClick={() => setToValue(0)}>
        reset
      </button>
      <button onClick={() => setToValue(value + 1)}>
        increment
      </button>
    </div>
  )
}
```

现在可以把事件处理函数定义成一个用合适参数调用 _setToValue_ 的函数。重置应用状态的事件处理函数就是：

```js
<button onClick={() => setToValue(0)}>reset</button>
```

上面两种定义事件处理函数的方式选哪种，主要看个人喜好。

### 把事件处理函数传给子组件

我们把按钮提取成单独的组件：

```js
const Button = (props) => (
  <button onClick={props.onClick}>
    {props.text}
  </button>
)
```

组件从 _onClick_ prop 得到事件处理函数，从 _text_ prop 得到按钮文字。我们来使用这个新组件：

```js
const App = (props) => {
  // ...
  return (
    <div>
      {value}
      <Button onClick={() => setToValue(1000)} text="thousand" /> // highlight-line
      <Button onClick={() => setToValue(0)} text="reset" /> // highlight-line
      <Button onClick={() => setToValue(value + 1)} text="increment" /> // highlight-line
    </div>
  )
}
```

使用 <i>Button</i> 组件很简单，但向组件传 props 时必须确保用了正确的属性名。

![使用正确属性名的代码截图](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/1/12f.png)

### 不要在组件内部定义组件

我们开始用应用的 <i>Display</i> 组件来显示它的值。

我们修改应用，在 <i>App</i> 组件内部定义一个新组件。

```js
// This is the right place to define a component
const Button = (props) => (
  <button onClick={props.onClick}>
    {props.text}
  </button>
)

const App = () => {
  const [value, setValue] = useState(10)

  const setToValue = newValue => {
    console.log('value now', newValue)
    setValue(newValue)
  }

  // Do not define components inside another component
  const Display = props => <div>{props.value}</div> // highlight-line

  return (
    <div>
      <Display value={value} /> // highlight-line
      <Button onClick={() => setToValue(1000)} text="thousand" />
      <Button onClick={() => setToValue(0)} text="reset" />
      <Button onClick={() => setToValue(value + 1)} text="increment" />
    </div>
  )
}
```

应用看起来仍然能工作，但**不要这样实现组件！**永远不要在组件内部定义其他组件。这种做法毫无好处，只会带来问题。其中一个问题是，React 会把定义在另一个组件内部的组件，在每次渲染时都当成一个「新组件」，这使 React 无法对它进行优化。

我们把 <i>Display</i> 组件函数移到它正确的位置，也就是 <i>App</i> 组件函数之外：

```js
const Display = props => <div>{props.value}</div>

const Button = (props) => (
  <button onClick={props.onClick}>
    {props.text}
  </button>
)

const App = () => {
  const [value, setValue] = useState(10)

  const setToValue = newValue => {
    console.log('value now', newValue)
    setValue(newValue)
  }

  return (
    <div>
      <Display value={value} />
      <Button onClick={() => setToValue(1000)} text="thousand" />
      <Button onClick={() => setToValue(0)} text="reset" />
      <Button onClick={() => setToValue(value + 1)} text="increment" />
    </div>
  )
}
```

### 实用阅读材料

互联网上到处是 React 相关资料。不过我们使用的是新风格的 React，网上找到的绝大部分资料对它来说已经过时。

下面这些链接可能对你有用：

- [React 官方文档](https://react.dev/learn)值得找个时候看看，不过其中大部分内容要到课程后面才用得上。另外，一切与基于类的组件相关的内容都与我们无关；
- [Egghead.io](https://egghead.io) 上的一些课程质量很高，比如 [Start learning React](https://egghead.io/courses/start-learning-react)；最近更新的 [Beginner's Guide to React](https://egghead.io/courses/the-beginner-s-guide-to-react) 也相当不错。两门课介绍的概念在本课程后面也会讲到。**注意** 第一门用的是类组件，后一门用的是新的函数式组件。

### Web 程序员誓言

编程很难。正因如此，作为开发者，我要用一切可能的手段让它变得容易些。

- 我要让浏览器的开发者控制台一直开着。
- 我要小步前进，确保每一步代码都能工作。
- 我要写很多 _console.log_ 语句，确保自己理解代码的行为，并帮助定位问题。
- 如果代码不工作，我不再写更多代码。我要么开始删代码直到它能工作，要么退回到程序还能工作的状态。
- 在课程的 Discord 频道或其他地方求助时，我要把问题提得像样。如何求助见[这一节](http://fullstackopen.com/en/part0/general_info#how-to-get-help-in-discord)。

### 使用大语言模型

[ChatGPT](https://chat.openai.com/auth/login)、[Claude](https://claude.ai/) 和 [GitHub Copilot](https://github.com/features/copilot) 等大语言模型已经证明在软件开发中非常有用。

我个人主要用 GitHub Copilot，它现在已经[原生集成到 Visual Studio Code 中](https://code.visualstudio.com/docs/copilot/overview)
提醒一下，如果你是大学生，可以通过 [GitHub Student Developer Pack](https://education.github.com/pack) 免费使用 Copilot Pro。

Copilot 在多种场景下都很有用。比如，可以用文字描述想要的功能，让 Copilot 为打开的文件生成代码：

![vscode 中的 copilot 输入框](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/1/gpt1.png)

如果代码看起来不错，Copilot 就把它添加到文件里：

![copilot 添加的代码](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/1/gpt2.png)

在我们的例子里，Copilot 只创建了一个按钮，事件处理函数 _handleResetClick_ 没有定义。

事件处理函数也可以生成。写出函数的第一行，Copilot 就会给出要生成的功能：

![copilot 的代码建议](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/1/gpt3.png)

在 Copilot 的聊天窗口里，可以要求它解释选中代码区域的功能：

![copilot 在聊天窗口中解释选中代码的工作方式](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/1/gpt4.png)

Copilot 对调试也有帮助。把错误信息复制到 Copilot 的聊天窗口里，你会得到问题的解释和修复建议：

![copilot 解释错误并给出修复建议](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/1/gpt5.png)

Copilot 的聊天功能还可以创建更大块的功能。比如下图展示了 Copilot 用 _useState_ hook 创建一个登录组件。

![copilot 按要求创建登录组件](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/1/gpt6.png)

Copilot 和其他语言模型在编程中的用处因情况而异。语言模型最大的问题是[幻觉（hallucination）](https://en.wikipedia.org/wiki/Hallucination_(artificial_intelligence))。大语言模型有时生成看似正确、实则完全错误的回答。在编程中，幻觉代码里的错误往往很快就能发现，因为代码跑不起来。不过，语言模型生成的有些代码起初能运行，却仍藏着问题，比如逻辑错误或安全漏洞。

把语言模型用于软件开发的另一个问题是，它们很难「理解」较大的项目。语言模型的一大局限是无法跨多个文件实施改动。语言模型目前也无法对代码做概括复用。比如，程序员要求的新功能本可以用现有的函数或组件实现（哪怕稍作调整），语言模型却可能用不上它们。这会让代码库质量恶化，因为语言模型生成了重复的函数和组件。更多信息见[这篇文章](https://visualstudiomagazine.com/articles/2024/01/25/copilot-research.aspx)。

如果你选择在编程时使用语言模型，请记住：它的产出由你负责。

语言模型的快速发展把学编程的学生置于一个两难的境地。既然几乎什么都能从语言模型那里拿到现成的，还值不值得、甚至有没有必要把编程学得很细？

这时值得记起 *The C Programming Language* 合著者 [Brian Kerningham](https://en.wikipedia.org/wiki/Brian_Kernighan) 的那句老话：

![人人都知道，调试程序比当初编写它难一倍。所以，如果你写程序时已经使出了全部聪明才智，你又怎么调试它呢？―― Brian Kernighan](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/1/kerningham.png)

换句话说，既然调试比编程难一倍，就不值得写出自己都勉强看懂的代码。如果软件开发者把编程外包给了语言模型，连被调试的代码都看不懂，调试又从何谈起？

到目前为止，语言模型和人工智能的发展仍处于还不能自给自足的阶段，最难的问题还是留给人来解决。正因如此，即使是新手软件开发者，为防万一也必须把编程学得很扎实。也许尽管语言模型在发展，需要的反而是更深入的知识。人工智能做容易的事，而要收拾 AI 捅出的最复杂的烂摊子，需要人。GitHub Copilot 这个产品名起得很好，因为它是副驾驶（copilot），在飞机上协助主驾驶的第二名飞行员。程序员仍然是主驾驶、是机长，是最终承担责任的人。

在整个课程期间，默认关掉 Copilot、只在真正紧急时才依靠它，可能对你自己有好处。

<div class="tasks">

<h3>练习 1.6.-1.14.</h3>

提交练习答案时，先把代码推送到 GitHub，然后在[提交应用](https://studies.cs.helsinki.fi/stats/courses/fullstackopen)的「my submissions」标签页中标记已完成的练习。

记住，一个部分的**全部**练习要**一次性提交**。某个部分的答案一旦提交，**就不能再为该部分提交更多练习**。

<i>有些练习做的是同一个应用。这种情况下只提交应用的最终版本就够了。如果愿意，可以每做完一道练习提交一次 commit，但不是必须的。</i>

某些情况下，你可能还需要在项目根目录运行下面的命令：

```bash
rm -rf node_modules/ && npm i
```

如果（其实是<i>当</i>）你遇到错误信息

> <i>Objects are not valid as a React child</i>

记住[这里](https://fullstackopen.com/en/part1/introduction_to_react#do-not-render-objects)讲过的内容。

<h4> 1.6: unicafe 第 1 步</h4>

和大多数公司一样，赫尔辛基大学的学生餐厅 [Unicafe](https://www.unicafe.fi) 会收集顾客反馈。你的任务是实现一个收集顾客反馈的 Web 应用。反馈只有三个选项：<i>good</i>、<i>neutral</i> 和 <i>bad</i>。

应用必须显示每个类别收到的反馈总数。最终应用可以是这样的：

![反馈选项的截图](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/1/13e.png)

注意，应用只需要在单次浏览器会话中工作。刷新页面后，收集到的反馈可以消失。

建议沿用教材和上一道练习使用的结构。文件 <i>main.jsx</i> 如下：

```js
import ReactDOM from 'react-dom/client'

import App from './App'

ReactDOM.createRoot(document.getElementById('root')).render(<App />)
```

可以用下面的代码作为 <i>App.jsx</i> 文件的起点：

```js
import { useState } from 'react'

const App = () => {
  // save clicks of each button to its own state
  const [good, setGood] = useState(0)
  const [neutral, setNeutral] = useState(0)
  const [bad, setBad] = useState(0)

  return (
    <div>
      code here
    </div>
  )
}

export default App
```

<h4>1.7: unicafe 第 2 步</h4>

扩展应用，让它显示关于所收集反馈的更多统计数据：反馈总数、平均分（反馈的分值为：good 1，neutral 0，bad -1）和正面反馈百分比。

![显示平均分和正面百分比的反馈截图](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/1/14e.png)

<h4>1.8: unicafe 第 3 步</h4>

重构应用，把统计数据的显示提取到单独的 <i>Statistics</i> 组件里。应用状态仍应保留在根组件 <i>App</i> 中。

记住，组件不应该定义在其他组件内部：

```js
// a proper place to define a component
const Statistics = (props) => {
  // ...
}

const App = () => {
  const [good, setGood] = useState(0)
  const [neutral, setNeutral] = useState(0)
  const [bad, setBad] = useState(0)

  // do not define a component within another component
  const Statistics = (props) => {
    // ...
  }

  return (
    // ...
  )
}
```

<h4>1.9: unicafe 第 4 步</h4>

修改应用，只有在收集到反馈之后才显示统计数据。

![提示尚无反馈的文字截图](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/1/15e.png)

<h4>1.10: unicafe 第 5 步</h4>

继续重构应用。提取下面两个组件：

- <i>Button</i> 处理每个反馈提交按钮的功能。
- <i>StatisticLine</i> 用来显示单项统计数据，比如平均分。

明确一下：<i>StatisticLine</i> 组件总是只显示一项统计数据，也就是说应用要用多个该组件来渲染全部统计数据：

```js
const Statistics = (props) => {
  /// ...
  return(
    <div>
      <StatisticLine text="good" value={...} />
      <StatisticLine text="neutral" value={...} />
      <StatisticLine text="bad" value={...} />
      // ...
    </div>
  )
}

```

应用状态仍应保留在根组件 <i>App</i> 中。

<h4>1.11*: unicafe 第 6 步</h4>

用 HTML [表格（table）](https://developer.mozilla.org/en-US/docs/Learn/HTML/Tables/Basics)显示统计数据，让应用大致像这样：

![统计表格的截图](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/1/16e.png)

记住让控制台一直开着。如果在控制台里看到这条警告：

![控制台警告](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/1/17a.png)

那就采取必要措施让警告消失。卡住的话，可以试着把错误信息粘贴到搜索引擎里。

<i>错误 _Unchecked runtime.lastError: Could not establish connection. Receiving end does not exist._ 的常见来源是某个 Chrome 扩展。试着打开 _chrome://extensions/_，逐个停用扩展并刷新 React 应用页面，错误最终应该会消失。</i>

**从现在起，确保控制台里看不到任何警告！**

<h4>1.12*: 名言轶事（anecdotes）第 1 步</h4>

软件工程的世界里充满了各种[名言轶事](http://www.comp.nus.edu.sg/~damithch/pages/SE-quotes.htm)，把本领域历久弥新的真理浓缩成一句句短语。

扩展下面的应用，添加一个按钮，点击后显示一条<i>随机的</i>软件工程名言：

```js
import { useState } from 'react'

const App = () => {
  const anecdotes = [
    'If it hurts, do it more often.',
    'Adding manpower to a late software project makes it later!',
    'The first 90 percent of the code accounts for the first 90 percent of the development time...The remaining 10 percent of the code accounts for the other 90 percent of the development time.',
    'Any fool can write code that a computer can understand. Good programmers write code that humans can understand.',
    'Premature optimization is the root of all evil.',
    'Debugging is twice as hard as writing the code in the first place. Therefore, if you write the code as cleverly as possible, you are, by definition, not smart enough to debug it.',
    'Programming without an extremely heavy use of console.log is same as if a doctor would refuse to use x-rays or blood tests when diagnosing patients.',
    'The only way to go fast, is to go well.'
  ]
   
  const [selected, setSelected] = useState(0)

  return (
    <div>
      {anecdotes[selected]}
    </div>
  )
}

export default App
```

文件 <i>main.jsx</i> 的内容与前面的练习相同。

查一查如何在 JavaScript 里生成随机数，比如用搜索引擎或在 [Mozilla Developer Network](https://developer.mozilla.org) 上查。记住，可以直接在浏览器控制台里试验生成随机数等操作。

完成后的应用大致可以是这样：

![随机名言和下一条按钮](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/1/18a.png)

<h4>1.13*: 名言轶事第 2 步</h4>

扩展应用，让用户可以给当前显示的名言投票。

![添加了投票按钮的名言应用](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/1/19a.png)

**注意** 把每条名言的票数存在组件状态的数组或对象里。记住，更新存放在对象、数组等复杂数据结构中的状态，正确做法是复制一份状态。

可以这样复制一个对象：

```js
const votes = { 0: 1, 1: 3, 2: 4, 3: 2 }

const copy = { ...votes }
// increment the property 2 value by one
copy[2] += 1     
```

或者这样复制一个数组：

```js
const votes = [1, 4, 6, 3]

const copy = [...votes]
// increment the value in position 2 by one
copy[2] += 1     
```

在这里用数组可能是更简单的选择。在网上搜索能找到很多关于如何[创建指定长度、全部填零的数组](https://stackoverflow.com/questions/20222501/how-to-create-a-zero-filled-javascript-array-of-arbitrary-length/22209781)的提示。

<h4>1.14*: 名言轶事第 3 步</h4>

现在实现应用的最终版本，显示得票最多的名言：

![得票最多的名言](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/1/20a.png)

如果有多条名言并列第一，只显示其中一条就够了。

这是本课程这一部分的最后一道练习，现在该把代码推送到 GitHub，并在[提交应用](https://studies.cs.helsinki.fi/stats/courses/fullstackopen)的「my submissions」标签页中标记所有已完成的练习了。

</div>
