> 来源：Full Stack Open 官方英文教材（© University of Helsinki，CC BY-NC-SA 3.0）。中文为海纳协会机器辅助翻译的非官方译文，仅抽查校对，按同一协议共享，仅供非商业学习；版权归原作者所有。

我们继续扩展 Zustand 版笔记应用。

为了方便开发，我们修改初始状态，让它一开始就包含几条笔记：

```js
// highlight-start
const initialNotes = [
    {
      id: 1,
      content: 'Zustand is less complex than Redux',
      important: true,
    }, {
      id: 2,
      content: 'React app benefits from custom hooks',
      important: false,
    }, {
      id: 3,
      content: 'Remember to sleep well',
      important: true,
    }
  ]

//highlight-end

const useNoteStore = create((set) => ({
  notes: initialNotes,
  // ...
}
```

### 更复杂的状态

我们来实现对应用中所显示笔记的过滤，让用户可以限定可见的笔记。过滤器用[单选按钮（radio button）](https://developer.mozilla.org/en-US/docs/Web/HTML/Element/input/radio)实现：

![页面顶部是添加笔记的表单（一个输入框和一个添加按钮）。下面是选择显示哪些笔记的单选按钮，选项为 all、important 和 nonimportant。再下面渲染出所有笔记，标记为重要的笔记旁有 important 字样。](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/6/u1.png)

问题是过滤器的状态怎样管理最好。基本上有两种选择：为过滤器单独建一个 Zustand store，或者把它加进现有的 store。两种方案都说得通。网上的[最佳实践](https://tkdodo.eu/blog/working-with-zustand#keep-the-scope-of-your-store-small)建议把完全不相关的东西放在不同的 store 里。不过笔记列表和过滤的关系足够紧密，我们把两者放在同一个 store 中：

```js
const useNoteStore = create((set) => ({
  notes: initialNotes,
  filter: 'all', // highlight-line
  actions: {
    add: note => set(
      state => ({ notes: state.notes.concat(note) })
    ),
    toggleImportance: id => set(
      state => ({
        notes: state.notes.map(note =>
          note.id === id ? { ...note, important: !note.important } : note
        )
      })
    ),
    setFilter: value => set(() => ({ filter: value })) // highlight-line
  }
}))

export const useNotes = () => useNoteStore((state) => state.notes)
export const useFilter = () => useNoteStore((state) => state.filter) // highlight-line
export const useNoteActions = () => useNoteStore((state) => state.actions)
```

设置过滤器取值的组件：

```js
import { useNoteActions } from './store'

const VisibilityFilter = () => {
  const { setFilter } = useNoteActions()

  return (
    <div>
      <input
        type="radio"
        name="filter"
        onChange={() => setFilter('all')}
        defaultChecked
      />
      all
      <input
        type="radio"
        name="filter"
        onChange={() => setFilter('important')}
      />
      important
      <input
        type="radio"
        name="filter"
        onChange={() => setFilter('nonimportant')}
      />
      not important
    </div>
  )
}

export default VisibilityFilter
```

<i>App</i> 组件渲染过滤器：

```js
const App = () => (
  <div>
    <NoteForm />
    <VisibilityFilter /> // highlight-line
    <NoteList />
  </div>
)
```

对显示笔记的过滤可以放在 <i>NoteList</i> 组件里处理，例如这样：

```js
import { useNotes, useFilter } from './store'
import Note from './Note'

const NoteList = () => {
  const notes = useNotes()
  const filter = useFilter() // highlight-line

  // highlight-start
  const notesToShow = notes.filter(note => {
    if (filter === 'important') return note.important
    if (filter === 'nonimportant') return !note.important
    return true
  })
  // highlight-end

  return (
    <ul>
      {notesToShow.map(note => ( // highlight-line
        <Note key={note.id} note={note} />
      ))}
    </ul>
  )
}
```

更好的办法是把过滤逻辑直接写进 store 的 <i>useNotes</i> 函数：

```js
import { create } from 'zustand'

const useNoteStore = create((set) => ({
  // ...
}))

// highlight-start
export const useNotes = () => {
  const notes = useNoteStore((state) => state.notes)
  const filter = useNoteStore((state) => state.filter)

  if (filter === 'important') return notes.filter(n => n.important)
  if (filter === 'nonimportant') return notes.filter(n => !n.important)

  return notes
}
// highlight-end
```

这样，函数 <i>useNotes</i> 返回的总是按期望方式过滤好的笔记列表。使用它的 <i>NoteList</i> 组件甚至不需要知道过滤器的存在：

```js
import { useNotes } from './store'
import Note from './Note'

const NoteList = () => {
  // component gets always the properly filtered set of notes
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

这个方案很优雅！

> #### 另一种可能的方案
>
> 另一种做法是直接在选择器函数里实现过滤，这样在一次 <i>useNoteStore</i> 调用中就同时读取了笔记和过滤器：
>
>```js
>export const useNotes = () => useNoteStore(({ notes, filter }) => {
>  if (filter === 'important') return notes.filter(n => n.important)
>  if (filter === 'nonimportant') return notes.filter(n => !n.important)
>  return notes
>})
>```
>
> 但这种写法行不通，因为过滤器一改变就会陷入无限重新渲染的循环。
>
> 原因如下：Zustand 用 <i>===</i> 运算符比较选择器的返回值。由于 <i>notes.filter(...)</i> 每次渲染都会创建一个新数组，React 总认为这是一个新状态，于是再触发一次渲染，渲染时又创建一个新数组，如此反复。
>
> 解决办法是加上 [useShallow](https://zustand.docs.pmnd.rs/reference/hooks/use-shallow)，它把 <i>===</i> 比较换成浅比较（shallow comparison）：逐个比较数组元素。如果内容没有变化，它返回旧数组的引用而不是新数组，于是 React 认为状态没有变，不会重新渲染。
>
>```js
>import { useShallow } from 'zustand/react/shallow'
>
>//...
>
>export const useNotes = () => useNoteStore(useShallow(({ notes, filter }) => {
>  if (filter === 'important') return notes.filter(n => n.important)
>  if (filter === 'nonimportant') return notes.filter(n => !n.important)
>  return notes
>}))
>```
>
> 这个方案可行，但稍微难懂一些。本课程教材采用前面介绍的、分两次调用 <i>useNoteStore</i> 的版本。

应用当前的完整代码见 [GitHub](https://github.com/fullstack-hy2020/zustand-notes/tree/part6-3) 的 <i>part6-3</i> 分支。

<div class="tasks">

### 练习 6.6

我们继续做名言应用。

#### 6.6 名言应用，第 5 步

实现对应用中所显示名言的过滤：

![顶部增加了一个文本框，在其中输入内容即可把显示的名言限定为包含该字符串的那些](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/6/u3.png)

创建一个 <i>Filter</i> 组件在屏幕上显示过滤器。可以用下面的代码作为起点：

```js
const Filter = () => {
  const handleChange = (event) => {
    // the value of the input field is in event.target.value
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

### 把数据存到服务器

我们扩展应用，让笔记存储在后端。这里使用第 2 部分熟悉过的 [JSON Server](https://fullstackopen.com/en/part2/getting_data_from_server)。

把数据库的初始状态保存到项目根目录的 <i>db.json</i> 文件中：

```json
{
  "notes": [
    {
      "id": 1,
      "content": "Zustand is less complex than Redux",
      "important": true
    },
    {
      "id": 2,
      "content": "React app benefits from custom hooks",
      "important": false
    },
    {
      "id": 3,
      "content": "Remember to sleep well",
      "important": true
    }
  ]
}
```

安装 JSON Server：

```bash
npm install json-server --save-dev
```

并在 <i>package.json</i> 的 <i>scripts</i> 部分加上下面这一行：

```js
"scripts": {
  "server": "json-server -p 3001 db.json",
  // ...
}
```

用命令 _npm run server_ 启动 JSON Server。

### Fetch API

软件开发中经常要权衡：某个功能是用外部库实现，还是利用运行环境提供的原生方案。两种做法各有优点和难处。

在本课程前面的部分，我们一直用 [Axios](https://axios-http.com/docs/intro) 库发送 HTTP 请求。现在来认识另一种发送 HTTP 请求的方式：原生的 [Fetch API](https://developer.mozilla.org/en-US/docs/Web/API/Fetch_API)。

像 <i>Axios</i> 这样的外部库，通常本身又是用别的外部库实现的。例如用命令 <i>npm install axios</i> 在项目里安装 Axios，控制台输出是：

```bash
$ npm install axios

added 23 packages, and audited 302 packages in 1s

71 packages are looking for funding
  run `npm fund` for details

found 0 vulnerabilities
```

也就是说，这条命令安装的不只是 Axios 库，还有 Axios 运行所需的 20 多个其他 npm 包。

<i>Fetch API</i> 提供了和 Axios 类似的发送 HTTP 请求的方式，但使用它不需要安装外部库。要更新的库少了，应用的维护就更容易；应用的潜在攻击面缩小，安全性也随之提高。应用的安全与维护在课程[第 7 部分](https://fullstackopen.com/en/part7/class_components_miscellaneous#security-in-react-and-node-applications)会有所涉及。

实际发送请求用的是 <i>fetch()</i> 函数，它的语法和 Axios 有些差别。很快我们也会发现，Axios 原来替我们处理了一些事情，让我们省心不少。不过现在我们要用 Fetch API，因为它是一个广泛使用的原生方案，每个全栈开发者都应当熟悉。

### 从服务器获取数据

在文件 <i>src/services/notes.js</i> 中创建一个从后端获取数据的函数：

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

仔细看一下 <i>getAll</i> 函数的实现。现在笔记是通过调用 <i>fetch()</i> 函数从后端获取的，后端的 URL 作为实参传给它。请求类型没有另外指定，所以 <i>fetch</i> 执行默认操作，即 GET 请求。

响应到达后，我们查看 <i>response.ok</i> 字段判断请求是否成功，必要时抛出错误：

```js
if (!response.ok) {
  throw new Error('Failed to fetch notes')
}
```

如果请求成功，也就是响应状态码在 200-299 范围内，属性 <i>response.ok</i> 的值为 <i>true</i>。其他状态码（例如 404 或 500）下它的值为 <i>false</i>。

注意，即使响应状态码是比如 404，<i>fetch</i> 也不会自动抛出错误。错误处理必须手动实现，就像我们刚才做的那样。

如果请求成功，就把响应中的数据转换成 JSON 格式：

```js
const data = await response.json()
```

<i>fetch</i> 不会自动把响应附带的数据按 JSON 格式转换，必须手动转换。还要注意，<i>response.json()</i> 是异步函数，所以必须配合 <i>await</i> 关键字使用。

我们稍微简化一下代码，直接返回 <i>response.json()</i> 函数返回的数据：

```js
const getAll = async () => {
  const response = await fetch(baseUrl)

  if (!response.ok) {
    throw new Error('Failed to fetch notes')
  }

  return await response.json() // highlight-line
}
```

给 store 添加一个函数，用从服务器获取的笔记来初始化状态：

```js
const useNoteStore = create((set) => ({
  notes: [], // highlight-line
  filter: '',
  actions: {
    // ...
    setFilter: value => set(() => ({ filter: value })),
    initialize: notes => set(() => ({ notes })) // highlight-line
  }
}))
```

我们在 <i>App</i> 组件中实现笔记的初始化。和通常从服务器获取数据时一样，使用 <i>useEffect</i> hook：

```js
const App = () => {
  const { initialize } = useNoteActions()

 // highlight-start
  useEffect(() => {
    noteService.getAll().then(notes => initialize(notes))
  }, [initialize])
 // highlight-end

  return (
    <div>
      <NoteForm />
      <VisibilityFilter />
      <NoteList />
    </div>
  )
}
```

于是笔记用我们定义的 <i>getAll()</i> 函数从服务器取回，再用 store 的 <i>initialize</i> 函数存起来。这些操作放在 <i>useEffect</i> hook 中完成，也就是说它们在 App 组件首次渲染时执行。

再仔细看一个小细节。我们把 <i>initialize</i> 函数加进了 <i>useEffect</i> hook 的依赖数组。如果试着用空的依赖数组，ESLint 会给出如下警告：<i>React Hook useEffect has a missing dependency: 'initialize'</i>。这是怎么回事？

即使用空的依赖数组，代码在逻辑上的运行结果也完全一样，因为在程序运行期间 <i>initialize</i> 指向的始终是同一个函数。不过好的编程习惯是：凡是 _useEffect_ hook 用到的、定义在组件内部的变量和函数，都加进依赖里。这有助于避免意想不到的 bug。

### 向服务器发送数据

接下来实现把新笔记发送到服务器的功能，同时练习怎样用 <i>fetch()</i> 函数发送 POST 请求。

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

仔细看一下 <i>createNew</i> 函数的实现。<i>fetch()</i> 函数的第一个参数指定请求发往的 URL。第二个参数是一个对象，定义请求的其他细节，例如请求类型、请求头和随请求发送的数据。把定义请求细节的对象存到单独的辅助变量 <i>options</i> 中，可以让代码更清楚：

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

- <i>method</i> 定义请求类型，这里是 <i>POST</i>
- <i>headers</i> 定义请求头。我们给请求附上请求头 <i>'Content-Type': 'application/json'</i>，让服务器知道请求携带的数据是 JSON 格式，从而正确处理请求
- <i>body</i> 包含随请求发送的数据。这个字段不能直接放 JavaScript 对象，必须先调用 <i>JSON.stringify()</i> 把它转成 JSON 字符串

和 GET 请求一样，这里也要检查响应状态码是否表示错误：

```js
if (!response.ok) {
  throw new Error('Failed to create note')
}
```

如果请求成功，<i>JSON Server</i> 返回刚创建的笔记，并且已经为它生成了唯一的 <i>id</i>。响应中的数据仍然需要用 <i>response.json()</i> 函数转换成 JSON 格式：

```js
return await response.json()
```

接着修改应用的 <i>NoteForm</i> 组件，让新笔记发送到后端。组件的 <i>addNote</i> 函数略有变化：

```js
import { useNoteActions } from './store'
import noteService from './services/notes'

const NoteForm = () => {
  const { add } = useNoteActions()

  const addNote = async (e) => {
    e.preventDefault()
    const content = e.target.note.value
    const newNote = await noteService.createNew(content) // highlight-line
    add(newNote)
    e.target.reset()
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

调用 <i>createNew()</i> 函数在后端创建新笔记后，返回给我们的是一个描述该笔记的对象，后端已经为它生成了 <i>id</i>。

应用当前的完整代码见 [GitHub](https://github.com/fullstack-hy2020/zustand-notes/tree/part6-4) 的 <i>part6-4</i> 分支。

### 异步 action

我们的做法相当不错，但有一点不太理想：与服务器的通信发生在定义组件的那些函数代码里。如果能把通信从组件中抽离出来，让组件只需调用 store 提供的合适函数就更好了。

我们希望 <i>App</i> 这样初始化应用状态：

```js
const App = () => {
  const { initialize } = useNoteActions()  // highlight-line

  useEffect(() => {
    initialize()  // highlight-line
  }, [initialize])

  return (
    <div>
      <NoteForm />
      <VisibilityFilter />
      <NoteList />
    </div>
  )
}
```

<i>NoteForm</i> 则这样创建新笔记：

```js
const NoteForm = () => {
  const { add } = useNoteActions()  // highlight-line

  const addNote = async (e) => {
    e.preventDefault()
    const content = e.target.note.value
    await add(content)  // highlight-line
    e.target.reset()
  }

  return (
    <form onSubmit={addNote}>
      <input name="note" />
      <button type="submit">add</button>
    </form>
  )
}
```

<i>store.js</i> 的改动如下：

```js
import { create } from 'zustand'
import noteService from './services/notes' // highlight-line

const useNoteStore = create((set) => ({
  notes: [],
  filter: '',
  actions: {
    add: async (content) => {  // highlight-line
      const newNote = await noteService.createNew(content)  // highlight-line
      set(state => ({ notes: state.notes.concat(newNote) })) 
    },
    initialize: async () => {  // highlight-line
      const notes = await noteService.getAll()  // highlight-line
      set(() => ({ notes }))
    },
    // ...
  }
}))
```

函数 <i>add</i> 和 <i>initialize</i> 就这样改成了异步函数：先调用相应的 noteService 函数，再更新状态。

这个方案很优雅：状态管理和与服务器的通信完全分离到了 React 组件之外。

最后把切换重要性的改动同步到服务器，完成这个应用。

<i>noteService.js</i> 扩展如下：

```js
const update = async (id, note) => {
  const response = await fetch(`${baseUrl}/${id}`, {
    method: 'PUT',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(note),
  })

  if (!response.ok) {
    throw new Error('Failed to update note')
  }

  return await response.json()
}

export default { getAll, createNew, update } 
```

store 的 <i>toggleImportance</i> 函数改动如下：

```js
const useNoteStore = create((set) => ({
  notes: [],
  filter: '',
  actions: {
    add: async (content) => {
      const newNote = await noteService.createNew(content)
      set(state => ({ notes: state.notes.concat(newNote) }))
    },
    // highlight-start
    toggleImportance: async (id) => {
      const note = useNoteStore.getState().notes.find(n => n.id === id)
      const updated = await noteService.update(
        id, { ...note, important: !note.important }
      )
      set(state => ({
        notes: state.notes.map(n => n.id === id ? updated : n)
      }))
    },
    // highlight-end
    setFilter: value => set(() => ({ filter: value })),
    initialize: async () => {
      const notes = await noteService.getAll()
      set(() => ({ notes }))
    }
  }
}))
```

新函数里有一个值得注意的细节。函数接收的参数是笔记的 id，但发给后端的必须是修改后的笔记。可以调用 store 的 <i>getState</i> 函数找到它：

```js
const note = useNoteStore.getState().notes.find(n => n.id === id)
```

Zustand 的 store 还有其他一些[辅助函数](https://zustand.docs.pmnd.rs/reference/apis/create#returns)，在某些场景下可能有用。

不过我们还是把 store 的定义改一下：让传给 <i>create</i> 的函数同时接收参数 <i>get</i>，需要时就可以通过它访问状态中的值：

```js
const useNoteStore = create((set, get) => ({ // highlight-line
  notes: [],
  filter: '',
  actions: {
    toggleImportance: async (id) => {
      const note = get().notes.find(n => n.id === id) // highlight-line
      const updated = await noteService.update(
        id, { ...note, important: !note.important }
      )
      set(state => ({
        notes: state.notes.map(n => n.id === id ? updated : n)
      }))
    },
    // ...
  }
}))
```

函数 <i>get</i> 返回 store 的当前状态。例如调用 <i>get().notes</i> 得到 store 中当前的笔记。函数 <i>get</i> 在功能上等同于调用 <i>useNoteStore.getState()</i>，但在 store 自己的函数内部引用 store 状态时，它是最地道的写法。

应用代码见 [GitHub](https://github.com/fullstack-hy2020/zustand-notes/tree/part6-5) 的 <i>part6-5</i> 分支。

<div class="tasks">

### 练习 6.7.-6.11.

#### 6.7 名言应用，第 6 步

应用启动时从 JSON Server 后端获取名言。使用 Fetch API 发送 HTTP 请求。

后端的初始内容可以从例如[这里](https://github.com/fullstack-hy2020/misc/blob/master/anecdotes.json)找到。

#### 6.8 名言应用，第 7 步

修改创建新名言的功能，让名言存储在后端。实现时使用 Fetch API。

#### 6.9 名言应用，第 8 步

投票目前还不会把改动保存到后端。请修复这个问题。

#### 6.10 名言应用，第 9 步

应用里有一个现成的 <i>Notification</i> 组件骨架：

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

扩展应用：在给名言投票或创建新名言时，用 <i>Notification</i> 组件显示一条持续五秒的通知：

![投票时显示通知：you voted 'if it hurts, do it more often'](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/6/8eb.png)

通知的状态用 Zustand 管理。为通知单独建一个 Zustand store 可能是个好主意，因为随着应用变大，通知可能会扩展到应用的其他地方，例如用户登录。

#### 6.11 名言应用，第 10 步

我们发现用户添加的名言有些不太好。请实现一个功能，允许删除零票的名言。

#### 附加：名言应用测试

**从 9 月 21 日起，提交的作业必须通过测试**

练习仓库 https://github.com/fullstack-hy2020/fs-statemanagement 中也包含名言应用的测试。

确保现在测试能在本地通过：

```bash
cd anecdotes-tests
npm install
npx playwright install chromium
npm test
```

文件 .github/workflows/anecdotes-tests.yaml 定义了一个 GitHub Actions 工作流，让测试也在 GitHub 上运行。像下面这样修改该文件，启用测试：

高亮行：5
name: Anecdotes tests

```bash
on:
  push:
    branches: [main] // highlight-line
```

把代码推送到 GitHub，并确认测试通过！

</div>

### 中间件

开发应用时，经常会遇到很难弄懂应用为什么行为异常的情况。状态因为某些 action 函数的调用而改变，却不清楚是哪次调用改了什么、按什么顺序改的。传统做法是在各个函数里用 console 打日志，帮助有限。

Zustand 支持所谓的中间件（middleware），可以在不触碰 store 自身逻辑的情况下，透明地给 store 添加功能。中间件的思路很简单：它把 store「包」起来，例如可以自动记录每一次状态变化。

中间件函数的形式有点晦涩。下面是一个 <i>logger</i>，每当状态变化时就打印 store 的旧状态和新状态：

```js
const logger = (config) => (set, get) => config(
  (...args) => {
    console.log('prev state', get());
    set(...args);
    console.log('next state', get());
  },
  get
);
```

启用中间件的方式，是把传给 Zustand <i>create</i> 作参数的函数「包」起来：

```js
const useNoteStore = create(logger((set, get) => ({ // highlight-line
  notes: [],
  filter: '',
  actions: {
    // ...
  }
}))) // highlight-line
```

现在只要 store 的状态发生变化，我们总能在控制台里看到它是怎么变的：

![](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/6/u4.png)

实际上，我们定义的这个中间件是把原来的函数 <i>set</i> 替换成下面这个函数来起作用的：

```js
  (...args) => {
    console.log('prev state', get());
    set(...args);
    console.log('next state', get());
  }
```

它除了调用 <i>set</i>，还把旧状态和新状态（通过 <i>get</i> 函数获取）打印到控制台。第二个参数是原样不变的 <i>get</i>。

Zustand 还有一个现成的 <i>devtools</i> 中间件，可以把 store 和浏览器的 [Redux DevTools](https://chromewebstore.google.com/detail/redux-devtools/lmhkpmbekcpmknklioeibfkpmmfibljd) 扩展接起来。Devtools 是一个极其有用的开发工具，能让你直观地追踪状态变化。

配置很简单：

```js
import { create } from 'zustand'
import { devtools } from 'zustand/middleware' // highlight-line

const useNoteStore = create(devtools((set, get) => ({ // highlight-line
  notes: [],
  filter: '',
  actions: {
    // ...
  }
}))) // highlight-line
```

浏览器装好 Redux DevTools 扩展后，就可以在浏览器的开发者工具中查看 store 的状态及其变化：

![浏览器中的 Redux DevTools 视图：左侧是状态变化列表，右侧是树形展示的状态内容](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/6/u6.png)

### 测试 Zustand store

最后来看怎样用 Vitest 测试 Zustand store。

为简单起见，先从计数器 store 开始：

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

export const useCounter = () => useCounterStore(state => state.counter)
export const useCounterControls = () => useCounterStore(state => state.actions)

export default useCounterStore // highlight-line
```

我们在定义上为测试加了一个导出，测试可以通过它访问 store。

安装 Vitest：

```
npm install --save-dev vitest
```

在文件 <i>store.test.js</i> 中编写测试：

```js
import { beforeEach, describe, expect, it } from 'vitest'
import useCounterStore from './store'

beforeEach(() => {
  useCounterStore.setState({ counter: 0 })
})

describe('counter store', () => {
  it('initial state is 0', () => {
    expect(useCounterStore.getState().counter).toBe(0)
  })

  it('increment increases counter by 1', () => {
    useCounterStore.getState().actions.increment()
    expect(useCounterStore.getState().counter).toBe(1)
  })

  it('decrement decreases counter by 1', () => {
    useCounterStore.getState().actions.decrement()
    expect(useCounterStore.getState().counter).toBe(-1)
  })

  it('zero resets counter to 0', () => {
    useCounterStore.getState().actions.increment()
    useCounterStore.getState().actions.increment()
    useCounterStore.getState().actions.zero()
    expect(useCounterStore.getState().counter).toBe(0)
  })
})
```

这些测试很直白，利用 store 的 [getState](https://zustand.docs.pmnd.rs/reference/apis/create#returns) 函数读取 store 的状态并执行 store 的函数。

每个测试之前，在 <i>beforeEach</i> 块中用 store 的 [setState](https://zustand.docs.pmnd.rs/reference/apis/create#returns) 函数把 store 重置为初始状态。

在我们的例子里，把 store 重置为初始状态很简单，但并非总是如此。Zustand 的[文档](https://zustand.docs.pmnd.rs/learn/guides/testing#vitest)介绍了一种为测试创建特殊 store 版本的方法，它会在每个测试前自动重置为初始状态。不过这个方法比较复杂，我们也用不着，这里就先跳过。

这些测试是直接使用 store 的。如果通过自定义 hook 使用 store 时实现了更复杂的逻辑，可能就需要编写同样使用这些 hook 的测试。在计数器里，store 是通过 hook <i>useCounter</i> 和 <i>useCounterControls</i> 使用的：

```js
const useCounterStore = create(set => ({
  // ...
}))

// hightlight-start
export const useCounter = () => useCounterStore(state => state.counter)
export const useCounterControls = () => useCounterStore(state => state.actions)
// hightlight-end
```

这里的 hook 不含任何逻辑，只是分别暴露 store 中存放的值和 store 的函数。因此前面的测试方式完全没有问题。

不过为了举例，我们再写另一个版本的测试，按照和应用完全相同的方式使用 store。

<i>useCounter</i> 和 <i>useCounterControls</i> 是 React hook，测试它们需要 [React Testing Library](https://github.com/testing-library/react-testing-library) 和 [jsdom](https://github.com/jsdom/jsdom) 库：

```
npm install --save-dev @testing-library/react jsdom
```

在 <i>vite.config.js</i> 中加上测试环境配置：

```js
import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'

export default defineConfig({
  plugins: [react()],
  // highlight-start
  test: {
    environment: 'jsdom',
  },
   // highlight-end
})
```

测试如下：

```js
import { beforeEach, describe, expect, it } from 'vitest'
import { renderHook, act } from '@testing-library/react'
import useCounterStore, { useCounter, useCounterControls } from './store'

beforeEach(() => {
  useCounterStore.setState({ counter: 0 })
})

describe('counter hooks', () => {
  it('useCounter returns initial value of 0', () => {
    const { result } = renderHook(() => useCounter())
    expect(result.current).toBe(0)
  })

  it('increment updates counter', () => {
    const { result: counter } = renderHook(() => useCounter())
    const { result: controls } = renderHook(() => useCounterControls())

    act(() => controls.current.increment())

    expect(counter.current).toBe(1)
  })

  it('decrement updates counter', () => {
    const { result: counter } = renderHook(() => useCounter())
    const { result: controls } = renderHook(() => useCounterControls())

    act(() => controls.current.decrement())

    expect(counter.current).toBe(-1)
  })

  it('zero resets counter', () => {
    const { result: counter } = renderHook(() => useCounter())
    const { result: controls } = renderHook(() => useCounterControls())

    act(() => {
      controls.current.increment()
      controls.current.increment()
      controls.current.zero()
    })

    expect(counter.current).toBe(0)
  })
})
```

测试里有几处值得注意。测试开头用 [renderHook](https://testing-library.com/docs/react-testing-library/api/#renderhook) 函数渲染这些 hook：

```js
const { result: counter } = renderHook(() => useCounter())
const { result: controls } = renderHook(() => useCounterControls())
```

这样测试就能拿到 hook 返回的值，它们存放在变量 <i>counter</i> 和 <i>controls</i> 中。

调用 hook 返回的函数时，要把调用包在 [act](https://testing-library.com/docs/react-testing-library/api/#act) 函数里：

```js
act(() => {
  controls.current.increment()
  controls.current.increment()
  controls.current.zero()
})
```

最后是测试的断言：

```js
expect(counter.current).toBe(0)
```

可以看到，要访问 hook 本身的返回值，还需要从 <i>renderHook</i> 返回的对象中取 <i>current</i> 字段，它对应 hook 的当前值。

> #### act 是什么？
>
> <i>act</i> 是一个辅助函数，它保证所有状态更新及其副作用都处理完毕之后，测试代码才继续往下执行。
>
> React 组件或 hook 中发生状态变化时，React 不会立即更新状态，而是把更新排进队列。act 会强制执行这些排队的更新。
>
> 不用 act 的话，测试可能在 React 还没来得及更新状态时就去检查，导致测试失败或结果不正确。
>
> React Testing Library 的很多函数（如 fireEvent、userEvent）已经自动包了 act，但直接测试 hook 时通常需要自己写。

通过 hook 测试要用到 React Testing Library，并借助 jsdom 在真实的 React 上下文中渲染 hook。这种方式比直接使用 store 的测试慢得多，所以如果 hook 里没有复杂逻辑，直接用 store 跑测试可能就够了。

包含 Zustand 计数器测试的代码见 [GitHub](https://github.com/fullstack-hy2020/zustand-counter)。

### 测试笔记 store

测试笔记应用的 store 要难一些，因为 store 里有调用服务器的异步函数：

```js
import { create } from 'zustand'
import noteService from './services/notes'

const useNoteStore = create(set => ({
  notes: [],
  filter: '',
  actions: {
    add: async (content) => {
      const newNote = await noteService.createNew(content) // highlight-line
      set(state => ({ notes: state.notes.concat(newNote) }))
    },
    toggleImportance: async (id) => {
      const note = useNoteStore.getState().notes.find(n => n.id === id)
      // highlight-start
      const updated = await noteService.update(
        id, { ...note, important: !note.important }
      )
       // highlight-end
      set(state => ({
        notes: state.notes.map(n => n.id === id ? updated : n)
      }))
    },
    setFilter: value => set(() => ({ filter: value })),
    initialize: async () => {
      const notes = await noteService.getAll() // highlight-line
      set(() => ({ notes }))
    }
  }
}))

export const useNotes = () => { 
  const notes = useNoteStore((state) => state.notes)
  const filter = useNoteStore((state) => state.filter)

  if (filter === 'important') return notes.filter(n => n.important)
  if (filter === 'nonimportant') return notes.filter(n => !n.important)
  return notes
}

export const useFilter = () => useNoteStore((state) => state.filter)
export const useNoteActions = () => useNoteStore((state) => state.actions)
```

这次 <i>useNotes</i> 也包含不少逻辑，所以大概应该借助 React Testing Library 通过 hook 来测试。

安装所需的库：

```
npm install --save-dev vitest @testing-library/react jsdom
```

在 <i>vite.config.js</i> 中加上测试环境配置：

```js
import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'

export default defineConfig({
  plugins: [react()],
  // highlight-start
  test: {
    environment: 'jsdom',
  },
   // highlight-end
})
```

测试的第一部分如下：

```js
import { describe, it, expect, beforeEach, vi } from 'vitest'
import { renderHook, act } from '@testing-library/react'

vi.mock('./services/notes', () => ({
  default: {
    getAll: vi.fn(),
    createNew: vi.fn(),
    update: vi.fn(),
  }
}))

import noteService from './services/notes'
import useNoteStore, { useNotes, useFilter, useNoteActions } from './store'

beforeEach(() => {
  useNoteStore.setState({ notes: [], filter: '' })
  vi.clearAllMocks()
})

describe('useNoteActions', () => {
  it('initialize loads notes from service', async () => {
    const mockNotes = [{ id: 1, content: 'Test', important: false }]
    noteService.getAll.mockResolvedValue(mockNotes)

    const { result } = renderHook(() => useNoteActions())

    await act(async () => {
      await result.current.initialize()
    })

    const { result: notesResult } = renderHook(() => useNotes())
    expect(notesResult.current).toEqual(mockNotes)
  })

  it('add appends a new note', async () => {
    const newNote = { id: 2, content: 'New note', important: false }
    noteService.createNew.mockResolvedValue(newNote)

    const { result } = renderHook(() => useNoteActions())

    await act(async () => {
      await result.current.add('New note')
    })

    const { result: notesResult } = renderHook(() => useNotes())
    expect(notesResult.current).toContainEqual(newNote)
  })

  it('toggleImportance flips important flag', async () => {
    const note = { id: 1, content: 'Test', important: false }
    useNoteStore.setState({ notes: [note] })
    noteService.update.mockResolvedValue({ ...note, important: true })

    const { result } = renderHook(() => useNoteActions())

    await act(async () => {
      await result.current.toggleImportance(1)
    })

    const { result: notesResult } = renderHook(() => useNotes())
    expect(notesResult.current[0].important).toBe(true)
  })
})
```

这些测试里有很多东西要消化。测试用 Vitest 为负责与服务器通信的 <i>noteService</i> 创建了一个[模拟（mock）](https://vitest.dev/guide/mocking)版本：

```js
import { describe, it, expect, beforeEach, vi } from 'vitest'

vi.mock('./services/notes', () => ({
  default: {
    getAll: vi.fn(),
    createNew: vi.fn(),
    update: vi.fn(),
  }
}))
```

[vi.mock](https://vitest.dev/api/vi.html#vi-mock) 把 <i>./services/notes</i> 模块中的 <i>noteService</i> 替换成自己的版本，其中所有函数都换成 [vi.fn](https://vitest.dev/api/vi.html#vi-fn) 返回的模拟函数。

每个测试之前，store 重置为初始状态，模拟函数也被清空：

```js
beforeEach(() => {
  useNoteStore.setState({ notes: [], filter: '' })
  vi.clearAllMocks()
})
```

每个测试开头，通过 [mockResolvedValue](https://vitest.dev/api/mock.html#mockresolvedvalue) 函数告诉被模拟的 <i>noteService</i> 在本测试中应当怎样表现：

```js
it('initialize loads notes from service', async () => {
  // highlight-start
  const mockNotes = [{ id: 1, content: 'Test', important: false }]
  noteService.getAll.mockResolvedValue(mockNotes)
  // highlight-end

  const { result } = renderHook(() => useNoteActions())

  await act(async () => {
    await result.current.initialize()
  })

  const { result: notesResult } = renderHook(() => useNotes())
  expect(notesResult.current).toEqual(mockNotes)
})
```

首先，测试规定：调用 <i>noteService.getAll</i> 函数时，把 <i>mockNotes</i> 数组中的笔记返回给 store。

要测试的是对 <i>initialize</i> 函数的调用：

```js
await act(async () => {
  await result.current.initialize()
})
```

由于它是异步函数，必须用 <i>await</i> 关键字等待调用完成。

最后，测试验证 store 状态中的笔记列表与模拟的 <i>noteService.getAll</i> 返回的相同：

```js
const { result: notesResult } = renderHook(() => useNotes())
expect(notesResult.current).toEqual(mockNotes)
```

其他测试遵循同样的模式：先定义 store 调用的 <i>noteService</i> 函数返回什么，再执行实际的测试。

测试的第二部分验证过滤功能是否正确：

```js
describe('useNotes filtering', () => {
  const notes = [
    { id: 1, content: 'A', important: true },
    { id: 2, content: 'B', important: false },
  ]

  beforeEach(() => {
    useNoteStore.setState({ notes })
  })

  it('returns all notes with no filter', () => {
    const { result } = renderHook(() => useNotes())
    expect(result.current).toHaveLength(2)
  })

  it('filters important notes', () => {
    useNoteStore.setState({ notes, filter: 'important' })
    const { result } = renderHook(() => useNotes())
    expect(result.current).toEqual([notes[0]])
  })

  it('filters nonimportant notes', () => {
    useNoteStore.setState({ notes, filter: 'nonimportant' })
    const { result } = renderHook(() => useNotes())
    expect(result.current).toEqual([notes[1]])
  })
})
```

状态用两条笔记初始化，一条重要，另一条不重要。三个测试用例验证 <i>useNotes</i> 在过滤器的每种取值下都返回正确的笔记。

应用的最终代码见 [GitHub](https://github.com/fullstack-hy2020/zustand-notes/tree/part6-6) 的 <i>part6-6</i> 分支。

<div class="tasks">

### 练习 6.12.-6.15.

#### 6.12 名言应用，第 11 步

编写测试，验证状态是用后端返回的名言初始化的。

#### 6.13 名言应用，第 12 步

编写测试，验证显示名言的组件从 store 拿到的名言是按票数排序的。

#### 6.14 名言应用，第 13 步

编写测试，验证相应的 React 组件收到的是正确过滤后的名言列表。

#### 6.15 名言应用，第 14 步

编写测试，验证投票会增加名言的票数。

#### 附加：测试你的测试

**从 9 月 21 日起，提交的作业必须通过测试**

练习仓库 https://github.com/fullstack-hy2020/fs-typescript 中还包含一些针对你在前面练习里所写测试的「测试」。

确保这些检查能在本地通过：

```bash
cd anecdotes-tests
npm run verify:tests-are-real
```

文件 .github/workflows/anecdotes-tests.yaml 为这些检查定义了一个 GitHub Actions 工作流。像下面这样修改该文件，启用它们：

```bash
name: Anecdotes tests check

on:
  push:
    branches: [main] // highlight-line
```

把代码推送到 GitHub，并确认所有工作流都是绿色的：

![](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/6/tests2.png)

</div>
