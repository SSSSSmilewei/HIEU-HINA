> 来源：Full Stack Open 官方英文教材（© University of Helsinki，CC BY-NC-SA 3.0）。中文为海纳协会机器辅助翻译的非官方译文，仅抽查校对，按同一协议共享，仅供非商业学习；版权归原作者所有。

本部分的最后，我们再看几种管理应用状态的方式。

我们继续做笔记应用，重点放在与服务器的通信上。应用从头写起，第一个版本如下：

```js
const App = () => {
  const addNote = async (event) => {
    event.preventDefault()
    const content = event.target.note.value
    event.target.reset()
    console.log(content)
  }

  const toggleImportance = (note) => {
    console.log('toggle importance of', note.id)
  }

  const notes = []

  return (
    <div>
      <h2>Notes app</h2>
      <form onSubmit={addNote}>
        <input name="note" />
        <button type="submit">add</button>
      </form>
      {notes.map((note) => (
        <li key={note.id} onClick={() => toggleImportance(note)}>
          {note.important ? <strong>{note.content}</strong> : note.content}
          <button onClick={() => toggleImportance(note.id)}>
            {note.important ? 'make not important' : 'make important'}
          </button>  
        </li>
      ))}
    </div>
  )
}

export default App
```

初始代码在 GitHub 的这个[仓库](https://github.com/fullstack-hy2020/query-notes/tree/part6-0)的 <i>part6-0</i> 分支中。

### 用 TanStack Query 库管理服务器上的数据

现在我们用 [TanStack Query](https://tanstack.com/query/latest) 库来存储和管理从服务器取得的数据。

用下面的命令安装这个库：

```bash
npm install @tanstack/react-query
```

需要在 <i>main.jsx</i> 文件中添加几处代码，把库的功能提供给整个应用：

```js
import { createRoot } from 'react-dom/client'
import { QueryClient, QueryClientProvider } from '@tanstack/react-query' // highlight-line

import App from './App.jsx'

const queryClient = new QueryClient() // highlight-line

createRoot(document.getElementById('root')).render(
  <QueryClientProvider client={queryClient}> // highlight-line
    <App />
  </QueryClientProvider> // highlight-line
)
```

和前面几部分一样，我们用 [JSON Server](https://github.com/typicode/json-server) 模拟后端。示例项目中已经配置好了 JSON Server，项目根目录有一个 <i>db.json</i> 文件，默认包含两条笔记。可以这样启动服务器：

```js
npm run server
```

现在可以在 <i>App</i> 组件中获取笔记了。代码扩展如下：

```js
import { useQuery } from '@tanstack/react-query' // highlight-line

const App = () => {
  const addNote = async (event) => {
    event.preventDefault()
    const content = event.target.note.value
    event.target.reset()
    console.log(content)
  }

  const toggleImportance = (note) => {
    console.log('toggle importance of', note.id)
  }

  // highlight-start
  const result = useQuery({
    queryKey: ['notes'],
    queryFn: async () => {
      const response = await fetch('http://localhost:3001/notes')
      if (!response.ok) {
        throw new Error('Failed to fetch notes')
      }
      return await response.json()
    }
  })
 
  console.log(JSON.parse(JSON.stringify(result)))
 
  if (result.isPending) {
    return <div>loading data...</div>
  }
 
  const notes = result.data
  // highlight-end

  return (
    // ...
  )
}
```

从服务器获取数据仍和上一章一样，用 Fetch API 的 <i>fetch</i> 函数。不过现在这个函数调用包装进了一个由 [useQuery](https://tanstack.com/query/latest/docs/react/reference/useQuery) 函数构成的[查询（query）](https://tanstack.com/query/latest/docs/react/guides/queries)。调用 <i>useQuery</i> 时传入一个对象作参数，它包含字段 <i>queryKey</i> 和 <i>queryFn</i>。<i>queryKey</i> 字段的值是一个包含字符串 <i>notes</i> 的数组，它是所定义查询（即笔记列表）的[键](https://tanstack.com/query/latest/docs/react/guides/query-keys)。

<i>useQuery</i> 函数的返回值是一个表示查询状态的对象。控制台的输出说明了情况：

![浏览器开发者工具中显示 success 状态](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/6/t3.png)

也就是说，组件第一次渲染时查询还处于 <i>pending</i> 状态，即相应的 HTTP 请求尚未完成。这个阶段只渲染出下面的内容：

```html
<div>loading data...</div>
```

不过这个 HTTP 请求完成得太快，连 Max Verstappen 也来不及看清那行文字。请求完成后，组件再次渲染。第二次渲染时查询处于 <i>success</i> 状态，查询对象的 <i>data</i> 字段包含请求返回的数据，也就是渲染到屏幕上的笔记列表。

可见，这个应用从服务器取得数据并渲染到屏幕上，完全没有用到第 2-5 章中使用的 React hook <i>useState</i> 和 <i>useEffect</i>。服务器上的数据现在完全由 TanStack Query 库掌管，应用根本不需要用 React 的 <i>useState</i> hook 定义状态！

我们把实际发送 HTTP 请求的函数移到单独的文件 <i>src/requests.js</i> 中：

```js
const baseUrl = 'http://localhost:3001/notes'

export const getNotes = async () => {
  const response = await fetch(baseUrl)
  if (!response.ok) {
    throw new Error('Failed to fetch notes')
  }
  return await response.json()
}
```

<i>App</i> 组件现在稍微简化了一些：

```js
import { useQuery } from '@tanstack/react-query' 
import { getNotes } from './requests' // highlight-line

const App = () => {
  // ...

  const result = useQuery({
    queryKey: ['notes'],
    queryFn: getNotes // highlight-line
  })

  // ...
}
```

应用当前的代码在 [GitHub](https://github.com/fullstack-hy2020/query-notes/tree/part6-1) 的 <i>part6-1</i> 分支中。

### 用 TanStack Query 把数据同步到服务器

数据已经能从服务器成功取回了。接下来要保证新增和修改的数据保存到服务器上。先从添加新笔记开始。

在 <i>requests.js</i> 文件中写一个 <i>createNote</i> 函数，用来保存新笔记：

```js
const baseUrl = 'http://localhost:3001/notes'

export const getNotes = async () => {
  const response = await fetch(baseUrl)
  if (!response.ok) {
    throw new Error('Failed to fetch notes')
  }
  return await response.json()
}

// highlight-start
export const createNote = async (newNote) => {
  const options = {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(newNote)
  }
 
  const response = await fetch(baseUrl, options)
 
  if (!response.ok) {
    throw new Error('Failed to create note')
  }
 
  return await response.json()
}
// highlight-end
```

<i>App</i> 组件改动如下：

```js
import { useQuery, useMutation } from '@tanstack/react-query' // highlight-line
import { getNotes, createNote } from './requests' // highlight-line

const App = () => {
  //highlight-start
  const newNoteMutation = useMutation({
    mutationFn: createNote,
  })
  // highlight-end

  const addNote = async (event) => {
    event.preventDefault()
    const content = event.target.note.value
    event.target.reset()
    newNoteMutation.mutate({ content, important: true }) // highlight-line
  }

  //

}
```

要创建新笔记，需要用 [useMutation](https://tanstack.com/query/latest/docs/react/reference/useMutation) 函数定义一个[变更（mutation）](https://tanstack.com/query/latest/docs/react/guides/mutations)：

```js
const newNoteMutation = useMutation({
  mutationFn: createNote,
})
```

传给它的参数是我们添加到 <i>requests.js</i> 文件里的函数，该函数用 Fetch API 把新笔记发送到服务器。

事件处理函数 <i>addNote</i> 通过调用变更对象的 <i>mutate</i> 函数并把新笔记作为实参传入，来执行变更：

```js
newNoteMutation.mutate({ content, important: true })
```

我们的方案不错，只是它不管用。新笔记保存到了服务器上，但屏幕上没有更新。

要让新笔记也渲染出来，需要告诉 TanStack Query：键为字符串 <i>notes</i> 的那个查询的旧结果应当[失效（invalidate）](https://tanstack.com/query/latest/docs/react/guides/invalidations-from-mutations)。

幸好让查询失效很简单，给变更定义一个合适的 <i>onSuccess</i> 回调函数即可：

```js
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query' // highlight-line
import { getNotes, createNote } from './requests'

const App = () => {
  const queryClient = useQueryClient() // highlight-line

  const newNoteMutation = useMutation({
    mutationFn: createNote,
    onSuccess: () => {  // highlight-line
      queryClient.invalidateQueries({ queryKey: ['notes'] }) // highlight-line
    }, // highlight-line
  })

  // ...
}
```

现在变更成功执行后，会调用下面的函数：

```js
queryClient.invalidateQueries({ queryKey: ['notes'] })
```

这会使 TanStack Query 自动更新键为 <i>notes</i> 的查询，也就是从服务器重新获取笔记。结果应用渲染出服务器上的最新状态，新增的笔记也就显示出来了。

我们也来实现修改笔记的重要性。在 <i>requests.js</i> 文件中添加一个更新笔记的函数：

```js
export const updateNote = async (updatedNote) => {
  const options = {
    method: 'PUT',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(updatedNote)
  }

  const response = await fetch(`${baseUrl}/${updatedNote.id}`, options)

  if (!response.ok) {
    throw new Error('Failed to update note')
  }

  return await response.json()
}
```

更新笔记同样通过变更来完成。<i>App</i> 组件扩展如下：

```js
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { getNotes, createNote, updateNote } from './requests' // highlight-line

const App = () => {
  const queryClient = useQueryClient()

  const newNoteMutation = useMutation({
    mutationFn: createNote,
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['notes'] })
    }
  })

  // highlight-start
  const updateNoteMutation = useMutation({
    mutationFn: updateNote,
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['notes'] })
    }
  })
  // highlight-end

  const addNote = async (event) => {
    event.preventDefault()
    const content = event.target.note.value
    event.target.reset()
    newNoteMutation.mutate({ content, important: true })
  }

  const toggleImportance = (note) => {
    updateNoteMutation.mutate({...note, important: !note.important }) // highlight-line
  }

  // ...
}
```

同样，我们创建的变更会让 notes 查询失效，使更新后的笔记正确渲染出来。变更用起来很简单，<i>mutate</i> 函数接收一条笔记作为参数，这条笔记的重要性已经改为原值取反。

应用当前的代码在 [GitHub](https://github.com/fullstack-hy2020/query-notes/tree/part6-2) 的 <i>part6-2</i> 分支中。

### 优化性能

应用运行良好，代码也比较简单。修改笔记列表居然这么容易，尤其让人意外。例如修改一条笔记的重要性时，只要让查询 <i>notes</i> 失效，应用数据就更新了：

```js
const updateNoteMutation = useMutation({
  mutationFn: updateNote,
  onSuccess: () => {
    queryClient.invalidateQueries({ queryKey: ['notes'] }) // highlight-line
  }
})
```

这样做的后果当然是：在修改笔记的 PUT 请求之后，应用还会再发一个 GET 请求，从服务器取回查询数据：

![开发者工具的 Network 标签页，高亮标出 3 和 notes 请求](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/6/t4.png)

如果应用取回的数据量不大，这其实无所谓。毕竟从浏览器端功能的角度看，多发一个 HTTP GET 请求没什么影响，但某些情况下可能给服务器带来压力。

必要时也可以[手动更新](https://tanstack.com/query/latest/docs/react/guides/updates-from-mutation-responses) TanStack Query 维护的查询状态来优化性能。

添加新笔记的变更改动如下：

```js
const App = () => {
  const queryClient = useQueryClient()

  const newNoteMutation = useMutation({
    mutationFn: createNote,
    // highlight-start
    onSuccess: (newNote) => {
      const notes = queryClient.getQueryData(['notes'])
      queryClient.setQueryData(['notes'], notes.concat(newNote))
    // highlight-end
    }
  })

  // ...
}
```

也就是说，在 <i>onSuccess</i> 回调中，<i>queryClient</i> 对象先读取查询现有的 <i>notes</i> 状态，再把新笔记添加进去完成更新，而新笔记是作为回调函数的参数拿到的。这个参数的值就是 <i>createNote</i> 函数的返回值，该函数在 <i>requests.js</i> 文件中定义如下：

```js
export const createNote = async (newNote) => {
  const options = {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(newNote)
  }

  const response = await fetch(baseUrl, options)

  if (!response.ok) {
    throw new Error('Failed to create note')
  }

  return await response.json() // highlight-line
}
```

对修改笔记重要性的变更做类似改动也比较容易，我们把它留作选做练习。

最后注意一个有趣的细节。当我们切换到浏览器的其他标签页再切回应用的标签页时，TanStack Query 会重新获取所有笔记。在开发者控制台的 Network 标签页可以观察到：

![笔记应用与开发者工具，一个箭头指向新标签页，另一个箭头指向控制台 Network 标签页中状态为 200 的 notes 请求](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/6/t5.png)

这是怎么回事？阅读[文档](https://tanstack.com/query/latest/docs/react/reference/useQuery)可以发现，TanStack Query 查询的默认行为是：当<i>窗口焦点（window focus）</i>变化时，更新那些状态为 <i>stale</i>（过期）的查询。如果愿意，可以像下面这样创建查询来关掉这个功能：

```js
const App = () => {
  // ...
  const result = useQuery({
    queryKey: ['notes'],
    queryFn: getNotes,
    refetchOnWindowFocus: false // highlight-line
  })

  // ...
}
```

如果在代码里加一条 console.log 语句，就能从浏览器控制台看到 TanStack Query 让应用重新渲染得有多频繁。经验法则是：至少在有需要的时候，也就是查询状态变化时，会重新渲染。更多内容可以看例如[这里](https://tkdodo.eu/blog/react-query-render-optimizations)。

### 自定义 hook useNotes

我们的方案相当不错，但有点烦人的是，很多 TanStack Query 的实现细节直接写在了 React 组件里。我们把它们提取到一个单独的自定义 hook 函数中：

```js
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { getNotes, createNote, updateNote } from '../requests'

export const useNotes = () => {
  const queryClient = useQueryClient()

  const result = useQuery({
    queryKey: ['notes'],
    queryFn: getNotes,
    refetchOnWindowFocus: false
  })

  const newNoteMutation = useMutation({
    mutationFn: createNote,
    onSuccess: (newNote) => {
      const notes = queryClient.getQueryData(['notes'])
      queryClient.setQueryData(['notes'], notes.concat(newNote))
    }
  })

  const updateNoteMutation = useMutation({
    mutationFn: updateNote,
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['notes'] })
    }
  })

  return {
    notes: result.data,
    isPending: result.isPending,
    addNote: (content) => newNoteMutation.mutate({ content, important: true }),
    toggleImportance: (note) => updateNoteMutation.mutate({ 
      ...note, important: !note.important 
    }),
  }
}
```

这个 hook 函数封装了所有与 TanStack Query 相关的代码：获取笔记的查询，以及创建和更新笔记的两个变更。这些实现细节对 hook 的使用者是隐藏的，因为函数返回的是一个简单对象，其中包含：

- <i>notes</i>：笔记列表
- <i>isPending</i>：数据是否仍在加载
- <i>addNote</i>：只需传入内容字符串就能添加新笔记的函数
- <i>toggleImportance</i>：切换笔记重要性的函数

<i>App</i> 组件大大简化：

```js
import { useNotes } from './hooks/useNotes'

const App = () => {
  const { notes, isPending, addNote: addNoteToServer, toggleImportance } = useNotes()

  const addNote = async (event) => {
    event.preventDefault()
    const content = event.target.note.value
    event.target.reset()
    addNoteToServer(content)
  }

  if (isPending) {
    return <div>loading data...</div>
  }

  return (
    <div>
      <h2>Notes app</h2>
      <form onSubmit={addNote}>
        <input name="note" />
        <button type="submit">add</button>
      </form>
      {notes.map((note) => (
        <li key={note.id}>
          {note.important ? <strong>{note.content}</strong> : note.content}
          <button onClick={() => toggleImportance(note)}>
            {note.important ? 'make not important' : 'make important'}
          </button>
        </li>
      ))}
    </div>
  )
}
```

应用代码在 [GitHub](https://github.com/fullstack-hy2020/query-notes/tree/part6-3) 的 <i>part6-3</i> 分支中。

TanStack Query 是一个用途广泛的库，从我们已经看到的情况来看，它让应用变简单了。那么有了 TanStack Query，像 Zustand 这样更复杂的状态管理方案是否就没必要了？并非如此。某些情况下 TanStack Query 可以部分取代应用状态，但正如[文档](https://tanstack.com/query/latest/docs/react/guides/does-this-replace-client-state)所说：

- TanStack Query 是一个<i>服务端状态库（server-state library）</i>，负责管理服务器与客户端之间的异步操作
- Zustand 等是<i>客户端状态库（client-state library）</i>，虽然可以用来存异步数据，但与 TanStack Query 这类工具相比效率不高

所以 TanStack Query 是一个在前端维护<i>服务端状态</i>的库，也就是充当服务器所存数据的缓存。TanStack Query 简化了对服务器数据的处理，某些情况下可以让前端状态里完全不必保存服务器数据。

大多数 React 应用不仅需要一种临时存放服务器数据的办法，还需要某种方案来处理前端其余的状态（例如表单或通知的状态）。

<div class="tasks">

### 练习 6.16.-6.19.

#### 练习 6.16

现在用 TanStack Query 库做一个名言应用的新版本。

以提交仓库中 *query-anecdotes* 目录里的项目为基础完成你的解答。

项目中已经装好了 JSON Server，它的行为稍有改动（详情请看 server.js 文件。请确认你连接的是正确的 PORT）。用 npm run server 启动服务器。

应用应当做到：如果与服务器通信出现问题，只显示一个错误页面：

![浏览器提示由于 localhost 上的服务器出现问题，名言服务不可用](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/6/65new.png)

如何检测可能出现的错误，可以看[这里](https://tanstack.com/query/latest/docs/react/guides/queries)。

可以通过例如关掉 JSON Server 来模拟服务器故障。请注意，出问题时查询会先有一段时间处于 <i>isPending</i> 状态，因为请求失败后 TanStack Query 会重试几次，然后才认定请求不成功。可以选择指定不重试：

```js
const result = useQuery(
  {
    queryKey: ['anecdotes'],
    queryFn: getAnecdotes,
    retry: false
  }
)
```

或者指定例如只重试一次：

```js
const result = useQuery(
  {
    queryKey: ['anecdotes'],
    queryFn: getAnecdotes,
    retry: 1
  }
)
```

#### 练习 6.17

用 TanStack Query 实现把新名言添加到服务器。应用默认应当把新名言渲染出来。注意名言内容至少要有 5 个字符，否则服务器会拒绝 POST 请求。现在不用操心错误处理。

#### 练习 6.18

仍然用 TanStack Query 实现给名言投票。应用应当自动渲染出被投票名言增加后的票数。

#### 练习 6.19

把 TanStack Query 的细节提取到一个自定义 hook 函数中。

#### 附加：测试，第 1 部分

**从 9 月 21 日起，提交的作业必须通过测试**

练习仓库 https://github.com/fullstack-hy2020/fs-statemanagement 中也包含前面练习所做应用的测试。

确保现在测试能在本地通过：

```bash
cd query-anecdote-tests
npm install
npx playwright install chromium
npm run test:anecdotes
```

文件 .github/workflows/anecdotes-tests1.yaml 定义了一个 GitHub Actions 工作流，让测试也在 GitHub 上运行。像下面这样修改该文件，启用测试：

```bash
name: Query anecdotes tests 1

on:
  push:
    branches: [main] // highlight-line
```

把代码推送到 GitHub，并确认测试通过！

</div>

### Context API

我们回到熟悉的计数器应用。应用定义如下：

```js
import { useState } from 'react'
import Display from './components/Display'
import Controls from './components/Controls'

const App = () => {
  const [counter, setCounter] = useState(0)

  return (
    <div>
      <Display counter={counter} />
      <Controls counter={counter} setCounter={setCounter} />
    </div>
  )
}
```

<i>App</i> 组件定义应用状态，并把它传给渲染计数器值的 <i>Display</i> 组件：

```js
const Display = ({ counter }) => {

  return (
    <div>{counter}</div>
  )
}
```

以及渲染按钮的 <i>Controls</i> 组件：

```js
const Controls = ({ counter, setCounter }) => {
  const increment = () => setCounter(counter + 1)
  const decrement = () => setCounter(counter - 1)
  const zero = () => setCounter(0)

  return (
    <div>
      <button onClick={increment}>plus</button>
      <button onClick={decrement}>minus</button>
      <button onClick={zero}>zero</button>
    </div>
  )
}
```

应用变大了：

![](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/6/t6.png)

<i>App</i> 组件的角色变了：它仍然持有应用状态，但不再直接渲染使用计数器状态的组件：

```js
const App = () => {
  const [counter, setCounter] = useState(0)

  return (
    <div>
      <Navbar />
      <Panel counter={counter} setCounter={setCounter} />
      <Footer />
    </div>
  )
}
```

新的 <i>Panel</i> 组件负责渲染显示计数器和按钮的组件：

```js
import Display from './Display'
import Controls from './Controls'

const Panel = ({ counter, setCounter }) => {
  return (
    <div>
      <Display counter={counter} />
      <Controls counter={counter} setCounter={setCounter} />
    </div>
  )
}
```

应用的组件层次结构如下：

```
App (state)
 ├── Panel 
 │    ├── Display
 │    └── Controls
 └── Footer
```

应用状态仍在 <i>App</i> 组件里。为了让 <i>Display</i> 和 <i>Controls</i> 能访问计数器状态，状态和它的更新函数必须作为 props 经由 <i>Panel</i> 组件传递下去，尽管 <i>Panel</i> 本身并不需要它们。使用 <i>useState</i> hook 创建的状态时，很容易出现这种情况。这个现象叫作 [prop drilling（属性逐层传递）](https://kentcdodds.com/blog/prop-drilling)。

React 内置的 [Context API](https://react.dev/learn/passing-data-deeply-with-context) 为这个问题提供了解决办法。React 的 context 是应用的一种全局状态，可以让任何组件直接访问它。

现在我们在应用中创建一个 context，用来存放计数器的状态管理。

context 用 React 的工厂函数 [createContext](https://react.dev/reference/react/createContext) 创建。我们在文件 <i>src/CounterContext.jsx</i> 中创建它：

```js
import { createContext } from 'react'

const CounterContext = createContext()

export default CounterContext
```

<i>App</i> 组件现在可以像下面这样把 context <i>提供</i>给子组件：

```js
// ...
import CounterContext from './components/CounterContext'

const App = () => {
  const [counter, setCounter] = useState(0)

  return (
    <CounterContext.Provider value={{counter, setCounter}}> // highlight-line
      <Panel /> // highlight-line
      <Footer />
    </CounterContext.Provider> // highlight-line
  )
}
```

提供 context 的方式是：把子组件包在 <i>CounterContext.Provider</i> 组件里，并给 context 设置一个合适的值。

context 的值现在是一个带有属性 <i>counter</i> 和 <i>setCounter</i> 的对象，也就是计数器状态和更新它的函数。

注意，<i>Panel</i> 组件不再接收任何与计数器有关的 props，因此简化为：

```js
const Panel = () => {
  return (
    <div>
      <Display />
      <Controls />
    </div>
  )
}
```

其他组件现在可以用 [useContext](https://react.dev/reference/react/useContext) hook 访问这个 context。<i>Display</i> 组件改动如下：

```js
import { useContext } from 'react' // highlight-line
import CounterContext from './CounterContext' // highlight-line

const Display = () => {  // highlight-line
  const { counter } = useContext(CounterContext) // highlight-line

  return <div>{counter}</div>
}
```

<i>Display</i> 组件不再需要任何 props。它以 <i>CounterContext</i> 对象为参数调用 <i>useContext</i> hook，从而取得计数器的值。

<i>Controls</i> 组件也类似地改为：

```js
import { useContext } from 'react' // highlight-line
import CounterContext from './CounterContext' // highlight-line

const Controls = () => {
  const { counter, setCounter } = useContext(CounterContext) // highlight-line

  const increment = () => setCounter(counter + 1)
  const decrement = () => setCounter(counter - 1)
  const zero = () => setCounter(0)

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

现在组件可以访问 context 提供者设置的内容，即计数器状态和它的更新函数。

组件用 JavaScript 的解构语法取出自己需要的属性：

```js
const { counter } = useContext(CounterContext)
```

### 把计数器 context 定义在单独的文件里

应用还有一点让人不舒服：计数器状态管理的功能定义在 <i>App</i> 组件内部。我们把所有与计数器有关的代码移到 <i>CounterContext.jsx</i> 文件中：

```js
import { createContext, useState } from 'react'

const CounterContext = createContext()

export default CounterContext

// highlight-start
export const CounterContextProvider = (props) => {
  const [counter, setCounter] = useState(0)

  return (
    <CounterContext.Provider value={{ counter, setCounter }}>
      {props.children}
    </CounterContext.Provider>
  )
}
// highlight-end
```

现在这个文件同时导出 <i>CounterContext</i> 对象和 <i>CounterContextProvider</i> 组件，后者本质上是一个 context 提供者，它的值包含计数器和更新函数。

我们直接在 <i>main.jsx</i> 文件中使用这个 context 提供者：

```js
import { StrictMode } from 'react'
import { createRoot } from 'react-dom/client'

import App from './App'
import { CounterContextProvider } from './CounterContext' // highlight-line

createRoot(document.getElementById('root')).render(
  <CounterContextProvider> // highlight-line
    <App />
  </CounterContextProvider> // highlight-line
)
```

现在，定义计数器值和功能的 context 对应用中的<i>所有</i>组件都可用了。

<i>App</i> 组件简化为：

```js
import Panel from './components/Panel'
import Footer from './components/Footer'

const App = () => {

  return (
    <div>
      <Navbar />
      <Panel />
      <Footer />
  </div>
  )
}

export default App
```

context 的使用方式不变，其他组件不需要任何改动。例如 <i>Controls</i> 仍然是：

```js
const Controls = () => {
  const { counter, setCounter } = useContext(CounterContext)
  const increment = () => setCounter(counter + 1)
  const decrement = () => setCounter(counter - 1)
  const zero = () => setCounter(0)

  return (
    <div>
      <button onClick={increment}>plus</button>
      <button onClick={decrement}>minus</button>
      <button onClick={zero}>zero</button>
    </div>
  )
}
```

这个方案相当好。整个应用状态，也就是计数器的值，现在隔离在 <i>CounterContext</i> 文件中。组件用 <i>useContext</i> hook 和 JavaScript 的解构语法，只访问 context 中自己需要的那部分。

我们再做一个小改进，把计数器的更新函数 <i>increment</i>、<i>decrement</i> 和 <i>zero</i> 也定义在 context 里：

```js
import { createContext, useState } from 'react'

const CounterContext = createContext()

export default CounterContext

export const CounterContextProvider = (props) => {
  const [counter, setCounter] = useState(0)

// highlight-start
  const increment = () => setCounter(counter + 1)
  const decrement = () => setCounter(counter - 1)
  const zero = () => setCounter(0)
// highlight-end

  return (
    <CounterContext.Provider value={{ counter, increment, decrement, zero }}> // highlight-line
      {props.children}
    </CounterContext.Provider>
  )
}
```

现在可以直接把从 context 拿到的函数用作按钮的事件处理函数：

```js
import { useContext } from 'react'
import CounterContext from '../CounterContext' 

const Controls = () => {
  const { increment, decrement, zero } = useContext(CounterContext) // highlight-line

  return (
    <div>
      <button onClick={increment}>plus</button>
      <button onClick={decrement}>minus</button>
      <button onClick={zero}>zero</button>
    </div>
  )
}
```

还有一处可以改进。看看计数器 context 的用法就会发现，使用它的两个组件里出现了同样的样板代码：

```js
import { useContext } from 'react'
import CounterContext from '../CounterContext' 

const Display = () => {
  const { counter } = useContext(CounterContext)
  // ...
}
```

```js
import { useContext } from 'react'
import CounterContext from '../CounterContext' 

const Controls = () => {
  const { increment, decrement, zero } = useContext(CounterContext) // highlight-line
  // ...
}
```

可以再进一步：写一个直接返回 context 的自定义 hook。我们把它加到文件 <i>hooks/useCounter.js</i> 中：

```js
import { useContext } from 'react'
import CounterContext from '../CounterContext'

const useCounter = () => useContext(CounterContext)

export default useCounter

```

现在使用 context 又简单了一步：

```js
import useCounter from '../hooks/useCounter'

const Display = () => {
  const { counter } = useCounter()
  // ...
}

import useCounter from '../hooks/useCounter'

const Controls = () => {
  const { increment, decrement, zero } = useCounter()
  // ...
}
```

我们对这个方案很满意。它把所有状态管理完全隔离在 context 内部。使用状态的组件不知道状态是怎么实现的；多亏了自定义 hook，它们甚至不太清楚这个方案基于 Context API。

应用代码在 GitHub 仓库 [https://github.com/fullstack-hy2020/context-counter](https://github.com/fullstack-hy2020/context-counter) 中。

<div class="tasks">

### 练习 6.20.-6.22.

#### 练习 6.20.

应用中有一个用来向用户显示通知的 <i>Notification</i> 组件。

用 Context API 实现应用的通知状态管理。创建新名言或给名言投票时，通知应当告知用户：

![浏览器显示添加名言后的通知](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/6/66new.png)

通知显示五秒。

#### 练习 6.21.

练习 6.17 说过，服务器要求添加的名言内容至少有 5 个字符。现在为插入操作实现错误处理。实际上，在 POST 请求失败时给用户显示一条通知就够了：

![浏览器显示添加过短的名言时的错误通知](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/6/67new.png)

错误情况应当在为它注册的回调函数中处理，注册方法见[这里](https://tanstack.com/query/latest/docs/react/reference/useMutation)。

#### 练习 6.22.

如果你还没做，请把与通知有关的 context 移到单独的文件 <i>NotificationContext.jsx</i>，做法和教材中把计数器应用的 context 移到 <i>CounterContext.jsx</i> 一样。另外创建一个封装通知逻辑的自定义 hook <i>useNotify</i>。简化使用通知的组件，让它们直接调用这个 hook，而不是各自调用 <i>useContext</i>。

这是本部分课程的最后一个练习。现在把代码推送到 GitHub，并在[练习提交系统](https://studies.cs.helsinki.fi/stats/courses/fullstackopen)中标记你完成的所有练习。

#### 附加：测试，第 2 部分

**从 9 月 21 日起，提交的作业必须通过测试**

练习仓库 https://github.com/fullstack-hy2020/fs-statemanagement 中也包含前面练习的测试。

确保现在测试能在本地通过：

```bash
cd query-anecdote-tests
npm run test:notifications
```

文件 .github/workflows/anecdotes-tests12yaml 定义了一个 GitHub Actions 工作流，让测试也在 GitHub 上运行。像下面这样修改该文件，启用测试：

```bash
name: Query anecdotes tests 2

on:
  push:

    branches: [main] // highlight-line
```

把代码推送到 GitHub，并确认测试通过！

</div>

### 该选哪种状态管理方案？

第 1-5 章中，应用的全部状态管理都用 React 的 <i>useState</i> hook 处理。对后端的异步调用在某些情况下需要用到 <i>useEffect</i> hook。原则上，除此之外什么都不需要。

基于 <i>useState</i> hook 所建状态的方案有一个不太明显的问题：如果应用状态的某一部分被多个组件需要，状态和操作它的函数就必须通过 props 传给所有处理它的组件。有时 props 要穿过好几层组件，而途中的组件可能对这个状态毫无兴趣。这个有点讨厌的现象叫作 <i>prop drilling</i>。

这些年来，React 应用的状态管理出现了好几种替代方案，可以用来缓解 prop drilling 之类的麻烦。不过没有哪个方案是「终极」的，每个都有利弊，新方案也在不断出现。

这种局面可能让初学者甚至有经验的 Web 开发者感到困惑。到底该用哪个方案？

对简单应用来说，<i>useState</i> 无疑是个好起点。如果应用要与服务器通信，可以像第 1-5 章那样用应用自己的状态处理通信。不过近来更常见的做法是把通信和相关的状态管理至少部分交给 TanStack Query（或别的类似库）。如果你在意 useState 带来的 prop drilling，用 context 可能是个好选择。有些情况下，一部分状态用 useState、另一部分用 context 处理也说得通。

很长一段时间里，最流行、最全面的状态管理方案是 Redux，它是实现所谓 [Flux](https://facebookarchive.github.io/flux/) 架构的一种方式。不过 Redux 以复杂和样板代码多而著称，这正是更新的状态管理方案出现的动因。在本课程教材中，Redux 已换成 [Zustand](https://zustand.docs.pmnd.rs/) 库，它提供同等的功能，API 简单得多。当你需要的比 useState 能给的多、又觉得整套 Redux 机制太重时，Zustand 已经成为热门选择。由于有了 [Redux Toolkit](https://redux-toolkit.js.org/)，对 Redux 僵化的一些批评已经过时，Redux 至今仍被广泛使用，尤其是在较大的项目里。

Zustand 和 Redux 都不必在整个应用里处处使用。例如把表单状态放在它们之外管理可能更合理，尤其是表单状态不影响应用其他部分的时候。在同一个应用中把 Zustand 或 Redux 和 TanStack Query 一起使用也完全可行。

用哪种状态管理方案这个问题一点也不简单。不可能给出唯一正确的答案，而且随着应用变大，选定的方案很可能不再是最优的，即使应用已经投入生产，也可能需要改换做法。
