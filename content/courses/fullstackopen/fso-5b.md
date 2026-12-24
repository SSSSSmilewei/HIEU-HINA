> 来源：Full Stack Open 官方英文教材（© University of Helsinki，CC BY-NC-SA 3.0）。中文为海纳协会机器辅助翻译的非官方译文，仅抽查校对，按同一协议共享，仅供非商业学习；版权归原作者所有。

本节使用 React 19 编写，本章介绍的一些 React 特性在旧版本上无法使用。课程前面的部分用的是 React 18，所以请确认你的项目现在安装的是 React 19。

可以检查 <i>package.json</i> 文件，确认使用的是 19 版的 <i>react</i> 和 <i>react-dom</i> 库：

```json
{
  // ...
  "dependencies": {
    "axios": "^1.9.0",
    "react": "^19.1.0", // highlight-line
    "react-dom": "^19.1.0" // highlight-line
  },
  // ...
}
```

另外执行 _npm install_ 命令，它会按 <i>package.json</i> 文件安装依赖。比如你是在课程早些时候克隆的示例仓库，那时用的还是旧版 React，就有必要这样做。

### 仅在需要时显示登录表单

我们修改应用，让登录表单默认不显示：

![浏览器默认只显示 log in 按钮](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/5/10e.png)

用户按下 <i>login</i> 按钮时，登录表单才出现：

![用户在登录界面准备按 cancel](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/5/11e.png)

用户点击 <i>cancel</i> 按钮可以关闭登录表单。

先把登录表单提取成独立的组件：

```js
const LoginForm = ({
   handleSubmit,
   handleUsernameChange,
   handlePasswordChange,
   username,
   password
  }) => {
  return (
    <div>
      <h2>Login</h2>

      <form onSubmit={handleSubmit}>
        <div>
          username
          <input
            value={username}
            onChange={handleUsernameChange}
          />
        </div>
        <div>
          password
          <input
            type="password"
            value={password}
            onChange={handlePasswordChange}
          />
      </div>
        <button type="submit">login</button>
      </form>
    </div>
  )
}

export default LoginForm
```

state 以及与它相关的所有函数都定义在组件外部，作为 props 传给组件。

注意，props 是通过<i>解构</i>赋给变量的，也就是说，原本要这样写：

```js
const LoginForm = (props) => {
  return (
    <div>
      <h2>Login</h2>
      <form onSubmit={props.handleSubmit}>
        <div>
          username
          <input
            value={props.username}
            onChange={props.handleChange}
            name="username"
          />
        </div>
        // ...
        <button type="submit">login</button>
      </form>
    </div>
  )
}
```

通过 _props.handleSubmit_ 之类的方式访问 _props_ 对象的属性；而现在这些属性直接赋给了各自的变量。

实现这个功能的一种快捷方式是把 <i>App</i> 组件的 _loginForm_ 函数改成这样：

```js
const App = () => {
  const [loginVisible, setLoginVisible] = useState(false) // highlight-line

  // ...

  const loginForm = () => {
    const hideWhenVisible = { display: loginVisible ? 'none' : '' }
    const showWhenVisible = { display: loginVisible ? '' : 'none' }

    return (
      <div>
        <div style={hideWhenVisible}>
          <button onClick={() => setLoginVisible(true)}>log in</button>
        </div>
        <div style={showWhenVisible}>
          <LoginForm
            username={username}
            password={password}
            handleUsernameChange={({ target }) => setUsername(target.value)}
            handlePasswordChange={({ target }) => setPassword(target.value)}
            handleSubmit={handleLogin}
          />
          <button onClick={() => setLoginVisible(false)}>cancel</button>
        </div>
      </div>
    )
  }

  // ...
}
```

<i>App</i> 组件的 state 现在包含一个布尔值 <i>loginVisible</i>，它决定是否向用户显示登录表单。

_loginVisible_ 的值由两个按钮切换。两个按钮的事件处理函数都直接定义在组件中：

```js
<button onClick={() => setLoginVisible(true)}>log in</button>

<button onClick={() => setLoginVisible(false)}>cancel</button>
```

