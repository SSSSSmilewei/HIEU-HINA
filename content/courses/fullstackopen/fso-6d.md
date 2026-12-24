> 来源：Full Stack Open 官方英文教材（© University of Helsinki，CC BY-NC-SA 3.0）。中文为海纳协会机器辅助翻译的非官方译文，仅抽查校对，按同一协议共享，仅供非商业学习；版权归原作者所有。

<div class="tasks">

这里是已从课程中移除的 Redux 相关教材。如果你已经用 Redux 开始学习本部分，可以继续使用这份教材和它的练习；否则建议学习新教材。这份教材将于 2026 年 6 月移除。

</div>

到目前为止，我们一直遵循 React 推荐的状态管理约定：把状态和处理它的函数放在应用组件结构中[较高的层级](https://react.dev/learn/sharing-state-between-components)。应用的大部分状态和修改状态的函数常常直接放在根组件里，状态及其处理方法再通过 props 传给其他组件。这种做法在一定程度上行得通，但应用变大后，状态管理就变得棘手了。

### Flux 架构

多年前 Facebook 就开发了 [Flux](https://facebookarchive.github.io/flux/docs/in-depth-overview) 架构，让 React 应用的状态管理变得更容易。在 Flux 中，状态从 React 组件中分离出来，放进单独的 <i>store</i>。
store 中的状态不直接修改，而是通过各种 <i>action</i> 来修改。

当某个 action 改变了 store 的状态，视图就会重新渲染：

![示意图 action->dispatcher->store->view](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/6/flux1.png)

如果应用上的某个操作（例如按下按钮）需要改变状态，就用一个 action 来完成修改。
这又会使视图重新渲染：

![与上图相同的示意图，但 action 形成回路](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/6/flux2.png)

Flux 为应用状态放在哪里、怎样放以及如何修改提供了一套标准做法。

### Redux

Facebook 有自己的 Flux 实现，但我们将使用 [Redux](https://redux.js.org) 库。它的工作原理相同，但更简单一些。Facebook 现在也用 Redux 取代了最初的 Flux。

我们再实现一次计数器应用，借此认识 Redux：

![浏览器中的计数器应用](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/6/1.png)

创建一个新的 Vite 应用，并用下面的命令安装 </i>redux</i>：

```bash
npm install redux
```

和 Flux 一样，在 Redux 中状态也存放在 [store](https://redux.js.org/tutorials/essentials/part-1-overview-concepts#store) 里。

应用的全部状态都存放在 store 中的<i>一个</i> JavaScript 对象里。我们的应用只需要计数器的值，所以直接把它存进 store。如果状态更复杂，状态中不同的内容会作为对象的不同字段保存。

store 的状态通过 [action](https://redux.js.org/tutorials/essentials/part-1-overview-concepts#actions) 来改变。action 是对象，至少有一个字段用来确定 action 的<i>类型（type）</i>。
例如我们的应用需要下面这样的 action：

```js
{
  type: 'INCREMENT'
}
```

如果 action 还带有数据，可以按需声明其他字段。不过我们的计数应用太简单了，action 只要有 type 字段就够了。

action 对应用状态的影响由 [reducer](https://redux.js.org/tutorials/essentials/part-1-overview-concepts#reducers) 定义。实际上 reducer 就是一个函数，接收当前状态和一个 action 作为参数，<i>返回</i>一个新状态。

现在在 <i>main.jsx</i> 中为应用定义一个 reducer。文件一开始是这样的：

```js
const counterReducer = (state, action) => {
  if (action.type === 'INCREMENT') {
    return state + 1
  } else if (action.type === 'DECREMENT') {
    return state - 1
  } else if (action.type === 'ZERO') {
    return 0
  }

  return state
}
```

第一个参数是 store 中的<i>状态</i>。reducer 根据 _action_ 的类型返回一个<i>新状态</i>。比如当 action 的类型是 <i>INCREMENT</i> 时，状态变为旧值加一；当 action 的类型是 <i>ZERO</i> 时，状态的新值为零。

我们稍微改一下代码。刚才用 if-else 语句来响应 action、改变状态，但写 reducer 最常见的方式是用 [switch](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference/Statements/switch) 语句。

再给参数 <i>state</i> 定义一个[默认值](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference/Functions/Default_parameters) 0。这样即使 store 的状态还没有初始化，reducer 也能工作。

```js
// highlight-start
const counterReducer = (state = 0, action) => {
  // highlight-end
  switch (action.type) {
    case 'INCREMENT':
      return state + 1
    case 'DECREMENT':
      return state - 1
    case 'ZERO':
      return 0
    default: // if none of the above matches, code comes here
      return state
  }
}
```

应用代码里永远不应该直接调用 reducer，只应把它作为参数传给创建 store 的 _createStore_ 函数：

```js
import { createStore } from 'redux' // highlight-line

const counterReducer = (state = 0, action) => {
  switch (action.type) {
    case 'INCREMENT':
      return state + 1
    case 'DECREMENT':
      return state - 1
    case 'ZERO':
      return 0
    default:
      return state
  }
}

const store = createStore(counterReducer) // highlight-line
```

代码编辑器可能会警告 _createStore_ 已弃用（deprecated）。暂时忽略它，下面有更详细的解释。

现在 store 用这个 reducer 处理 <i>action</i>，action 通过 store 的 [dispatch](https://redux.js.org/tutorials/essentials/part-1-overview-concepts#dispatch) 方法<i>派发（dispatch）</i>，也就是「发送」给 store。

```js
store.dispatch({ type: 'INCREMENT' })
```

可以用 [getState](https://redux.js.org/api/store#getstate) 方法查看 store 的状态。

例如下面的代码：

```js
// ...

const store = createStore(counterReducer)

// highlight-start
console.log(store.getState())
store.dispatch({type: 'INCREMENT'})
store.dispatch({type: 'INCREMENT'})
store.dispatch({type: 'INCREMENT'})
console.log(store.getState())
store.dispatch({type: 'ZERO'})
store.dispatch({type: 'DECREMENT'})
console.log(store.getState())
// highlight-end
```

会向控制台打印以下内容：

```
0
3
-1
```

因为一开始 store 的状态是 0。三个 <i>INCREMENT</i> action 之后状态是 3。最后经过 <i>ZERO</i> 和 <i>DECREMENT</i> action，状态为 -1。

store 的第三个重要方法是 [subscribe](https://redux.js.org/api/store#subscribelistener)，用它注册回调函数，每当有 action 派发到 store 时，store 就会调用这些函数。

例如，如果把下面的函数注册到 subscribe，<i>store 中的每次变化</i>都会打印到控制台。

```js
store.subscribe(() => {
  const storeNow = store.getState()
  console.log(storeNow)
})
```

于是代码

```js
// ...

const store = createStore(counterReducer)

// highlight-start
store.subscribe(() => {
  const storeNow = store.getState()
  console.log(storeNow)
})
// highlight-end

// highlight-start
store.dispatch({ type: 'INCREMENT' })
store.dispatch({ type: 'INCREMENT' })
store.dispatch({ type: 'INCREMENT' })
store.dispatch({ type: 'ZERO' })
store.dispatch({ type: 'DECREMENT' })
// highlight-end
```

会打印出以下内容：

```
1
2
3
0
-1
```

计数器应用的代码如下。所有代码都写在同一个文件里，所以 React 代码可以直接使用 <i>store</i>。后面我们会学到组织 React/Redux 代码的更好方式。<i>main.jsx</i> 文件如下：

```js
import ReactDOM from 'react-dom/client'
import { createStore } from 'redux'

const counterReducer = (state = 0, action) => {
  switch (action.type) {
    case 'INCREMENT':
      return state + 1
    case 'DECREMENT':
      return state - 1
    case 'ZERO':
      return 0
    default:
      return state
  }
}

const store = createStore(counterReducer)

const App = () => {
  return (
    <div>
      <div>{store.getState()}</div>
      <button onClick={() => store.dispatch({ type: 'INCREMENT' })}>
        plus
      </button>
      <button onClick={() => store.dispatch({ type: 'DECREMENT' })}>
        minus
      </button>
      <button onClick={() => store.dispatch({ type: 'ZERO' })}>
        zero
      </button>
    </div>
  )
}

const root = ReactDOM.createRoot(document.getElementById('root'))

const renderApp = () => {
  root.render(<App />)
}

renderApp()
store.subscribe(renderApp)
```

代码里有几处值得注意。
<i>App</i> 用 _store.getState()_ 方法向 store 要计数器的值并渲染出来。按钮的事件处理函数向 store <i>派发</i>相应的 action。

store 中的状态改变时，React 无法自动重新渲染应用。因此我们用 _store.subscribe_ 方法注册了渲染整个应用的函数 _renderApp_，让它监听 store 的变化。注意必须立即调用一次 _renderApp_ 方法，否则应用的首次渲染永远不会发生。

### 关于 createStore 的说明

细心的读者会发现函数名 createStore 上面划了一条线。把鼠标移到名字上会出现一段说明：

![vscode 错误提示：createStore 已弃用，请改用 configureStore](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/6/30new.png)

完整的说明如下：

><i>我们建议使用 @reduxjs/toolkit 包的 configureStore 方法，它取代了 createStore。</i>
>
><i>Redux Toolkit 是我们如今推荐的编写 Redux 逻辑的方式，涵盖 store 配置、reducer、数据获取等等。</i>
>
><i>更多细节请阅读这篇 Redux 文档：<https://redux.js.org/introduction/why-rtk-is-redux-today></i>
>
><i>Redux Toolkit 的 configureStore 是 createStore 的改进版，它简化了配置，并有助于避免常见错误。</i>
>
><i>如今除了学习目的，不应该单独使用 redux 核心包。核心 redux 包中的 createStore 方法不会被移除，但我们鼓励所有用户把全部 Redux 代码迁移到 Redux Toolkit。</i>

所以建议不用 <i>createStore</i> 函数，而用稍微「高级」一点的 <i>configureStore</i> 函数；等我们实现了 Redux 的基本功能后也会改用它。

顺带一提：<i>createStore</i> 被标为「deprecated」，这通常意味着该功能会在库的某个更新版本中移除。上面的说明和这个[讨论](https://stackoverflow.com/questions/71944111/redux-createstore-is-deprecated-cannot-get-state-from-getstate-in-redux-ac)表明 <i>createStore</i> 并不会被移除，它被标上 <i>deprecated</i> 状态，理由也许并不完全恰当。所以这个函数并没有过时，只是如今有一种更推荐的新方式能做几乎同样的事。

### Redux 版笔记应用

我们打算把笔记应用改成用 Redux 管理状态。不过先通过一个简化版笔记应用讲几个关键概念。

应用的第一个版本写在 <i>main.jsx</i> 文件中，如下：

```js
import ReactDOM from 'react-dom/client'
import { createStore } from 'redux'

const noteReducer = (state = [], action) => {
  switch (action.type) {
    case 'NEW_NOTE':
      state.push(action.payload)
      return state
    default:
      return state
  }
}

const store = createStore(noteReducer)

store.dispatch({
  type: 'NEW_NOTE',
  payload: {
    content: 'the app state is in redux store',
    important: true,
    id: 1
  }
})

store.dispatch({
  type: 'NEW_NOTE',
  payload: {
    content: 'state changes are made with actions',
    important: false,
    id: 2
  }
})

const App = () => {
  return (
    <div>
      <ul>
        {store.getState().map(note => (
          <li key={note.id}>
            {note.content} <strong>{note.important ? 'important' : ''}</strong>
          </li>
        ))}
      </ul>
    </div>
  )
}

const root = ReactDOM.createRoot(document.getElementById('root'))

const renderApp = () => {
  root.render(<App />)
}

renderApp()
store.subscribe(renderApp)
```

目前应用还没有添加新笔记的功能，不过可以通过派发 <i>NEW\_NOTE</i> action 来添加。

现在 action 有类型和一个 <i>payload</i> 字段，其中放着要添加的笔记：

```js
{
  type: 'NEW_NOTE',
  payload: {
    content: 'state changes are made with actions',
    important: false,
    id: 2
  }
}
```

字段名并不是随便选的。一般约定是 action 恰好有两个字段：<i>type</i> 表示类型，<i>payload</i> 存放随 action 一起的数据。

### 纯函数、不可变

reducer 的最初版本非常简单：

```js
const noteReducer = (state = [], action) => {
  switch (action.type) {
    case 'NEW_NOTE':
      state.push(action.payload)
      return state
    default:
      return state
  }
}
```

现在状态是一个数组。<i>NEW\_NOTE</i> 类型的 action 用 [push](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference/Global_Objects/Array/push) 方法把新笔记添加到状态中。

应用看起来能用，但我们声明的这个 reducer 很糟糕。它违反了 reducer 必须是[纯函数](https://en.wikipedia.org/wiki/Pure_function)这一[基本假定](https://redux.js.org/tutorials/essentials/part-1-overview-concepts#reducers)。

纯函数是这样的函数：<i>不产生任何副作用</i>，并且用相同参数调用时必须总是返回相同的结果。

我们用 _state.push(action.payload)_ 方法向状态添加新笔记，这<i>改变</i>了 state 对象的状态。这是不允许的。用 [concat](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference/Global_Objects/Array/concat) 方法很容易解决问题，它创建一个<i>新数组</i>，包含旧数组的全部元素和新元素：

```js
const noteReducer = (state = [], action) => {
  switch (action.type) {
    case 'NEW_NOTE':
      return state.concat(action.payload) // highlight-line
    default:
      return state
  }
}
```

reducer 的状态必须由[不可变](https://en.wikipedia.org/wiki/Immutable_object)对象组成。状态发生变化时，不修改旧对象，而是<i>用一个改过的新对象替换它</i>。新 reducer 做的正是这件事：用新数组替换旧数组。

我们扩展 reducer，让它能处理修改笔记的重要性：

```js
{
  type: 'TOGGLE_IMPORTANCE',
  payload: {
    id: 2
  }
}
```

由于还没有任何代码用到这个功能，我们用「测试驱动」的方式扩展 reducer。

### 配置测试环境

首先要给项目配置 [Vitest](https://vitest.dev/) 测试库。把它安装为应用的开发依赖：

```js
npm install --save-dev vitest
```

在 <i>package.json</i> 中加一个运行测试的脚本：

```json
{
  // ...
  "scripts": {
    "dev": "vite",
    "build": "vite build",
    "lint": "eslint .",
    "preview": "vite preview",
    "test": "vitest" // highlight-line
  },
  // ...
}
```

为了便于测试，我们把 reducer 的代码移到单独的模块，即文件 <i>src/reducers/noteReducer.js</i>：

```js
const noteReducer = (state = [], action) => {
  switch (action.type) {
    case 'NEW_NOTE':
      return state.concat(action.payload)
    default:
      return state
  }
}

export default noteReducer
```

<i>main.jsx</i> 文件改动如下：

```js
import ReactDOM from 'react-dom/client'
import { createStore } from 'redux'
import noteReducer from './reducers/noteReducer' // highlight-line

const store = createStore(noteReducer)

// ...
```

我们还要加入 [deep-freeze](https://www.npmjs.com/package/deep-freeze) 库，用它可以确保 reducer 被正确定义为不可变函数。
把这个库安装为开发依赖：

```js
npm install --save-dev deep-freeze
```

现在可以写测试了。

### noteReducer 的测试

先为处理 <i>NEW\_NOTE</i> action 写一个测试。测试定义在文件 <i>src/reducers/noteReducer.test.js</i> 中，内容如下：

```js
import deepFreeze from 'deep-freeze'
import { describe, expect, test } from 'vitest'
import noteReducer from './noteReducer'

describe('noteReducer', () => {
  test('returns new state with action NEW_NOTE', () => {
    const state = []
    const action = {
      type: 'NEW_NOTE',
      payload: {
        content: 'the app state is in redux store',
        important: true,
        id: 1
      }
    }

    deepFreeze(state)
    const newState = noteReducer(state, action)

    expect(newState).toHaveLength(1)
    expect(newState).toContainEqual(action.payload)
  })
})
```

用 <i>npm test</i> 运行测试。这个测试确保 reducer 返回的新状态是一个只含一个元素的数组，该元素与 action 的 <i>payload</i> 字段中的对象相同。

<i>deepFreeze(state)</i> 命令保证 reducer 不会改变作为参数传给它的 store 状态。如果 reducer 用 _push_ 命令操作状态，测试就会失败：

![终端显示测试失败，错误提示不应使用 array.push](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/6/2.png)

现在为 <i>TOGGLE\_IMPORTANCE</i> action 写一个测试：

```js
test('returns new state with action TOGGLE_IMPORTANCE', () => {
  const state = [
    {
      content: 'the app state is in redux store',
      important: true,
      id: 1
    },
    {
      content: 'state changes are made with actions',
      important: false,
      id: 2
    }
  ]

  const action = {
    type: 'TOGGLE_IMPORTANCE',
    payload: {
      id: 2
    }
  }

  deepFreeze(state)
  const newState = noteReducer(state, action)

  expect(newState).toHaveLength(2)

  expect(newState).toContainEqual(state[0])

  expect(newState).toContainEqual({
    content: 'state changes are made with actions',
    important: true,
    id: 2
  })
})
```

也就是说，下面这个 action

```js
{
  type: 'TOGGLE_IMPORTANCE',
  payload: {
    id: 2
  }
}
```

必须改变 id 为 2 的笔记的重要性。

reducer 扩展如下：

```js
const noteReducer = (state = [], action) => {
  switch(action.type) {
    case 'NEW_NOTE':
      return state.concat(action.payload)
    // highlight-start
    case 'TOGGLE_IMPORTANCE': {
      const id = action.payload.id
      const noteToChange = state.find(n => n.id === id)
      const changedNote = {
        ...noteToChange,
        important: !noteToChange.important
      }
      return state.map(note => (note.id !== id ? note : changedNote))
    }
    // highlight-end
    default:
      return state
  }
}
```

我们用[第 2 部分学过的](https://fullstackopen.com/en/part2/altering_data_in_server#changing-the-importance-of-notes)语法，为重要性改变了的笔记创建一个副本，再用一个新状态替换原状态，新状态包含所有未改动的笔记和改动过的笔记副本 <i>changedNote</i>。

我们回顾一下代码里发生了什么。首先找到要修改重要性的那个笔记对象：

```js
const noteToChange = state.find(n => n.id === id)
```

然后创建一个新对象，它是原笔记的<i>副本</i>，只有 <i>important</i> 字段的值改成了原来的相反值：

```js
const changedNote = { 
  ...noteToChange, 
  important: !noteToChange.important 
}
```

接着返回新状态。新状态由旧状态中除目标笔记以外的所有笔记，加上替换目标笔记的那个略有改动的副本组成：

```js
state.map(note => (note.id !== id ? note : changedNote))
```

### 数组展开语法

现在 reducer 有了相当好的测试，可以放心地重构代码了。

添加新笔记时返回的状态是由数组的 _concat_ 函数生成的。我们看看如何用 JavaScript 的[数组展开](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference/Operators/Spread_operator)语法达到同样效果：

```js
const noteReducer = (state = [], action) => {
  switch(action.type) {
    case 'NEW_NOTE':
      return [...state, action.payload] // highlight-line
    case 'TOGGLE_IMPORTANCE': {
      // ...
    }
    default:
    return state
  }
}
```

展开语法的工作方式如下。如果声明

```js
const numbers = [1, 2, 3]
```

<code>...numbers</code> 把数组拆成单独的元素，这些元素可以放进另一个数组。

```js
[...numbers, 4, 5]
```

结果就是数组 <i>[1, 2, 3, 4, 5]</i>。

如果不用展开语法，直接把数组放进另一个数组

```js
[numbers, 4, 5]
```

结果会是 <i>[ [1, 2, 3], 4, 5]</i>。

当我们用[解构](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference/Operators/Destructuring_assignment)从数组中取元素时，有一种看起来类似的语法用来<i>收集</i>剩余的元素：

```js
const numbers = [1, 2, 3, 4, 5, 6]

const [first, second, ...rest] = numbers

console.log(first)     // prints 1
console.log(second)   // prints 2
console.log(rest)     // prints [3, 4, 5, 6]
```

<div class="tasks">

### 练习 6.1.-6.2.

我们来做第 1 部分 unicafe 练习的一个简化版，用 Redux 处理状态管理。

可以把这个仓库 <https://github.com/fullstack-hy2020/unicafe-redux> 中的代码作为项目的基础。

<i>先删除克隆下来的仓库的 git 配置，再安装依赖</i>

```bash
cd unicafe-redux   // go to the directory of cloned repository
rm -rf .git
npm install
```

#### 6.1：重做 Unicafe，第 1 步

在实现界面功能之前，先实现 store 所需的功能。

需要把每种反馈的数量保存到 store，因此 store 中状态的形式是：

```js
{
  good: 5,
  ok: 4,
  bad: 2
}
```

项目中有下面这个 reducer 基础代码：

```js
const initialState = {
  good: 0,
  ok: 0,
  bad: 0
}

const counterReducer = (state = initialState, action) => {
  console.log(action)
  switch (action.type) {
    case 'GOOD':
      return state
    case 'OK':
      return state
    case 'BAD':
      return state
    case 'RESET':
      return state
    default:
      return state
  }
}

export default counterReducer
```

以及测试的基础代码：

```js
import deepFreeze from 'deep-freeze'
import { describe, expect, test } from 'vitest'
import counterReducer from './reducer'

describe('unicafe reducer', () => {
  const initialState = {
    good: 0,
    ok: 0,
    bad: 0
  }

  test('should return a proper initial state when called with undefined state', () => {
    const action = {
      type: 'DO_NOTHING'
    }

    const newState = counterReducer(undefined, action)
    expect(newState).toEqual(initialState)
  })

  test('good is incremented', () => {
    const action = {
      type: 'GOOD'
    }
    const state = initialState

    deepFreeze(state)
    const newState = counterReducer(state, action)
    expect(newState).toEqual({
      good: 1,
      ok: 0,
      bad: 0
    })
  })
})
```

**实现 reducer 及其测试。**

已提供的第一个测试应当不做任何改动就能通过。Redux 要求：当 reducer 的第一个参数（代表之前的<i>状态</i>）值为 <i>undefined</i> 时，reducer 返回原始状态。

先扩展 reducer，让两个测试都通过。然后为 reducer 的各种 action 添加其余测试，并在 reducer 中实现相应功能。

在测试中用 <i>deep-freeze</i> 库确保 reducer 是<i>不可变函数</i>。上面的 [redux-notes](https://fullstackopen.com/en/part6/flux_architecture_and_redux#pure-functions-immutable) 示例是编写 reducer 的好范例。

#### 6.2：重做 Unicafe，第 2 步

现在实现应用的实际功能。

应用外观可以很朴素，只需要按钮和每种评价的数量：

![浏览器中显示 good、bad、ok 按钮](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/6/50new.png)

</div>

### 非受控表单

我们来添加创建新笔记和修改笔记重要性的功能：

```js
// ...

const generateId = () => Number((Math.random() * 1000000).toFixed(0)) // highlight-line

const App = () => {
  // highlight-start
  const addNote = event => {
    event.preventDefault()
    const content = event.target.note.value
    event.target.note.value = ''
    store.dispatch({
      type: 'NEW_NOTE',
      payload: {
        content,
        important: false,
        id: generateId()
      }
    })
  }
    // highlight-end

  // highlight-start
  const toggleImportance = id => {
    store.dispatch({
      type: 'TOGGLE_IMPORTANCE',
      payload: { id }
    })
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
        {store.getState().map(note => (
          <li key={note.id} onClick={() => toggleImportance(note.id)}> // highlight-line
            {note.content} <strong>{note.important ? 'important' : ''}</strong>
          </li>
        ))}
      </ul>
    </div>
  )
}

// ...
```

两个功能的实现都很直接。值得注意的是，我们<i>没有</i>像之前那样把表单字段的状态绑定到 <i>App</i> 组件的状态上。React 把这类表单称为[非受控](https://react.dev/reference/react-dom/components/input#controlling-an-input-with-a-state-variable)表单。

>非受控表单有一些局限（例如无法做动态错误提示，或根据输入禁用提交按钮）。不过对我们目前的需求来说是合适的。

关于非受控表单，可以在[这里](https://goshakkk.name/controlled-vs-uncontrolled-inputs-react/)进一步阅读。

添加新笔记的方法很简单，它派发添加笔记的 action：

```js
addNote = event => {
  event.preventDefault()
  const content = event.target.note.value
  event.target.note.value = ''
  store.dispatch({
    type: 'NEW_NOTE',
    payload: {
      content,
      important: false,
      id: generateId()
    }
  })
}
```

新笔记的内容直接从表单的输入框中取得，可以通过事件对象访问输入框：

```js
const content = event.target.note.value
```

请注意，输入框必须有 name 属性才能访问它的值：

```js
<form onSubmit={addNote}>
  <input name="note" /> // highlight-line
  <button type="submit">add</button>
</form>
```

点击笔记名称可以修改它的重要性。事件处理函数很简单：

```js
toggleImportance = id => {
  store.dispatch({
    type: 'TOGGLE_IMPORTANCE',
    payload: { id }
  })
}
```

### action 创建函数

我们开始发现，即使在像我们这样简单的应用里，使用 Redux 也能简化前端代码。不过还可以做得好得多。

React 组件没有必要知道 Redux action 的类型和形式。
我们把创建 action 的代码分离到单独的函数中：

```js
const createNote = content => {
  return {
    type: 'NEW_NOTE',
    payload: {
      content,
      important: false,
      id: generateId()
    }
  }
}

const toggleImportanceOf = id => {
  return {
    type: 'TOGGLE_IMPORTANCE',
    payload: { id }
  }
}
```

创建 action 的函数叫作 [action 创建函数（action creator）](https://redux.js.org/tutorials/essentials/part-1-overview-concepts#action-creators)。

<i>App</i> 组件现在完全不需要知道 action 的内部表示，只要调用创建函数就能拿到正确的 action：

```js
const App = () => {
  const addNote = event => {
    event.preventDefault()
    const content = event.target.note.value
    event.target.note.value = ''
    store.dispatch(createNote(content)) // highlight-line
    
  }
  
  const toggleImportance = id => {
    store.dispatch(toggleImportanceOf(id))// highlight-line
  }

  // ...
}
```

### 把 Redux store 传给各个组件

除了 reducer，应用还挤在一个文件里。这当然不合理，应该把 <i>App</i> 分到它自己的模块里。

那么问题来了：移出去之后 <i>App</i> 怎么访问 store？更一般地说，当一个组件由许多更小的组件组成时，必须有办法让所有组件都能访问 store。

把 Redux store 共享给组件有多种方式。我们先看最新、可能也是最简单的方式：使用 [react-redux](https://react-redux.js.org/) 库的 [hooks](https://react-redux.js.org/api/hooks) API。

首先安装 react-redux：

```bash
npm install react-redux
```

我们把应用代码更合理地组织到几个文件里。改动后 _main.jsx_ 文件如下：

```js
import ReactDOM from 'react-dom/client'
import { createStore } from 'redux'
import { Provider } from 'react-redux'

import App from './App'
import noteReducer from './reducers/noteReducer'

const store = createStore(noteReducer)

ReactDOM.createRoot(document.getElementById('root')).render(
  <Provider store={store}>
    <App />
  </Provider>
)
```

注意，应用现在定义为 react-redux 库提供的 [Provider](https://react-redux.js.org/api/provider) 组件的子组件。应用的 store 作为属性 <i>store</i> 传给 Provider：

```js
const store = createStore(noteReducer)

ReactDOM.createRoot(document.getElementById('root')).render(
  <Provider store={store}> // highlight-line
    <App />
  </Provider> // highlight-line
)
```

这样应用中的所有组件都能访问 store，马上就会看到。

action 创建函数的定义移到了定义 reducer 的文件 <i>src/reducers/noteReducer.js</i> 中。这个文件如下：

```js
const noteReducer = (state = [], action) => {
  switch (action.type) {
    case 'NEW_NOTE':
      return [...state, action.payload]
    case 'TOGGLE_IMPORTANCE': {
      const id = action.payload.id
      const noteToChange = state.find(n => n.id === id)
      const changedNote = {
        ...noteToChange,
        important: !noteToChange.important
      }
      return state.map(note => (note.id !== id ? note : changedNote))
    }
    default:
      return state
  }
}

const generateId = () =>
  Number((Math.random() * 1000000).toFixed(0))

export const createNote = (content) => {
  return {
    type: 'NEW_NOTE',
    payload: {
      content,
      important: false,
      id: generateId()
    }
  }
}

export const toggleImportanceOf = (id) => {
  return {
    type: 'TOGGLE_IMPORTANCE',
    payload: { id }
  }
}

export default noteReducer
```

现在这个模块有多个 [export](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference/Statements/export) 语句。reducer 函数仍用 <i>export default</i> 导出，所以可以按通常方式导入：

```js
import noteReducer from './reducers/noteReducer'
```

一个模块只能有<i>一个默认导出</i>，但可以有多个「普通」导出：

```js
export const createNote = (content) => {
  // ...
}

export const toggleImportanceOf = (id) => { 
  // ...
}
```

普通（非默认）导出的函数可以用花括号语法导入：

```js
import { createNote } from '../../reducers/noteReducer'
```

接下来把 _App_ 组件移到它自己的文件 _src/App.jsx_ 中。文件内容如下：

```js
import { createNote, toggleImportanceOf } from './reducers/noteReducer'
import { useSelector, useDispatch } from 'react-redux' 

const App = () => {
  const dispatch = useDispatch()
  const notes = useSelector(state => state)

  const addNote = (event) => {
    event.preventDefault()
    const content = event.target.note.value
    event.target.note.value = ''
    dispatch(createNote(content))
  }

  const toggleImportance = (id) => {
    dispatch(toggleImportanceOf(id))
  }

  return (
    <div>
      <form onSubmit={addNote}>
        <input name="note" /> 
        <button type="submit">add</button>
      </form>
      <ul>
        {notes.map(note => 
          <li
            key={note.id} 
            onClick={() => toggleImportance(note.id)}
          >
            {note.content} <strong>{note.important ? 'important' : ''}</strong>
          </li>
        )}
      </ul>
    </div>
  )
}

export default App
```

代码中有几处要注意。原来的代码通过调用 Redux store 的 dispatch 方法派发 action：

```js
store.dispatch({
  type: 'TOGGLE_IMPORTANCE',
  payload: { id }
})
```

现在改用 [useDispatch](https://react-redux.js.org/api/hooks#usedispatch) hook 返回的 <i>dispatch</i> 函数来做：

```js
import { useSelector, useDispatch } from 'react-redux'  // highlight-line

const App = () => {
  const dispatch = useDispatch()  // highlight-line
  // ...

  const toggleImportance = (id) => {
    dispatch(toggleImportanceOf(id)) // highlight-line
  }

  // ...
}
```

<i>useDispatch</i> hook 让任何 React 组件都能访问 <i>main.jsx</i> 中定义的 Redux store 的 dispatch 函数。这样所有组件都能修改 Redux store 的状态。

组件可以用 react-redux 库的 [useSelector](https://react-redux.js.org/api/hooks#useselector) hook 访问 store 中存放的笔记。

```js
import { useSelector, useDispatch } from 'react-redux'  // highlight-line

const App = () => {
  // ...
  const notes = useSelector(state => state)  // highlight-line
  // ...
}
```

<i>useSelector</i> 接收一个函数作为参数，这个函数在 Redux store 中查找或选取数据。
这里我们需要全部笔记，所以选择器函数返回整个状态：

```js
state => state
```

它是下面写法的简写：

```js
(state) => {
  return state
}
```

通常选择器函数要更有意思一些，只返回 Redux store 内容中选定的部分。
例如可以只返回标记为重要的笔记：

```js
const importantNotes = useSelector(state => state.filter(note => note.important))  
```

应用当前版本见 [GitHub](https://github.com/fullstack-hy2020/redux-notes/tree/part6-0) 的 <i>part6-0</i> 分支。

### 更多组件

我们把负责创建新笔记的表单分离成单独的组件，放在文件 <i>src/components/NoteForm.jsx</i> 中：

```js
import { useDispatch } from 'react-redux'
import { createNote } from '../reducers/noteReducer'

const NoteForm = () => {
  const dispatch = useDispatch()

  const addNote = (event) => {
    event.preventDefault()
    const content = event.target.note.value
    event.target.note.value = ''
    dispatch(createNote(content))
  }

  return (
    <form onSubmit={addNote}>
      <input name="note" />
      <button type="submit">add</button>
    </form>
  )
}

export default NoteForm
```

与不用 Redux 时的 React 代码不同，改变应用状态（现在放在 Redux 里）的事件处理函数从 <i>App</i> 移到了子组件中。改变 Redux 状态的逻辑仍然与应用的整个 React 部分清晰分开。

我们还要把笔记列表和单条笔记的显示分离成各自的组件，两者都放在文件 <i>src/components/Notes.jsx</i> 中：

```js
import { useDispatch, useSelector } from 'react-redux'
import { toggleImportanceOf } from '../reducers/noteReducer'

const Note = ({ note, handleClick }) => {
  return (
    <li onClick={handleClick}>
      {note.content}
      <strong> {note.important ? 'important' : ''}</strong>
    </li>
  )
}

const Notes = () => {
  const dispatch = useDispatch()
  const notes = useSelector(state => state)

  return (
    <ul>
      {notes.map(note => (
        <Note
          key={note.id}
          note={note}
          handleClick={() => dispatch(toggleImportanceOf(note.id))}
        />
      ))}
    </ul>
  )
}

export default Notes
```

修改笔记重要性的逻辑现在位于管理笔记列表的组件中。

<i>App.jsx</i> 文件里只剩下很少的代码：

```js
import NoteForm from './components/NoteForm'
import Notes from './components/Notes'

const App = () => {
  return (
    <div>
      <NoteForm />
      <Notes />
    </div>
  )
}

export default App
```

负责渲染单条笔记的 <i>Note</i> 非常简单，它并不知道自己从 props 拿到的事件处理函数会派发 action。在 React 术语里这类组件叫作[展示型组件（presentational component）](https://medium.com/@dan_abramov/smart-and-dumb-components-7ca2f9a7c7d0)。

而 <i>Notes</i> 是[容器型组件（container component）](https://medium.com/@dan_abramov/smart-and-dumb-components-7ca2f9a7c7d0)，因为它包含一些应用逻辑：它定义 <i>Note</i> 组件事件处理函数的行为，并协调<i>展示型</i>组件（即各个 <i>Note</i>）的配置。

这个 Redux 应用的代码见 [GitHub](https://github.com/fullstack-hy2020/redux-notes/tree/part6-1) 的 <i>part6-1</i> 分支。

<div class="tasks">

### 练习 6.3.-6.8.

我们来做第 1 部分名言投票应用的新版本。以这个仓库 <https://github.com/fullstack-hy2020/redux-anecdotes> 中的项目作为解答的基础。

如果你把项目克隆到一个已有的 git 仓库里，<i>请删除克隆下来的应用的 git 配置：</i>

```bash
cd redux-anecdotes  // go to the cloned repository
rm -rf .git
```

应用可以照常启动，但要先安装依赖：

```bash
npm install
npm run dev
```

完成这些练习后，应用应当如下所示：

![浏览器中显示名言和投票按钮](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/6/3.png)

#### 6.3：名言应用，第 1 步

实现给名言投票的功能。票数必须保存到 Redux store。

#### 6.4：名言应用，第 2 步

实现添加新名言的功能。

可以像[前面](https://fullstackopen.com/en/part6/flux_architecture_and_redux#uncontrolled-form)那样让表单保持非受控。

#### 6.5：名言应用，第 3 步

确保名言按票数排序。

#### 6.6：名言应用，第 4 步

如果还没有做，请把创建 action 对象的代码分离为 [action 创建函数](https://read.reduxbook.com/markdown/part1/04-action-creators.html)，放在 <i>src/reducers/anecdoteReducer.js</i> 文件中，也就是照 [action 创建函数](https://fullstackopen.com/en/part6/flux_architecture_and_redux#action-creators)一节起的做法来做。

#### 6.7：名言应用，第 5 步

把创建新名言的部分分离到名为 <i>AnecdoteForm</i> 的组件中。把创建新名言的所有逻辑移到这个新组件里。

#### 6.8：名言应用，第 6 步

把名言列表的渲染分离到名为 <i>AnecdoteList</i> 的组件中。把与给名言投票相关的所有逻辑移到这个新组件里。

现在 <i>App</i> 组件应当如下所示：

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

</div>

我们继续做笔记应用的简化版 [Redux 版本](https://fullstackopen.com/en/part6/flux_architecture_and_redux#redux-notes)。

为了方便开发，修改 reducer，让 store 初始化时就带有几条笔记的状态：

```js
// highlight-start
const initialState = [
  {
    content: 'reducer defines how redux store works',
    important: true,
    id: 1,
  },
  {
    content: 'state of store can contain any data',
    important: false,
    id: 2,
  },
]
//highlight-end

const noteReducer = (state = initialState, action) => { // highlight-line
  // ...
}

// ...

export default noteReducer
```

### 结构复杂的 store 状态

我们来实现对展示给用户的笔记进行过滤。过滤器的界面用[单选按钮](https://developer.mozilla.org/en-US/docs/Web/HTML/Element/input/radio)实现：

![浏览器中显示 important 等单选按钮和列表](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/6/01f.png)

先从一个非常简单直接的实现开始：

```js
import NoteForm from './components/NoteForm'
import Notes from './components/Notes'

const App = () => {
//highlight-start
  const filterSelected = (value) => {
    console.log(value)
  }
//highlight-end

  return (
    <div>
      <NoteForm />
      //highlight-start
      <div>
        <input
          type="radio"
          name="filter"
          onChange={() => filterSelected('ALL')}
        />
        all
        <input
          type="radio"
          name="filter"
          onChange={() => filterSelected('IMPORTANT')}
        />
        important
        <input
          type="radio"
          name="filter"
          onChange={() => filterSelected('NONIMPORTANT')}
        />
        nonimportant
      </div>
      //highlight-end
      <Notes />
    </div>
  )
}
```

由于所有单选按钮的 <i>name</i> 属性相同，它们组成一个<i>按钮组</i>，只能选中其中一个。

这些按钮有一个 change 处理函数，目前只把与所点按钮关联的字符串打印到控制台。

下一节我们将实现过滤，把笔记和<i>过滤器的值</i>都存入 redux store。完成后，我们希望 store 的状态如下所示：

```js
{
  notes: [
    { content: 'reducer defines how redux store works', important: true, id: 1},
    { content: 'state of store can contain any data', important: false, id: 2}
  ],
  filter: 'IMPORTANT'
}
```

应用之前的实现中，状态里只存了笔记数组。新实现中状态对象有两个属性：<i>notes</i> 存放笔记数组，<i>filter</i> 存放表示应向用户显示哪些笔记的字符串。

### 组合 reducer

我们可以修改现有的 reducer 来处理状态的新结构。不过在这种情况下，更好的办法是为过滤器状态单独定义一个新 reducer。我们同时创建一个新的 _action 创建函数_，并把代码放进模块 <i>src/reducers/filterReducer.js</i>：

```js
const filterReducer = (state = 'ALL', action) => {
  switch (action.type) {
    case 'SET_FILTER':
      return action.payload
    default:
      return state
  }
}

export const filterChange = filter => {
  return {
    type: 'SET_FILTER',
    payload: filter
  }
}

export default filterReducer
```

改变过滤器状态的 action 是这样的：

```js
{
  type: 'SET_FILTER',
  payload: 'IMPORTANT'
}
```

用 [combineReducers](https://redux.js.org/api/combinereducers) 函数把现有的两个 reducer 组合起来，就得到应用真正使用的 reducer。

我们在 <i>main.jsx</i> 文件中定义组合后的 reducer。文件更新后的内容如下：

```js
import ReactDOM from 'react-dom/client'
import { Provider } from 'react-redux'
import { createStore, combineReducers } from 'redux'

import App from './App'
import filterReducer from './reducers/filterReducer'
import noteReducer from './reducers/noteReducer'

const reducer = combineReducers({
  notes: noteReducer,
  filter: filterReducer
})

const store = createStore(reducer)

console.log(store.getState())

ReactDOM.createRoot(document.getElementById('root')).render(
  <Provider store={store}>
    <div />
  </Provider>
)
```

由于应用此时会完全无法运行，我们不渲染 <i>App</i> 组件，而是渲染一个空的 <i>div</i> 元素。

借助 console.log 语句，store 的状态会打印到控制台：

![开发者工具控制台显示笔记数组数据](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/6/4e.png)

从输出可以看到，store 的结构正是我们想要的！

我们仔细看看组合 reducer 是怎样创建的：

```js
const reducer = combineReducers({
  notes: noteReducer,
  filter: filterReducer,
})
```

上面的 reducer 所定义的 store 状态是一个有两个属性的对象：<i>notes</i> 和 <i>filter</i>。<i>notes</i> 属性的值由 <i>noteReducer</i> 定义，它不需要处理状态的其他属性。同样，<i>filter</i> 属性由 <i>filterReducer</i> 管理。

在继续改代码之前，我们看看不同的 action 如何改变组合 reducer 所定义的 store 状态。先临时在 <i>main.jsx</i> 文件中加入下面几行：

```js
// ...

const store = createStore(reducer)

console.log(store.getState())

// highlight-start
import { createNote } from './reducers/noteReducer'
import { filterChange } from './reducers/filterReducer'
// highlight-end

// highlight-start
store.subscribe(() => console.log(store.getState()))
store.dispatch(filterChange('IMPORTANT'))
store.dispatch(createNote('combineReducers forms one reducer from many simple reducers'))
// highlight-end

ReactDOM.createRoot(document.getElementById('root')).render(
  <Provider store={store}>
    <div />
  </Provider>
)
```

像这样模拟创建笔记和改变过滤器状态，store 每次变化后，其状态都会打印到控制台：

![开发者工具控制台输出，显示 notes、filter 和新笔记](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/6/5e.png)

这里应当注意一个虽小但重要的细节。如果我们<i>在两个 reducer 的开头</i>都加上一条 console log 语句：

```js
const filterReducer = (state = 'ALL', action) => {
  console.log('ACTION: ', action) // highlight-line
  // ...
}
```

从控制台输出看，可能会觉得每个 action 都重复了一遍：

![开发者工具控制台输出，显示笔记 reducer 和过滤器 reducer 中 action 重复出现](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/6/6.png)

代码里有 bug 吗？没有。组合 reducer 的工作方式是：每个 <i>action</i> 都会在组合 reducer 的<i>每一</i>部分中处理，换句话说，每个 reducer 都「监听」所有派发的 action，如果被要求对某个 action 做出响应就做。通常某个 action 只有一个 reducer 关心，但也有多个 reducer 根据同一个 action 修改各自那部分状态的情况。

### 完成过滤器

我们来完成应用，让它使用组合 reducer。删掉 <i>main.jsx</i> 中多余的测试代码，恢复让 _App_ 作为渲染的组件。文件更新后的内容如下：

```js
import ReactDOM from 'react-dom/client'
import { Provider } from 'react-redux'
import { createStore, combineReducers } from 'redux'

import App from './App'
import filterReducer from './reducers/filterReducer'
import noteReducer from './reducers/noteReducer'

const reducer = combineReducers({
  notes: noteReducer,
  filter: filterReducer
})

const store = createStore(reducer)

console.log(store.getState())

ReactDOM.createRoot(document.getElementById('root')).render(
  <Provider store={store}>
    <App />
  </Provider>
)
```

接下来修一个 bug：代码以为应用的 store 是一个笔记数组，由此引发了下面的错误：

![浏览器报错 TypeError: notes.map is not a function](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/6/7v.png)

很好修。笔记在 store 的 <i>notes</i> 字段里，只需稍微改一下选择器函数：

```js
const Notes = () => {
  const dispatch = useDispatch()
  const notes = useSelector(state => state.notes) // highlight-line

  return(
    <ul>
      {notes.map(note =>
        <Note
          key={note.id}
          note={note}
          handleClick={() => 
            dispatch(toggleImportanceOf(note.id))
          }
        />
      )}
    </ul>
  )
}
```

原来选择器函数返回 store 的整个状态：

```js
const notes = useSelector(state => state)
```

现在只返回它的 <i>notes</i> 字段：

```js
const notes = useSelector(state => state.notes)
```

我们把可见性过滤器提取到单独的组件 <i>src/components/VisibilityFilter.jsx</i> 中：

```js
import { useDispatch } from 'react-redux'
import { filterChange } from '../reducers/filterReducer'

const VisibilityFilter = () => {
  const dispatch = useDispatch()

  return (
    <div>
      <input
        type="radio"
        name="filter"
        onChange={() => dispatch(filterChange('ALL'))}
      />
      all
      <input
        type="radio"
        name="filter"
        onChange={() => dispatch(filterChange('IMPORTANT'))}
      />
      important
      <input
        type="radio"
        name="filter"
        onChange={() => dispatch(filterChange('NONIMPORTANT'))}
      />
      nonimportant
    </div>
  )
}

export default VisibilityFilter
```

有了这个新组件，<i>App</i> 可以简化如下：

```js
import NoteForm from './components/NoteForm'
import Notes from './components/Notes'
import VisibilityFilter from './components/VisibilityFilter'

const App = () => {
  return (
    <div>
      <NoteForm />
      <VisibilityFilter />
      <Notes />
    </div>
  )
}

export default App
```

实现相当直接：点击不同的单选按钮就改变 store 中 <i>filter</i> 属性的状态。

我们修改 <i>Notes</i> 组件，把过滤器纳入进来：

```js
const Notes = () => {
  const dispatch = useDispatch()
  // highlight-start
  const notes = useSelector(state => {
    if (state.filter === 'ALL') {
      return state.notes
    }
    return state.filter === 'IMPORTANT'
      ? state.notes.filter(note => note.important)
      : state.notes.filter(note => !note.important)
  })
  // highlight-end

  return (
    <ul>
      {notes.map(note => (
        <Note
          key={note.id}
          note={note}
          handleClick={() => dispatch(toggleImportanceOf(note.id))}
        />
      ))}
    </ul>
  )
}
```

只需修改选择器函数，它原来是：

```js
useSelector(state => state.notes)
```

我们通过解构参数接收到的状态中的字段来简化选择器：

```js
const notes = useSelector(({ filter, notes }) => {
  if ( filter === 'ALL' ) {
    return notes
  }
  return filter  === 'IMPORTANT' 
    ? notes.filter(note => note.important)
    : notes.filter(note => !note.important)
})
```

应用还有一个小小的外观缺陷：虽然过滤器默认设为 <i>ALL</i>，对应的单选按钮却没有选中。这个问题当然能修，但这个 bug 虽然让人不舒服、终究无害，我们以后再修。

应用当前版本见 [GitHub](https://github.com/fullstack-hy2020/redux-notes/tree/part6-2) 的 <i>part6-2</i> 分支。

<div class="tasks">

### 练习 6.9

#### 6.9 名言应用，第 7 步

实现对展示给用户的名言进行过滤。

![浏览器中显示名言过滤功能](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/6/9ea.png)

把过滤器的状态存入 redux store。建议创建新的 reducer 和 action 创建函数，并用 <i>combineReducers</i> 函数为 store 创建组合 reducer。

创建一个新的 <i>Filter</i> 组件显示过滤器。可以把下面的代码用作组件模板：

```js
const Filter = () => {
  const handleChange = (event) => {
    // input-field value is in variable event.target.value
  }
  const style = {
    marginBottom: 10
  }

  return (
    <div style={style}>
      filter <input onChange={handleChange} />
    </div>
  )
}

export default Filter
```

</div>

### Redux Toolkit 与重构 store 配置

到目前为止可以看到，配置 Redux 和实现状态管理要费不少功夫。例如 reducer 和 action 创建函数的代码里有些重复的样板代码。[Redux Toolkit](https://redux-toolkit.js.org/) 是解决这些常见 Redux 问题的库。例如它大大简化了 Redux store 的配置，并提供大量工具让状态管理更轻松。

我们通过重构现有代码开始在应用中使用 Redux Toolkit。首先安装这个库：

```bash
npm install @reduxjs/toolkit
```

接着打开目前创建 Redux store 的 <i>main.jsx</i> 文件。不用 Redux 的 <em>createStore</em> 函数，改用 Redux Toolkit 的 [configureStore](https://redux-toolkit.js.org/api/configureStore) 函数创建 store：

```js
import ReactDOM from 'react-dom/client'
import { Provider } from 'react-redux'
import { configureStore } from '@reduxjs/toolkit' // highlight-line

import App from './App'
import filterReducer from './reducers/filterReducer'
import noteReducer from './reducers/noteReducer'

 // highlight-start
const store = configureStore({
  reducer: {
    notes: noteReducer,
    filter: filterReducer
  }
})
// highlight-end

console.log(store.getState())

ReactDOM.createRoot(document.getElementById('root')).render(
  <Provider store={store}>
    <App />
  </Provider>
)
```

我们已经少写了几行代码，现在创建 store 的 reducer 不需要 <em>combineReducers</em> 函数了。很快会看到 <em>configureStore</em> 函数还有很多好处，例如无需额外配置就能轻松集成开发工具和许多常用库。

我们把创建 Redux store 的代码移到单独的文件里，进一步清理 <i>main.jsx</i>。新建文件 <i>src/store.js</i>：

```js
import { configureStore } from '@reduxjs/toolkit'

import noteReducer from './reducers/noteReducer'
import filterReducer from './reducers/filterReducer'

const store = configureStore({
  reducer: {
    notes: noteReducer,
    filter: filterReducer
  }
})

export default store
```

改动后 <i>main.jsx</i> 的内容如下：

```js
import ReactDOM from 'react-dom/client'
import { Provider } from 'react-redux'

import App from './App'
import store from './store'

ReactDOM.createRoot(document.getElementById('root')).render(
  <Provider store={store}>
    <App />
  </Provider>
)
```

### Redux Toolkit 与重构 reducer

接下来重构 reducer，Redux Toolkit 的好处由此体现出来。用 Redux Toolkit 的 [createSlice](https://redux-toolkit.js.org/api/createSlice) 函数可以轻松创建 reducer 和相关的 action 创建函数。我们可以像下面这样用 <em>createSlice</em> 函数重构 <i>reducers/noteReducer.js</i> 中的 reducer 和 action 创建函数：

```js
import { createSlice } from '@reduxjs/toolkit' // highlight-line

const initialState = [
  {
    content: 'reducer defines how redux store works',
    important: true,
    id: 1,
  },
  {
    content: 'state of store can contain any data',
    important: false,
    id: 2,
  },
]

const generateId = () =>
  Number((Math.random() * 1000000).toFixed(0))

// highlight-start
const noteSlice = createSlice({
  name: 'notes',
  initialState,
  reducers: {
    createNote(state, action) {
      const content = action.payload

      state.push({
        content,
        important: false,
        id: generateId(),
      })
    },
    toggleImportanceOf(state, action) {
      const id = action.payload

      const noteToChange = state.find(n => n.id === id)

      const changedNote = { 
        ...noteToChange, 
        important: !noteToChange.important 
      }

      return state.map(note =>
        note.id !== id ? note : changedNote 
      )     
    }
  },
})
// highlight-end

// highlight-start
export const { createNote, toggleImportanceOf } = noteSlice.actions
export default noteSlice.reducer
// highlight-end
```

<em>createSlice</em> 函数的 <em>name</em> 参数定义 action 类型值中使用的前缀。例如后面定义的 <em>createNote</em> action，其类型值为 <em>notes/createNote</em>。好的做法是给这个参数一个在各 reducer 中唯一的值，这样应用的 action 类型值之间就不会意外冲突。
<em>initialState</em> 参数定义 reducer 的初始状态。
<em>reducers</em> 参数以对象的形式接收 reducer 本身，对象中的各个函数处理特定 action 引起的状态变化。注意函数中的 <em>action.payload</em> 包含调用 action 创建函数时传入的实参：

```js
dispatch(createNote('Redux Toolkit is awesome!'))
```

这个 dispatch 调用等价于派发下面这个对象：

```js
dispatch({ type: 'notes/createNote', payload: 'Redux Toolkit is awesome!' })
```

如果你看得仔细，可能会注意到 <em>createNote</em> action 里似乎做了违反前面所说 reducer 不可变原则的事：

```js
createNote(state, action) {
  const content = action.payload

  state.push({
    content,
    important: false,
    id: generateId(),
  })
}
```

我们调用 <em>push</em> 方法修改了 <em>state</em> 参数中的数组，而不是返回一个新的数组实例。这是怎么回事？

Redux Toolkit 在 <em>createSlice</em> 函数创建的 reducer 中使用了 [Immer](https://immerjs.github.io/immer/) 库，使得可以在 reducer 内部直接修改 <em>state</em> 参数。Immer 用被修改过的状态生成一个新的不可变状态，因此状态变化仍然是不可变的。注意也可以不「直接修改」就改变 <em>state</em>，就像我们在 <em>toggleImportanceOf</em> action 中做的那样，这时函数直接<i>返回</i>新状态。不过直接修改状态经常很方便，尤其是需要更新复杂状态时。

<em>createSlice</em> 函数返回一个对象，包含 reducer 以及由 <em>reducers</em> 参数定义的 action 创建函数。reducer 通过 <em>noteSlice.reducer</em> 属性访问，action 创建函数通过 <em>noteSlice.actions</em> 属性访问。文件的导出可以这样写：

```js
const noteSlice = createSlice({
  // ...
})

// highlight-start
export const { createNote, toggleImportanceOf } = noteSlice.actions
export default noteSlice.reducer
// highlight-end
```

其他文件中的导入和以前一样工作：

```js
import noteReducer, { createNote, toggleImportanceOf } from './reducers/noteReducer'
```

由于 ReduxToolkit 的命名约定，我们需要修改测试中的 action 类型名：

```js 
import deepFreeze from 'deep-freeze'
import { describe, expect, test } from 'vitest'
import noteReducer from './noteReducer'

describe('noteReducer', () => {
  test('returns new state with action notes/createNote', () => { // highlight-line
    const state = []
    const action = {
      type: 'notes/createNote', // highlight-line
      payload: 'the app state is in redux store' // highlight-line
    }

    deepFreeze(state)
    const newState = noteReducer(state, action)

    expect(newState).toHaveLength(1)
    expect(newState.map(note => note.content)).toContainEqual(action.payload) // highlight-line
  })
})

test('returns new state with action notes/toggleImportanceOf', () => { // highlight-line
  const state = [
    {
      content: 'the app state is in redux store',
      important: true,
      id: 1
    },
    {
      content: 'state changes are made with actions',
      important: false,
      id: 2
    }
  ]

  const action = {
    type: 'notes/toggleImportanceOf', // highlight-line
    payload: 2 // highlight-line
  }

  deepFreeze(state)
  const newState = noteReducer(state, action)

  expect(newState).toHaveLength(2)

  expect(newState).toContainEqual(state[0])

  expect(newState).toContainEqual({
    content: 'state changes are made with actions',
    important: true,
    id: 2
  })
})
```

当前应用的完整代码见[这个 GitHub 仓库](https://github.com/fullstack-hy2020/redux-notes/tree/part6-3)的 <i>part6-3</i> 分支。

### Redux Toolkit 与 console.log

我们已经知道，console.log 是一个极其强大的工具，常常能帮我们摆脱麻烦。

我们试着在用 createSlice 函数创建的 reducer 中间，把 Redux store 的状态打印到控制台：

```js
const noteSlice = createSlice({
  name: 'notes',
  initialState,
  reducers: {
    // ...
    toggleImportanceOf(state, action) {
      const id = action.payload

      const noteToChange = state.find(n => n.id === id)

      const changedNote = { 
        ...noteToChange, 
        important: !noteToChange.important 
      }

      console.log(state) // highlight-line

      return state.map(note =>
        note.id !== id ? note : changedNote 
      )     
    }
  },
})
```

现在点击笔记名称改变它的重要性时，控制台打印出下面的内容：

![开发者工具控制台显示 Handler、Target 为 null 而 IsRevoked 为 true](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/6/40new.png)

输出很有意思，但用处不大。这和前面提到的 Immer 库有关，Redux Toolkit 在内部用它保存 store 的状态。

用 immer 库的 [current](https://redux-toolkit.js.org/api/other-exports#current) 函数可以把状态转成人能读懂的格式。用下面的语句导入这个函数：

```js
import { current } from '@reduxjs/toolkit'
```

之后用下面的命令把状态打印到控制台：

```js
console.log(current(state))
```

控制台输出现在可读了：

![开发者工具显示包含 2 条笔记的数组](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/6/41new.png)

### Redux DevTools

[Redux DevTools](https://chrome.google.com/webstore/detail/redux-devtools/lmhkpmbekcpmknklioeibfkpmmfibljd) 是一个 Chrome 扩展，为 Redux 提供实用的开发工具。例如可以用它查看 Redux store 的状态，以及通过浏览器控制台派发 action。用 Redux Toolkit 的 <em>configureStore</em> 函数创建 store 时，Redux DevTools 无需任何额外配置即可工作。

扩展装好后，点击浏览器开发者工具中的 <i>Redux</i> 标签页，应当就会打开 Redux DevTools：

![浏览器开发者工具中的 redux 扩展](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/6/42new.png)

点击某个 action，可以查看派发它是如何改变状态的：

![开发者工具中查看 redux 的状态树](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/6/43new.png)

也可以用开发工具向 store 派发 action：

![开发者工具中派发带 payload 的 createNote](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/6/44new.png)

<div class="tasks">

### 练习 6.10.-6.13.

我们继续做练习 6.3 开始的使用 Redux 的名言应用。

#### 6.10 名言应用，第 8 步

为项目安装 Redux Toolkit。把 Redux store 的创建移到文件 <i>store.js</i> 中，用 Redux Toolkit 的 <em>configureStore</em> 创建 store。

把 <i>filter 的 reducer 和 action 创建函数</i>的定义改为使用 Redux Toolkit 的 <em>createSlice</em> 函数。

另外，开始用 Redux DevTools 调试应用状态，会轻松一些。

#### 6.11 名言应用，第 9 步

把 <i>anecdote 的 reducer 和 action 创建函数</i>的定义也改为使用 Redux Toolkit 的 <em>createSlice</em> 函数。

#### 6.12 名言应用，第 10 步

应用里有一个现成的 <i>Notification</i> 组件框架：

```js
const Notification = () => {
  const style = {
    border: 'solid',
    padding: 10,
    borderWidth: 1,
    marginBottom: 10
  }

  return (
    <div style={style}>
      render here notification...
    </div>
  )
}

export default Notification
```

扩展组件，让它渲染存放在 Redux store 中的消息。用 Redux Toolkit 的 <em>createSlice</em> 函数为这个新功能单独创建一个 reducer。

在练习的这个阶段，应用还不需要智能地使用 <i>Notification</i> 组件，只要能显示 <i>notificationReducer</i> 中为消息设置的初始值就够了。

#### 6.13 名言应用，第 11 步

扩展应用：用户给名言投票或创建新名言时，用 <i>Notification</i> 组件显示一条持续五秒的消息：

![浏览器显示投票后的消息](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/6/8eb.png)

建议为设置和移除通知分别创建 [action 创建函数](https://redux-toolkit.js.org/api/createSlice#reducers)。

</div>

### 搭建 JSON Server

我们扩展应用，让笔记存储在后端。使用第 2 部分熟悉过的 [json-server](https://fullstackopen.com/en/part2/getting_data_from_server)。

数据库的初始状态保存在项目根目录的 <i>db.json</i> 文件中：

```json
{
  "notes": [
    {
      "content": "the app state is in redux store",
      "important": true,
      "id": 1
    },
    {
      "content": "state changes are made with actions",
      "important": false,
      "id": 2
    }
  ]
}
```

为项目安装 json-server：

```js
npm install json-server --save-dev
```

并在 <i>package.json</i> 文件的 <i>scripts</i> 部分加上下面这一行：

```js
"scripts": {
  "server": "json-server -p 3001 db.json",
  // ...
}
```

现在用命令 _npm run server_ 启动 json-server。

### Fetch API

软件开发中经常要考虑：某个功能应该用外部库实现，还是利用运行环境提供的原生方案更好。两种做法各有优点和难处。

在本课程前面的部分，我们用 [Axios](https://axios-http.com/docs/intro) 库发送 HTTP 请求。现在来看另一种发送 HTTP 请求的方式：原生的 [Fetch API](https://developer.mozilla.org/en-US/docs/Web/API/Fetch_API)。

像 <i>Axios</i> 这样的外部库通常本身又用别的外部库实现。例如用命令 _npm install axios_ 在项目中安装 Axios，控制台输出如下：

```bash
$ npm install axios

added 23 packages, and audited 302 packages in 1s

71 packages are looking for funding
  run `npm fund` for details

found 0 vulnerabilities
```

也就是说，除了 Axios 库，这条命令还会安装 Axios 运行所需的 20 多个其他 npm 包。

<i>Fetch API</i> 提供与 Axios 类似的发送 HTTP 请求的方式，但使用它不需要安装任何外部库。要更新的库少了，应用的维护就更容易；应用的潜在攻击面缩小，安全性也随之提高。应用的安全性和可维护性在课程[第 7 部分](https://fullstackopen.com/en/part7/class_components_miscellaneous#react-node-application-security)会进一步讨论。

实际上用 _fetch()_ 函数发送请求。它的语法与 Axios 有些不同。很快我们也会发现 Axios 替我们处理了一些事情，让我们省心不少。不过现在我们要用 Fetch API，因为它是一个广泛使用的原生方案，每个全栈开发者都应当熟悉。

### 从后端获取数据

在文件 <i>src/services/notes.js</i> 中创建一个从后端获取数据的方法：

```js
const baseUrl = 'http://localhost:3001/notes'

const getAll = async () => {
  const response = await fetch(baseUrl)

  if (!response.ok) {
    throw new Error('Failed to fetch notes')
  }

  const data = await response.json()
  return data
}

export default { getAll }
```

仔细看一下 _getAll_ 方法的实现。现在笔记是通过调用 _fetch()_ 函数从后端获取的，后端的 URL 作为实参传给它。请求类型没有明确指定，所以 _fetch_ 执行默认操作，即 GET 请求。

响应到达后，用 _response.ok_ 属性检查请求是否成功，必要时抛出错误：

```js
if (!response.ok) {
  throw new Error('Failed to fetch notes')
}
```

如果请求成功，也就是响应状态码在 200 到 299 之间，_response.ok_ 属性为 _true_。其他状态码（例如 404 或 500）下它为 _false_。

注意，即使响应状态码是比如 404，_fetch_ 也不会自动抛出错误。错误处理必须手动实现，就像我们这里做的那样。

如果请求成功，就把响应中的数据转换成 JSON 格式：

```js
const data = await response.json()
```

_fetch_ 不会自动把响应包含的数据按 JSON 格式转换，必须手动转换。还要注意 _response.json()_ 是异步方法，所以需要 <i>await</i> 关键字。

我们进一步简化代码，直接返回 _response.json()_ 方法返回的数据：

```js
const getAll = async () => {
  const response = await fetch(baseUrl)

  if (!response.ok) {
    throw new Error('Failed to fetch notes')
  }

  return await response.json() // highlight-line
}
```

### 用从服务器取得的数据初始化 store

现在修改应用，让应用状态用从服务器取得的笔记初始化。

在 <i>noteReducer.js</i> 文件中修改笔记状态的初始化，使默认情况下没有笔记：

```js
const noteSlice = createSlice({
  name: 'notes',
  initialState: [], // highlight-line
  // ...
})
```

我们添加一个名为 <em>setNotes</em> 的 action 创建函数，用它可以直接替换笔记数组。用 <em>createSlice</em> 函数可以这样创建所需的 action 创建函数：

```js
// ...

const noteSlice = createSlice({
  name: 'notes',
  initialState: [],
  reducers: {
    createNote(state, action) {
      const content = action.payload
      state.push({
        content,
        important: false,
        id: generateId()
      })
    },
    toggleImportanceOf(state, action) {
      const id = action.payload
      const noteToChange = state.find(n => n.id === id)
      const changedNote = {
        ...noteToChange,
        important: !noteToChange.important
      }
      return state.map(note => (note.id !== id ? note : changedNote))
    },
    // highlight-start
    setNotes(state, action) {
      return action.payload
    }
    // highlight-end
  }
})

export const { createNote, toggleImportanceOf, setNotes } = noteSlice.actions // highlight-line
export default noteSlice.reducer
```

我们在 <i>App</i> 组件中实现笔记的初始化。和通常从服务器获取数据时一样，使用 <i>useEffect</i> hook：

```js
import { useEffect } from 'react' // highlight-line
import { useDispatch } from 'react-redux' // highlight-line

import NoteForm from './components/NoteForm'
import Notes from './components/Notes'
import VisibilityFilter from './components/VisibilityFilter'
import { setNotes } from './reducers/noteReducer' // highlight-line
import noteService from './services/notes' // highlight-line

const App = () => {
  const dispatch = useDispatch() // highlight-line

  // highlight-start
  useEffect(() => {
    noteService.getAll().then(notes => dispatch(setNotes(notes)))
  }, [dispatch])
  // highlight-end

  return (
    <div>
      <NoteForm />
      <VisibilityFilter />
      <Notes />
    </div>
  )
}

export default App
```

笔记用我们定义的 _getAll()_ 方法从服务器取回，再派发 _setNotes_ action 创建函数返回的 action，存入 Redux store。这些操作在 <i>useEffect</i> hook 中进行，也就是说在 App 组件首次渲染时执行。

再仔细看一个小细节。我们把 _dispatch_ 变量加进了 <i>useEffect</i> hook 的依赖数组。如果试着用空的依赖数组，ESLint 会给出如下警告：<i>React Hook useEffect has a missing dependency: 'dispatch'</i>。这是什么意思？

从逻辑上说，即使用空依赖数组，代码的运行结果也完全一样，因为在程序执行期间 dispatch 指向的始终是同一个函数。不过好的编程习惯是：凡是 _useEffect_ hook 内部用到的、定义在组件内部的变量和函数，都加进依赖数组。这有助于避免意想不到的 bug。

### 向后端发送数据

接下来实现把新笔记发送到服务器的功能。借此也可以练习怎样用 _fetch()_ 方法发送 POST 请求。

把 <i>src/services/notes.js</i> 中与服务器通信的代码扩展如下：

```js
const baseUrl = 'http://localhost:3001/notes'

const getAll = async () => {
  const response = await fetch(baseUrl)

  if (!response.ok) {
    throw new Error('Failed to fetch notes')
  }

  return await response.json()
}

// highlight-start
const createNew = async (content) => {
  const response = await fetch(baseUrl, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ content, important: false }),
  })
  
  if (!response.ok) {
    throw new Error('Failed to create note')
  }
  
  return await response.json()
}
// highlight-end

export default { getAll, createNew } // highlight-line
```

仔细看一下 _createNew_ 方法的实现。_fetch()_ 函数的第一个参数指定请求发往的 URL。第二个参数是一个对象，定义请求的其他细节，例如请求类型、请求头和随请求发送的数据。把定义请求细节的对象存到单独的 <i>options</i> 变量中，可以让代码更清楚：

```js
const createNew = async (content) => {
  // highlight-start
  const options = {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ content, important: false }),
  }
  
  const response = await fetch(baseUrl, options)
  // highlight-end

  if (!response.ok) {
    throw new Error('Failed to create note')
  }
  
  return await response.json()
}
```

仔细看一下 <i>options</i> 对象：

- <i>method</i> 定义请求的类型，这里是 <i>POST</i>
- <i>headers</i> 定义请求头。我们加上请求头 _'Content-Type': 'application/json'_，让服务器知道随请求发送的数据是 JSON 格式，从而正确处理请求
- <i>body</i> 包含随请求发送的数据。这个字段不能直接赋 JavaScript 对象，必须先调用 _JSON.stringify()_ 函数把它转成 JSON 字符串

和 GET 请求一样，要检查响应状态码是否表示错误：

```js
if (!response.ok) {
  throw new Error('Failed to create note')
}
```

如果请求成功，<i>JSON Server</i> 返回新创建的笔记，并且已经为它生成了唯一的 <i>id</i>。不过响应中的数据仍然需要用 _response.json()_ 方法转换成 JSON 格式：

```js
return await response.json()
```

接着修改应用的 <i>NoteForm</i> 组件，让新笔记发送到后端。组件的 _addNote_ 方法会略有变化：

```js
import { useDispatch } from 'react-redux'
import { createNote } from '../reducers/noteReducer'
import noteService from '../services/notes' // highlight-line

const NoteForm = (props) => {
  const dispatch = useDispatch()
  
  const addNote = async (event) => { // highlight-line
    event.preventDefault()
    const content = event.target.note.value
    event.target.note.value = ''
    const newNote = await noteService.createNew(content) // highlight-line
    dispatch(createNote(newNote)) // highlight-line
  }

  return (
    <form onSubmit={addNote}>
      <input name="note" />
      <button type="submit">add</button>
    </form>
  )
}

export default NoteForm
```

调用 _createNew()_ 方法在后端创建新笔记时，返回值是一个表示该笔记的对象，后端已经为它生成了唯一的 <i>id</i>。因此我们把 <i>notesReducer.js</i> 中定义的 action 创建函数 <i>createNote</i> 修改如下：

```js
const noteSlice = createSlice({
  name: 'notes',
  initialState: [],
  reducers: {
    createNote(state, action) {
      state.push(action.payload) // highlight-line
    },
    // ..
  },
})
```

修改笔记重要性可以按同样的原理实现：对服务器做一次异步方法调用，然后派发相应的 action。

应用代码的当前状态见 [GitHub](https://github.com/fullstack-hy2020/redux-notes/tree/part6-4) 的 <i>part6-4</i> 分支。

<div class="tasks">

### 练习 6.14.-6.15.

#### 6.14 名言应用与后端，第 1 步

应用启动时，从用 json-server 实现的后端获取名言。使用 Fetch API 发送 HTTP 请求。

后端的初始数据可以使用例如[这个](https://github.com/fullstack-hy2020/misc/blob/master/anecdotes.json)。

#### 6.15 名言应用与后端，第 2 步

修改创建新名言的功能，让名言存储在后端。实现时再次使用 Fetch API。

</div>

### 异步 action 与 Redux Thunk

我们的做法相当不错，但与服务器的通信发生在组件的函数里，这一点不太好。如果能把通信从组件中抽离出来，让组件只需调用相应的 <i>action 创建函数</i>就更好了。例如 <i>App</i> 这样初始化应用状态：

```js
const App = () => {
  const dispatch = useDispatch()

  useEffect(() => {
    dispatch(initializeNotes())
  }, [dispatch]) 
  
  // ...
}
```

<i>NoteForm</i> 这样创建新笔记：

```js
const NoteForm = () => {
  const dispatch = useDispatch()
  
  const addNote = async (event) => {
    event.preventDefault()
    const content = event.target.note.value
    event.target.note.value = ''
    dispatch(createNote(content))
  }

  // ...
}
```

在这种实现里，两个组件都只是派发一个 action，无需知道背后与服务器的通信。这类<i>异步 action</i> 可以用 [Redux Thunk](https://github.com/reduxjs/redux-thunk) 库实现。用 Redux Toolkit 的 <em>configureStore</em> 函数创建 Redux store 时，使用这个库不需要任何额外配置，甚至不需要安装。

有了 Redux Thunk，就可以定义返回函数而不是对象的 <i>action 创建函数</i>。这样就能实现异步的 action 创建函数：先等某个异步操作完成，然后才派发真正的 action。

如果 action 创建函数返回的是一个函数，Redux 会自动把 Redux store 的 <em>dispatch</em> 和 <em>getState</em> 方法作为实参传给这个返回的函数。这样我们就可以在 <i>noteReducer.js</i> 文件中定义一个名为 <em>initializeNotes</em> 的 action 创建函数，从服务器获取初始笔记，如下：

```js
import { createSlice } from '@reduxjs/toolkit'
import noteService from '../services/notes' // highlight-line

const noteSlice = createSlice({
  name: 'notes',
  initialState: [],
  reducers: {
    createNote(state, action) {
      state.push(action.payload)
    },
    toggleImportanceOf(state, action) {
      const id = action.payload
      const noteToChange = state.find((n) => n.id === id)
      const changedNote = {
        ...noteToChange,
        important: !noteToChange.important,
      }
      return state.map((note) => (note.id !== id ? note : changedNote))
    },
    setNotes(state, action) {
      return action.payload
    },
  },
})

const { setNotes } = noteSlice.actions // highlight-line

// highlight-start
export const initializeNotes = () => {
  return async (dispatch) => {
    const notes = await noteService.getAll()
    dispatch(setNotes(notes))
  }
}
// highlight-end

export const { createNote, toggleImportanceOf } = noteSlice.actions // highlight-line

export default noteSlice.reducer
```

在它的内层函数，也就是<i>异步 action</i> 中，先从服务器获取全部笔记，然后<i>派发</i>把这些笔记加入 store 的 action。值得注意的是，Redux 会自动把 _dispatch_ 方法的引用作为实参传给这个函数，所以 action 创建函数 _initializeNotes_ 不需要任何参数。

action 创建函数 _setNotes_ 不再导出到模块之外，因为笔记的初始状态现在用我们创建的异步 action 创建函数 _initializeNotes_ 设置。不过模块内部仍然使用 _setNotes_ action 创建函数。

现在 <i>App</i> 组件可以这样定义：

```js
import { useEffect } from 'react'
import { useDispatch } from 'react-redux'

import NoteForm from './components/NoteForm'
import Notes from './components/Notes'
import VisibilityFilter from './components/VisibilityFilter'
import { initializeNotes } from './reducers/noteReducer' // highlight-line

const App = () => {
  const dispatch = useDispatch()

  useEffect(() => {
    dispatch(initializeNotes()) // highlight-line
  }, [dispatch])

  return (
    <div>
      <NoteForm />
      <VisibilityFilter />
      <Notes />
    </div>
  )
}

export default App
```

这个方案很优雅。笔记的初始化逻辑完全从 React 组件中分离出来了。

接下来创建一个名为 _appendNote_ 的异步 action 创建函数：

```js
import { createSlice } from '@reduxjs/toolkit'
import noteService from '../services/notes'

const noteSlice = createSlice({
  name: 'notes',
  initialState: [],
  reducers: {
    createNote(state, action) {
      state.push(action.payload)
    },
    toggleImportanceOf(state, action) {
      const id = action.payload
      const noteToChange = state.find((n) => n.id === id)
      const changedNote = {
        ...noteToChange,
        important: !noteToChange.important,
      }
      return state.map((note) => (note.id !== id ? note : changedNote))
    },
    setNotes(state, action) {
      return action.payload
    },
  },
})

const { createNote, setNotes } = noteSlice.actions // highlight-line

export const initializeNotes = () => {
  return async (dispatch) => {
    const notes = await noteService.getAll()
    dispatch(setNotes(notes))
  }
}

// highlight-start
export const appendNote = (content) => {
  return async (dispatch) => {
    const newNote = await noteService.createNew(content)
    dispatch(createNote(newNote))
  }
}
// highlight-end

export const { toggleImportanceOf } = noteSlice.actions // highlight-line

export default noteSlice.reducer
```

原理仍然相同。先执行异步操作，完成后<i>派发</i>一个更新 store 状态的 action。_createNote_ action 创建函数不再导出到文件之外，只在 _appendNote_ 函数的实现内部使用。

<i>NoteForm</i> 组件改动如下：

```js
import { useDispatch } from 'react-redux'
import { appendNote } from '../reducers/noteReducer' // highlight-line

const NoteForm = () => {
  const dispatch = useDispatch()

  const addNote = async (event) => {
    event.preventDefault()
    const content = event.target.note.value
    event.target.note.value = ''
    dispatch(appendNote(content)) // highlight-line
  }

  return (
    <form onSubmit={addNote}>
      <input name="note" />
      <button type="submit">add</button>
    </form>
  )
}
```

应用代码的当前状态见 [GitHub](https://github.com/fullstack-hy2020/redux-notes/tree/part6-5) 的 <i>part6-5</i> 分支。

Redux Toolkit 提供了许多简化异步状态管理的工具。适合这种场景的工具有例如 [createAsyncThunk](https://redux-toolkit.js.org/api/createAsyncThunk) 函数和 [RTK Query](https://redux-toolkit.js.org/rtk-query/overview) API。

<div class="tasks">

### 练习 6.16.-6.19.

#### 6.16 名言应用与后端，第 3 步

把 Redux store 的初始化改为使用异步 action 创建函数，这靠 Redux Thunk 库实现。

#### 6.17 名言应用与后端，第 4 步

创建新名言也改为使用异步 action 创建函数，同样靠 Redux Thunk 库实现。

#### 6.18 名言应用与后端，第 5 步

投票目前还不会把改动保存到后端。请借助 Redux Thunk 库和 Fetch API 修复这个问题。

#### 6.19 名言应用与后端，第 6 步

创建通知仍然有点麻烦，因为要做两个 action 并使用 _setTimeout_ 函数：

```js
dispatch(setNotification(`new anecdote '${content}'`))
setTimeout(() => {
  dispatch(clearNotification())
}, 5000)
```

请编写一个 action 创建函数，让通知可以这样给出：

```js
dispatch(setNotification(`you voted '${anecdote.content}'`, 10))
```

第一个参数是要渲染的文本，第二个参数是通知显示的时间，以秒为单位。

在应用中使用这个改进后的通知。

</div>
