> 本页是 Full Stack Open 官方教材（© University of Helsinki，CC BY-NC-SA 3.0）对应章节的官方中文翻译，按原样收录，仅供本校内部非商业学习交流；右侧/下方英文为同一章节的官方英文原文。

让我们用简化的[redux版本](https://fullstackopen.com/en/part6/flux_architecture_and_redux#redux-notes)来继续我们的笔记应用的工作。

为了简化我们的开发，让我们改变我们的还原器，使存储空间被初始化为一个包含几个笔记的状态。

```js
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

const noteReducer = (state = initialState, action) => {
  // ...
}

// ...
export default noteReducer
```

### Store with complex state

让我们实现对显示给用户的笔记的过滤。过滤器的用户界面将用[单选按钮](https://developer.mozilla.org/en-US/docs/Web/HTML/Element/input/radio)来实现。

![](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/6/01e.png)

让我们从一个非常简单和直接的实现开始。

```js
import NewNote from './components/NewNote'
import Notes from './components/Notes'

const App = () => {
//highlight-start
  const filterSelected = (value) => {
    console.log(value)
  }
//highlight-end

  return (
    <div>
      <NewNote />
        //highlight-start
      <div>
        all          <input type="radio" name="filter"
          onChange={() => filterSelected('ALL')} />
        important    <input type="radio" name="filter"
          onChange={() => filterSelected('IMPORTANT')} />
        nonimportant <input type="radio" name="filter"
          onChange={() => filterSelected('NONIMPORTANT')} />
      </div>
      //highlight-end
      <Notes />
    </div>
  )
}
```

由于所有的单选按钮的<i>名称</i>属性是相同的，它们形成一个<i>按钮组</i>，其中只有一个选项可以选择。

这些按钮有一个变化处理程序，目前只将与被点击的按钮相关的字符串打印到控制台。

我们决定通过在redux存储中存储<i>过滤器的值</i>来实现过滤器的功能，除了笔记本身之外。在做了这些改变之后，商店的状态应该是这样的。

```js
{
  notes: [
    { content: 'reducer defines how redux store works', important: true, id: 1},
    { content: 'state of store can contain any data', important: false, id: 2}
  ],
  filter: 'IMPORTANT'
}
```

在我们应用的当前实现中，只有笔记数组被存储在状态中。在新的实现中，状态对象有两个属性，<i>notes</i>包含笔记数组，<i>filter</i>包含一个字符串，表示哪些笔记应该被显示给用户。

### Combined reducers

我们可以修改我们当前的还原器来处理状态的新形状。然而，在这种情况下，一个更好的解决方案是为过滤器的状态定义一个新的单独的还原器。

```js
const filterReducer = (state = 'ALL', action) => {
  switch (action.type) {
    case 'SET_FILTER':
      return action.filter
    default:
      return state
  }
}
```

改变过滤器状态的动作如下所示：

```js
{
  type: 'SET_FILTER',
  filter: 'IMPORTANT'
}
```

让我们也创建一个新的_action creator_函数。我们将在一个新的<i>src/reducers/filterReducer.js</i>模块中编写动作创建者的代码。

```js
const filterReducer = (state = 'ALL', action) => {
  // ...
}

export const filterChange = filter => {
  return {
    type: 'SET_FILTER',
    filter,
  }
}

export default filterReducer
```

我们可以通过使用[combinedReducers](https://redux.js.org/api/combinereducers)函数结合两个现有的减速器，为我们的应用创建实际的减速器。

让我们在<i>index.js</i>文件中定义组合减速器。

```js
import React from 'react'
import ReactDOM from 'react-dom/client'
import { createStore, combineReducers } from 'redux' // highlight-line
import { Provider } from 'react-redux'
import App from './App'

import noteReducer from './reducers/noteReducer'
import filterReducer from './reducers/filterReducer' // highlight-line

 // highlight-start
const reducer = combineReducers({
  notes: noteReducer,
  filter: filterReducer
})
 // highlight-end

const store = createStore(reducer)

console.log(store.getState())

ReactDOM.createRoot(document.getElementById('root')).render(
  /*
  <Provider store={store}>
    <App />
  </Provider>,
  */
  <div />
)
```

由于我们的应用在此时完全中断，我们渲染一个空的<i>div</i>元素而不是<i>App</i>组件。

商店的状态被打印到控制台。

![](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/6/4e.png)

从输出中我们可以看到，商店的形状正是我们想要的!

让我们仔细看看组合减速器是如何创建的。

```js
const reducer = combineReducers({
  notes: noteReducer,
  filter: filterReducer,
})
```

上面的还原器所定义的商店的状态是一个有两个属性的对象。<i>notes</i>和<i>filter</i>。<i>notes</i>属性的值由<i>noteReducer</i>定义，它不需要处理状态的其他属性。同样地，<i>filter</i>属性也由<i>filterReducer</i>管理。

在我们对代码做更多修改之前，让我们看看不同的动作是如何改变由组合式还原器定义的存储的状态的。让我们在<i>index.js</i>文件中添加以下内容。

```js
import { createNote } from './reducers/noteReducer'
import { filterChange } from './reducers/filterReducer'
//...
store.subscribe(() => console.log(store.getState()))
store.dispatch(filterChange('IMPORTANT'))
store.dispatch(createNote('combineReducers forms one reducer from many simple reducers'))
```

通过模拟创建一个笔记，并以这种方式改变过滤器的状态，商店的状态会在每次对商店进行改变后被记录到控制台。

![](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/6/5e.png)

在这一点上，最好能意识到一个微小但重要的细节。如果我们<i>在两个还原器的开头</i>添加一个控制台日志语句，那么。

```js
const filterReducer = (state = 'ALL', action) => {
  console.log('ACTION: ', action)
  // ...
}
```

根据控制台的输出，人们可能会得到这样的印象：每个动作都被重复了。

![](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/6/6.png)

我们的代码中存在一个错误吗？不是的。组合式还原器的工作方式是每个<i>动作</i>都在组合式还原器的<i>每个</i>部分得到处理。通常情况下，只有一个还原器对任何给定的动作感兴趣，但也有这样的情况：多个还原器基于同一个动作改变各自的状态部分。

### Finishing the filters

让我们完成应用，使其使用组合式还原器。我们首先改变应用的渲染，并在<i>index.js</i>文件中把商店与应用挂起。

```js
ReactDOM.createRoot(document.getElementById('root')).render(
  <Provider store={store}>
    <App />
  </Provider>,
  document.getElementById('root')
)
```

接下来，让我们修复一个bug，这个bug是由代码期望应用商店是一个笔记数组所引起的。

![](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/6/7ea.png)

这是个简单的修正。因为笔记是在商店的字段<i>notes</i>中，我们只需对选择器函数做一点改变。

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

以前的选择器函数返回整个商店的状态。

```js
const notes = useSelector(state => state)
```

而现在它只返回它的字段<i>notes</i>。

```js
const notes = useSelector(state => state.notes)
```

让我们把可见性过滤器提取到自己的<i>src/components/VisibilityFilter.js</i>组件中。

```js
import { filterChange } from '../reducers/filterReducer'
import { useDispatch } from 'react-redux'

const VisibilityFilter = (props) => {
  const dispatch = useDispatch()

  return (
    <div>
      all
      <input
        type="radio"
        name="filter"
        onChange={() => dispatch(filterChange('ALL'))}
      />
      important
      <input
        type="radio"
        name="filter"
        onChange={() => dispatch(filterChange('IMPORTANT'))}
      />
      nonimportant
      <input
        type="radio"
        name="filter"
        onChange={() => dispatch(filterChange('NONIMPORTANT'))}
      />
    </div>
  )
}

export default VisibilityFilter
```

有了这个新的组件，<i>App</i>就可以简化成如下。

```js
import Notes from './components/Notes'
import NewNote from './components/NewNote'
import VisibilityFilter from './components/VisibilityFilter'

const App = () => {
  return (
    <div>
      <NewNote />
      <VisibilityFilter />
      <Notes />
    </div>
  )
}

export default App
```

实现起来相当简单。点击不同的单选按钮可以改变商店的<i>过滤器</i>属性的状态。

让我们改变<i>Notes</i>组件以纳入过滤器。

```js
const Notes = () => {
  const dispatch = useDispatch()
  // highlight-start
  const notes = useSelector(state => {
    if ( state.filter === 'ALL' ) {
      return state.notes
    }
    return state.filter  === 'IMPORTANT'
      ? state.notes.filter(note => note.important)
      : state.notes.filter(note => !note.important)
  })
  // highlight-end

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
```

我们只对选择器函数做了修改，它以前是

```js
useSelector(state => state.notes)
```

让我们简化选择器，从它收到的状态中解构字段作为一个参数。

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

在我们的应用中存在一个轻微的外观缺陷。即使过滤器被默认设置为<i>ALL</i>，相关的单选按钮也没有被选中。自然，这个问题可以被修复，但由于这是一个令人不快但最终无害的错误，我们将把修复工作留到以后。为了缓解这些常见的Redux相关问题

### Redux Toolkit

正如我们到目前为止所看到的，Redux's的配置和状态管理实现需要相当多的努力。例如，这体现在减速器和动作创建者的相关代码中，这些代码有一些重复的模板。[Redux Toolkit](https://redux-toolkit.js.org/)是一个解决这些常见的Redux相关问题的库。例如，该库大大简化了Redux商店的配置，并提供了大量的工具来简化状态管理。

让我们通过重构现有代码开始在我们的应用中使用Redux工具包。首先，我们需要安装该库。

```
npm install @reduxjs/toolkit
```

接下来，打开目前创建Redux商店的<i>index.js</i>文件。取代Redux的<em>createStore</em>函数，让我们使用Redux工具包的[configureStore](https://redux-toolkit.js.org/api/configureStore)函数创建商店。

```js
import React from 'react'
import ReactDOM from 'react-dom/client'
import { Provider } from 'react-redux'
import { configureStore } from '@reduxjs/toolkit' // highlight-line
import App from './App'

import noteReducer from './reducers/noteReducer'
import filterReducer from './reducers/filterReducer'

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
  </Provider>,
  document.getElementById('root')
)
```

我们已经摆脱了几行代码，现在我们不需要<em>combineReducers</em>函数来创建商店的还原器。我们很快就会看到，<em>configureStore</em>函数有许多额外的好处，比如毫不费力地集成开发工具和许多常用的库，而不需要额外的配置。

让我们继续重构还原器，这才真正体现了Redux Toolkit的好处。通过Redux Toolkit，我们可以使用[createSlice](https://redux-toolkit.js.org/api/createSlice)函数轻松创建还原器和相关的动作创建器。我们可以使用<em>createSlice</em>函数来重构<i>reducers/noteReducer.js</i>文件中的reducer和action creators，方法如下。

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
```

<em>createSlice</em>函数的<em>name</em>参数定义了动作类型值中使用的前缀。例如，稍后定义的<em>createNote</em>动作将有<em>notes/createNote</em>类型值。一个好的做法是给参数一个在还原器中唯一的值。这样就不会出现应用的动作类型值之间的意外冲突。<em>initialState</em>参数定义了还原器的初始状态。<em>reducers</em>参数把reducer本身作为一个对象，其中的函数处理由某些动作引起的状态变化。注意，函数中的<em>action.payload</em>包含调用动作创建者提供的参数。

```js
dispatch(createNote('Redux Toolkit is awesome!'))
```

这个调度调用响应了调度以下对象。

```js
dispatch({ type: 'notes/createNote', payload: 'Redux Toolkit is awesome!' })
```

如果你密切关注，你可能已经注意到在<em>createNote</em>动作里面，似乎发生了一些违反前面提到的reducers'' immutability原则的事情。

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

我们通过调用<em>push</em>方法来改变<em>state</em>参数的数组，而不是返回数组的一个新实例。这到底是怎么回事？

Redux Toolkit利用[Immer](https://immerjs.github.io/immer/)库与由<em>createSlice</em>函数创建的还原器，这使得在还原器内部改变<em>state</em>参数成为可能。Immer使用改变的状态来产生一个新的、不可变的状态，因此状态的改变仍然是不可变的。请注意，状态可以在不 "改变 "的情况下被改变，就像我们在<em>toggleImportanceOf</em>动作中做的那样。在这种情况下，函数<i>会返回</i>新的状态。然而，改变状态经常会派上用场，特别是当一个复杂的状态需要被更新时。

<em>createSlice</em>函数返回一个对象，包含还原器以及由<em>reducers</em>参数定义的动作创建者。可以通过<em>noteSlice.reducer</em>属性访问还原器，而通过<em>noteSlice.actions</em>属性访问动作创建者。我们可以通过以下方式产生文件''的输出。

```js
const noteSlice = createSlice(/* ... */)

// highlight-start
export const { createNote, toggleImportanceOf } = noteSlice.actions

export default noteSlice.reducer
// highlight-end
```

其他文件中的导入将像以前一样工作。

```js
import noteReducer, { createNote, toggleImportanceOf } from './reducers/noteReducer'
```

由于ReduxToolkit的命名惯例，我们需要改变一下测试。

```js
import noteReducer from './noteReducer'
import deepFreeze from 'deep-freeze'

describe('noteReducer', () => {
  test('returns new state with action notes/createNote', () => {
    const state = []
    const action = {
      type: 'notes/createNote', // highlight-line
      payload: 'the app state is in redux store', // highlight-line
    }

    deepFreeze(state)
    const newState = noteReducer(state, action)

    expect(newState).toHaveLength(1)
    expect(newState.map(s => s.content)).toContainEqual(action.payload) // highlight-line
  })

  test('returns new state with action notes/toggleImportanceOf', () => {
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
})
```

### Redux DevTools

[Redux DevTools](https://chrome.google.com/webstore/detail/redux-devtools/lmhkpmbekcpmknklioeibfkpmmfibljd) 是一个Chrome插件，为Redux提供有用的开发工具。例如，它可以用来检查Redux商店的状态，并通过浏览器的控制台调度行动。当使用Redux Toolkit的<em>configureStore</em>函数创建存储时，Redux DevTools不需要额外的配置就可以工作。

一旦插件安装完毕，点击浏览器控制台中的<i>Redux</i>标签就可以打开开发工具。

![](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/6/11ea.png)

你可以通过点击某个动作来检查调度某个动作如何改变状态。

![](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/6/12ea.png)

也可以使用开发工具向商店调度动作。

![](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/6/13ea.png)

你可以在[这个Github仓库](https://github.com/fullstack-hy2020/redux-notes/tree/part6-2)的<i>part6-2</i>分支中找到我们当前应用的全部代码。

<div class="tasks">

### Exercises 6.9.-6.12.

让我们继续研究我们在练习6.3中开始的使用Redux的名言警句应用。

#### 6.9 Better anecdotes, step7

为该项目安装Redux工具包。将Redux商店的创建移到自己的文件<i>store.js</i>中，并使用Redux Toolkit's <em>configureStore</em>来创建商店。同时，开始使用Redux DevTools来更容易地调试应用的状态。

#### 6.10 Better anecdotes, step8

该应用有一个现成的<i>Notification</i>组件主体。

```js
const Notification = () => {
  const style = {
    border: 'solid',
    padding: 10,
    borderWidth: 1
  }
  return (
    <div style={style}>
      render here notification...
    </div>
  )
}

export default Notification
```

扩展该组件，使其渲染存储在Redux商店中的消息，使该组件采取以下形式。

```js
import { useSelector } from 'react-redux' // highlight-line

const Notification = () => {
  const notification = useSelector(/* something here */) // highlight-line
  const style = {
    border: 'solid',
    padding: 10,
    borderWidth: 1
  }
  return (
    <div style={style}>
      {notification} // highlight-line
    </div>
  )
}
```

你将不得不对应用现有的还原器进行修改。通过使用Redux工具包的<em>createSlice</em>函数，为新功能创建一个单独的reducer。同时，重构应用，使其使用一个组合的还原器，如教材中的这一部分所示。

在练习的这一点上，应用不需要以智能方式使用<i>Notification</i>组件。应用只需显示在<i>notificationReducer</i>中为消息设置的初始值即可。

#### 6.11 Better anecdotes, step9

扩展应用，使其使用<i>Notification</i>组件，在用户为名言警句投票或创建新的名言警句时，显示一条消息五秒钟。

![](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/6/8ea.png)

建议创建单独的[动作创建者](https://redux-toolkit.js.org/api/createSlice#reducers)来设置和删除通知。

#### 6.12* Better anecdotes, step10

对显示给用户的名言警句实施过滤。

![](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/6/9ea.png)

在redux存储中存储过滤器的状态。建议为此目的创建一个新的还原器和动作创建器。使用Redux工具包的<em>createSlice</em>函数实现还原器和动作创建器。

创建一个新的<i>Filter</i>组件来显示过滤器。你可以使用下面的代码作为该组件的模板。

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
