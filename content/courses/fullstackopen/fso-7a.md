> 来源：Full Stack Open 官方英文教材（© University of Helsinki，CC BY-NC-SA 3.0）。中文为海纳协会机器辅助翻译的非官方译文，仅抽查校对，按同一协议共享，仅供非商业学习；版权归原作者所有。

本部分的练习和之前的略有不同。和往常一样，本章有一些与理论相关的练习；本部分的其他章节没有单独的练习。

此外，本部分还包含一组较大的练习，继续扩展第 4、5 部分构建的 BlogList 应用。这组练习见[这里](https://fullstackopen.com/en/part7/exercises_extending_the_bloglist)。

### React Hook

React 提供 18 个不同的[内置 hook](https://react.dev/reference/react/hooks)，其中最常用的是我们已经大量使用过的 [useState](https://react.dev/reference/react/useState) 和 [useEffect](https://react.dev/reference/react/useEffect)。

在[第 5 部分](https://fullstackopen.com/en/part5/props_children_and_component_refs#references-to-components-with-ref)，我们用了 [useRef](https://react.dev/reference/react/useRef) 和 [useImperativeHandle](https://react.dev/reference/react/useImperativeHandle)，它们让一个组件能把自己的函数开放给其他组件使用。在[第 6 部分](https://fullstackopen.com/en/part6/react_query_use_reducer_and_the_context)，我们用 [useContext](https://react.dev/reference/react/useContext) 实现了全局状态。

近几年，hook 已经成为各个库开放 API 的标准方式。本课程中我们已经见过几个例子：[Zustand](https://zustand-demo.pmnd.rs/) 提供 <i>useStore</i> 访问全局状态，[React Router](https://reactrouter.com/) 提供 <i>useNavigate</i> 和 <i>useParams</i> 做编程式导航和读取 URL 参数，[React Query](https://tanstack.com/query/latest) 提供 <i>useQuery</i> 和 <i>useMutation</i> 管理服务端状态。

[第 1 部分](https://fullstackopen.com/en/part1/a_more_complex_state_debugging_react_apps#rules-of-hooks)提到过，hook 不是普通函数，使用时必须遵守一定的[规则或限制](https://react.dev/warnings/invalid-hook-call-warning#breaking-rules-of-hooks)。我们回顾一下使用 hook 的规则，以下内容原样摘自 React 官方文档：

**不要在循环、条件或嵌套函数中调用 Hook。** 应当始终在 React 函数的顶层使用 Hook。

**只能在 React 渲染函数组件时调用 Hook：**

- 在函数组件函数体的顶层调用。
- 在自定义 Hook 函数体的顶层调用。

有一个现成的 [ESlint 插件](https://www.npmjs.com/package/eslint-plugin-react-hooks)可以用来检查应用是否正确使用了 hook：

![vscode 错误提示：useState 被条件性调用](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/7/60ea.png)

除了我们用过的 hook，React 还提供了几个值得了解的内置 hook。本节看其中两个与性能优化有关的 <i>useMemo</i> 和 <i>useCallback</i>。之后转向自定义 hook，它能把任意组合的 hook 打包成你自己的可复用函数。

### useMemo

React 组件每次重新渲染时，整个函数体都会重新执行。对大多数组件这没有问题，但偶尔某个组件要做开销很大的计算，例如过滤一个很大的列表、给数据排序或推导一个复杂的值，每次渲染都重算一遍就浪费时间了。

[useMemo](https://react.dev/reference/react/useMemo) 让你在多次渲染之间缓存计算结果。它接收一个执行计算的函数和一个依赖数组。只有某个依赖变化时 React 才重新运行这个函数，否则返回之前缓存的结果。

来看一个组件，它渲染按搜索词过滤后的一个大列表：

```js
import { useState } from 'react'

const expensiveCalculation = () => {
  let sum = 0
  for (let i = 0; i < 100000; i++) sum += i
  return sum
}

const ITEMS = Array.from({ length: 10000 }, (_, i) => `item ${i + 1}`)

const FilteredList = () => {
  const [filter, setFilter] = useState('')
  const [darkMode, setDarkMode] = useState(false)

  console.log('filtering...')
  const filtered = ITEMS.filter(item => {
    expensiveCalculation()
    return item.includes(filter)
  })

  return (
    <div style={{ background: darkMode ? '#333' : '#fff' }}>
      <input
        value={filter}
        onChange={e => setFilter(e.target.value)}
        placeholder="filter items"
      />
      <button onClick={() => setDarkMode(!darkMode)}>toggle dark mode</button>
      <ul>
        {filtered.map(item => <li key={item}>{item}</li>)}
      </ul>
    </div>
  )
}

export default FilteredList
```

现在过滤列表要花一些时间，部分原因是我们人为加的延迟。

这个组件的问题是：点击深色模式按钮也会把 10000 个条目全部重新过滤一遍，尽管过滤文本根本没变。

用 <i>useMemo</i> 可以解决：

```js
import { useState, useMemo } from 'react' // highlight-line

const FilteredList = () => {
  const [filter, setFilter] = useState('')
  const [darkMode, setDarkMode] = useState(false)

  const filtered = useMemo(() => {  // highlight-line
    console.log('filtering...')
    return ITEMS.filter(item => {
      expensiveCalculation()
      return item.includes(filter)
    })
  }, [filter])  // highlight-line

  return (
    <div style={{ background: darkMode ? '#333' : '#fff' }}>
      //...
    </div>
  )
}
```

用了 <i>useMemo</i> 之后，开销大的过滤只在 <i>filter</i> 变化时执行。切换深色模式只更新背景色，缓存的过滤结果立即返回。

依赖数组的工作方式与 <i>useEffect</i> 中的完全一样：React 把每个值与上一次渲染时比较。如果全部相同，就复用缓存；只要有一个值不同，就重新运行函数，并把结果缓存给下一次渲染。

<i>useMemo</i> 还可以用来记忆化（memoize）作为 props 传递的对象和数组，避免依赖引用相等判断的子组件做不必要的重新渲染。例如：

```js
const App = () => {
  const [filter, setFilter] = useState('')

  // Without useMemo, 'options' is a new object on every render even if filter hasn't changed
  const options = useMemo(() => ({ caseSensitive: false, filter }), [filter]) // highlight-line

  return <SearchResults options={options} />
}
```

<i>useMemo</i> 是一种性能优化手段，不应默认就用。当计算很快时，[过早记忆化](https://wiki.c2.com/?PrematureOptimization)只增加复杂度而没有收益。先测量，确认某个计算确实是瓶颈后再加 <i>useMemo</i>。

### React.memo

<i>useMemo</i> 缓存组件内部某个计算的结果，而 [React.memo](https://react.dev/reference/react/memo) 换了一个角度：它缓存整个组件的渲染输出。<i>React.memo</i> 不是 hook，而是一个高阶组件（higher-order component），因为它与 <i>useMemo</i> 配合得很好，所以放在这里讲。组件用 <i>React.memo</i> 包裹后，如果它的 props 自上次渲染以来没有变化，React 就跳过它的重新渲染。

```js
const MyComponent = React.memo(({ value }) => {
  console.log('rendered')
  return <div>{value}</div>
})
```

没有 <i>React.memo</i> 时，<i>MyComponent</i> 会在父组件每次渲染时都重新渲染，即使 <i>value</i> 没变。有了它，React 用浅比较对比新旧 props，只有确实发生变化时才重新渲染。

注意 <i>React.memo</i> 只检查 props。如果组件使用了 context 的值或自己的状态，这些变化时它仍然会重新渲染。

<i>React.memo</i> 和 <i>useMemo</i> 天然搭配：<i>useMemo</i> 避免开销大的计算重复执行，<i>React.memo</i> 避免组件本身重新渲染。

如果记忆化的组件每次渲染都收到一个新的函数或对象引用，记忆化就失效了，这时就轮到 <i>useCallback</i> 出场。

### useCallback

组件内部定义的函数在每次渲染时都会作为新对象重新创建。通常这没有什么害处，但在两种特定情况下会成为问题：

- 一个用 [React.memo](https://react.dev/reference/react/memo) 包裹的子组件把这个函数作为 prop 接收。由于函数每次都是新对象，子组件总认为 prop 变了，照样重新渲染，记忆化就白做了。
- 某个函数被列为 <i>useEffect</i> 或 <i>useMemo</i> 的依赖。每次渲染都新建函数，意味着副作用函数或记忆化计算每次渲染都重新执行。

[useCallback](https://react.dev/reference/react/useCallback) 的解决办法是在多次渲染之间缓存函数本身，只要依赖不变就返回同一个函数对象。它接收一个函数和一个依赖数组，结构与 <i>useMemo</i> 完全相同。

来看一个具体例子。有一个渲染开销很大的 <i>NoteList</i> 组件，所以我们用 <i>React.memo</i> 包裹它：

```js
// React.memo makes this component skip re-rendering if its props haven't changed
const NoteList = memo(({ onDelete, notes }) => {
  console.log('NoteList rendered')
  return (
    <ul>
      {notes.map(note => (
        <li key={note.id}>
          {note.content}
          <button onClick={() => onDelete(note.id)}>delete</button>
        </li>
      ))}
    </ul>
  )
})

const App = () => {
  const [notes, setNotes] = useState([
    { id: 1, content: 'Learn React' },
    { id: 2, content: 'Learn hooks' },
    { id: 3, content: 'Learn useMemo' },
    { id: 4, content: 'Learn useCallback' },
    { id: 5, content: 'Build something cool' },
  ])
  const [newNote, setNewNote] = useState('')

  const handleDelete = (id) => {
    setNotes(notes => notes.filter(note => note.id !== id))
  }

  const handleAdd = () => {
    setNotes(notes => [...notes, { id: Date.now(), content: newNote }])
    setNewNote('')
  }

  return (
    <div>
      <input value={newNote} onChange={e => setNewNote(e.target.value)} />
      <button onClick={handleAdd}>add</button>
      <NoteList notes={notes} onDelete={handleDelete} />
    </div>
  )
}
```

问题在于 <i>handleDelete</i> 在 <i>App</i> 内部定义为普通函数。<i>App</i> 每次重新渲染（在笔记输入框里每敲一个键都会发生）都会创建一个全新的函数对象，并作为 <i>onDelete</i> prop 传给 <i>NoteList</i>。

在 <i>React.memo</i> 看来 prop 变了，所以即使列表本身没变，<i>NoteList</i> 也会重新渲染：

![许多次重新渲染……](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/7/h1.png)

用 <i>useCallback</i> 可以解决，只要依赖不变，它就在多次渲染之间返回同一个函数对象：

```js
import { useState, useCallback, memo } from 'react'

const App = () => {
  const [notes, setNotes] = useState([])
  const [newNote, setNewNote] = useState('')

// highlight-start
  const handleDelete = useCallback((id) => { // highlight-line
    setNotes(notes => notes.filter(note => note.id !== id))
  }, []) // no external dependencies: this function never needs to change
// highlight-end

  // ...
  return (
    // ...
  )
}
```

现在 <i>handleDelete</i> 稳定了：React 每次渲染都返回完全相同的函数对象，于是 <i>React.memo</i> 认为 <i>onDelete</i> prop 没变，完全跳过 <i>NoteList</i> 的重新渲染。

和 <i>useMemo</i> 一样，只有遇到具体问题时才用 <i>useCallback</i>，例如记忆化的子组件做了不必要的重新渲染，或 <i>useEffect</i> 因为函数依赖而运行得太频繁。到处都加只会让代码更难读，却带不来性能收益。

### 自定义 hook

React 允许创建[自定义](https://react.dev/learn/reusing-logic-with-custom-hooks) hook。按 React 的说法，自定义 hook 的主要目的是方便复用组件中使用的逻辑。

> <i>编写自己的 Hook 可以把组件逻辑提取到可复用的函数中。</i>

自定义 hook 是普通的 JavaScript 函数，只要遵守 [hook 规则](https://fullstackopen.com/en/part1/a_more_complex_state_debugging_react_apps#rules-of-hooks)，就可以使用任何其他 hook。此外，自定义 hook 的名字必须以 <i>use</i> 开头。

关键在于：任何在多个组件间重复出现的有状态逻辑，都可以考虑提取为自定义 hook。每次调用同一个 hook 都会创建一份独立的状态。这正是自定义 hook 与普通工具函数的区别。

我们在第 6 部分已经实现过几个自定义 hook。<i>useNotes</i> 和 <i>useNoteActions</i> 是在 [Zustand](https://fullstackopen.com/en/part6/flux_architecture_and_zustand#zustand-notes) 一节创建的，<i>useCounter</i> 定义于 [React Query 与 Context](https://fullstackopen.com/en/part6/react_query_context_api#defining-the-counter-context-in-its-own-file) 一节。

#### 计数器 hook

我们在[第 1 部分](https://fullstackopen.com/en/part1/component_state_event_handlers#event-handling)实现过一个计数器应用，它的值可以加一、减一或清零。应用代码如下：

```js  
import { useState } from 'react'

const App = () => {
  const [counter, setCounter] = useState(0)

  return (
    <div>
      <div>{counter}</div>
      <button onClick={() => setCounter(counter + 1)}>
        plus
      </button>
      <button onClick={() => setCounter(counter - 1)}>
        minus
      </button>      
      <button onClick={() => setCounter(0)}>
        zero
      </button>
    </div>
  )
}
```

我们把计数器逻辑提取到自定义 hook 中。hook 代码如下：

```js
const useCounter = () => {
  const [value, setValue] = useState(0)

  const increase = () => {
    setValue(value + 1)
  }

  const decrease = () => {
    setValue(value - 1)
  }

  const zero = () => {
    setValue(0)
  }

  return {
    value, 
    increase,
    decrease,
    zero
  }
}
```

我们的自定义 hook 内部用 <i>useState</i> hook 创建状态。它返回一个对象，属性包括计数器的值以及操作这个值的函数。

React 组件可以像下面这样使用这个 hook：

```js
const App = () => {
  const counter = useCounter()

  return (
    <div>
      <div>{counter.value}</div>
      <button onClick={counter.increase}>
        plus
      </button>
      <button onClick={counter.decrease}>
        minus
      </button>      
      <button onClick={counter.zero}>
        zero
      </button>
    </div>
  )
}
```

这样就能把 <i>App</i> 组件的状态及其操作完全提取到 <i>useCounter</i> hook 中。管理计数器状态和逻辑现在是自定义 hook 的职责。

同一个 hook 可以在记录左右按钮点击次数的应用中<i>复用</i>：

```js

const App = () => {
  const left = useCounter()
  const right = useCounter()

  return (
    <div>
      {left.value}
      <button onClick={left.increase}>
        left
      </button>
      <button onClick={right.increase}>
        right
      </button>
      {right.value}
    </div>
  )
}
```

这个应用创建了<i>两个</i>完全独立的计数器。第一个赋给变量 <i>left</i>，另一个赋给变量 <i>right</i>。每次调用 <i>useCounter</i> 都创建自己独立的一份状态。

#### 自定义 hook 与组件重新渲染

这里自然会问：使用自定义 hook 的组件到底什么时候重新渲染？

弄清自定义 hook 究竟是什么之后，答案就很简单了。从组件的角度看，自定义 hook 并不是一个单独的实体，它只是组件自身的一段逻辑，被挪到了单独的函数里。这意味着 hook 内部定义的所有状态和副作用都属于调用它的组件，而不属于 hook 本身。

因此，重新渲染的规则与内置 hook 完全相同。当 hook 内部管理的状态变化、它订阅的 context 值变化，或者它内部调用的任何 hook 触发重新渲染时，组件就重新渲染。

另一方面，hook 内部普通变量被重新赋值，或者传给 hook 的实参自己发生变化，并不会引起重新渲染。

不过实参值得仔细看看。向 hook 传一个新值本身不会安排重新渲染，但如果 hook 把这个实参用作 <i>useEffect</i> 或 <i>useMemo</i> 的依赖，实参变化就会让副作用函数或记忆化计算重新执行；如果其中又调用了状态设置函数，组件就会重新渲染。

一个有用的理解方式：设想把自定义 hook 里的代码全部复制粘贴到组件里，重新渲染的行为会一模一样。hook 只是组织代码的一种方式，并不是 React 特殊对待的边界。

```js
const useCounter = () => {
  const [count, setCount] = useState(0) // this state belongs to the calling component
  return { count, increment: () => setCount(c => c + 1) }
}

const MyComponent = () => {
  const { count, increment } = useCounter()
  // re-renders whenever the count state inside the hook is updated
}
```

#### 表单字段 hook

在 React 中处理表单有点麻烦。下面的应用给用户一个表单，要求填写姓名、生日和身高：

```js
const App = () => {
  const [name, setName] = useState('')
  const [born, setBorn] = useState('')
  const [height, setHeight] = useState('')

  return (
    <div>
      <form>
        name: 
        <input
          type='text'
          value={name}
          onChange={(event) => setName(event.target.value)} 
        /> 
        <br/> 
        birthdate:
        <input
          type='date'
          value={born}
          onChange={(event) => setBorn(event.target.value)}
        />
        <br /> 
        height:
        <input
          type='number'
          value={height}
          onChange={(event) => setHeight(event.target.value)}
        />
      </form>
      <div>
        {name} {born} {height} 
      </div>
    </div>
  )
}
```

表单的每个字段都有自己的状态。为了让表单状态与用户输入的数据保持同步，必须给每个 <i>input</i> 元素注册合适的 <i>onChange</i> 处理函数。每个字段的写法完全相同，只是状态变量名不同。这正是自定义 hook 要消除的那种重复。

我们定义自己的自定义 hook <i>useField</i>，简化表单的状态管理：

```js
const useField = (type) => {
  const [value, setValue] = useState('')

  const onChange = (event) => {
    setValue(event.target.value)
  }

  return {
    type,
    value,
    onChange
  }
}
```

这个 hook 函数接收输入框的类型作为参数。它返回 <i>input</i> 需要的全部属性：类型、值和 onChange 处理函数。

这个 hook 可以这样使用：

```js
const App = () => {
  const name = useField('text')
  // ...

  return (
    <div>
      <form>
        <input
          type={name.type}
          value={name.value}
          onChange={name.onChange} 
        /> 
        // ...
      </form>
// ...
      <div>
        {name.value} {born} {height}  // highlight-line
      </div>      
    </div>
  )
}
```

### 展开属性

还可以再简化一点。由于 <i>name</i> 对象恰好包含 <i>input</i> 元素期望作为 props 接收的全部属性，可以用[展开语法](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference/Operators/Spread_syntax)像下面这样把 props 传给元素：

```js
<input {...name} /> 
```

正如 React 文档中的[例子](https://react.dev/learn/updating-objects-in-state#copying-objects-with-the-spread-syntax)所说，下面两种向组件传 props 的方式效果完全相同：

```js
<Greeting firstName='Arto' lastName='Hellas' />

const person = {
  firstName: 'Arto',
  lastName: 'Hellas'
}

<Greeting {...person} />
```

应用简化成了下面的样子：

```js
const App = () => {
  const name = useField('text')
  const born = useField('date')
  const height = useField('number')

  return (
    <div>
      <form>
        name: 
        <input  {...name} /> 
        <br/> 
        birthdate:
        <input {...born} />
        <br /> 
        height:
        <input {...height} />
      </form>
      <div>
        {name.value} {born.value} {height.value}
      </div>
    </div>
  )
}
```

把同步表单状态这些烦人的细节封装进自定义 hook 之后，处理表单就简单多了。

#### 用自定义 hook 持久化状态

自定义 hook 可以组合多个内置 hook，封装更复杂的行为。一个常见需求是把状态持久化到 <i>localStorage</i>，使它在页面刷新后依然存在。下面是一个 <i>useLocalStorage</i> hook，它包装了 <i>useState</i>，并让值与 localStorage 保持同步：

```js
import { useState } from 'react'

const useLocalStorage = (key, initialValue) => {
  const [storedValue, setStoredValue] = useState(() => {
    try {
      const item = window.localStorage.getItem(key)
      return item ? JSON.parse(item) : initialValue
    } catch (error) {
      return initialValue
    }
  })

  const setValue = (value) => {
    try {
      setStoredValue(value)
      window.localStorage.setItem(key, JSON.stringify(value))
    } catch (error) {
      console.error(error)
    }
  }

  return [storedValue, setValue]
}
```

这个 hook 接收一个存储键和一个初始值。首次渲染时它从 localStorage 读取，如果还没有存过任何内容就退回使用 <i>initialValue</i>。返回的设置函数会同时更新 React 状态和 localStorage。

使用它的组件和使用普通 <i>useState</i> 的组件看起来一模一样：

```js
const App = () => {
  const [name, setName] = useLocalStorage('name', '')

  return (
    <div>
      <input value={name} onChange={e => setName(e.target.value)} />
      <p>Hello, {name}! (your name is stored in localStorage)</p>
    </div>
  )
}
```

组件完全不知道背后用到了 localStorage，这件事整个藏在 hook 内部。

### 更多关于 hook 的内容

自定义 hook 不只是复用代码的工具，它还提供了一种把代码拆分成更小的模块化部分的更好方式。

互联网上关于 hook 的有用资料越来越多。下面这些来源值得一看：

- [Awesome React Hooks Resources](https://github.com/rehooks/awesome-react-hooks)
- [Gabe Ragland 的易懂 React Hook 示例](https://usehooks.com/)

<div class="tasks">

### 提交用仓库

与课程之前的部分不同，本部分的练习在一个单独的仓库里完成。

现在新建一个仓库，把这个仓库 https://github.com/fullstack-hy2020/fs-extension 的内容复制进去

仓库里的全部内容（.git 目录除外）都必须复制到你仓库的根目录。因此，你的提交仓库根目录的内容应当正好如下：

```bash
.git 
.github
.gitignore
routed-anecdotes
routed-anecdotes-tests
bloglist
bloglist-tests
```

本部分练习中开发的所有应用还配有自动化测试。

**从 9 月 21 日起，提交的作业必须通过测试**

### 练习 7.1.-7.6.

我们再次回到名言应用。以仓库 https://github.com/fullstack-hy2020/fs-extension 中的 *routed-anecdotes* 目录里的应用作为练习的起点。

#### 7.1：useField hook

把自定义 hook <i>useField</i> 复制到文件 <i>src/hooks/index.js</i> 中。这个 hook 应当管理单个表单输入字段的状态，返回一个带有以下属性的对象：<i>type</i>、<i>value</i> 和 <i>onChange</i>。

如果使用[命名导出](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference/Statements/export#Description)而不是默认导出：

```js
import { useState } from 'react'

export const useField = (type) => { // highlight-line
  const [value, setValue] = useState('')

  const onChange = (event) => {
    setValue(event.target.value)
  }

  return {
    type,
    value,
    onChange
  }
}

// modules can have several named exports
export const useAnotherHook = () => { // highlight-line
  // ...
}
```

那么[导入](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference/Statements/import)要这样写：

```js
import  { useField } from './hooks'

const App = () => {
  // ...
  const username = useField('text')
  // ...
}
```

在创建名言的表单中使用这个 hook。

#### 7.2：带 reset 的 useField

给表单添加一个清空所有输入字段的按钮：

![浏览器中的名言应用，带有 reset 按钮](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/7/e2.png)

扩展 <i>useField</i> hook，让它提供一个用于清空字段值的 <i>reset</i> 函数。

根据你的实现方式，控制台里可能出现下面的警告：

![开发者工具控制台警告 reset prop 的值无效](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/7/62ea.png)

下一个练习会回到这个警告。

#### 7.3：修复展开语法的问题

如果你的实现没有让控制台出现警告，这个练习就已经完成了。

如果控制台里看到 <i>Invalid value for prop \`reset\` on \<input\> tag</i> 警告，请做必要的修改消除它。

出现这个警告的原因是：改动应用之后，下面这个表达式：

```js
<input {...content}/>
```

本质上等同于这个：

```js
<input
  value={content.value} 
  type={content.type}
  onChange={content.onChange}
  reset={content.reset} // highlight-line
/>
```

不应该给 <i>input</i> 元素传 <i>reset</i> 属性。

一个简单的修法是不用展开语法，把所有表单都写成这样：

```js
<input
  value={username.value} 
  type={username.type}
  onChange={username.onChange}
/>
```

但这样做会失去 <i>useField</i> hook 带来的大部分好处。请改为想一个既能解决问题、又仍然方便配合展开语法使用的办法。

#### 7.4：useAnecdotes，第 1 步

项目里已经配置好了 JSON 服务器，可以这样启动：

```bash
npm run server
```

这会启动一个 JSON Server 后端，在 <i>http://localhost:3001/anecdotes</i> 把名言集合作为 REST 资源开放出来。

现有的 <i>services/anecdotes.js</i> 文件包含与后端通信所需的函数（最后一个练习除外）。注意这个服务用 [Fetch API](https://developer.mozilla.org/en-US/docs/Web/API/Fetch_API) 而不是 Axios 发送 HTTP 请求。如果不熟悉 Fetch，请先看[第 6 部分](https://fullstackopen.com/en/part6/complex_state_fetch_testing#fetch-api)再继续。

在 React 中从服务器获取数据的典型写法是这样的：

```js
import { useState, useEffect } from 'react'
import anecdoteService from './services/anecdotes'

const App = () => {
  const [anecdotes, setAnecdotes] = useState([])

  useEffect(() => {
    anecdoteService.getAll().then(data => setAnecdotes(data))
  }, [])

  // ...
}
```

实现一个自定义 hook <i>useAnecdotes</i> 来封装这段与服务器的通信。本练习中 hook 只要能获取全部名言就够了，添加新名言可以在下一个练习处理。

这个 hook 应当这样使用：

```js
// ...
import { useAnecdotes } from './hooks' // highlight-line

const App = () => {
  const { anecdotes } = useAnecdotes() // highlight-line

  const addAnecdote = () => {} // a dummy function to keep code from breaking

  return (
    <Router>
      <div>
        <h1>Software anecdotes</h1>
        <Menu />
        <Routes>
          <Route path="/" element={<AnecdoteList anecdotes={anecdotes} />} />
          <Route path="/create" element={<CreateNew addAnecdote={addAnecdote} />} />
          <Route path="/about" element={<About />} />
        </Routes>
        <Footer />
      </div>
    </Router>
  )
}

export default App
```

**提示**：前面提到过

> 一个有用的理解方式（指 hook 的工作方式）：设想把自定义 hook 里的代码全部复制粘贴到组件里。

现在你要做的差不多是反过来：把组件里相关的代码复制粘贴到 hook 中。这包括 <i>useState</i> 和 <i>useEffect</i> 两个 hook。

#### 7.5：useAnecdotes，第 2 步

扩展 <i>useAnecdotes</i> hook，让它还支持创建新名言。hook 应当提供一个 <i>addAnecdote</i> 函数，把新名言发送到服务器并更新本地状态。

现在 hook 应当可以这样使用：

```js
const { anecdotes, addAnecdote } = useAnecdotes()
```

更新 <i>App</i> 组件，把 <i>addAnecdote</i> 传给 <i>CreateNew</i> 组件，替换掉占位函数。

#### 7.6：useAnecdotes，第 3 步

给 <i>useAnecdotes</i> hook 加上 <i>deleteAnecdote</i> 函数，从服务器删除一条名言并更新本地状态。在列表中每条名言旁边添加删除按钮。

另外重构应用，使名言数据和 hook 函数都不再作为 props 向下传递，而是由需要它们的组件直接调用 <i>useAnecdotes</i>。这样 <i>App</i> 就不再需要充当在组件树中传递数据和回调的中间人。

重构之后，<i>App</i> 应当如下所示：

```js
const App = () => {
  return (
    <Router>
      <div>
        <h1>Software anecdotes</h1>
        <Menu />
        <Routes>
          <Route path="/" element={<AnecdoteList />} />
          <Route path="/create" element={<CreateNew />} />
          <Route path="/about" element={<About />} />
        </Routes>
        <Footer />
      </div>
    </Router>
  )
}
```

#### 附加：测试

**从 9 月 21 日起，提交的作业必须通过测试**

练习仓库 https://github.com/fullstack-hy2020/fs-extension 包含本部分练习中开发的所有应用的测试。现在在本地运行前面练习的测试：

```bash
cd routed-anecdotes-tests
npm install
npx playwright install chromium
npm test
```

所有测试都应该通过，如果没有，请修改你的代码。

文件 .github/workflows/routed-anecdotes.yml 定义了一个 GitHub Actions 工作流，当你把代码推送到 GitHub 时，它会在那里运行测试。

像下面这样修改该文件，启用测试：

```bash
name: Routed anecdotes tests

on:
  push:
  // highlight-start
    branches: [main] 
      // highlight-end
```

把代码推送到 GitHub，并确认测试通过。

</div>
