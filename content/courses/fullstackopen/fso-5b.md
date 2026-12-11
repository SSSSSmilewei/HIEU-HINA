> 本页是 Full Stack Open 官方教材（© University of Helsinki，CC BY-NC-SA 3.0）对应章节的官方中文翻译，按原样收录，仅供本校内部非商业学习交流；右侧/下方英文为同一章节的官方英文原文。

### Displaying the login form only when appropriate

让我们修改应用，使其默认不显示登录表单。

![](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/5/10e.png)

当用户按下<i>login</i>按钮时，登录表单就会出现。

![](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/5/11e.png)

用户可以通过点击<i>取消</i>按钮来关闭登录表格。

我们先把登录表单提取到它自己的组件中。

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

状态和所有与之相关的功能都是在组件之外定义的，并作为prop传递给组件。

注意，props是通过<i>destructuring</i>分配给变量的，这意味着不用再写。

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

通过例如_props.handleSubmit_来访问_props_对象的属性，而是直接将属性分配给它们自己的变量。

实现该功能的一个快速方法是像这样改变<i>App</i>组件的_loginForm_函数。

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

<i>App</i>组件的状态现在包含布尔值<i>loginVisible</i>，它定义了登录表单是否应该显示给用户。

loginVisible的值是通过两个按钮来切换的。这两个按钮的事件处理程序都直接定义在组件中。

```js
<button onClick={() => setLoginVisible(true)}>log in</button>

<button onClick={() => setLoginVisible(false)}>cancel</button>
```

