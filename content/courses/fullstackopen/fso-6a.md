> 本页是 Full Stack Open 官方教材（© University of Helsinki，CC BY-NC-SA 3.0）对应章节的官方中文翻译，按原样收录，仅供本校内部非商业学习交流；右侧/下方英文为同一章节的官方英文原文。

到目前为止，我们一直遵循React推荐的状态管理约定。我们把状态和处理状态的方法放到了应用的[根组件](https://reactjs.org/docs/lifting-state-up.html)。然后，状态和它的处理方法被用prop传递给其他组件。这在一定程度上是可行的，但当应用越来越大时，状态管理就变得很有挑战性。

### Flux-architecture

Facebook开发了[Flux](https://facebookarchive.github.io/flux/docs/in-depth-overview//)-架构，使状态管理更容易。在Flux中，状态被完全从React组件中分离出来，进入它自己的<i>存储</i>。

存储器中的状态不是直接改变的，而是通过不同的<i>动作</i>改变的。

当一个动作改变了商店的状态时，视图会被重新渲染。

![](https://facebookarchive.github.io/flux/img/overview/flux-simple-f8-diagram-1300w.png)

如果应用上的某些动作，例如按下一个按钮，导致需要改变状态，则用一个动作进行改变。

这将导致再次重新渲染视图。

![](https://facebookarchive.github.io/flux/img/overview/flux-simple-f8-diagram-with-client-action-1300w.png)

Flux为应用的状态如何保存、在哪里保存以及如何修改提供了一个标准的方法。

### Redux

Facebook有一个Flux的实现，但我们将使用[Redux](https://redux.js.org) - 库。它的工作原理是一样的，但要简单一些。Facebook现在也使用Redux，而不是他们原来的Flux。

我们将再次通过实现一个计数器应用来了解Redux。

![](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/6/1.png)

创建一个新的create-react-app-application并安装<i>redux</i>，命令如下

```bash
npm install redux
```

和Flux一样，在Redux中，状态也被存储在一个[存储](https://redux.js.org/basics/store)中。

应用的整个状态被存储在商店的<i>一个</i>JavaScript-object中。因为我们的应用只需要计数器的值，所以我们将直接把它保存到存储区。如果状态更复杂，状态中的不同事物将被保存为对象的独立字段。

存储器的状态是通过[动作](https://redux.js.org/basics/actions)改变的。行动是对象，它至少有一个字段决定行动的<i>类型</i>。

例如，我们的应用需要以下动作。

```js
{
  type: 'INCREMENT'
}
```

如果行动中涉及到数据，可以根据需要声明其他字段。  然而，我们的计数应用非常简单，动作只需要类型字段就可以了。

动作对应用状态的影响是用一个[reducer](https://redux.js.org/basics/reducers)来定义的。在实践中，还原器是一个函数，它被赋予当前状态和一个动作作为参数。它<i>返回</i>一个新的状态。

现在让我们为我们的应用定义一个还原器。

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

第一个参数是商店里的<i>状态</i>。还原器根据动作类型返回一个<i>新状态</i>。

让我们改变一下代码。习惯上，在还原器中使用[switch](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference/Statements/switch) -命令而不是ifs。

我们也为参数<i>state</i>定义一个[默认值](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference/Functions/Default_parameters)为0。现在，即使商店的状态还没有被引出，还原器也能工作。

```js
const counterReducer = (state = 0, action) => {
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

Reducer不应该从应用代码中直接调用。还原器只是作为创建存储的_createStore_函数的一个参数。

```js
import { createStore } from 'redux'

const counterReducer = (state = 0, action) => {
  // ...
}

const store = createStore(counterReducer)
```

存储器现在使用还原器来处理<i>操作</i>，这些操作被<i>分派</i>或"发送"到存储器的[dispatch](https://redux.js.org/api/store#dispatchaction)-方法。

```js
store.dispatch({type: 'INCREMENT'})
```

你可以用[getState](https://redux.js.org/api/store#getstate)方法找出商店的状态。

例如，下面的代码。

```js
const store = createStore(counterReducer)
console.log(store.getState())
store.dispatch({type: 'INCREMENT'})
store.dispatch({type: 'INCREMENT'})
store.dispatch({type: 'INCREMENT'})
console.log(store.getState())
store.dispatch({type: 'ZERO'})
store.dispatch({type: 'DECREMENT'})
console.log(store.getState())
```

会在控制台中打印以下内容

```
0
3
-1
```

因为一开始商店的状态是0，经过三个<i>INCREMENT</i>动作后，状态是3。 最后，经过<i>ZERO</i>和<i>DECREMENT</i>动作，状态是-1。

存储器的第三个重要方法是[subscribe](https://redux.js.org/api/store#subscribelistener)，它被用来创建存储器在其状态改变时调用的回调函数。

例如，如果我们将添加以下函数到subscribe，<i>商店的每一个变化</i>将被打印到控制台。

```js
store.subscribe(() => {
  const storeNow = store.getState()
  console.log(storeNow)
})
```

所以代码

```js
const store = createStore(counterReducer)

store.subscribe(() => {
  const storeNow = store.getState()
  console.log(storeNow)
})

store.dispatch({ type: 'INCREMENT' })
store.dispatch({ type: 'INCREMENT' })
store.dispatch({ type: 'INCREMENT' })
store.dispatch({ type: 'ZERO' })
store.dispatch({ type: 'DECREMENT' })
```

将导致以下内容被打印出来

```
1
2
3
0
-1
```

我们的计数器应用的代码如下。所有的代码都写在同一个文件中，所以<i>store</i>对React代码来说是直接可用的。我们以后会了解到更好的结构React/Redux代码的方法。

```js
import React from 'react'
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
      <div>
        {store.getState()}
      </div>
      <button
        onClick={e => store.dispatch({ type: 'INCREMENT' })}
      >
        plus
      </button>
      <button
        onClick={e => store.dispatch({ type: 'DECREMENT' })}
      >
        minus
      </button>
      <button
        onClick={e => store.dispatch({ type: 'ZERO' })}
      >
        zero
      </button>
    </div>
  )
}

const renderApp = () => {
  ReactDOM.createRoot(document.getElementById('root')).render(<App />)
}

renderApp()
store.subscribe(renderApp)
```

代码中有几个值得注意的地方。
<i>App</i> renders the value of the counter by asking it from the store with the method _store.getState()_. The actionhandlers of the buttons <i>dispatch</i> the right actions to the store.

当商店里的状态改变时，React不能自动重新渲染应用。因此，我们注册了一个函数_renderApp_，它渲染了整个应用，用_store.subscribe_方法来监听商店的变化。请注意，我们必须立即调用_renderApp_方法。没有这个调用，应用的第一次渲染就不会发生。

### Redux-notes

我们的目的是修改我们的笔记应用，以使用Redux进行状态管理。然而，让我们先通过一个简化的笔记应用来介绍一些关键的概念。

我们应用的第一个版本是这样的

```js
const noteReducer = (state = [], action) => {
  if (action.type === 'NEW_NOTE') {
    state.push(action.data)
    return state
  }

  return state
}

const store = createStore(noteReducer)

store.dispatch({
  type: 'NEW_NOTE',
  data: {
    content: 'the app state is in redux store',
    important: true,
    id: 1
  }
})

store.dispatch({
  type: 'NEW_NOTE',
  data: {
    content: 'state changes are made with actions',
    important: false,
    id: 2
  }
})

const App = () => {
  return(
    <div>
      <ul>
        {store.getState().map(note=>
          <li key={note.id}>
            {note.content} <strong>{note.important ? 'important' : ''}</strong>
          </li>
        )}
        </ul>
    </div>
  )
}
```

到目前为止，这个应用还没有添加新笔记的功能，尽管可以通过调度<i>NEW\_NOTE</i>动作来实现。

现在行动有一个类型和一个字段<i>data</i>，它包含要添加的笔记。

```js
{
  type: 'NEW_NOTE',
  data: {
    content: 'state changes are made with actions',
    important: false,
    id: 2
  }
}
```

### Pure functions, immutable

减速器的初始版本非常简单。

```js
const noteReducer = (state = [], action) => {
  if (action.type === 'NEW_NOTE') {
    state.push(action.data)
    return state
  }

  return state
}
```

现在的状态是一个数组。<i>NEW\_NOTE</i>-类型的动作导致一个新的笔记被添加到[push](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference/Global_Objects/Array/push)方法的状态。

应用似乎在工作，但我们所声明的还原器是坏的。它打破了Redux减速器的[基本假设](https://redux.js.org/tutorials/essentials/part-1-overview-concepts#reducers)，即减速器必须是[纯函数](https://en.wikipedia.org/wiki/Pure_function)。

纯函数是这样的，它们<i>不会引起任何副作用</i>，而且当用同样的参数调用时，它们必须总是返回同样的响应。

我们用_state.push(action.data)_方法给状态添加了一个新的注释，该方法<i>改变了</i>状态对象的状态。这是不允许的。这个问题可以通过使用[concat](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference/Global_Objects/Array/concat)方法轻松解决，该方法会创建一个<i>新数组</i>，其中包含旧数组的所有元素和新元素。

```js
const noteReducer = (state = [], action) => {
  if (action.type === 'NEW_NOTE') {
    return state.concat(action.data)
  }

  return state
}
```

一个还原器的状态必须由[immutable](https://en.wikipedia.org/wiki/Immutable_object)对象组成。如果状态有变化，旧的对象不会被改变，但它会被一个新的、改变了的对象所取代</i>。这正是我们对新的还原器所做的：旧的数组被新的数组所取代。

让我们扩展我们的还原器，使其能够处理笔记重要性的变化。

```js
{
  type: 'TOGGLE_IMPORTANCE',
  data: {
    id: 2
  }
}
```

由于我们还没有任何使用这个功能的代码，我们以"测试驱动"的方式来扩展减速器。

让我们先创建一个测试来处理<i>NEW\_NOTE</i>动作。

为了使测试更容易，我们首先将减速器的代码移到它自己的模块中，即文件<i>src/reducers/noteReducer.js</i>。我们还将添加库[deep-freeze](https://www.npmjs.com/package/deep-freeze)，它可以用来确保减速器被正确地定义为一个不可变的函数。

让我们把这个库作为开发依赖项来安装

```js
npm install --save-dev deep-freeze
```

我们在文件<i>src/reducers/noteReducer.test.js</i>中定义的测试，有以下内容。

```js
import noteReducer from './noteReducer'
import deepFreeze from 'deep-freeze'

describe('noteReducer', () => {
  test('returns new state with action NEW_NOTE', () => {
    const state = []
    const action = {
      type: 'NEW_NOTE',
      data: {
        content: 'the app state is in redux store',
        important: true,
        id: 1
      }
    }

    deepFreeze(state)
    const newState = noteReducer(state, action)

    expect(newState).toHaveLength(1)
    expect(newState).toContainEqual(action.data)
  })
})
```

<i>deepFreeze(state)</i> 命令确保了还原器不会改变作为参数给它的存储的状态。如果reducer使用_push_命令来操作状态，测试将不会通过

![](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/6/2.png)

现在我们要为<i>TOGGLE\_IMPORTANCE</i>动作创建一个测试。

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
    }]

  const action = {
    type: 'TOGGLE_IMPORTANCE',
    data: {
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

所以下面的动作

```js
{
  type: 'TOGGLE_IMPORTANCE',
  data: {
    id: 2
  }
}
```

必须改变id为2的笔记的重要性。

减速器的扩展如下

```js
const noteReducer = (state = [], action) => {
  switch(action.type) {
    case 'NEW_NOTE':
      return state.concat(action.data)
    case 'TOGGLE_IMPORTANCE': {
      const id = action.data.id
      const noteToChange = state.find(n => n.id === id)
      const changedNote = {
        ...noteToChange,
        important: !noteToChange.important
      }
      return state.map(note =>
        note.id !== id ? note : changedNote
      )
     }
    default:
      return state
  }
}
```

我们用[熟悉的第二章节](https://fullstackopen.com/en/part2/altering_data_in_server#changing-the-importance-of-notes)的语法创建一个重要性已经改变的笔记的副本，并用一个包含所有没有改变的笔记和改变的笔记<i>changedNote</i>的副本的新状态取代该状态。

让我们回顾一下代码中的内容。首先，我们搜索一个特定的笔记对象，我们想改变它的重要性。

```js
const noteToChange = state.find(n => n.id === id)
```

然后我们创建一个新的对象，它是原始笔记的<i>拷贝</i>，只是<i>重要</i>字段的值被改成了与原来相反的。

```js
const changedNote = {
  ...noteToChange,
  important: !noteToChange.important
}
```

然后一个新的状态被返回。我们通过从旧状态中提取所有的笔记来创建它，除了所需的笔记，我们用它的略微改动的副本来替换它。

```js
state.map(note =>
  note.id !== id ? note : changedNote
)
```

### Array spread syntax

因为我们现在对还原器有很好的测试，我们可以安全地重构代码。

添加一个新的注释，用Arrays _concat_-function创建它返回的状态。让我们来看看我们如何通过使用JavaScript [array spread](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference/Operators/Spread_operator) -语法来实现同样的效果。

```js
const noteReducer = (state = [], action) => {
  switch(action.type) {
    case 'NEW_NOTE':
      return [...state, action.data]
    case 'TOGGLE_IMPORTANCE':
      // ...
    default:
    return state
  }
}
```

传播-语法的工作原理如下。如果我们声明

```js
const numbers = [1, 2, 3]
```

<code>...numbers</code> breaks the array up into individual elements, which can be placed in another array.

```js
[...numbers, 4, 5]
```

结果是一个数组`[1, 2, 3, 4, 5]'。

如果我们将这个数组放置在另一个数组中，而不使用spread

```js
[numbers, 4, 5]
```

结果会是`[[1, 2, 3], 4, 5]`。

当我们通过[解构](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference/Operators/Destructuring_assignment)从一个数组中取出元素时，一个看起来类似的语法被用来<i>收集</i>其余的元素。

```js
const numbers = [1, 2, 3, 4, 5, 6]

const [first, second, ...rest] = numbers

console.log(first)     // prints 1
console.log(second)   // prints 2
console.log(rest)     // prints [3, 4, 5, 6]
```

<div class="tasks">

### Exercises 6.1.-6.2.

让我们做一个第一章节的unicafe练习的简化版。让我们用Redux来处理状态管理。

你可以把这个仓库的项目 https://github.com/fullstack-hy2020/unicafe-redux ，作为你项目的基础。

<i>Start by removing the git-configuration of the cloned repository, and by installing dependencies</i>

```bash
cd unicafe-redux   // go to the directory of cloned repository
rm -rf .git
npm install
```

#### 6.1: unicafe revisited, step1

在实现用户界面的功能之前，让我们先实现商店所需的功能。

我们要把每种反馈的数量保存到商店里，所以商店里的状态的形式是。

```js
{
  good: 5,
  ok: 4,
  bad: 2
}
```

该项目有以下的还原器基础。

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
    case 'ZERO':
      return state
  }
  return state
}

export default counterReducer
```

及其测试的基础

```js
import deepFreeze from 'deep-freeze'
import counterReducer from './reducer'

describe('unicafe reducer', () => {
  const initialState = {
    good: 0,
    ok: 0,
    bad: 0
  }

  test('should return a proper initial state when called with undefined state', () => {
    const state = {}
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

**实现减速器和其测试**。

在测试中，确保减速器是一个使用<i>deep-freeze</i>-library的<i>immutable function</i>。

确保所提供的第一个测试通过，因为Redux期望还原器在被调用时返回一个合理的原始状态，这样代表先前状态的第一个参数<i>state</i>就是
<i>undefined</i>.

从扩展还原器开始，使两个测试都能通过。然后加入其余的测试，最后加入它们所测试的功能。

一个好的还原器模型是[redux-notes](https://fullstackopen.com/en/part6/flux_architecture_and_redux#pure-function-immutable)

上面的例子。

#### 6.2: unicafe revisited, step2

现在实现应用的实际功能。

注意，由于所有的代码都在文件<i>index.js</i>中，而且你可能需要在每次改变后手动重新加载页面，因为浏览器内容的自动重载并不总是对该文件起作用!

</div>

### Uncontrolled form

让我们添加添加新笔记和改变其重要性的功能。

```js
const generateId = () =>
  Number((Math.random() * 1000000).toFixed(0))

const App = () => {
  const addNote = (event) => {
    event.preventDefault()
    const content = event.target.note.value
    event.target.note.value = ''
    store.dispatch({
      type: 'NEW_NOTE',
      data: {
        content,
        important: false,
        id: generateId()
      }
    })
  }

  const toggleImportance = (id) => {
    store.dispatch({
      type: 'TOGGLE_IMPORTANCE',
      data: { id }
    })
  }

  return (
    <div>
      <form onSubmit={addNote}>
        <input name="note" />
        <button type="submit">add</button>
      </form>
      <ul>
        {store.getState().map(note =>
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
```

这两个功能的实现都很简单。值得注意的是，我们没有像之前那样将表单字段的状态与<i>App</i>组件的状态绑定。React称这种表单为[uncontrolled](https://reactjs.org/docs/uncontrolled-components.html)。

>不受控制的表单有一定的限制（例如，动态错误信息或根据输入禁用提交按钮是不可能的）。但是它们适合我们目前的需要。

你可以阅读更多关于不受控制的表单[这里](https://goshakkk.name/controlled-vs-uncontrolled-inputs-react/)。

处理添加新笔记的方法很简单，它只是分派添加笔记的动作。

```js
addNote = (event) => {
  event.preventDefault()
  const content = event.target.note.value  // highlight-line
  event.target.note.value = ''
  store.dispatch({
    type: 'NEW_NOTE',
    data: {
      content,
      important: false,
      id: generateId()
    }
  })
}
```

我们可以直接从表单字段中获取新注释的内容。因为这个字段有一个名字，我们可以通过事件对象<i>event.target.note.value</i>来访问其内容。

```js
<form onSubmit={addNote}>
  <input name="note" /> // highlight-line
  <button type="submit">add</button>
</form>
```

一个笔记的重要性可以通过点击它的名字来改变。该事件处理程序非常简单。

```js
toggleImportance = (id) => {
  store.dispatch({
    type: 'TOGGLE_IMPORTANCE',
    data: { id }
  })
}
```
### Action creators

我们开始注意到，即使在像我们这样简单的应用中，使用Redux可以简化前端的代码。然而，我们可以做得更好。

实际上，React组件没有必要知道Redux的动作类型和形式。

让我们把创建动作分离到他们自己的函数中。

```js
const createNote = (content) => {
  return {
    type: 'NEW_NOTE',
    data: {
      content,
      important: false,
      id: generateId()
    }
  }
}

const toggleImportanceOf = (id) => {
  return {
    type: 'TOGGLE_IMPORTANCE',
    data: { id }
  }
}
```

创建动作的函数被称为[动作创建者](https://redux.js.org/advanced/async-actions#synchronous-action-creators)。

<i>App</i>组件不必再知道任何关于动作的内部表示，它只是通过调用创建者函数来获得正确的动作。

```js
const App = () => {
  const addNote = (event) => {
    event.preventDefault()
    const content = event.target.note.value
    event.target.note.value = ''
    store.dispatch(createNote(content)) // highlight-line

  }

  const toggleImportance = (id) => {
    store.dispatch(toggleImportanceOf(id))// highlight-line
  }

  // ...
}
```

### Forwarding Redux-Store to various components

除了还原器之外，我们的应用是在一个文件中。这当然是不理智的，我们应该把<i>App</i>分成自己的模块。

现在的问题是，移动之后，<i>App</i>如何访问存储空间？而且更广泛地说，当一个组件由许多小的组件组成时，必须有一种方法让所有的组件都能访问存储空间。

有多种方法可以与组件共享redux-store。首先我们将研究最新的，也可能是最简单的方法，使用[react-redux](https://react-redux.js.org/)库的[hooks](https://react-redux.js.org/api/hooks)-api。

首先我们安装 react-redux

```bash
npm install react-redux
```

接下来我们把_App_组件移到它自己的文件_App.js_中。让我们看看这对其他的应用文件有什么影响。

_index.js_变成。

```js
import React from 'react'
import ReactDOM from 'react-dom/client'

import App from './App'

import { createStore } from 'redux'
import { Provider } from 'react-redux' // highlight-line
import App from './App'
import noteReducer from './reducers/noteReducer'

const store = createStore(noteReducer)

ReactDOM.createRoot(document.getElementById('root')).render(
  <Provider store={store}>  // highlight-line
    <App />
  </Provider>,  // highlight-line
  document.getElementById('root')
)
```

注意，应用现在被定义为由react redux库提供的[Provider](https://react-redux.js.org/api/provider)-组件的一个子组件。

应用的存储被赋予给Provider，作为其属性<i></i>。

store</i>。

定义动作创建者已被移到文件<i>reducers/noteReducer.js</i>，其中定义了还原器。文件如下所示：

```js
const noteReducer = (state = [], action) => {
  // ...
}

const generateId = () =>
  Number((Math.random() * 1000000).toFixed(0))

export const createNote = (content) => { // highlight-line
  return {
    type: 'NEW_NOTE',
    data: {
      content,
      important: false,
      id: generateId()
    }
  }
}

export const toggleImportanceOf = (id) => { // highlight-line
  return {
    type: 'TOGGLE_IMPORTANCE',
    data: { id }
  }
}

export default noteReducer
```

如果应用有许多需要存储的组件，<i>App</i>-组件必须将<i>store</i>作为prop传递给所有这些组件。

该模块现在有多个[export](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference/Statements/export)命令。

减速器函数仍然用<i>export default</i>命令返回，所以减速器可以用通常的方式被导入。

```js
import noteReducer from './reducers/noteReducer'
```

一个模块只能有<i>一个默认导出</i>，但有多个 "正常 "导出

```js
export const createNote = (content) => {
  // ...
}

export const toggleImportanceOf = (id) => {
  // ...
}
```

通常（不是作为默认）导出的函数可以用大括号语法导入。

```js
import { createNote } from './../reducers/noteReducer'
```

<i>App</i>组件的代码</i>组件的代码

```js
import { createNote, toggleImportanceOf } from './reducers/noteReducer' // highlight-line
import { useSelector, useDispatch } from 'react-redux'  // highlight-line

const App = () => {
  const dispatch = useDispatch()  // highlight-line
  const notes = useSelector(state => state)  // highlight-line

  const addNote = (event) => {
    event.preventDefault()
    const content = event.target.note.value
    event.target.note.value = ''
    dispatch(createNote(content))  // highlight-line
  }

  const toggleImportance = (id) => {
    dispatch(toggleImportanceOf(id)) // highlight-line
  }

  return (
    <div>
      <form onSubmit={addNote}>
        <input name="note" />
        <button type="submit">add</button>
      </form>
      <ul>
        {notes.map(note =>  // highlight-line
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

在代码中，有几件事需要注意。以前，代码通过调用redux-store的dispatch方法来分配动作。

```js
store.dispatch({
  type: 'TOGGLE_IMPORTANCE',
  data: { id }
})
```

现在它通过[useDispatch](https://react-redux.js.org/api/hooks#usedispatch) -hook的<i>dispatch</i>-函数来做。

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

<i>useDispatch</i>-hook为任何React组件提供了对<i>index.js</i>中定义的redux-store的dispatch-function的访问。

这允许所有组件对redux-store的状态进行更改。

组件可以通过react-redux库的[useSelector](https://react-redux.js.org/api/hooks#useselector)-hook访问存储在商店中的笔记。

```js
import { useSelector, useDispatch } from 'react-redux'  // highlight-line

const App = () => {
  // ...
  const notes = useSelector(state => state)  // highlight-line
  // ...
}
```

<i>useSelector</i> receives a function as a parameter. The function either searches for or selects data from the redux-store.

这里我们需要所有的笔记，所以我们的选择器函数返回整个状态。

```js
state => state
```

这是对以下内容的简写

```js
(state) => {
  return state
}
```

通常选择器函数会更有趣一些，它只返回redux-store内容中的选定部分。

例如，我们可以只返回标记为重要的笔记。

```js
const importantNotes = useSelector(state => state.filter(note => note.important))
```

### More components

让我们把创建一个新的笔记分离成自己的组件。

```js
import { useDispatch } from 'react-redux' // highlight-line
import { createNote } from '../reducers/noteReducer' // highlight-line

const NewNote = (props) => {
  const dispatch = useDispatch() // highlight-line

  const addNote = (event) => {
    event.preventDefault()
    const content = event.target.note.value
    event.target.note.value = ''
    dispatch(createNote(content)) // highlight-line
  }

  return (
    <form onSubmit={addNote}>
      <input name="note" />
      <button type="submit">add</button>
    </form>
  )
}

export default NewNote
```

与我们不使用Redux的React代码不同，改变应用状态的事件处理程序（现在住在Redux中）已经从<i>App</i>移到了一个子组件。Redux中改变状态的逻辑仍然与整个应用的React部分整齐地分开。

我们还将把笔记列表和显示单个笔记分离成各自的组件（这两个组件都将被放在<i>Notes.js</i>文件中）。

```js
import { useDispatch, useSelector } from 'react-redux' // highlight-line
import { toggleImportanceOf } from '../reducers/noteReducer' // highlight-line

const Note = ({ note, handleClick }) => {
  return(
    <li onClick={handleClick}>
      {note.content}
      <strong> {note.important ? 'important' : ''}</strong>
    </li>
  )
}

const Notes = () => {
  const dispatch = useDispatch() // highlight-line
  const notes = useSelector(state => state) // highlight-line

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

export default Notes
```

改变一个笔记的重要性的逻辑现在在管理笔记列表的组件中。

在<i>App</i>中已经没有多少代码了。

```js
const App = () => {

  return (
    <div>
      <NewNote />
      <Notes />
    </div>
  )
}
```

<i>Note</i>, responsible for rendering a single note, is very simple, and is not aware that the event handler it gets as props dispatches an action. These kind of components are called [presentational](https://medium.com/@dan_abramov/smart-and-dumb-components-7ca2f9a7c7d0) in React terminology.

<i>Notes</i>, on the other hand, is a [container](https://medium.com/@dan_abramov/smart-and-dumb-components-7ca2f9a7c7d0) component, as it contains some application logic: it defines what the event handlers of the <i>Note</i> components do and coordinates the configuration of <i>presentational</i> components, that is, the <i>Note</i>s.

我们将在本章节的后面回到渲染/容器的划分。

Redux应用的代码可以在[Github](https://github.com/fullstack-hy2020/redux-notes/tree/part6-1)找到，分支<i>part6-1</i>。

<div class="tasks">

### Exercises 6.3.-6.8.

让我们为第一章节中的名言警句投票应用制作一个新版本。从这个仓库中获取项目 https://github.com/fullstack-hy2020/redux-anecdotes ，作为你的解决方案的基础。

如果你把项目克隆到一个现有的git-repository中，<i>删除克隆的应用的git-configuration：</i>。

```bash
cd redux-anecdotes  // go to the cloned repository
rm -rf .git
```

应用可以像往常一样启动，但你必须先安装依赖性。

```bash
npm install
npm run dev
```

完成这些练习后，你的应用应该是这样的。

![](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/6/3.png)

#### 6.3: anecdotes, step1

实现投票名言警句的功能。投票的数量必须被保存到Redux-store中。

#### 6.4: anecdotes, step2

实现添加新名言警句的功能。

你可以保持表单不受控制，就像我们[之前]做的那样(/en/part6/flux_architecture_and_redux#uncontrolled-form)。

#### 6.5: anecdotes, step3

确保名言警句是按投票数排序的。

#### 6.6: anecdotes, step4

如果你还没有这样做，把行动对象的创建分离到[行动创造者](https://read.reduxbook.com/markdown/part1/04-action-creators.html)函数中，并把它们放在<i>src/reducers/anecdoteReducer.js</i>文件中，这样做就像我们从[行动创造者](https://fullstackopen.com/en/part6/flux_architecture_and_redux#action-creators)这一章中一直做的。

#### 6.7: anecdotes, step5

将创建新的名言警句分离到自己的组件中，称为<i>AnecdoteForm</i>。将所有创建新名言警句的逻辑移到这个新组件中。

#### 6.8: anecdotes, step6

将名言警句列表的渲染分离到自己的组件中，称为<i>AnecdoteList</i>。将所有与投票给名言警句有关的逻辑移到这个新组件中。

现在，<i>App</i>组件应该如下所示：

```js
import AnecdoteForm from './components/AnecdoteForm'
import AnecdoteList from './components/AnecdoteList'

const App = () => {
  return (
    <div>
      <h2>Anecdotes</h2>
      <AnecdoteForm />
      <AnecdoteList />
    </div>
  )
}

export default App
```
</div>
