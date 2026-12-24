> 来源：Full Stack Open 官方英文教材（© University of Helsinki，CC BY-NC-SA 3.0）。中文为海纳协会机器辅助翻译的非官方译文，仅抽查校对，按同一协议共享，仅供非商业学习；版权归原作者所有。

此前我们一直按 React 推荐的做法管理应用状态：把多个组件需要的状态以及处理它们的函数，定义在组件层次结构的[顶层](https://reactjs.org/docs/lifting-state-up.html)组件里。通常大部分状态和处理函数都直接定义在根组件中，再通过 props 传给需要它们的组件。这种做法在一定程度上行得通，但随着应用变大，状态管理会变得很棘手。

### Flux 架构

在 React 发展的早期，Facebook 开发了 [Flux](https://facebookarchive.github.io/flux/docs/in-depth-overview) 架构来缓解状态管理的难题。在 Flux 中，应用状态的管理完全从 React 组件中分离出来，放到外部的 <i>store</i> 里。store 中的状态不能直接修改，只能通过专门为此创建的 <i>action</i> 来修改。

当某个 action 改变了 store 的状态，视图就会重新渲染：

![Action -> Dispatcher -> Store -> View](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/6/flux1.png)

如果使用应用的过程（例如按下一个按钮）需要改变状态，就通过 action 来完成修改，这又会使视图重新渲染：

![Action -> Dispatcher -> Store -> View -> Action -> Dispatcher -> View](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/6/flux2.png)

可见，Flux 为应用状态放在哪里、怎样放以及如何修改状态提供了一套标准做法。

### Redux

遵循 Flux 架构的 [Redux](https://redux.js.org) 在将近十年里一直是 React 应用状态管理的主流方案。本课程直到 2026 年春季也还在使用 Redux。Redux 一直受困于复杂度高和样板代码多。[Redux Toolkit](https://redux-toolkit.js.org/) 推出后情况大为改善，但社区仍在不断开发其他状态管理方案，例如 [MobX](https://mobx.js.org/)、[Recoil](https://recoiljs.org/) 和 [Jotai](https://www.npmjs.com/package/jotai)。它们的受欢迎程度各有起伏。

在这些后起之秀中，最有意思、也毫无疑问最流行的是 [Zustand](https://zustand.docs.pmnd.rs/)，我们也选它作为状态管理方案。Zustand 的流行度看起来已经赶上了 Redux：

![](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/6/redux-vs-rest.png)

### Zustand

我们再实现一次计数器应用，借此熟悉 Zustand：

![渲染出的整数和三个按钮：加号、减号和清零](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/6/1.png)

创建一个新的 Vite 应用并安装 <i>Zustand</i>：

```bash
npm install zustand
```

第一个版本只实现了计数器加一，代码如下：

```bash
import { create } from 'zustand'

const useCounterStore = create(set => ({
  counter: 0,
  increment: () => set(state => ({ counter: state.counter + 1 })),
}))

const App = () => {
  const counter = useCounterStore(state => state.counter)
  const increment = useCounterStore(state => state.increment)

  return (
    <div>
      <div>{counter}</div>
      <div>
        <button onClick={increment}>plus</button>
        <button>minus</button>
        <button>zero</button>
      </div>
      
    </div>
  )
}
```

应用首先用 Zustand 的 [create](https://zustand.docs.pmnd.rs/reference/apis/create) 函数创建 <i>store</i>，也就是全局状态：

```bash
import { create } from 'zustand'

const useCounterStore = create(set => ({
  counter: 0,
  increment: () => set(state => ({ counter: state.counter + 1 })),
}))
```

这个函数接收一个<i>函数</i>作为参数，该函数返回要为应用定义的状态。因此这个参数就是下面这部分：

```js
set => ({
  counter: 0,
  increment: () => set(state => ({ counter: state.counter + 1 })),
})
```

于是状态里定义了值为零的 <i>counter</i>，以及一个函数 <i>increment</i>。

应用的组件可以通过 <i>useCounterStore</i> 函数访问状态中定义的值和函数，这个函数是用 Zustand 的 <i>create</i> 定义的。<i>App</i> 组件使用<i>选择器（selector）</i>从状态中取出 <i>counter</i> 的值和 <i>increment</i> 函数：

```js
const App = () => {
  // highlight-start
  // using selector to pick right part of the store state
  const counter = useCounterStore(state => state.counter)
  const increment = useCounterStore(state => state.increment)
  // highlight-end

  return (
    <div>
      <div>{counter}</div> // highlight-line
      <div>
        <button onClick={increment}>plus</button>  // highlight-line
        <button>minus</button>
        <button>zero</button>
      </div>
      
    </div>
  )
}
```

代码像下面这样把 store 中的计数器值存入一个变量：

```js
const counter = useCounterStore(state => state.counter)
```

这里用到了选择器函数 <i>state => state.counter</i>，它决定从 store 的内容中返回什么。同样，store 中存放的函数也被取出来存入变量 <i>increment</i>。

状态函数 <i>increment</i> 定义如下，它被用作「plus」按钮的点击处理函数：

```js
const useCounterStore = create(set => ({
  counter: 0,
  increment: () => set(state => ({ counter: state.counter + 1 })), // highlight-line
}))
```

单独看一下这个函数的定义：

```js
() => set(state => ({ counter: state.counter + 1 }))
```

这个函数调用了 [set](https://zustand.docs.pmnd.rs/learn/guides/updating-state) 函数，并把另一个函数作为参数传给它。这个作为参数传入的函数定义了状态如何变化：

```js
state => ({ counter: state.counter + 1 })
```

它是下面写法的简写：

```js
state => {
  return { counter: state.counter + 1 }
}
```

这个函数返回一个新状态，新状态是根据旧状态计算出来的，旧状态可以通过参数 <i>state</i> 访问。例如，如果旧状态是：

```js
{
  counter: 1,
  increment: // function definition
}
```

那么新状态就变成：

```js
{
  counter: 2,
  increment: // function definition
}
```

状态里也始终包含修改状态的函数 <i>increment</i>。

状态转换函数

```js
state => ({ counter: state.counter + 1 })
```

只影响状态中 <i>counter</i> 的值。

没有什么能阻止我们在状态转换函数里改掉状态中的函数。例如，如果这样定义它：

```js
state => {
  return {
    counter: state.counter + 1 ,
    increment: console.log('increment broken')
  }
}
```

那么加一按钮只有第一次有效，之后再按按钮只会向控制台打印内容。

当这样设置新状态时：

```js
state => ({ counter: state.counter + 1 })
```

状态中只有 <i>counter</i> 键的值会更新；新状态是把旧状态与状态修改函数的返回值合并得到的。正因如此，下面这个状态转换函数：

```js
state => ({})
```

对状态完全没有影响。

我们把剩下几个按钮的功能也补全：

```js
const useCounterStore = create(set => ({
  counter: 0,
  increment: () => set(state => ({ counter: state.counter + 1 })),
  decrement: () => set(state => ({ counter: state.counter - 1 })),
  zero: () => set(() => ({ counter: 0 })),  
}))

const App = () => {
  const counter = useCounterStore(state => state.counter)
  const increment = useCounterStore(state => state.increment)
  const decrement = useCounterStore(state => state.decrement)
  const zero = useCounterStore(state => state.zero)

  return (
    <div>
      <div>{counter}</div>
      <div>
        <button onClick={increment}>plus</button>
        <button onClick={decrement}>minus</button>
        <button onClick={zero}>zero</button>
      </div>
      
    </div>
  )
}
```

> #### set 和 state 是从哪里来的？
>
> <i>set</i> 从哪里来？它是 Zustand 的 <i>create</i> 函数提供的辅助函数，用来更新状态。<i>create</i> 会调用它收到的参数函数，并自动把 <i>set</i> 传给它。你不需要自己调用或导入它，Zustand 会处理好。
>
> <i>state</i> 又从哪里来？当传给 <i>set</i> 的参数是一个函数（而不是直接传一个新的状态对象）时，Zustand 会以 store 的当前状态为实参调用这个函数。这样，更新状态的函数就能读到旧状态，从而计算出新状态。

### 在不同组件中使用状态

我们重构应用：把 store 的定义移到单独的文件 <i>store.js</i>，并把视图拆成多个组件，每个组件定义在各自的文件里。

<i>store.js</i> 的内容很直白：

```js
export const useCounterStore = create(set => ({
  counter: 0,
  increment: () => set(state => ({ counter: state.counter + 1 })),
  decrement: () => set(state => ({ counter: state.counter - 1 })),
  zero: () => set(() => ({ counter: 0 })),  
}))
```

<i>App</i> 组件简化为：

```js
import Display from './Display'
import Controls from './Controls'

const App = () => {
  return (
    <div>
      <Display />
      <Controls />
    </div>
  )
}

export default App
```

值得注意的是，<i>App</i> 组件不再向子组件传递状态。事实上，这个组件完全不接触状态，store 的定义已经彻底分离到组件之外。

渲染计数器值的组件很简单：

```js
import { useCounterStore } from './store'

const Display = () => {
  const counter = useCounterStore(state => state.counter)

  return (
    <div>{counter}</div>
  )
}

export default Display
```

这个组件通过定义 store 的 <i>useCounterStore</i> 函数访问计数器的值。这在很多方面都很方便，例如不需要再通过 props 把状态传给组件。

定义按钮的组件如下：

```js
import { useCounterStore } from './store'

const Controls = () => {
  const increment = useCounterStore(state => state.increment)
  const decrement = useCounterStore(state => state.decrement)
  const zero = useCounterStore(state => state.zero)

  return (
    <div>
      <button onClick={increment}>plus</button>
      <button onClick={decrement}>minus</button>
      <button onClick={zero}>zero</button>
    </div>
  )
}

export default Controls
```

<i>useCounterStore</i> 函数接收一个选择器函数作为参数，由它决定使用状态的哪一部分。例如：

```js
  const increment = useCounterStore(state => state.increment)
```

这里选择器函数 <i>state => state.increment</i> 从状态中挑出 <i>increment</i> 键的值（也就是让计数器加一的函数），并存入变量 <i>increment</i>。

我们也可以像下面这样访问整个状态：

```js
  const state = useCounterStore()
  // does the same as useCounterStore(state => state), i.e., selects the entire state
```

然后就可以用点号写法引用计数器的值和那些函数，即 <i>state.counter</i> 和 <i>state.increment</i>。

自然会有一个问题：能不能用解构一次取出状态的多个部分：

```js
import { useCounterStore } from './store'

const Controls = () => {
  const { increment, decrement, zero } = useCounterStore() // highlight-line

  return (
    <div>
      <button onClick={increment}>plus</button>
      <button onClick={decrement}>minus</button>
      <button onClick={zero}>zero</button>
    </div>
  )
}

export default Controls
```

这样写能用，但有一个明显的缺点。解构会导致每次计数器值变化时 <i>Controls</i> 组件都重新渲染，尽管它只显示按钮，并不显示数值本身。

因此 Zustand 的最佳实践是：只从状态中选取当前组件真正需要的那些部分。组件只有在自己选取的那部分状态变化时才会重新渲染。如果改成这样写：

```js
  const increment = useCounterStore((state) => state.increment)
  const decrement = useCounterStore((state) => state.decrement)
  const zero = useCounterStore((state) => state.zero) 
```

组件就不再对计数器值的变化做出反应，因为它没有从状态中选取这个值。

### 重新组织状态

不过，只要像下面这样重新组织状态，就能得到一个相当漂亮的方案：

```js
export const useCounterStore = create(set => ({
  counter: 0,
  actions: {
    increment: () => set(state => ({ counter: state.counter + 1 })),
    decrement: () => set(state => ({ counter: state.counter - 1 })),
    zero: () => set(() => ({ counter: 0 })),
  }  
}))
```

修改状态的函数现在归到了单独的键 <i>actions</i> 下，可以整体选取再解构：

```js
const Controls = () => {
  
  const { increment, decrement, zero } = useCounterStore(state => state.actions)

  return (
    <div>
      <button onClick={increment}>plus</button>
      <button onClick={decrement}>minus</button>
      <button onClick={zero}>zero</button>
    </div>
  )
}
```

现在不会发生重新渲染了，因为从状态中只选取了函数，而它们在 store 的整个生命周期内保持不变。

按照一些[最佳实践](https://tkdodo.eu/blog/working-with-zustand#only-export-custom-hooks)，不建议把定义整个状态的函数导出给整个应用使用。应当基于它创建若干更小的视图，只暴露状态中必要的部分。我们把 <i>store.js</i> 修改如下：

```js
import { create } from 'zustand'

const useCounterStore = create(set => ({
  counter: 0,
  actions: {
    increment: () => set(state => ({ counter: state.counter + 1 })),
    decrement: () => set(state => ({ counter: state.counter - 1 })),
    zero: () => set(() => ({ counter: 0 })),
  }  
}))

// the hook functions that are used elsewhere in app
export const useCounter = () => useCounterStore(state => state.counter)
export const useCounterControls = () => useCounterStore(state => state.actions)
```

现在，在定义状态的模块之外可以使用两个函数：调用后返回计数器值的 <i>useCounter</i>，以及返回修改计数器值的函数的 <i>useCounterControls</i>。用法略有变化：

```js
import { useCounter } from './store' // highlight-line

const Display = () => {
  const counter = useCounter() // highlight-line

  return (
    <div>{counter}</div>
  )
}
```

```js
import { useCounterControls } from './store' // highlight-line

const Controls = () => {
  const { increment, decrement, zero } = useCounterControls() // highlight-line

  return (
    <div>
      <button onClick={increment}>plus</button>
      <button onClick={decrement}>minus</button>
      <button onClick={zero}>zero</button>
    </div>
  )
}
```

这样使用状态时，就不再需要写选择器函数了，因为它们已经藏在新辅助函数的定义里。

细心的读者可能注意到了，与 Zustand 相关的函数名字都以 <i>use</i> 开头。原因是 Zustand 的 <i>create</i> 函数返回的函数（本例中的 <i>useCounterStore</i>）是一个 React [自定义 hook（custom hook）](https://react.dev/learn/reusing-logic-with-custom-hooks)函数。我们自己写的辅助函数 <i>useCounter</i> 和 <i>useCounterControls</i> 本质上也是自定义 hook，因为它们内部封装了对自定义 hook <i>useCounterStore</i> 的使用。

自定义 hook 有一套规则，例如名字应当总是以 <i>use</i> 开头。[第 1 部分](https://fullstackopen.com/en/part1/a_more_complex_state_debugging_react_apps#rules-of-hooks)讲过的 [hook 规则](https://react.dev/warnings/invalid-hook-call-warning)同样适用于自定义 hook！

<div class="tasks">

### 提交用仓库

与课程之前的部分不同，本部分的练习在一个单独的仓库里完成。

现在新建一个仓库，把这个仓库 https://github.com/fullstack-hy2020/fs-statemanagement 的内容复制进去

仓库里的全部内容（.git 目录除外）都必须复制到你仓库的根目录。因此，你的提交仓库根目录的内容应当正好如下：

```bash
.git 
.github
.gitignore
unicafe
unicafe-tests
anecdotes
anecdotes-tests
query-anecdotes
query-anecdotes-tests
```

本部分练习中开发的所有应用还配有自动化测试。

**从 9 月 21 日起，提交的作业必须通过测试**

### 练习 1

#### 6.1：重做 Unicafe

第一个练习：现在请你写一个第 1 部分 Unicafe 练习的新版本，应用的状态管理要使用 Zustand。

在 unicafe 目录中实现该应用原有的全部功能。

你的应用在外观和功能上应当与第 1 部分相同：

![](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/1/16e.png)

#### 附加：Unicafe 测试

**从 9 月 21 日起，提交的作业必须通过测试**

练习仓库 https://github.com/fullstack-hy2020/fs-statemanagement 中包含本部分练习所开发的全部应用的测试。现在在本地运行上一个练习的测试：

```bash
cd unicafe-tests
npm install
npx playwright install chromium
npm test
```

所有测试都应该通过，如果没有，请修改你的代码。

文件 .github/workflows/unicafe-tests.yaml 定义了一个 GitHub Actions 工作流，当你把代码推送到 GitHub 时，它会在那里运行测试。

像下面这样修改该文件，启用测试：

```bash
name: Unicafe tests

on:
  push:
  // highlight-start
    branches: [main] 
      // highlight-end
```

把代码推送到 GitHub，并确认测试通过：

![](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/6/tests1.png)

</div>

### Zustand 版笔记应用

我们的目标是为熟悉的笔记应用做一个基于 Zustand 的版本。

应用的第一个版本如下。<i>App</i> 组件：

```js
import { useNotes } from './store'

const App = () => {
  const notes = useNotes()

  return (
    <div>
      <ul>
        {notes.map(note => (
          <li key={note.id}>
            {note.important ? <strong>{note.content}</strong> : note.content}
          </li>
        ))}
      </ul>
    </div>
  )
}
export default App
```

store 最初的定义如下：

```js
import { create } from 'zustand'

const useNoteStore = create(set => ({
  notes: [
    {
      id: 1,
      content: 'Zustand is less complex than Redux',
      important: true,
    },
  ],
}))

export const useNotes = () => useNoteStore(state => state.notes)
```

目前应用还没有添加新笔记的功能，store 也还不支持。状态在初始化时已经放入了一条笔记，好让我们验证应用能成功渲染状态。

### 纯函数与不可变对象

添加笔记的 action，第一次尝试如下：

```js
note => set(
          state => {
            state.notes.push(note)
            return state
          }
        )
```

这个函数接收一条笔记作为参数，返回一个在旧状态 <i>state</i> 上添加了新笔记的状态。

可是这个写法违反了规则。Zustand 的[文档](https://zustand.docs.pmnd.rs/learn/guides/immutable-state-and-merging)指出：<i>和 React 的 useState 一样，我们需要以不可变的方式更新状态</i>。我们知道，<i>state.notes.push</i> 会直接修改（mutate）状态对象，所以必须换一种写法。

正确的做法是使用例如 [Array.concat](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference/Global_Objects/Array/concat) 函数，它不会修改现有状态，而是创建一个添加了新笔记的新副本：

```js
note => set(
          state => {
            return { notes: state.notes.concat(note) }
          }
        )
```

现在 store 的定义如下：

```js
import { create } from 'zustand'

const useNoteStore = create(set => ({
  notes: [],
  actions: {
    add: note => set(
      state => ({ notes: state.notes.concat(note) })
    )
  }
}))

export const useNotes = () => useNoteStore(state => state.notes)
export const useNoteActions = () => useNoteStore(state => state.actions)
```

> #### 数组展开语法
>
> 另一种常见的等价写法是使用数组[展开](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference/Operators/Spread_syntax)语法：
>
> ```js
> state => ({ notes: [...state.notes, note] })
> ```
>
> 这里用展开语法把 <i>state.notes</i> 数组的每个元素展开，组成一个新数组，再把新笔记追加到末尾。用展开语法还是 <i>concat</i> 函数，看个人喜好。

严格地说，用 Zustand 创建的状态是[不可变的（immutable）](https://developer.mozilla.org/en-US/docs/Glossary/Immutable)，修改状态的 action 函数必须是[纯函数（pure function）](https://en.wikipedia.org/wiki/Pure_function)。

纯函数是指<i>不产生副作用</i>、并且用相同参数调用时总是返回相同结果的函数。

### 非受控表单

给应用加上创建新笔记的功能：

```js
import { useNotes, useNoteActions } from './store'

const App = () => {
  const notes = useNotes()
  const { add } = useNoteActions() // highlight-line

  const generateId = () => Number((Math.random() * 1000000).toFixed(0))  // highlight-line

 // highlight-start
  const addNote = (e) => {
    e.preventDefault()
    const content = e.target.note.value
    add({ id: generateId(), content, important: false })
    e.target.reset()
  }
   // highlight-end

  return (
    <div>
     // highlight-start
      <form onSubmit={addNote}>
        <input name="note" />
        <button type="submit">add</button>
      </form>
       // highlight-end
      <ul>
        {notes.map(note => (
          <li key={note.id}>
            {note.important ? <strong>{note.content}</strong> : note.content}
          </li>
        ))}
      </ul>
    </div>
  )
}
```

实现相当直接。添加新笔记这一处值得注意的是：与之前用 React 实现的表单不同，我们<i>没有</i>把表单字段的值绑定到 <i>App</i> 组件的状态上。React 把这类表单称为[非受控（uncontrolled）](https://react.dev/learn/sharing-state-between-components#controlled-and-uncontrolled-components)表单。

> 非受控表单有一些局限。例如，它无法做到即时显示校验提示、根据内容禁用提交按钮等等。不过对我们这次的用途来说它很合适。
如果你愿意，可以在[这里](https://goshakkk.name/controlled-vs-uncontrolled-inputs-react/)进一步了解这个话题。

表单非常简单：

```js
<form onSubmit={addNote}>
  <input name="note" />
  <button type="submit">add</button>
</form>
```

这个表单值得注意的一点是输入框带有 name 属性，这样处理函数就能访问该字段的值。

添加笔记的处理函数同样很直白：

```js
  const addNote = (e) => {
    e.preventDefault()
    const content = e.target.note.value
    add({ id: generateId(), content, important: false })
    e.target.reset()
  }
```

内容通过 <i>e.target.note.value</i> 从表单的文本框中取出并存入一个变量，再作为参数传给添加笔记的函数 <i>add</i>。

最后一行 <i>e.target.reset()</i> 清空表单。

应用当前的完整代码见 [GitHub](https://github.com/fullstack-hy2020/zustand-notes/tree/part6-1) 的 <i>part6-1</i> 分支。

### 更多组件和功能

我们把应用拆成更多组件：创建新笔记、笔记列表和单条笔记的显示，分别放进各自的组件。

修改后的 <i>App</i> 组件很简单：

```js
const App = () => (
  <div>
    <NoteForm />
    <NoteList />
  </div>
)
```

创建笔记的部分，即 <i>NoteForm</i>，没有什么特别之处，这里就不展示代码了。

负责列出笔记的组件 <i>NoteList</i> 如下：

```js
import { useNotes } from './store'
import Note from './Note'

const NoteList = () => {
  const notes = useNotes()

  return (
    <ul>
      {notes.map(note => (
        <Note key={note.id} note={note} />
      ))}
    </ul>
  )
}
```

这个组件从 store 中取出笔记列表，为每条笔记创建一个对应的 <i>Note</i> 组件，并把笔记数据作为 props 传入：

```js
const Note = ({ note }) => (
  <li>
    {note.important ? <strong>{note.content}</strong> : note.content}
  </li>
)
```

我们再加上切换笔记重要性的功能。修改后的组件如下：

```js
import { useNoteActions } from './store'

const Note = ({ note }) => {
  const { toggleImportance } = useNoteActions() // highlight-line

  return (
    <li>
      {note.important ? <strong>{note.content}</strong> : note.content}
      // highlight-start
      <button onClick={() => toggleImportance(note.id)}>
        {note.important ? 'make not important' : 'make important'}
      </button>
      // highlight-end
    </li>
  )
}
```

组件从 <i>useNoteActions</i> 的返回值中解构出切换重要性的函数，并在点击切换按钮时调用它。

切换重要性的函数实现如下：

```js
import { create } from 'zustand'

const useNoteStore = create(set => ({
  notes: [],
  actions: {
    add: note => set(
      state => ({ notes: state.notes.concat(note) })
    ),
    // highlight-start
    toggleImportance: id => set(
      state => ({
        notes: state.notes.map(note =>
          note.id === id ? { ...note, important: !note.important } : note
        )
      })
    )
     // highlight-end
  }
}))

```

这个函数接收要修改的笔记的 id 作为参数。新状态是用 <i>map</i> 函数从旧状态生成的：其余旧笔记原样保留，只有要修改的那条笔记生成一个重要性取反的版本：

```js
{ ...note, important: !note.important } 
```

应用当前的完整代码见 [GitHub](https://github.com/fullstack-hy2020/zustand-notes/tree/part6-2) 的 <i>part6-2</i> 分支。

<div class="tasks">

### 练习 6.2.-6.5.

我们来实现第 1 部分那个名言投票应用的新版本。

以提交仓库中 *anecdotes* 目录里的项目为基础完成你的解答。

#### 6.2：名言应用，第 1 步

实现给名言投票的功能。票数必须存放在 Zustand 的 store 中。

#### 6.3：名言应用，第 2 步

给应用加上添加新名言的功能。

添加表单可以像前面的示例那样保持[非受控](https://fullstackopen.com/en/part6/flux_architecture_and_zustand#uncontrolled-form)。

#### 6.4：名言应用，第 3 步

把创建新名言的部分拆到单独的组件 <i>AnecdoteForm</i> 中，把名言列表的显示拆到单独的组件 <i>AnecdoteList</i> 中。

完成本练习后，<i>App</i> 组件应当如下所示：

```js
import AnecdoteForm from './components/AnecdoteForm'
import AnecdoteList from './components/AnecdoteList'

const App = () => {
  return (
    <div>
      <h2>Anecdotes</h2>
      <AnecdoteList />
      <AnecdoteForm />
    </div>
  )
}

export default App
```

#### 6.5：名言应用，第 4 步

确保名言按票数从高到低排列。

**注意**：本练习建议使用 [Array.toSorted](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference/Global_Objects/Array/toSorted) 函数，它不会对原数组排序，而是创建一个排好序的副本。这是因为 Zustand 的状态不允许直接修改！

完成前面这些练习后，应用应当是这样的：

![应用渲染出多条名言，每条还显示得票数和一个投票按钮](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/6/u2.png)

</div>