组件的可见性通过给它一条[内联](https://fullstackopen.com/en/part2/adding_styles_to_react_app#inline-styles)样式规则来控制：如果不想显示组件，[display](https://developer.mozilla.org/en-US/docs/Web/CSS/display) 属性的值就是 <i>none</i>：

```js
const hideWhenVisible = { display: loginVisible ? 'none' : '' }
const showWhenVisible = { display: loginVisible ? '' : 'none' }

<div style={hideWhenVisible}>
  // button
</div>

<div style={showWhenVisible}>
  // button
</div>
```

我们又一次用到了「问号」三元运算符。如果 _loginVisible_ 是 <i>true</i>，组件的 CSS 规则就是：

```css
display: 'none';
```

如果 _loginVisible_ 是 <i>false</i>，<i>display</i> 就不会得到任何与组件可见性相关的值。

### 组件的子元素，即 props.children

与登录表单可见性管理相关的代码可以看作一个独立的逻辑实体，因此最好把它从 <i>App</i> 组件中提取成单独的组件。

我们的目标是实现一个新的 <i>Togglable</i> 组件，可以这样使用：

```js
<Togglable buttonLabel='login'>
  <LoginForm
    username={username}
    password={password}
    handleUsernameChange={({ target }) => setUsername(target.value)}
    handlePasswordChange={({ target }) => setPassword(target.value)}
    handleSubmit={handleLogin}
  />
</Togglable>
```

这个组件的用法和之前的组件略有不同。它有开始标签和结束标签，把一个 <i>LoginForm</i> 组件包在中间。用 React 的术语说，<i>LoginForm</i> 是 <i>Togglable</i> 的子组件。

<i>Togglable</i> 的开始和结束标签之间可以放任意的 React 元素，例如这样：

```js
<Togglable buttonLabel="reveal">
  <p>this line is at start hidden</p>
  <p>also this is hidden</p>
</Togglable>
```

<i>Togglable</i> 组件的代码如下：

```js
import { useState } from 'react'

const Togglable = (props) => {
  const [visible, setVisible] = useState(false)

  const hideWhenVisible = { display: visible ? 'none' : '' }
  const showWhenVisible = { display: visible ? '' : 'none' }

  const toggleVisibility = () => {
    setVisible(!visible)
  }

  return (
    <div>
      <div style={hideWhenVisible}>
        <button onClick={toggleVisibility}>{props.buttonLabel}</button>
      </div>
      <div style={showWhenVisible}>
        {props.children}
        <button onClick={toggleVisibility}>cancel</button>
      </div>
    </div>
  )
}

export default Togglable
```

代码中新鲜有趣的部分是 [props.children](https://react.dev/learn/passing-props-to-a-component#passing-jsx-as-children)，它用来引用组件的子组件。子组件就是我们在组件开始标签和结束标签之间定义的 React 元素。

这一次，子元素是在渲染组件自身的代码里渲染的：

```js
<div style={showWhenVisible}>
  {props.children}
  <button onClick={toggleVisibility}>cancel</button>
</div>
```

与之前见过的「普通」props 不同，<i>children</i> 由 React 自动添加，并且总是存在。如果组件用自闭合标签 _/>_ 定义，像这样：

```js
<Note
  key={note.id}
  note={note}
  toggleImportance={() => toggleImportanceOf(note.id)}
/>
```

那么 <i>props.children</i> 就是一个空数组。

<i>Togglable</i> 组件是可复用的，我们可以用它给创建新笔记的表单也加上类似的显示切换功能。

在此之前，先把创建笔记的表单提取成一个组件：

```js
const NoteForm = ({ onSubmit, handleChange, value}) => {
  return (
    <div>
      <h2>Create a new note</h2>

      <form onSubmit={onSubmit}>
        <input
          value={value}
          onChange={handleChange}
        />
        <button type="submit">save</button>
      </form>
    </div>
  )
}
```

接着把表单组件定义在 <i>Togglable</i> 组件内部：

```js
<Togglable buttonLabel="new note">
  <NoteForm
    onSubmit={addNote}
    value={newNote}
    handleChange={handleNoteChange}
  />
</Togglable>
```

当前应用的完整代码可以在[这个 GitHub 仓库](https://github.com/fullstack-hy2020/part2-notes-frontend/tree/part5-4)的 <i>part5-4</i> 分支中找到。

### 表单的状态

应用的状态目前在 _App_ 组件里。

关于状态应当放在哪里，React 文档是[这样说的](https://react.dev/learn/sharing-state-between-components)：

<i>有时，你希望两个组件的状态始终一起变化。要做到这一点，可以把状态从两个组件中移除，移到离它们最近的共同父组件里，再通过 props 传给它们。这称为状态提升（lifting state up），是你写 React 代码时最常做的事情之一。</i>

想想表单的状态，例如一条新笔记在创建之前的内容，_App_ 组件其实完全用不到它。完全可以把表单的状态移到相应的组件里。

创建新笔记的组件改成这样：

```js
import { useState } from 'react'

const NoteForm = ({ createNote }) => {
  const [newNote, setNewNote] = useState('')

  const addNote = (event) => {
    event.preventDefault()
    createNote({
      content: newNote,
      important: true
    })

    setNewNote('')
  }

  return (
    <div>
      <h2>Create a new note</h2>

      <form onSubmit={addNote}>
        <input
          value={newNote}
          onChange={event => setNewNote(event.target.value)}
        />
        <button type="submit">save</button>
      </form>
    </div>
  )
}

export default NoteForm
```

**注意**：同时我们改变了应用的行为，让新笔记默认是重要的，也就是字段 <i>important</i> 取值 <i>true</i>。

状态变量 <i>newNote</i> 和负责修改它的事件处理函数，已经从 _App_ 组件移到了负责笔记表单的组件中。

只剩下一个 prop，即 _createNote_ 函数，创建新笔记时表单会调用它。

去掉了 <i>newNote</i> state 及其事件处理函数之后，_App_ 组件变简单了。用于创建新笔记的 _addNote_ 函数以新笔记作为参数，它是我们传给表单的唯一 prop：

```js
const App = () => {
  // ...
  const addNote = (noteObject) => { // highlight-line
    noteService
      .create(noteObject)
      .then(returnedNote => {
        setNotes(notes.concat(returnedNote))
      })
  }
  // ...
  const noteForm = () => (
    <Togglable buttonLabel='new note'>
      <NoteForm createNote={addNote} />
    </Togglable>
  )

  // ...
}
```

登录表单也可以照样处理，不过这留作选做练习。

应用代码可以在 [GitHub](https://github.com/fullstack-hy2020/part2-notes-frontend/tree/part5-5) 的 <i>part5-5</i> 分支中找到。

### 用 ref 引用组件

目前的实现相当不错，但还有一处可以改进。

创建新笔记之后，隐藏新建笔记表单是合理的。现在表单会一直显示着。隐藏它有个小问题：可见性是由 <i>Togglable</i> 组件内部的状态变量 <i>visible</i> 控制的。

一种办法是把对 Togglable 组件状态的控制移到组件外部。但我们现在不打算这么做，因为我们希望组件自己负责自己的状态。所以得另想办法，找一个能从外部改变组件状态的机制。

从组件外部访问组件内函数有几种实现方式，我们使用 React 的 [ref](https://react.dev/learn/referencing-values-with-refs) 机制，它提供对组件的引用。

对 <i>App</i> 组件做如下修改：

```js
import { useState, useEffect, useRef } from 'react' // highlight-line

const App = () => {
  // ...
  const noteFormRef = useRef() // highlight-line

  const noteForm = () => (
    <Togglable buttonLabel='new note' ref={noteFormRef}>  // highlight-line
      <NoteForm createNote={addNote} />
    </Togglable>
  )

  // ...
}
```

[useRef](https://react.dev/reference/react/useRef) hook 用来创建一个引用 <i>noteFormRef</i>，它被赋给包含新建笔记表单的 <i>Togglable</i> 组件。<i>noteFormRef</i> 变量就充当对该组件的引用。这个 hook 保证在组件多次重新渲染之间保持同一个引用（ref）。

<i>Togglable</i> 组件也做如下修改：

```js
import { useState, useImperativeHandle } from 'react' // highlight-line

const Togglable = (props) => { // highlight-line
  const [visible, setVisible] = useState(false)

  const hideWhenVisible = { display: visible ? 'none' : '' }
  const showWhenVisible = { display: visible ? '' : 'none' }

  const toggleVisibility = () => {
    setVisible(!visible)
  }

// highlight-start
  useImperativeHandle(props.ref, () => {
    return { toggleVisibility }
  })
// highlight-end

  return (
    <div>
      <div style={hideWhenVisible}>
        <button onClick={toggleVisibility}>{props.buttonLabel}</button>
      </div>
      <div style={showWhenVisible}>
        {props.children}
        <button onClick={toggleVisibility}>cancel</button>
      </div>
    </div>
  )
}

export default Togglable
```

组件使用 [useImperativeHandle](https://react.dev/reference/react/useImperativeHandle) hook，让它的 <i>toggleVisibility</i> 函数可以在组件外部使用。

现在，创建新笔记后调用 <i>noteFormRef.current.toggleVisibility()</i> 就能隐藏表单了：

```js
const App = () => {
  // ...
  const addNote = (noteObject) => {
    noteFormRef.current.toggleVisibility() // highlight-line
    noteService
      .create(noteObject)
      .then(returnedNote => {     
        setNotes(notes.concat(returnedNote))
      })
  }
  // ...
}
```

回顾一下：[useImperativeHandle](https://react.dev/reference/react/useImperativeHandle) 函数是一个 React hook，用来在组件中定义可以从组件外部调用的函数。

这个技巧能用来改变组件的状态，但看起来有点别扭。用「旧 React」的类组件，可以用稍微更干净的代码实现同样功能。我们会在教材第 7 部分看看这些类组件。到目前为止，这是唯一一处用 React hooks 写出来的代码不如类组件干净的情况。

除了访问 React 组件之外，ref 还有[其他用途](https://react.dev/learn/manipulating-the-dom-with-refs)。

当前应用的完整代码可以在[这个 GitHub 仓库](https://github.com/fullstack-hy2020/part2-notes-frontend/tree/part5-6)的 <i>part5-6</i> 分支中找到。

### 关于组件的一点说明

当我们在 React 中定义一个组件：

```js
const Togglable = () => ...
  // ...
}
```

并这样使用它时：

```js
<div>
  <Togglable buttonLabel="1" ref={togglable1}>
    first
  </Togglable>

  <Togglable buttonLabel="2" ref={togglable2}>
    second
  </Togglable>

  <Togglable buttonLabel="3" ref={togglable3}>
    third
  </Togglable>
</div>
```

我们创建了<i>该组件的三个独立实例</i>，每个都有各自独立的状态：

![浏览器显示三个 togglable 组件](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/5/12e.png)

<i>ref</i> 属性用来把指向各个组件的引用分别赋给变量 <i>togglable1</i>、<i>togglable2</i> 和 <i>togglable3</i>。

### 更新版全栈开发者誓言

会动的部件越来越多。同时，在错误的地方找 bug 的可能性也在增加。所以我们需要更加有条不紊。

所以，让我们再次扩充誓言：

全栈开发<i>极其困难</i>，所以我会用尽一切手段让它变得容易一些

- 我会始终打开浏览器的开发者控制台
- 我会用浏览器开发者工具的网络标签页，确认前端和后端按我预期的方式通信
- 我会持续关注服务器的状态，确认前端发过去的数据按我预期的方式保存在那里
- 我会盯着数据库：后端是否以正确的格式保存了数据
- 我小步前进
- <i>当我怀疑前端有 bug 时，我会先确认后端按预期工作</i>
- <i>当我怀疑后端有 bug 时，我会先确认前端按预期工作</i>
- 我会写大量 _console.log_ 语句，确保自己理解代码和测试的行为，并帮助定位问题
- 如果代码不工作，我不会再写更多代码，而是开始删代码直到它能工作，或者直接回到一切正常时的状态
- 如果某个测试没通过，我会确认被测功能在应用中确实正常工作
- 在课程 Discord 频道或别处求助时，我会把问题表述清楚，参见[这里](https://fullstackopen.com/en/part0/general_info#how-to-get-help-in-discord)了解如何求助

<div class="tasks">

### 练习 5.5.-5.11.

#### 5.5 博客列表前端，第 5 步

修改创建博客文章的表单，让它只在需要时显示。功能类似[本部分前面的教材](https://fullstackopen.com/en/part5/props_children_and_component_refs#displaying-the-login-form-only-when-appropriate)所展示的。如果愿意，可以使用第 5 部分定义的 <i>Togglable</i> 组件。

默认情况下表单不可见

![浏览器显示新建按钮，没有表单](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/5/13ae.png)

点击按钮 <i>create new blog</i> 后表单展开

![浏览器显示带 create new 的表单](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/5/13be.png)

创建新博客后或按下 <i>cancel</i> 按钮后，表单再次隐藏。

#### 5.6 博客列表前端，第 6 步

把创建新博客的表单拆成独立组件（如果还没拆的话），并把创建新博客所需的全部状态移到这个组件中。

该组件的工作方式必须和本部分[教材](https://fullstackopen.com/en/part5/props_children_and_component_refs#state-of-the-forms)中的 <i>NoteForm</i> 组件一样。

#### 5.7 博客列表前端，第 7 步

给每篇博客添加一个按钮，控制是否显示该博客的全部详情。

点击按钮后展开博客的完整详情。

![浏览器显示一篇博客的完整详情，其他只有 view 按钮](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/5/13ea.png)

再次点击按钮时详情隐藏。

现阶段 <i>like</i> 按钮不需要有任何作用。

图中的应用加了一点额外的 CSS 来改善外观。

按第 2 部分展示的方法，用[内联](https://fullstackopen.com/en/part2/adding_styles_to_react_app#inline-styles)样式很容易给应用添加样式：

```js
const Blog = ({ blog }) => {
  const blogStyle = {
    paddingTop: 10,
    paddingLeft: 2,
    border: 'solid',
    borderWidth: 1,
    marginBottom: 5
  }

  return (
    <div style={blogStyle}> // highlight-line
      <div>
        {blog.title} {blog.author}
      </div>
      // ...
  </div>
)}
```

**注意**：虽然这里实现的功能和 <i>Togglable</i> 组件提供的功能几乎一样，但不能直接用它来实现所需行为。最简单的办法是给博客组件添加一个状态，控制是否显示详情。

#### 5.8：博客列表前端，第 8 步

实现点赞按钮的功能。通过向后端中该博客文章的唯一地址发送 HTTP _PUT_ 请求来增加点赞数。

由于后端操作会替换整篇博客文章，你必须在请求体中发送它的全部字段。如果想给下面这篇博客点一个赞：

```js
{
  _id: "5a43fde2cbd20b12a2c34e91",
  user: {
    _id: "5a43e6b6c37f3d065eaaa581",
    username: "mluukkai",
    name: "Matti Luukkainen"
  },
  likes: 0,
  author: "Joel Spolsky",
  title: "The Joel Test: 12 Steps to Better Code",
  url: "https://www.joelonsoftware.com/2000/08/09/the-joel-test-12-steps-to-better-code/"
},
```

就需要向地址 <i>/api/blogs/5a43fde2cbd20b12a2c34e91</i> 发送 HTTP PUT 请求，请求数据如下：

```js
{
  user: "5a43e6b6c37f3d065eaaa581",
  likes: 1,
  author: "Joel Spolsky",
  title: "The Joel Test: 12 Steps to Better Code",
  url: "https://www.joelonsoftware.com/2000/08/09/the-joel-test-12-steps-to-better-code/"
}
```

后端也要相应更新，以处理用户引用。

#### 5.9：博客列表前端，第 9 步

我们发现有点不对劲。在应用中给博客点赞后，详情里不再显示添加该博客的用户名：

![浏览器中点赞按钮下方缺少姓名](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/5/59put.png)

刷新浏览器后，这个人的信息又显示出来了。这是不能接受的，找出问题所在并做必要的修正。

当然，也可能你一开始就做对了，你的代码里没有这个问题。那样的话可以直接往下走。

#### 5.10：博客列表前端，第 10 步

修改应用，按 <i>likes</i> 数量对博客文章排序。排序可以用数组的 [sort](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference/Global_Objects/Array/sort) 方法完成。

#### 5.11：博客列表前端，第 11 步

添加一个删除博客文章的新按钮，同时在前端实现删除博客文章的逻辑。

你的应用可以是这个样子：

![浏览器中删除博客的确认框](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/5/14ea.png)

删除博客文章的确认对话框用 [window.confirm](https://developer.mozilla.org/en-US/docs/Web/API/Window/confirm) 函数很容易实现。

只有当博客文章是该用户添加的时，才显示删除按钮。

</div>

### ESlint

第 3 部分我们在后端配置了代码风格工具 [ESlint](https://fullstackopen.com/en/part3/validation_and_es_lint#lint)。现在也在前端用上它。

Vite 默认已在项目中装好了 ESlint，我们只需要在 <i>eslint.config.js</i> 文件中定义想要的配置。

创建一个 <i>eslint.config.js</i> 文件，内容如下：

```js
import js from '@eslint/js'
import globals from 'globals'
import reactHooks from 'eslint-plugin-react-hooks'
import reactRefresh from 'eslint-plugin-react-refresh'

export default [
  { ignores: ['dist'] },
  {
    files: ['**/*.{js,jsx}'],
    languageOptions: {
      ecmaVersion: 2020,
      globals: globals.browser,
      parserOptions: {
        ecmaVersion: 'latest',
        ecmaFeatures: { jsx: true },
        sourceType: 'module'
      }
    },
    plugins: {
      'react-hooks': reactHooks,
      'react-refresh': reactRefresh
    },
    rules: {
      ...js.configs.recommended.rules,
      ...reactHooks.configs.recommended.rules,
      'no-unused-vars': ['error', { varsIgnorePattern: '^[A-Z_]' }],
      'react-refresh/only-export-components': [
        'warn',
        { allowConstantExport: true }
      // highlight-start
      ],
      indent: ['error', 2],
      'linebreak-style': ['error', 'unix'],
      quotes: ['error', 'single'],
      semi: ['error', 'never'],
      eqeqeq: 'error',
      'no-trailing-spaces': 'error',
      'object-curly-spacing': ['error', 'always'],
      'arrow-spacing': ['error', { before: true, after: true }],
      'no-console': 'off'
      //highlight-end
    }
  }
]
```

注意：如果你在 Visual Studio Code 中配合 ESLint 插件使用，可能需要添加一条工作区设置才能生效。如果看到 <i>Failed to load plugin react: Cannot find module 'eslint-plugin-react'</i>，就需要额外配置。在 settings.json 中添加下面这行可能有帮助：

```js
"eslint.workingDirectories": [{ "mode": "auto" }]
```

更多信息见[这里](https://github.com/microsoft/vscode-eslint/issues/880#issuecomment-578052807)。

和往常一样，可以在命令行中用下面的命令做代码检查

```bash
npm run lint
```

也可以用编辑器的 Eslint 插件。

当前应用的完整代码可以在[这个 GitHub 仓库](https://github.com/fullstack-hy2020/part2-notes-frontend/tree/part5-7)的 <i>part5-7</i> 分支中找到。

<div class="tasks">

### 练习 5.12.

#### 5.12：博客列表前端，第 12 步

给项目添加 ESlint，按你的喜好定义配置。修复所有代码检查错误。

Vite 默认已在项目中装好了 ESlint，你只需要在 <i>eslint.config.js</i> 文件中定义想要的配置。

</div>
