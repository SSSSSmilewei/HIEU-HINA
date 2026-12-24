> 来源：Full Stack Open 官方英文教材（© University of Helsinki，CC BY-NC-SA 3.0）。中文为海纳协会机器辅助翻译的非官方译文，仅抽查校对，按同一协议共享，仅供非商业学习；版权归原作者所有。

我们应用的用户界面目前相当简陋：

![](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/5/u1.png)

我们想改变这一点。先从应用的导航结构开始。

Web 应用常见的做法是提供一个导航栏，让用户在应用内的不同视图之间切换。我们的笔记应用可以有一个主页：

![](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/5/u6.png)

一个单独查看笔记的页面：

![](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/5/u7.png)

以及一个创建笔记的页面：

![](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/5/u8.png)

[在老式 Web 应用中](https://fullstackopen.com/en/part0/fundamentals_of_web_apps#traditional-web-applications)，在应用显示的页面之间切换，需要浏览器向服务器发送新的 HTTP GET 请求，再渲染服务器返回的、与新视图对应的 HTML 代码。

而在单页应用中，你实际上一直处在同一个页面上，是浏览器中执行的 JavaScript 代码制造出了不同「页面」的错觉。如果切换视图时发出 HTTP 请求，也只是为了获取显示新视图可能需要的 JSON 格式数据。

带导航栏和多个视图的应用用 React 很容易实现，例如让应用的状态 <i>page</i> 记住用户在哪个页面，并据此渲染正确的视图：

```js
const App = () => {
  const [page, setPage] = useState('home')

 const  toPage = (page) => (event) => {
    event.preventDefault()
    setPage(page)
  }

  const content = () => {
    if (page === 'home') {
      return <Home />
    } else if (page === 'notes') {
      return <Notes />
    } else if (page === 'users') {
      return <Users />
    }
  }

  return (
    <div>
      <div>
        <a href="" onClick={toPage('home')} >
          home
        </a>
        <a href="" onClick={toPage('notes')}>
          notes
        </a>
        <a href="" onClick={toPage('users')} >
          users
        </a>
      </div>

      {content()}
    </div>
  )
}
```

不过这种方法并不理想：即使处在不同的视图上，网站的 URL 仍然不变。而每个视图本应有自己的 URL，这样用户才能收藏页面之类。另外，如果页面没有各自的地址，浏览器的后退按钮就不符合直觉：点后退不会回到应用中之前查看的视图，而是跳到完全别的地方。

### React Router

幸运的是，[React Router](https://reactrouter.com/) 库为 React 应用的导航管理提供了出色的解决方案。

安装 React Router：

```bash
npm install react-router-dom
```

创建一个新组件，作为应用的主页面

```js
const Home = () => {
  return (
    <div>
      Lorem ipsum dolor sit amet, consectetur adipiscing elit, sed do eiusmod tempor incididunt ut labore et dolore magna aliqua. Ut enim ad minim veniam, quis nostrud exercitation ullamco laboris nisi ut aliquip ex ea commodo consequat. Duis aute irure dolor in reprehenderit in voluptate velit esse cillum dolore eu fugiat nulla pariatur. Excepteur sint occaecat cupidatat non proident, sunt in culpa qui officia deserunt mollit anim id est laborum.
    </div>
  )
}

export default Home
```

把应用原来的主视图（在组件 <i>App</i> 中）提取成单独的组件，但把笔记状态的处理移到组件外面：

```js
// list of notes passed as a parameter
const NoteList = ({ notes }) => { // highlight-line
  // content mostly the same as in the App component
  // reference to NoteForm is removed
}
```

<i>App</i> 组件现在改成这样

```js
import { useState, useEffect } from 'react'
import noteService from './services/notes'

import {
  BrowserRouter as Router,
  Routes, Route, Link
} from 'react-router-dom'
import NoteList from './components/NoteList'
import Home from './components/Home'
import Footer from './components/Footer'
import NoteForm from './components/NoteForm'

const App = () => {
  const [notes, setNotes] = useState([])

  useEffect(() => {
    noteService.getAll().then(initialNotes => {
      setNotes(initialNotes)
    })
  }, [])

  const addNote = noteObject => {
    noteService.create(noteObject).then(returnedNote => {
      setNotes(notes.concat(returnedNote))
    })
  }

  const padding = {
    padding: 5
  }

  return (
    // highlight-start
    <Router>
      <div>
        <Link style={padding} to="/">home</Link>
        <Link style={padding} to="/notes">notes</Link>
        <Link style={padding} to="/create">new note</Link>
      </div>
        // highlight-end  

    // highlight-start
      <Routes>
        <Route path="/notes" element={
          <NoteList notes={notes} />
        } />
        <Route path="/create" element={
          <NoteForm createNote={addNote}/>
        } />
        <Route path="/" element={<Home />} />
      </Routes>

      <Footer />
    </Router>
    // highlight-end
  )
}

export default App
```

把组件作为 [Router](https://reactrouter.com/api/declarative-routers/Router) 组件的子元素放置，即放在 <i>Router</i> 标签内部，就启用了路由，也就是根据浏览器的 <i>URL</i> 条件渲染组件。

首先，用 [Link](https://reactrouter.com/api/components/Link) 组件定义应用的导航栏。<i>to</i> 属性指定点击链接时浏览器的 URL 如何变化：

```js
<div>
  <Link style={padding} to="/">home</Link>
  <Link style={padding} to="/notes">notes</Link>
  <Link style={padding} to="/create">new note</Link>
</div>
```

接着，用 [Routes](https://reactrouter.com/api/components/Routes) 组件定义应用的路由。在组件内部，用 [Route](https://reactrouter.com/api/components/Route) 定义一组规则以及对应要渲染的组件：

```js
<Routes>
  <Route path="/notes" element={
    <NoteList notes={notes} />
  } />
  <Route path="/create" element={
    <NoteForm createNote={addNote}/>
  } />
  <Route path="/" element={<Home />} />
</Routes>
```

如果处在应用的根 URL，就渲染组件 <i>Home</i>：

![](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/5/u2.png)

点击导航栏中的「notes」时，浏览器地址栏中的地址变为 <i>notes</i>，并渲染组件 <i>NoteList</i>：

![](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/5/u3.png)

同样，点击「new note」时，URL 变为 <i>create</i>，渲染 <i>NoteForm</i> 组件。

在普通网页上，改变浏览器地址栏中的地址会导致页面重新加载。使用 React Router 时则不会，路由完全由前端的 JavaScript 处理。

我们使用的 Router 组件是 [BrowserRouter](https://reactrouter.com/en/main/router-components/browser-router)：

```js
import {
  BrowserRouter as Router, // highlight-line
  Routes, Route, Link
} from 'react-router-dom'
```

根据[文档](https://reactrouter.com/en/main/router-components/browser-router)

> <i>BrowserRouter</i> 是一个 <i>Router</i>，它使用 HTML5 history API（pushState、replaceState 和 popstate 事件）让你的 UI 与 URL 保持同步。

<i>BrowserRouter</i> 使用 [HTML5 History API](https://css-tricks.com/using-the-html5-history-api/)，使浏览器地址栏中的 URL 可以用于 React 应用内部的「路由」。也就是说，即使地址栏中的 URL 变了，页面内容也只由 JavaScript 操控，浏览器不会从服务器加载新内容。不过浏览器的后退、前进和收藏功能的行为符合直觉，和传统网站一样。

应用当前的完整代码在 [GitHub](https://github.com/fullstack-hy2020/part2-notes-frontend/tree/part5-10) 的 <i>part5-10</i> 分支中。

### 参数化路由

我们把单条笔记的详情移到它自己的视图中，点击笔记名称即可进入：

![](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/5/u4.png)

名称可点击的功能在 <i>NoteList</i> 组件中这样实现：

```js
import { Link } from 'react-router-dom' // highlight-line

const NoteList = ({ notes }) => {
  // ...

  return (
    <div>
      <h1>Notes</h1>
      <Notification message={errorMessage} />

      {!user && loginForm()}

      <div>
        <button onClick={() => setShowAll(!showAll)}>
          show {showAll ? 'important' : 'all'}
        </button>
      </div>
      <ul>
        {notesToShow.map(note => (
          <li key={note.id}>
            <Link to={`/notes/${note.id}`}>{note.content}</Link> // highlight-line
          </li>
        ))}
      </ul>
    </div>
  )
}

export default NoteList
```

这里又用到了 [Link](https://reactrouter.com/api/components/Link)。例如，点击 <i>id</i> 为 12345 的笔记名称，浏览器的 URL 会更新为 <i>notes/12345</i>。

参数化 URL 在 <i>App</i> 组件的路由中这样定义：

```js
<Router>
  // ...

  <Routes>
    // highlight-start
    <Route path="/notes/:id" element={
      <Note notes={notes} toggleImportanceOf={toggleImportanceOf} />
     } />
    // highlight-end
    <Route path="/notes" element={<Notes notes={notes} />} />   
    <Route path="/users" element={user ? <Users /> : <Navigate replace to="/login" />} />
    <Route path="/login" element={<Login onLogin={login} />} />
    <Route path="/" element={<Home />} />      
  </Routes>
</Router>
```

渲染单条笔记视图的路由按「Express 风格」定义，用 <i>:id</i> 记法标出路径参数，如下：

```js
<Route path="/notes/:id" element={<Note notes={notes} ... />} />
```

当浏览器导航到某条笔记的唯一 URL，例如 <i>/notes/12345</i> 时，渲染 <i>Note</i> 组件。我们现在得对它稍作修改：

```js
import { useParams } from 'react-router-dom' // highlight-line

const Note = ({ notes, toggleImportance }) => {
  // highlight-start
  const id = useParams().id
  const note = notes.find(n => n.id === id)
  // highlight-end

  const label = note.important ? 'make not important' : 'make important'

  return (
    <li className="note">
      <span>{note.content}</span>
      <button onClick={() => toggleImportance(id)}>{label}</button>
    </li>
  )
}

export default Note
```

与之前不同，<i>Note</i> 组件现在通过 <i>notes</i> prop 接收<i>全部笔记</i>，它可以用 React Router 的 [useParams](https://reactrouter.com/api/hooks/useParams) 函数取得 URL 中的唯一部分，也就是要显示的笔记的 <i>id</i>。

### useNavigate

后端已经支持删除笔记。为实现这个功能，我们在应用的单条笔记页面上加一个按钮：

![](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/5/u5.png)

给 <i>App</i> 组件添加一个执行删除的处理函数，并传给 <i>Note</i> 组件：

```js
const App = () => {

  // highlight-start
  const deleteNote = (id) => {
    noteService.remove(id).then(() => {
      setNotes(notes.filter(n => n.id !== id))
    })
  }
  // highlight-end

  return (
      // ...

      <Routes>
        <Route path="/notes/:id" element={
          <Note 
            notes={notes}
            toggleImportanceOf={toggleImportanceOf}
            deleteNote={deleteNote} // highlight-line
          />
        } />
        <Route path="/notes" element={
          <NoteList notes={notes} />
        } />
        <Route path="/create" element={
          <NoteForm createNote={addNote}/>
        } />
        <Route path="/" element={<Home />} />
      </Routes>

      <Footer />
    </Router>
  )
}  
```

组件 <i>Note</i> 改成这样：

```js
import { useParams, useNavigate } from 'react-router-dom'

const Note = ({ notes, toggleImportanceOf, deleteNote }) => { // highlight-line
  const id = useParams().id
  const navigate = useNavigate()  // highlight-line
  const note = notes.find(n => n.id === id)

  const label = note.important ? 'make not important' : 'make important'

// highlight-start
  const handleDelete = () => {
    if (window.confirm(`Delete note "${note.content}"?`)) {
      deleteNote(id)
      navigate('/notes')
    }
  }
  // highlight-end

  return (
    <li className="note">
      <span>{note.content}</span>
      <button onClick={() => toggleImportanceOf(id)}>{label}</button>
      <button onClick={handleDelete}>delete</button>  // highlight-line
    </li>
  )
}

export default Note
```

删除笔记后，把用户导航回列出全部笔记的页面。做法是用目标 URL 调用 React Router 的 [useNavigate](https://reactrouter.com/api/components/Navigate) 返回的函数：<i>navigate('/notes')</i>。

React Router 库中的 [useParams](https://reactrouter.com/api/hooks/useParams) 和 [useNavigate](https://reactrouter.com/api/components/Navigate) 都是 hook 函数，和我们用过很多次的 useState、useEffect 一样。回忆第 1 部分，使用 hook 函数有一些[规则](https://fullstackopen.com/en/part1/a_more_complex_state_debugging_react_apps#rules-of-hooks)。

我们也修改 <i>NoteForm</i> 组件，让添加新笔记后把用户导航到包含全部笔记的页面：

```js
import { useState } from 'react' 
import { useNavigate } from 'react-router-dom' // highlight-line

const NoteForm = ({ createNote }) => {
  const [newNote, setNewNote] = useState('')
  const navigate = useNavigate() // highlight-line

  const addNote = event => {
    event.preventDefault()
    createNote({
      content: newNote,
      important: true
    })

    navigate('/notes') // highlight-line
    setNewNote('')
  }

  return (
    <div>
      <h2>Create a new note</h2>

      <form onSubmit={addNote}>
        <input
          value={newNote}
          onChange={event => setNewNote(event.target.value)}
          placeholder="write note content here"
        />
        <button type="submit">save</button>
      </form>
    </div>
  )
}
```

### 再看参数化路由

应用有一个稍微烦人的问题。_Note_ 组件以 props 接收<i>全部笔记</i>，尽管它只显示 <i>id</i> 与 URL 参数部分匹配的那一条：

```js
const Note = ({ notes, toggleImportance }) => { 
  const id = useParams().id
  const note = notes.find(n => n.id === Number(id))
  // ...
}
```

能不能修改应用，让 _Note_ 只以 prop 接收要显示的那条笔记：

```js
import { useParams, useNavigate } from 'react-router-dom'

const Note = ({ note, id, toggleImportanceOf, deleteNote }) => {  // highlight-line
  const id = useParams().id
  const navigate = useNavigate()

  // ...

  return (
    <li className="note">
      <span>{note.content}</span>
      <button onClick={() => toggleImportanceOf(id)}>{label}</button>
      <button onClick={handleDelete}>delete</button>
    </li>
  )
}

export default Note
```

一种办法是用 React Router 的 [useMatch](https://reactrouter.com/api/hooks/useMatch) hook 函数，在组件中确定要显示笔记的 <i>id</i>。

在定义应用可路由部分的同一个组件里，不能使用 <i>useMatch</i> hook。我们把 <i>Router</i> 组件移到 <i>App</i> 外面：

```js
ReactDOM.createRoot(document.getElementById('root')).render(
  <Router> // highlight-line
    <App />
  </Router> // highlight-line
)
```

组件 <i>App</i> 变成：

```js
import {
  // ...
  useMatch  // highlight-line
} from 'react-router-dom'

const App = () => {
  // ...

 // highlight-start
  const match = useMatch('/notes/:id')

  const note = match
    ? notes.find(note => note.id === match.params.id)
    : null
  // highlight-end

  return (
    <div>
      <div>
        <Link style={padding} to="/">home</Link>
        // ...
      </div>

      <Routes>
        <Route path="/notes/:id" element={
          <Note
            note={note} // highlight-line
            toggleImportanceOf={toggleImportanceOf}
            deleteNote={deleteNote}
          />
        } />
        <Route path="/notes" element={
          <NoteList notes={notes} />
        } />
        <Route path="/create" element={
          <NoteForm createNote={addNote}/>
        } />
        <Route path="/" element={<Home />} />
      </Routes>

      <div>
        <em>Note app, Department of Computer Science 2026</em>
      </div>
    </div>
  )
}    
```

每次渲染 <i>App</i> 组件时（实际上就是浏览器地址栏中的 URL 每次变化时），都会执行下面的命令

```js
const match = useMatch('/notes/:id')
```

如果 URL 是 _/notes/:id_ 的形式，即对应单条笔记的 URL，变量 <i>match</i> 会被赋值为一个对象，从中可以得到路径的参数部分，即笔记的 <i>id</i>。这样就能取出要渲染的笔记：

```js
const note = match 
  ? notes.find(note => note.id === match.params.id)
  : null
```

应用里还有一个小 bug。如果在单条笔记页面上刷新浏览器，会出错：

![](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/5/u5.png)

问题在于，笔记还没从后端取回来，页面就尝试渲染了。可以用条件渲染解决：

```js
const Note = ({ note, toggleImportanceOf, deleteNote }) => {
  const id = useParams().id
  const navigate = useNavigate()

// highlight-start
  if(!note) {
    return null
  }
  // highlight-end

  return (
    //...
  )
}
```

应用还有一个烦人的地方：登录逻辑仍然全部在列出笔记的页面上。不过暂时就让功能保持这种不太完整的状态。

应用当前的完整代码在 [GitHub](https://github.com/fullstack-hy2020/part2-notes-frontend/tree/part5-11) 的 <i>part5-11</i> 分支中。

<div class="tasks">

### 练习 5.24–5.28.

#### 5.24：带路由的博客应用，第 1 步

给博客应用添加 React Router，通过点击导航栏中的链接控制显示哪个视图。

在应用根路径 _/_ 上显示全部博客的列表：

![](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/5/l1.png)

路径 _/login_ 供用户登录

![](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/5/l2.png)

如果用户已登录，导航栏中出现退出按钮：

![](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/5/l3.png)

登录和退出之后，都应把用户带到列出全部博客的页面。

现阶段还不用考虑创建博客。

#### 5.25：带路由的博客应用，第 2 步

在应用中实现一个显示单篇博客信息的视图：

![](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/5/l5.png)

用户从博客列表进入单篇博客视图：

![](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/5/l4.png)

确保博客的点赞功能仍然可用！另外修改功能，只有已登录用户才能给博客点赞。

#### 5.26：带路由的博客应用，第 3 步

创建一个新建博客的视图，已登录用户可以通过导航进入：

![](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/5/l6.png)

添加新博客和删除已有博客后，应把用户重定向到全部博客视图

#### 5.27：带路由的博客应用，第 4 步

应用的易用性和外观现在比之前好了。可惜有些测试坏掉了。

现在按如下要求修改用 Vitest 创建的单篇博客视图测试

- 未登录用户能看到博客信息和点赞数，看不到按钮
- 已登录但不是博客创建者的用户只能看到点赞按钮
- 博客创建者还能看到删除按钮

#### 5.28：带路由的博客应用，第 5 步

接下来要修复用 Playwright 创建的端到端测试。之前写的测试已经彻底坏掉了，我们得做大幅修改。

为以下场景编写测试：

- 用户名和密码组合正确时登录成功
- 用户名或密码错误时登录失败
- 已登录用户可以创建博客
- 已登录用户可以给博客点赞
- 已登录用户可以删除博客

也就是说，按点赞数排序博客现在不做测试。

</div>

### UI 库

在第 2 部分，我们已经看过两种添加样式的方式：老式的[单一 CSS](https://fullstackopen.com/en/part2/adding_styles_to_react_app) 文件和[内联样式](https://fullstackopen.com/en/part2/adding_styles_to_react_app#inline-styles)。本节再看几种方式。

定义应用样式的一种做法是使用「UI 框架」，换句话说，一个 UI 样式库。

第一个广泛流行的 UI 框架是 Twitter 开发的 [Bootstrap](https://getbootstrap.com/)。过去几年里，UI 框架如雨后春笋般涌现。可选的实在太多，都不值得在这里尝试列全。

许多 UI 框架包含为 Web 应用预定义的主题，以及按钮、菜单、表格等「组件」。上面的「组件」加了引号，因为它和 React 组件指的不完全是一回事。最常见的用法是在应用中引入框架的 CSS 样式表和 JavaScript 代码。

许多 UI 框架都有适配 React 的版本，把框架定义的「组件」改写成了 React 组件。例如 Bootstrap 就有几个 React 版本，最流行的是 [React-Bootstrap](https://react-bootstrap.github.io/)。

我们不看 Bootstrap，而是看看眼下大概最流行的 UI 框架：React 库 [MaterialUI](https://mui.com/)，它实现了 Google 的 [Material Design](https://material.io/) 设计语言。

安装这个库：

```bash
npm install @mui/material @emotion/react @emotion/styled
```

使用 MaterialUI 时，通常把整个应用的内容渲染在 [Container](https://material-ui.com/components/container/) 组件内部：

```js
import { Container } from '@mui/material'

const App = () => {
  // ...
  return (
    <Container>
      // ...
    </Container>
  )
}
```

#### 表格

先从 <i>NoteList</i> 组件开始，把笔记列表渲染成一个[表格](https://mui.com/material-ui/react-table/#simple-table)，同时显示每条笔记的创建者：

```js
import { useState, useEffect } from 'react'

import { Table, TableBody, TableCell, TableContainer, TableHead, TableRow, Paper } from '@mui/material'

//...

const NoteList = ({ notes }) => {

  // ...

  return (
    <div>
      // ...
      <h2>Notes</h2>

      <TableContainer component={Paper}>
        <Table>
          <TableHead>
            <TableRow>
              <TableCell>content</TableCell>
              <TableCell>user</TableCell>
              <TableCell>important</TableCell>
            </TableRow>
          </TableHead>
          <TableBody>
            {notes.map(note => (
              <TableRow key={note.id}>
                <TableCell>
                  <Link to={`/notes/${note.id}`}>
                    {note.content}
                  </Link>
                </TableCell>
                <TableCell>
                  {note.user.name}
                </TableCell>
                <TableCell>
                  {note.important ? 'yes': ''}
                </TableCell>
              </TableRow>
            ))}
          </TableBody>
        </Table>
      </TableContainer>

    </div>
  )
}

export default NoteList
```

表格是这样的：

![](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/5/u10.png)

#### 表单

接下来用 [TextField](https://mui.com/components/text-fields/) 和 [Button](https://mui.com/api/button/) 组件改进创建新笔记的视图 <i>NoteForm</i>：

```js 
import { TextField, Button } from '@mui/material'

// ...

const NoteForm = ({ createNote }) => {
  // ...

  return (
    <div>
      <h2>Create a new note</h2>

      <form onSubmit={addNote}>
        <TextField
          label="note content"
          value={newNote}
          onChange={event => setNewNote(event.target.value)}
        />
        <div>
          <Button type="submit" variant="contained" style={{ marginTop: 10 }}>
            save
          </Button>
        </div>
      </form>
    </div>
  )
}

export default NoteForm

```

效果很优雅：

![](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/5/u11.png)

#### 通知

用 MaterialUI 的 [Alert](https://mui.com/components/alert/) 组件改进应用的通知组件：

```js
import { Alert } from '@mui/material'

const Notification = ({ notification }) => {
  if (notification === null) {
    return null
  }

  return (
    <Alert style={{ marginTop: 10, marginBottom: 10 }} severity={notification.type}>
      {notification.text}
    </Alert>
  )
}

export default Notification
```

把通知组件及其状态管理移到 <i>App</i> 组件中：

```js
const App = () => {
  const [notes, setNotes] = useState([])
  const [notification, setNotification] = useState(null) // highlight-line

  // ...

  const addNote = noteObject => {
    noteService.create(noteObject).then(returnedNote => {
      setNotes(notes.concat(returnedNote))
      setNotification({ text: `Note '${returnedNote.content}' added!`, type: 'success' }) // highlight-line
      setTimeout(() => {
        setNotification(null)
      }, 5000)
    })
  }

  return (
    <Container>
      <div>
        <Link style={padding} to="/">home</Link>
        <Link style={padding} to="/notes">notes</Link>
        <Link style={padding} to="/create">new note</Link>
      </div>

      <Notification notification={notification} /> // highlight-line

      <Routes>
        <Route path="/notes/:id" element={
          <Note
            note={note}
            toggleImportanceOf={toggleImportanceOf}
            deleteNote={deleteNote}
          />
        } />
        <Route path="/notes" element={
          <NoteList notes={notes} setNotification={setNotification} />
        } />
        <Route path="/create" element={
          <NoteForm createNote={addNote} />
        } />
        <Route path="/" element={<Home />} />
      </Routes>

      <Footer />
    </Container>
  )
}
```

Alert 的设计很时髦：

![](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/5/u12.png)

#### 导航菜单

导航菜单用 [AppBar](https://mui.com/components/app-bar/) 组件实现。

如果直接套用文档中的示例

```js
<AppBar position="static">
  <Toolbar>
    <Button color="inherit"><Link to="/">home</Link></Button>
    <Button color="inherit"><Link to="/notes">notes</Link></Button>
    <Button color="inherit"><Link to="/create">new note</Link></Button>
  </Toolbar>
</AppBar>
```

确实能得到一个可用的方案，但外观并不是最好的：

![](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/5/u15.png)

翻一翻[文档](https://mui.com/material-ui/guides/composition/# routing-libraries)就能找到更好的办法：[component prop](https://mui.com/material-ui/guides/composition/#component-prop)，它让你可以改变 MaterialUI 组件根元素的渲染方式。

通过这样定义

```js
<Button color="inherit" component={Link} to="/">
  home
</Button>
```

<i>Button</i> 组件渲染时，它的根组件就是来自 <i>react-router-dom</i> 库的 <i>Link</i> 组件，指定路径的 <i>to</i> prop 会传给它。

导航栏的完整代码如下

```js
<AppBar position="static">
  <Toolbar>
    <Button color="inherit" component={Link} to="/">home</Button>
    <Button color="inherit" component={Link} to="/notes">notes</Button>
    <Button color="inherit" component={Link} to="/create">new note</Button>
  </Toolbar>
</AppBar>
```

效果正是我们想要的：

![](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/5/u16.png)

不过我们注意到，鼠标移到导航栏上时，悬停提示太不明显。给这种情况定义一个稍好一点的背景色来解决：

```js
const style = { '&:hover': { bgcolor: 'rgba(255,255,255,0.3)' } }

return (
  <Container>
    <AppBar position="static">
      <Toolbar>
        <Button color="inherit" component={Link} to="/" sx={style}>
          home
        </Button>
        <Button color="inherit" component={Link} to="/notes" sx={style}>
          notes
        </Button>
        <Button color="inherit" component={Link} to="/create" sx={style}>
          new note
        </Button>
      </Toolbar>
    </AppBar>

    // ...
)
```

终于满意了：

![](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/5/u17.png)

应用当前的完整代码在 [GitHub](https://github.com/fullstack-hy2020/part2-notes-frontend/tree/part5-12) 的 <i>part5-12</i> 分支中。

### Styled Components

除了已经看过的方式，给 React 应用添加样式还有[其他办法](https://blog.bitsrc.io/5-ways-to-style-react-components-in-2019-30f1ccc2b5b)。

[styled-components](https://www.styled-components.com/) 库利用 ES6 的[带标签模板字面量（tagged template literal）](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference/Template_literals)语法，提供了一种有意思的样式定义方式。

我们来[安装](https://styled-components.com/docs/basics#installation) styled-components，并用它给笔记应用（安装 MaterialUI 之前的版本）做几处样式修改。首先为要用到的组件创建两个样式定义：

```js
import styled from 'styled-components'

const Button = styled.button`
  background: Bisque;
  font-size: 1em;
  margin: 1em;
  padding: 0.25em 1em;
  border: 2px solid Chocolate;
  border-radius: 3px;
`

const Input = styled.input`
  margin: 0.25em;
  width: 300px;  
`
```

这段代码为 HTML 元素 <i>button</i> 和 <i>input</i> 创建了带样式的版本，并赋给变量 <i>Button</i> 和 <i>Input</i>。

定义样式的语法很有意思，CSS 定义写在反引号里。这就是 ES6 的[带标签模板字面量](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference/Template_literals)语法。

定义出的组件用起来和普通的 <i>button</i>、<i>input</i> 元素一样，在应用中按通常方式使用：

```js
const NoteForm = ({ createNote }) => {
  // ...

  return (
    <div>
      <h2>Create a new note</h2>

      <form onSubmit={addNote}>
        <Input> // highlight-line
          value={newNote}
          onChange={event => setNewNote(event.target.value)}
          placeholder="write note content here"
        />
        <Button type="submit">save</Button> // highlight-line
      </form>
    </div>
  )
}
```

表单现在是这样的：

![](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/5/u20.png)

再定义下面这些用来添加样式的组件，它们都是 <i>div</i> 元素的增强版：

```js
const Page = styled.div`
  padding: 1em;
  background: papayawhip;
`

const Navigation = styled.div`
  background: BurlyWood;
  padding: 1em;
`

const Footer = styled.div`
  background: Chocolate;
  padding: 1em;
  margin-top: 1em;
`
```

现在可以在应用中使用这些新组件：

```js
const App = () => {
  // ...

  return (
    <Page> // highlight-line
      <Navigation> // highlight-line
        <Link style={padding} to="/">home</Link>
        <Link style={padding} to="/notes">notes</Link>
        <Link style={padding} to="/create">new note</Link>
      </Navigation> // highlight-line

      <Routes>
        <Route path="/notes/:id" element={
          <Note
            note={note}
            toggleImportanceOf={toggleImportanceOf}
            deleteNote={deleteNote}
          />
        } />
        <Route path="/notes" element={
          <NoteList notes={notes} />
        } />
        <Route path="/create" element={
          <NoteForm createNote={addNote}/>
        } />
        <Route path="/" element={<Home />} />
      </Routes>
// highlight-start
      <Footer>
         Note app, Department of Computer Science, University of Helsinki 2026
      </Footer>
    </Page>
    // highlight-end
  )
}
```

最终效果如下：

![](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/5/u21.png)

Styled-Components 近来人气稳步上升，目前看来很多人认为它是为 React 应用定义样式的最佳方式。

<div class="tasks">

### 练习 5.29–5.31

接下来，用 MaterialUI 或 Styled Components 改进博客应用的样式。

#### 5.29：带样式的博客应用，第 1 步

给应用的表单添加样式。

你的方案可以是类似下面的样子。登录表单：

![](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/5/l10.png)

创建新博客：

![](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/5/l11.png)

#### 5.30：带样式的博客应用，第 2 步

现在给应用的导航栏和显示通知的组件添加样式。效果可以是这样：

![](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/5/l12.png)

#### 5.31：带样式的博客应用，第 3 步

按你的喜好定制单篇博客显示组件的外观。下面是一个例子：

![](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/5/l14.png)

这是本节的最后一个练习，现在把代码推送到 GitHub，并在[练习提交系统](https://studies.cs.helsinki.fi/stats/courses/fullstackopen)中标记完成的练习。

</div>
