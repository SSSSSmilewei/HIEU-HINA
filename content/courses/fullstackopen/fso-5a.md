> 来源：Full Stack Open 官方英文教材（© University of Helsinki，CC BY-NC-SA 3.0）。中文为海纳协会机器辅助翻译的非官方译文，仅抽查校对，按同一协议共享，仅供非商业学习；版权归原作者所有。

前两部分我们主要关注后端。我们在[第 2 部分](https://fullstackopen.com/en/part2)开发的前端，还不支持第 4 部分在后端实现的用户管理。

目前前端能显示已有笔记，也能让用户把笔记在「重要」和「不重要」之间切换。但由于第 4 部分对后端的改动，现在无法添加新笔记了：后端要求新笔记必须附带一个验证用户身份的 token。

现在我们在前端实现所需用户管理功能的一部分。先从用户登录开始。在整个这一部分中，我们假定不会从前端添加新用户。

### 添加登录表单

页面顶部现在加上了一个登录表单：

![浏览器显示笔记应用的用户登录界面](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/5/1new.png)

<i>App</i> 组件的代码现在是这样：

```js
const App = () => {
  const [notes, setNotes] = useState([]) 
  const [newNote, setNewNote] = useState('')
  const [showAll, setShowAll] = useState(true)
  const [errorMessage, setErrorMessage] = useState(null)
  // highlight-start
  const [username, setUsername] = useState('') 
  const [password, setPassword] = useState('') 
// highlight-end

  useEffect(() => {
    noteService
      .getAll().then(initialNotes => {
        setNotes(initialNotes)
      })
  }, [])

  // ...

// highlight-start
  const handleLogin = (event) => {
    event.preventDefault()
    console.log('logging in with', username, password)
  }
  // highlight-end

  return (
    <div>
      <h1>Notes</h1>
      <Notification message={errorMessage} />
      
      // highlight-start
      <h2>Login</h2>
      <form onSubmit={handleLogin}>
        <div>
          <label>
            username
            <input
              type="text"
              value={username}
              onChange={({ target }) => setUsername(target.value)}
            />
          </label>
        </div>
        <div>
          <label>
            password
            <input
              type="password"
              value={password}
              onChange={({ target }) => setPassword(target.value)}
            />
          </label>
        </div>
        <button type="submit">login</button>
      </form>
    // highlight-end

      // ...
    </div>
  )
}

export default App
```

当前应用代码可以在 [GitHub](https://github.com/fullstack-hy2020/part2-notes-frontend/tree/part5-1) 的 <i>part5-1</i> 分支中找到。如果你克隆了仓库，运行前端之前别忘了先执行 _npm install_。

前端如果没有连上后端，就不会显示任何笔记。你可以在第 4 部分的后端文件夹里用 _npm run dev_ 启动后端，它会运行在 3001 端口。后端运行的同时，在另一个终端窗口用 _npm run dev_ 启动前端，就能看到第 4 部分保存在 MongoDB 数据库里的笔记了。

从现在起请记住这一点。

登录表单的处理方式和[第 2 部分](https://fullstackopen.com/en/part2/forms)处理表单的方式一样。应用的 state 中有 <i>username</i> 和 <i>password</i> 两个字段，用来存放表单数据。表单字段带有事件处理函数，把字段的变化同步到 <i>App</i> 组件的 state。事件处理函数很简单：它们接收一个对象作为参数，从中解构出 <i>target</i> 字段，再把它的值保存到 state。

```js
({ target }) => setUsername(target.value)
```

负责处理表单数据的 _handleLogin_ 方法还没有实现。

### 给登录表单添加逻辑

登录是通过向服务器地址 <i>api/login</i> 发送 HTTP POST 请求完成的。我们把负责这个请求的代码单独放进一个模块，即 <i>services/login.js</i> 文件。

发 HTTP 请求时，我们用 <i>async/await</i> 语法代替 Promise 写法：

```js
import axios from 'axios'
const baseUrl = '/api/login'

const login = async credentials => {
  const response = await axios.post(baseUrl, credentials)
  return response.data
}

export default { login }
```

处理登录的方法可以这样实现：

```js
import loginService from './services/login' // highlight-line

const App = () => {
  // ...
  const [username, setUsername] = useState('') 
  const [password, setPassword] = useState('') 
// highlight-start
  const [user, setUser] = useState(null)
// highlight-end

  // ...

  const handleLogin = async event => { // highlight-line
    event.preventDefault()
    
    // highlight-start
    try {
      const user = await loginService.login({ username, password })
      setUser(user)
      setUsername('')
      setPassword('')
    } catch {
      setErrorMessage('wrong credentials')
      setTimeout(() => {
        setErrorMessage(null)
      }, 5000)
    }
    // highlight-end
  }

  // ...
}
```

如果登录成功，清空表单字段，<i>并且</i>把服务器的响应（包括 <i>token</i> 和用户信息）保存到应用 state 的 <i>user</i> 字段。

如果登录失败，或者运行 _loginService.login_ 函数出错，则通知用户。

### 登录表单的条件渲染

登录成功时用户得不到任何提示。我们修改应用，只在<i>用户未登录</i>时（即 _user === null_）显示登录表单；只在<i>用户已登录</i>时（即 <i>user</i> state 中有用户信息）显示添加笔记的表单。

给 <i>App</i> 组件添加两个生成表单的辅助函数：

```js
const App = () => {
  // ...

  const loginForm = () => (
    <form onSubmit={handleLogin}>
      <div>
        <label>
          username
          <input
            type="text"
            value={username}
            onChange={({ target }) => setUsername(target.value)}
          />
        </label>
      </div>
      <div>
        <label>
          password
          <input
            type="password"
            value={password}
            onChange={({ target }) => setPassword(target.value)}
          />
        </label>
      </div>
      <button type="submit">login</button>
    </form>
  )

  const noteForm = () => (
    <form onSubmit={addNote}>
      <input value={newNote} onChange={handleNoteChange} />
      <button type="submit">save</button>
    </form>
  )

  return (
    // ...
  )
}
```

然后有条件地渲染它们：

```js
const App = () => {
  // ...

  const loginForm = () => (
    // ...
  )

  const noteForm = () => (
    // ...
  )

  return (
    <div>
      <h1>Notes</h1>
      <Notification message={errorMessage} />

      {!user && loginForm()} // highlight-line
      {user && noteForm()} // highlight-line

      <div>
        <button onClick={() => setShowAll(!showAll)}>
          show {showAll ? 'important' : 'all'}
        </button>
      </div>
      <ul>
        {notesToShow.map(note => (
          <Note
            key={note.id}
            note={note}
            toggleImportance={() => toggleImportanceOf(note.id)}
          />
        ))}
      </ul>

      <Footer />
    </div>
  )
}
```

这里用了一个看起来有点怪、但很常见的 [React 技巧](https://react.dev/learn/conditional-rendering#logical-and-operator-)来条件渲染表单：

```js
{!user && loginForm()}
```

如果第一个表达式求值为 false 或是[假值（falsy）](https://developer.mozilla.org/en-US/docs/Glossary/Falsy)，第二个表达式（生成表单）根本不会执行。

再做一处修改。如果用户已登录，就在屏幕上显示其姓名：

```js
return (
  <div>
    <h1>Notes</h1>
    <Notification message={errorMessage} />

    {!user && loginForm()}
    // highlight-start
    {user && (
      <div>
        <p>{user.name} logged in</p>
        {noteForm()}
      </div>
    )}
    // highlight-end

    <div>
      <button onClick={() => setShowAll(!showAll)}>
    // ...
```

这个方案并不完美，不过暂时就这样。

我们的主组件 <i>App</i> 现在实在太大了。刚做的这些改动清楚地表明，两个表单应当重构成各自的组件。不过这留作一道选做练习。

当前应用代码可以在 [GitHub](https://github.com/fullstack-hy2020/part2-notes-frontend/tree/part5-2) 的 <i>part5-2</i> 分支中找到。

### 关于 label 元素的使用

我们给登录表单中的 <i>input</i> 字段用了 [label](https://developer.mozilla.org/en-US/docs/Web/HTML/Reference/Elements/label) 元素。用户名的 <i>input</i> 字段放在对应的 <i>label</i> 元素内部：

```js
<div>
  <label>
    username
    <input
      type="text"
      value={username}
      onChange={({ target }) => setUsername(target.value)}
    />
  </label>
</div>
// ...
```

为什么要这样实现表单？从视觉上看，不单独用 <i>label</i> 元素、用更简单的代码也能得到同样效果：

```js
<div>
  username
  <input
    type="text"
    value={username}
    onChange={({ target }) => setUsername(target.value)}
  />
</div>
// ...
```

<i>label</i> 元素在表单中用来描述和命名 <i>input</i> 字段。它为输入框提供说明，帮助用户明白每个字段该填什么。这段说明在程序层面与对应的输入框相关联，提升了表单的无障碍性。

这样一来，当输入框被选中时，屏幕阅读器可以把字段名读给用户；点击 label 的文字时，焦点会自动落到正确的输入框上。即使不用 <i>label</i> 也能达到同样的视觉效果，仍然建议总是给 <i>input</i> 字段配上 <i>label</i> 元素。

把某个 <i>label</i> 关联到 <i>input</i> 元素有[几种方式](https://react.dev/reference/react-dom/components/input#providing-a-label-for-an-input)。最简单的是像本教材演示的那样，把 <i>input</i> 元素放在对应的 <i>label</i> 元素内部。这样 <i>label</i> 会自动关联到正确的输入框，不需要任何额外配置。

### 创建新笔记

登录成功后返回的 token 保存在应用的 state 中，即 <i>user</i> 的 <i>token</i> 字段：

```js
const handleLogin = async (event) => {
  event.preventDefault()
  try {
    const user = await loginService.login({
      username, password,
    })

    setUser(user) // highlight-line
    setUsername('')
    setPassword('')
  } catch (exception) {
    // ...
  }
}
```

我们来修好创建新笔记的功能，让它能配合后端工作。这意味着要把已登录用户的 token 加到 HTTP 请求的 Authorization 请求头里。

<i>noteService</i> 模块改成这样：

```js
import axios from 'axios'
const baseUrl = '/api/notes'

let token = null // highlight-line

// highlight-start
const setToken = newToken => {
  token = `Bearer ${newToken}`
}
// highlight-end

const getAll = () => {
  const request = axios.get(baseUrl)
  return request.then(response => response.data)
}

const create = async newObject => {
  // highlight-start
  const config = {
    headers: { Authorization: token }
  }
// highlight-end

  const response = await axios.post(baseUrl, newObject, config) // highlight-line
  return response.data
}

const update = (id, newObject) => {
  const request = axios.put(`${ baseUrl }/${id}`, newObject)
  return request.then(response => response.data)
}

export default { getAll, create, update, setToken } // highlight-line
```

noteService 模块中有一个私有变量 _token_。模块导出的 _setToken_ 函数可以修改它的值。_create_ 现在改用 async/await 语法，把 token 设置到 <i>Authorization</i> 请求头上。请求头作为 <i>post</i> 方法的第三个参数传给 axios。

负责登录的事件处理函数必须修改，让它在登录成功时调用 <code>noteService.setToken(user.token)</code> 方法：

```js
const handleLogin = async (event) => {
  event.preventDefault()

  try {
    const user = await loginService.login({ username, password })
    noteService.setToken(user.token) // highlight-line
    setUser(user)
    setUsername('')
    setPassword('')
  } catch {
    // ...
  }
}
```

现在又可以添加新笔记了！

### 把 token 保存到浏览器的 local storage

我们的应用有个小缺陷：如果刷新浏览器（例如按 F5），用户的登录信息就消失了。

把登录信息保存到 [local storage](https://developer.mozilla.org/en-US/docs/Web/API/Storage) 就能轻松解决。Local Storage 是浏览器中的一个[键值](https://en.wikipedia.org/wiki/Key-value_database)数据库。

它用起来很简单。用 [setItem](https://developer.mozilla.org/en-US/docs/Web/API/Storage/setItem) 方法可以把某个<i>键（key）</i>对应的<i>值（value）</i>存进数据库。例如：

```js
window.localStorage.setItem('name', 'juha tauriainen')
```

把第二个参数给出的字符串保存为键 <i>name</i> 的值。

用 [getItem](https://developer.mozilla.org/en-US/docs/Web/API/Storage/getItem) 方法可以查到某个键的值：

```js
window.localStorage.getItem('name')
```

而 [removeItem](https://developer.mozilla.org/en-US/docs/Web/API/Storage/removeItem) 用来删除键。

即使页面重新渲染，local storage 中的值也会保留。这个存储是按[源（origin）](https://developer.mozilla.org/en-US/docs/Glossary/Origin)区分的，每个 Web 应用有自己独立的存储。

我们来扩展应用，让它把已登录用户的信息保存到 local storage。

存储中保存的值是 [DOMstring](https://docs.w3cub.com/dom/domstring)，所以不能原样保存 JavaScript 对象。对象必须先用 _JSON.stringify_ 方法转成 JSON。相应地，从 local storage 读出 JSON 对象时，要用 _JSON.parse_ 解析回 JavaScript。

登录方法的改动如下：

```js
  const handleLogin = async (event) => {
    event.preventDefault()
    try {
      const user = await loginService.login({ username, password })

      // highlight-start
      window.localStorage.setItem(
        'loggedNoteappUser', JSON.stringify(user)
      ) 
      // highlight-end
      noteService.setToken(user.token)
      setUser(user)
      setUsername('')
      setPassword('')
    } catch (exception) {
      // ...
    }
  }
```

现在已登录用户的信息会保存到 local storage，可以在控制台查看（输入 _window.localStorage_）：

![浏览器控制台显示保存在 local storage 中的用户数据](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/5/3e.png)

也可以用开发者工具查看 local storage。在 Chrome 中打开 <i>Application</i> 标签页，选择 <i>Local Storage</i>（详见[这里](https://developer.chrome.com/docs/devtools/storage/localstorage)）。在 Firefox 中打开 <i>Storage</i> 标签页，选择 <i>Local Storage</i>（详见[这里](https://firefox-source-docs.mozilla.org/devtools-user/storage_inspector/index.html)）。

我们还得修改应用：进入页面时，检查 local storage 中是否已经有已登录用户的信息。如果有，就把信息保存到应用的 state 和 <i>noteService</i> 中。

正确的做法是用 [effect hook](https://react.dev/reference/react/useEffect)：这个机制我们在[第 2 部分](https://fullstackopen.com/en/part2/getting_data_from_server#effect-hooks)第一次遇到，用它从服务器获取笔记。

effect hook 可以有多个，所以我们再创建一个，处理页面的首次加载：

```js
const App = () => {
  const [notes, setNotes] = useState([])
  const [newNote, setNewNote] = useState('')
  const [showAll, setShowAll] = useState(true)
  const [errorMessage, setErrorMessage] = useState(null)
  const [username, setUsername] = useState('')
  const [password, setPassword] = useState('')
  const [user, setUser] = useState(null)

  useEffect(() => {
    noteService.getAll().then(initialNotes => {
      setNotes(initialNotes)
    })
  }, [])
  
  // highlight-start
  useEffect(() => {
    const loggedUserJSON = window.localStorage.getItem('loggedNoteappUser')
    if (loggedUserJSON) {
      const user = JSON.parse(loggedUserJSON)
      setUser(user)
      noteService.setToken(user.token)
    }
  }, [])
  // highlight-end

  // ...
}
```

副作用函数的参数传空数组，保证它只在组件[首次](https://react.dev/reference/react/useEffect#parameters)渲染时执行。

现在用户会永远保持登录状态。大概应该添加一个<i>退出登录</i>功能，从 local storage 中删除登录信息。不过这留作练习。

可以用控制台让用户退出登录，目前这样就够了。可以用下面的命令退出：

```js
window.localStorage.removeItem('loggedNoteappUser')
```

或者用这条彻底清空 <i>localstorage</i> 的命令：

```js
window.localStorage.clear()
```

当前应用代码可以在 [GitHub](https://github.com/fullstack-hy2020/part2-notes-frontend/tree/part5-3) 的 <i>part5-3</i> 分支中找到。

<div class="tasks">

### 练习 5.1.-5.4.

现在为上一部分做的博客列表后端创建一个前端。你可以用 GitHub 上的[这个应用](https://github.com/fullstack-hy2020/bloglist-frontend)作为起点。需要像[第 3 部分](https://fullstackopen.com/en/part3/deploying_app_to_internet#proxy)演示的那样，通过代理连接你的后端。

只提交完成后的解答就够了。你可以在每个练习之后 commit，但不强制。

开头几个练习复习我们目前学过的所有 React 知识。它们可能有难度，尤其是当你的后端还不完整时。最好使用我们标记为第 4 部分答案的那个后端。

做练习时，记得用上我们讲过的所有调试方法，尤其要盯着控制台。

**警告：**如果你发现自己在混用 _async/await_ 和 _then_，99.9% 可以肯定哪里做错了。二选一，绝不要两个都用。

#### 5.1：博客列表前端，第 1 步

用下面的命令从 [GitHub](https://github.com/fullstack-hy2020/bloglist-frontend) 克隆应用：

```bash
git clone https://github.com/fullstack-hy2020/bloglist-frontend
```

<i>删除克隆下来的应用的 git 配置</i>

```bash
cd bloglist-frontend   // go to cloned repository
rm -rf .git
```

应用按通常方式启动，但要先安装依赖：

```bash
npm install
npm run dev
```

在前端实现登录功能。登录成功后返回的 token 保存到应用的 <i>user</i> state 中。

如果用户未登录，<i>只</i>显示登录表单。

![浏览器只显示登录表单](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/5/4e.png)

如果用户已登录，显示用户姓名和博客列表。

![浏览器显示博客列表和当前登录用户](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/5/5e.png)

已登录用户的信息暂时不需要保存到 local storage。

**注意**：登录表单的条件渲染可以像下面这样实现，例如：

```js
  if (user === null) {
    return (
      <div>
        <h2>Log in to application</h2>
        <form>
          //...
        </form>
      </div>
    )
  }

  return (
    <div>
      <h2>blogs</h2>
      {blogs.map(blog =>
        <Blog key={blog.id} blog={blog} />
      )}
    </div>
  )
}
```

#### 5.2：博客列表前端，第 2 步

用 local storage 让登录「永久有效」。另外实现退出登录的方法。

![浏览器在登录后显示退出按钮](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/5/6e.png)

确保退出登录后浏览器不再记住用户信息。

#### 5.3：博客列表前端，第 3 步

扩展应用，让已登录用户能添加新博客：

![浏览器显示新建博客表单](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/5/7e.png)

#### 5.4：博客列表前端，第 4 步

在页面顶部实现通知，告诉用户操作成功与否。例如添加新博客时，可以显示如下通知：

![浏览器显示操作成功的通知](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/5/8e.png)

登录失败时可以显示如下通知：

![浏览器显示登录失败的通知](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/5/9e.png)

通知必须显示几秒钟。添加颜色不是强制要求。

</div>

### 关于使用 local storage 的说明

上一部分[结尾](https://fullstackopen.com/en/part4/token_authentication#problems-of-token-based-authentication)提到，基于 token 的身份认证的难点在于：需要撤销 token 持有者对 API 的访问权时该怎么办。

这个问题有两种解决办法。第一种是限制 token 的有效期，token 过期后强制用户重新登录应用。另一种是把每个 token 的有效性信息保存到后端数据库，这种方案常称为<i>服务器端会话</i>。

无论 token 的有效性如何检查和保证，如果应用存在允许[跨站脚本（Cross Site Scripting，XSS）](https://owasp.org/www-community/attacks/xss/)攻击的安全漏洞，把 token 保存在 local storage 就可能有安全风险。如果应用允许用户注入任意 JavaScript 代码（例如通过表单）并随后执行它，就可能发生 XSS 攻击。只要合理使用 React，这应该不会发生，因为 [React 会净化](https://legacy.reactjs.org/docs/introducing-jsx.html#jsx-prevents-injection-attacks)它渲染的所有文本，也就是说不会把渲染的内容当作 JavaScript 执行。

如果想稳妥行事，最好的选择是不把 token 存进 local storage。在 token 泄露可能造成灾难性后果的场合，可以考虑这样做。

有人建议用 [httpOnly cookie](https://developer.mozilla.org/en-US/docs/Web/HTTP/Cookies#restrict_access_to_cookies) 保存登录用户的身份，这样 JavaScript 代码完全无法访问 token。这个方案的缺点是会让 SPA 应用的实现复杂一些，至少需要单独做一个登录页面。

不过要注意，即使用 httpOnly cookie 也不能保证什么。甚至有人认为 httpOnly cookie 并不比 local storage [更安全](https://academind.com/tutorials/localstorage-vs-cookies-xss/)。

所以无论采用哪种方案，最重要的是从根本上[把 XSS 攻击的风险降到最低](https://cheatsheetseries.owasp.org/cheatsheets/DOM_based_XSS_Prevention_Cheat_Sheet.html)。