组件的可见性是通过给组件一个[inline](https://fullstackopen.com/en/part2/adding_styles_to_react_app#inline-styles)样式规则来定义的，其中[display](https://developer.mozilla.org/en-US/docs/Web/CSS/display)属性的值是<i>none</i>如果我们不希望组件被显示。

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

我们又一次使用了 "问号 "三元运算符。如果_loginVisible_是<i>true</i>，那么该组件的CSS规则将是。

```css
display: 'none';
```

如果_loginVisible_是<i>false</i>，那么<i>display</i>将不会收到与该组件的可见性有关的任何值。

### The components children, aka. props.children

与管理登录表单的可见性有关的代码可以被认为是它自己的逻辑实体，由于这个原因，最好把它从<i>App</i>组件中提取到它自己的独立组件中。

我们的目标是实现一个新的<i>Togglable</i>组件，可以按以下方式使用。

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

该组件的使用方式与我们以前的组件略有不同。该组件有开头和结尾标签，围绕着一个<i>LoginForm</i>组件。在React术语中，<i>LoginForm</i>是<i>Togglable</i>的一个子组件。

我们可以在<i>Togglable</i>的开头和结尾标签之间添加任何我们想要的React元素，比如说这样。

```js
<Togglable buttonLabel="reveal">
  <p>this line is at start hidden</p>
  <p>also this is hidden</p>
</Togglable>
```

<i>Togglable</i>组件的代码如下所示。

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

代码中新的和有趣的部分是[props.children](https://reactjs.org/docs/glossary.html#propschildren)，那是用来引用组件的子组件。子组件是我们在组件的打开和关闭标签之间定义的React元素。

这一次，子组件是在用于渲染组件本身的代码中被渲染出来的。

```js
<div style={showWhenVisible}>
  {props.children}
  <button onClick={toggleVisibility}>cancel</button>
</div>
```

与我们之前看到的 "普通 "prop不同，<i>children</i>是由React自动添加的，并且一直存在。如果一个组件被定义了一个自动关闭的_/>_标签，像这样。

```js
<Note
  key={note.id}
  note={note}
  toggleImportance={() => toggleImportanceOf(note.id)}
/>
```

那么<i>props.children</i>就是一个空数组。

<i>Togglable</i>组件是可重复使用的，我们可以用它来给用于创建新笔记的表单添加类似的可见性切换功能。

在我们这样做之前，让我们把创建笔记的表单提取到自己的组件中。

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

接下来让我们在一个<i>Togglable</i>组件中定义这个表单组件。

```js
<Togglable buttonLabel="new note">
  <NoteForm
    onSubmit={addNote}
    value={newNote}
    handleChange={handleNoteChange}
  />
</Togglable>
```

你可以在[这个github仓库](https://github.com/fullstack-hy2020/part2-notes/tree/part5-4)的<i>part5-4</i>分支中找到我们当前应用的全部代码。

### State of the forms

目前应用的状态在_App_组件中。

React 文档对放置状态的位置进行了[如下](https://zh-hans.react.dev/learn/sharing-state-between-components)说明：

> <i>有时，您希望两个组件的状态始终一起更改。要做到这一点，请从它们中删除状态，将其移动到它们最近的公共父级，然后通过 props 将其传递给它们。这被称为提升状态，这是你编写 React 代码时最常做的事情之一。</i>

如果我们考虑到表单的状态，例如一个新的笔记在创建之前的内容，_App_组件实际上并不需要它。

我们也可以把表单的状态移到相应的组件上。

一个笔记的组件是这样变化的：

```js
import { useState } from 'react'

const NoteForm = ({ createNote }) => {
  const [newNote, setNewNote] = useState('')

  const handleChange = (event) => {
    setNewNote(event.target.value)
  }

  const addNote = (event) => {
    event.preventDefault()
    createNote({
      content: newNote,
      important: Math.random() > 0.5,
    })

    setNewNote('')
  }

  return (
    <div>
      <h2>Create a new note</h2>

      <form onSubmit={addNote}>
        <input
          value={newNote}
          onChange={handleChange}
        />
        <button type="submit">save</button>
      </form>
    </div>
  )
}

export default NoteForm
```

**注意** 同时，我们改变了应用的行为，使得新的笔记默认为重要，也就是说，<i>important</i> 字段获得的值为 <i>true</i>。

<i>newNote</i> 状态变量和负责改变它的事件处理器已经从 _App_ 组件移动到负责笔记表单的组件。

现在只剩下一个 prop，即 _createNote_ 函数，当创建新的笔记时，表单会调用它。

_App_ 组件现在变得更简单，因为我们已经摆脱了 <i>newNote</i> 状态和它的事件处理器。
创建新笔记的 _addNote_ 函数接收一个新的笔记作为参数，函数是我们发送给表单的唯一 prop：

```js
const App = () => {
  // ...
  const addNote = (noteObject) => {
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

我们可以对登录表单做同样的事情，但我们将把这留作可选的练习。

应用程序代码可以在 [GitHub](https://github.com/fullstack-hy2020/part2-notes-frontend/tree/part5-5) 上找到，分支为 <i>part5-5</i>。

### References to components with ref

我们目前的实现相当不错，但它有一个可以改进的方面。

创建新的笔记后，隐藏新的笔记表单是有意义的。目前，表单仍然可见。隐藏表单有一个小问题。可见性是由 <i>Togglable</i> 组件内部的 <i>visible</i> 状态变量控制的。

解决这个问题的一个办法是将 Togglable 组件的状态控制移出组件。然而，我们现在不会这样做，因为我们希望组件负责自己的状态。所以我们必须找到另一种解决方案，并找到一种机制来从外部改变组件的状态。

有几种不同的方法可以实现从组件外部访问组件的函数，但让我们使用 React 的 [ref](https://react.dev/learn/referencing-values-with-refs) 机制，它提供了对组件的引用。

让我们对<i>App</i>组件做如下修改。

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

[useRef](https://reactjs.org/docs/hooks-reference.html#useref) 钩子被用来创建一个<i>noteFormRef</i>参考，它被分配给包含创建笔记表单的<i>Togglable</i>组件。<i>noteFormRef</i>变量作为该组件的引用。这个钩子确保了在组件的重新渲染过程中保持相同的引用（ref）。

我们还对<i>Togglable</i>组件做了如下修改。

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

该组件使用[useImperativeHandle](https://reactjs.org/docs/hooks-reference.html#useimperativehandle)钩子来使它的<i>toggleVisibility</i>函数在组件之外可用。

我们现在可以在创建一个新的笔记后，通过调用<i>noteFormRef.current.toggleVisibility()</i>来隐藏这个表单。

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

回顾一下，[useImperativeHandle](https://reactjs.org/docs/hooks-reference.html#useimperativehandle)函数是一个React钩子，用于在组件中定义可以从组件外部调用的函数。

这个技巧对于改变组件的状态是有效的，但它看起来有点不爽。我们可以使用 "老式React "基于类的组件，用稍微干净的代码完成同样的功能。我们将在教材的第7章节看一下这些类组件。到目前为止，这是唯一一种使用React钩子导致的代码不比使用类组件干净的情况。

除了访问React组件，还有[其他用例](https://reactjs.org/docs/refs-and-the-dom.html)的参考文献。

你可以在[这个github仓库](https://github.com/fullstack-hy2020/part2-notes/tree/part5-6)的<i>part5-6</i>分支中找到我们当前应用的全部代码。

### One point about components

当我们在React中定义一个组件。

```js
const Togglable = () => ...
  // ...
}
```

然后像这样使用它。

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

我们创建了<i>该组件的三个独立实例</i>，它们都有自己的独立状态。

![](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/5/12e.png)

<i>ref</i>属性用于为变量<i>togglable1</i>、<i>togglable2</i>和<i>togglable3</i>中的每个组件分配一个引用。

### 更新后的全栈开发者誓言

需要协调的部件数量在增加，与此同时，「在一个错误的地方找 bug」这种情况出现的概率也在上升。所以我们要更加系统化。

所以我们应当再一次扩展我们的誓言：

全栈开发<i>极其困难</i>，因此我要使用一切可能的手段让它变得简单

- 我会始终让浏览器的开发者控制台保持打开
- 我会使用浏览器开发者工具的网络标签页，确保前端和后端按照我的预期进行通信
- 我会时刻关注服务器的状态，确保前端发送的数据按照我的预期被保存
- 我会时刻关注数据库：后端是否以正确的格式把数据保存在那里
- 我会以小步前进
- <i>当我怀疑前端有 bug 时，我会先确认后端工作正常</i>
- <i>当我怀疑后端有 bug 时，我会先确认前端工作正常</i>
- 我会写很多 _console.log_ 语句，确保我理解代码和测试的行为，并帮助定位问题
- 如果我的代码不能工作，我不会继续写更多代码，而是开始删代码，直到它能工作，或者回退到一切正常的那个状态
- 如果某个测试没有通过，我会先确认被测试的功能在应用中工作正常
- 当我在课程 Discord 频道或其他地方寻求帮助时，我会好好组织我的问题，参见[这里](https://fullstackopen.com/en/part0/general_info#how-to-get-help-in-discord)

<div class="tasks">

### Exercises 5.5.-5.11.

#### 5.5 Blog list frontend, step5

改变创建博客文章的表格，使其只在适当的时候显示。使用类似于[在本章节教材的前面](https://fullstackopen.com/en/part5/props_children_and_proptypes#displaying-the-login-form-only-when-appropriate)所示的功能。如果你想这样做，你可以使用第五章节中定义的<i>Togglable</i>组件。

默认情况下，表单是不可见的

![](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/5/13ae.png)

当点击<i>创建新博客</i>按钮时，它就会展开。

![](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/5/13be.png)

当一个新的博客被创建或点击取消按钮后时，该表单就会关闭。

#### 5.6 Blog list frontend, step6

把创建新博客的表单分离到它自己的组件中（如果你还没有这样做的话），并把创建新博客所需的所有状态移到这个组件中。

该组件必须像本章节的[材料](https://fullstackopen.com/en/part5/props_children_and_proptypes)中的<i>NoteForm</i>组件那样工作。

#### 5.7* Blog list frontend, step7

让我们为每个博客添加一个按钮，它可以控制是否显示关于博客的所有细节。

当按钮被点击时，博客的全部细节就会打开。

![](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/5/13ea.png)

当再次点击按钮时，细节就会隐藏。

此时，<i>喜欢</i>按钮不需要做任何事情。

图中所示的应用有一点额外的CSS来改善其外观。

如第二章节所示，使用[inline](https://fullstackopen.com/en/part2/adding_styles_to_react_app#inline-styles)样式很容易为应用添加样式。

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

**NB:**尽管这部分实现的功能与<i>Togglable</i>组件提供的功能几乎相同，但不能直接使用该组件来实现所需的行为。最简单的解决方案是在博文中加入控制博文显示形式的状态。

#### 5.8: Blog list frontend, step8

实现喜欢按钮的功能。通过向后端的博文的唯一地址发出HTTP _PUT_请求来增加赞。

由于后端操作取代了整个博文，你必须在请求体中发送其所有字段。如果你想给下面的博文添加一个喜欢。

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

你必须向地址<i>/api/blogs/5a43fde2cbd20b12a2c34e91</i>发出一个HTTP PUT请求，请求数据如下。

```js
{
  user: "5a43e6b6c37f3d065eaaa581",
  likes: 1,
  author: "Joel Spolsky",
  title: "The Joel Test: 12 Steps to Better Code",
  url: "https://www.joelonsoftware.com/2000/08/09/the-joel-test-12-steps-to-better-code/"
}
```

**最后一个警告：**如果你注意到你在同一段代码中使用async/await和_then_方法，几乎可以肯定你做错了什么。坚持使用其中一个，而不要同时使用两个，"以防万一"。

#### 5.9: Blog List Frontend, step 9

我们注意到有些地方出问题了。当在应用中喜欢一篇博客时，添加该博客的用户的名字并未显示在其详细信息中：

![浏览器显示在喜欢按钮下方缺少名字](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/5/59put.png)

当浏览器刷新时，人物的信息就显示出来了。这是不可接受的，找出问题所在并做出必要的修正。

当然，也有可能你已经做得一切都正确，问题并没有出现在你的代码中。在那种情况下，你可以继续前进。

#### 5.10: Blog List Frontend, step 10

修改应用程序，按照 <i>likes</i> 的数量对博客帖子进行排序。排序可以使用数组的 [sort](https://developer.mozilla.org/zh-CN/docs/Web/JavaScript/Reference/Global_Objects/Array/sort) 方法。

#### 5.11: Blog List Frontend, step 11

添加一个新的按钮用于删除博客帖子。同时，在前端实现删除博客帖子的逻辑。

你的应用程序可能看起来像这样：

![博客移除确认的浏览器](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/5/14ea.png)

使用 [window.confirm](https://developer.mozilla.org/zh-CN/docs/Web/API/Window/confirm) 函数，实现删除博客帖子的确认对话框非常简单。

只有当博客帖子是由用户添加的时候，才显示删除博客帖子的按钮。

</div>

### ESlint

在第三章节，我们将[ESlint](https://fullstackopen.com/zh/part3/es_lint与代码检查#lint)代码风格工具配置到后端。让我们把ESlint也用在前端。

Vite 默认将 ESlint 安装到项目中，所以我们剩下要做的就是在 <i>eslint.config.js</i> 文件中定义我们想要的配置。

让我们创建一个包含以下内容的 <i>eslint.config.js</i> 文件：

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

注意：如果你在 Visual Studio Code 里使用 ESLint 插件，你可能需要修改一些工作区设置。如果你看到 <i>Failed to load plugin react: Cannot find module 'eslint-plugin-react'</i>，那么你需要添加额外的配置。把下一行到添加到 setting.json 中可能会有帮助：

```js
"eslint.workingDirectories": [{ "mode": "auto" }]
```

更多信息见[这里](https://github.com/microsoft/vscode-eslint/issues/880#issuecomment-578052807)。

通常来说，为了运行 lint，你既可以使用命令行的命令

```bash
npm run lint
```

也可以使用编辑器的 ESlint 插件。

你可以在[这个github仓库](https://github.com/fullstack-hy2020/part2-notes/tree/part5-7)的<i>part5-7</i>分支中找到我们当前应用的全部代码。

<div class="tasks">

### Exercise 5.12.

#### 5.12: Blog List Frontend, step 12

将 ESlint 添加到项目中。根据你的喜好定义配置。然后修复所有的 linter 错误。

Vite 已经默认在项目中安装了 ESlint，所以你需要做的就是在 <i>eslint.config.js</i> 文件中定义你想要的配置。

</div>
