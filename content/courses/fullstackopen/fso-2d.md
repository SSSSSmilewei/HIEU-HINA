> 来源：Full Stack Open 官方英文教材（© University of Helsinki，CC BY-NC-SA 3.0）。中文为海纳协会机器辅助翻译的非官方译文，仅抽查校对，按同一协议共享，仅供非商业学习；版权归原作者所有。

在应用中创建笔记时，我们自然希望把它们保存到某个后端服务器上。[json-server](https://github.com/typicode/json-server) 包在文档中自称是所谓的 REST（或 RESTful）API：

> <i>Get a full fake REST API with zero coding in less than 30 seconds (seriously)</i>（不到 30 秒，零代码获得一个完整的模拟 REST API（认真的））

json-server 并不完全符合教科书中对 REST API 的[定义](https://en.wikipedia.org/wiki/Representational_state_transfer)，不过大多数自称 RESTful 的 API 同样不符合。

课程[下一部分](https://fullstackopen.com/en/part3)会更仔细地研究 REST。但现在有必要先熟悉 json-server 以及一般 REST API 使用的一些[约定](https://en.wikipedia.org/wiki/REST#Applied_to_web_services)。具体来说，我们要看看 REST 中[路由](https://github.com/typicode/json-server#routes)的惯常用法，也就是 URL 和 HTTP 请求类型。

### REST

在 REST 的术语里，单个数据对象（比如应用中的笔记）称为<i>资源</i>。每个资源都有一个与之对应的唯一地址，也就是它的 URL。按照 json-server 采用的通用约定，单条笔记位于资源 URL <i>notes/3</i>，其中 3 是该资源的 id。而 <i>notes</i> 这个 URL 指向包含全部笔记的资源集合。

资源用 HTTP GET 请求从服务器获取。例如，向 URL <i>notes/3</i> 发送 HTTP GET 请求会返回 id 为 3 的笔记，向 <i>notes</i> URL 发送 HTTP GET 请求则返回所有笔记的列表。

按照 json-server 遵循的 REST 约定，要创建一个保存笔记的新资源，就向 <i>notes</i> URL 发送 HTTP POST 请求。新笔记资源的数据放在请求<i>体（body）</i>中发送。

json-server 要求所有数据以 JSON 格式发送。实际上这意味着数据必须是格式正确的字符串，并且请求必须带有值为 <i>application/json</i> 的 <i>Content-Type</i> 请求头。

### 向服务器发送数据

我们对负责创建新笔记的事件处理函数做如下修改：

```js
const addNote = event => {
  event.preventDefault()
  const noteObject = {
    content: newNote,
    important: Math.random() < 0.5,
  }

// highlight-start
  axios
    .post('http://localhost:3001/notes', noteObject)
    .then(response => {
      console.log(response)
    })
// highlight-end
}
```

我们为笔记创建一个新对象，但省略了 <i>id</i> 属性，因为资源的 id 最好交给服务器生成。

用 axios 的 <em>post</em> 方法把对象发送给服务器。注册的事件处理函数把服务器返回的响应打印到控制台。

尝试创建一条新笔记时，控制台会出现以下输出：

![控制台中输出的 JSON 数据](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/2/20new.png)

新创建的笔记资源保存在 _response_ 对象 <i>data</i> 属性的值里。

很多时候在 Chrome 开发者工具的 <i>Network</i> 标签页中检查 HTTP 请求很有用，[第 0 部分](https://fullstackopen.com/en/part0/fundamentals_of_web_apps#http-get)开头就大量用过它。

可以用检查工具确认 POST 请求发送的请求头是否符合预期：

![开发者工具中显示 localhost:3001/notes 的请求返回 201 created](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/2/21new1.png)

由于 POST 请求中发送的数据是一个 JavaScript 对象，axios 自动知道要把 <i>Content-Type</i> 请求头设为相应的值 <i>application/json</i>。

用 <i>payload</i> 标签页可以查看请求数据：

![开发者工具的 payload 标签页显示 content 和上述 important 字段](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/2/21new2.png)

<i>response</i> 标签页同样有用，它显示服务器返回了什么数据：

![开发者工具的 response 标签页内容与 payload 相同，但多了 id 字段](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/2/21new3.png)

新笔记还没有渲染到屏幕上。这是因为创建笔记时我们没有更新 <i>App</i> 组件的 state。我们来解决这个问题：

```js
const addNote = event => {
  event.preventDefault()
  const noteObject = {
    content: newNote,
    important: Math.random() > 0.5,
  }

  axios
    .post('http://localhost:3001/notes', noteObject)
    .then(response => {
      // highlight-start
      setNotes(notes.concat(response.data))
      setNewNote('')
      // highlight-end
    })
}
```

后端服务器返回的新笔记，按照惯常做法用 <em>setNotes</em> 函数添加到应用 state 的笔记列表中，然后重置创建笔记的表单。有个[重要细节](https://fullstackopen.com/en/part1/a_more_complex_state_debugging_react_apps#handling-arrays)要记住：<em>concat</em> 方法不会修改组件原来的 state，而是创建列表的一个新副本。

一旦服务器返回的数据开始影响 Web 应用的行为，我们立刻就会面对一整套新的挑战，比如通信的异步性。这需要新的调试策略，控制台打印和其他调试手段变得越来越重要。我们还必须对 JavaScript 运行时和 React 组件的原理有足够的理解。光靠猜是不够的。

查看后端服务器的状态很有帮助，例如通过浏览器：

![后端输出的 JSON 数据](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/2/22.png)

这样就能确认我们想发送的数据服务器确实都收到了。

课程下一部分将学习在后端实现我们自己的逻辑，届时会更仔细地了解 [Postman](https://www.postman.com/downloads/) 这类帮助调试服务器应用的工具。不过就目前的需要来说，在浏览器里查看 json-server 的状态就够了。

应用当前状态的代码在 [GitHub](https://github.com/fullstack-hy2020/part2-notes-frontend/tree/part2-5) 的 <i>part2-5</i> 分支中。

### 修改笔记的重要性

我们给每条笔记加一个按钮，用来切换它的重要性。

对 <i>Note</i> 组件做如下修改：

```js
const Note = ({ note, toggleImportance }) => {
  const label = note.important
    ? 'make not important' : 'make important'

  return (
    <li>
      {note.content} 
      <button onClick={toggleImportance}>{label}</button>
    </li>
  )
}
```

我们给组件加了一个按钮，并把通过 props 传入的 <em>toggleImportance</em> 函数指定为它的事件处理函数。

<i>App</i> 组件定义了事件处理函数 <em>toggleImportanceOf</em> 的初版，并把它传给每个 <i>Note</i> 组件：

```js
const App = () => {
  const [notes, setNotes] = useState([]) 
  const [newNote, setNewNote] = useState('')
  const [showAll, setShowAll] = useState(true)

  // ...

  // highlight-start
  const toggleImportanceOf = (id) => {
    console.log('importance of ' + id + ' needs to be toggled')
  }
  // highlight-end

  // ...

  return (
    <div>
      <h1>Notes</h1>
      <div>
        <button onClick={() => setShowAll(!showAll)}>
          show {showAll ? 'important' : 'all' }
        </button>
      </div>      
      <ul>
        {notesToShow.map(note => 
          <Note
            key={note.id}
            note={note} 
            toggleImportance={() => toggleImportanceOf(note.id)} // highlight-line
          />
        )}
      </ul>
      // ...
    </div>
  )
}
```

注意，由于每条笔记的 <i>id</i> 是唯一的，每条笔记都得到了自己<i>独有的</i>事件处理函数。

例如，如果 <i>note.id</i> 是 3，_toggleImportance(note.id)_ 返回的事件处理函数就是：

```js
() => { console.log('importance of 3 needs to be toggled') }
```

这里简单提醒一下。事件处理函数打印的字符串是用类似 Java 的方式，以加号拼接字符串来定义的：

```js
console.log('importance of ' + id + ' needs to be toggled')
```

用 ES6 新增的[模板字符串](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference/Template_literals)语法，可以把类似的字符串写得漂亮得多：

```js
console.log(`importance of ${id} needs to be toggled`)
```

现在可以用「美元符号加花括号」的语法，在字符串中插入会对 JavaScript 表达式求值的部分，例如变量的值。注意，模板字符串使用反引号，而不是普通 JavaScript 字符串用的引号。

保存在 json-server 后端的单条笔记，可以通过向该笔记的唯一 URL 发送 HTTP 请求来修改，方式有两种：用 HTTP PUT 请求<i>替换</i>整条笔记，或者用 HTTP PATCH 请求只修改笔记的部分属性。

事件处理函数的最终形式如下：

```js
const toggleImportanceOf = id => {
  const url = `http://localhost:3001/notes/${id}`
  const note = notes.find(n => n.id === id)
  const changedNote = { ...note, important: !note.important }

  axios.put(url, changedNote).then(response => {
    setNotes(notes.map(note => note.id === id ? response.data : note))
  })
}
```

函数体几乎每一行都包含重要的细节。第一行根据 id 定义每个笔记资源的唯一 URL。

用数组的 [find 方法](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference/Global_Objects/Array/find)找到要修改的笔记，然后把它赋给变量 _note_。

之后，我们创建一个<i>新对象</i>，它是旧笔记的完全拷贝，只有 important 属性的值翻转了（true 变 false，或 false 变 true）。

用[对象展开](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference/Operators/Spread_syntax)语法创建新对象的代码，乍看可能有点奇怪：

```js
const changedNote = { ...note, important: !note.important }
```

实际上，<em>{ ...note }</em> 创建一个新对象，其中复制了 _note_ 对象的所有属性。当我们在花括号内、展开对象之后添加属性时，例如 <em>{ ...note, important: true }</em>，新对象的 _important_ 属性值就是 _true_。在我们的例子里，<em>important</em> 属性取它在原对象中旧值的相反值。

有几点需要指出。下面的代码看起来也能工作，我们为什么还要给想修改的笔记对象做一份拷贝呢？

```js
const note = notes.find(n => n.id === id)
note.important = !note.important

axios.put(url, note).then(response => {
  // ...
```

不推荐这样做，因为变量 <em>note</em> 是对组件 state 中 <em>notes</em> 数组某个元素的引用，而我们记得，在 React 中[绝对不能直接修改 state](https://react.dev/learn/updating-objects-in-state#why-is-mutating-state-not-recommended-in-react)。

还值得注意的是，新对象 _changedNote_ 只是所谓的[浅拷贝](https://en.wikipedia.org/wiki/Object_copying#Shallow_copy)，即新对象的属性值和旧对象相同。如果旧对象的某些值本身是对象，那么新对象中复制来的值引用的仍是旧对象里的那些对象。

然后用 PUT 请求把新笔记发送到后端，在那里它会替换旧对象。

回调函数把组件的 <em>notes</em> state 设为一个新数组，其中包含原 <em>notes</em> 数组的所有项，只是旧笔记换成了服务器返回的更新版本：

```js
axios.put(url, changedNote).then(response => {
  setNotes(notes.map(note => note.id === id ? response.data : note))
})
```

这是用 <em>map</em> 方法实现的：

```js
notes.map(note => note.id === id ? response.data : note)
```

map 方法把旧数组的每一项映射成新数组中的一项，从而创建一个新数组。在我们的例子里，新数组按条件生成：如果 <em>note.id === id</em> 为 true，就把服务器返回的笔记对象放进数组；如果条件为 false，就直接把旧数组中的项复制到新数组。

这个 <em>map</em> 技巧乍看可能有点奇怪，但值得花些时间把它想明白。整个课程中我们会多次用到这种做法。

### 把与后端的通信提取到单独的模块

加入与后端服务器通信的代码后，<i>App</i> 组件变得有些臃肿。本着[单一职责原则](https://en.wikipedia.org/wiki/Single_responsibility_principle)，明智的做法是把这部分通信代码提取到单独的[模块](https://fullstackopen.com/en/part2/rendering_a_collection_modules#refactoring-modules)中。

创建 <i>src/services</i> 目录，并在其中添加一个名为 <i>notes.js</i> 的文件：

```js
import axios from 'axios'
const baseUrl = 'http://localhost:3001/notes'

const getAll = () => {
  return axios.get(baseUrl)
}

const create = newObject => {
  return axios.post(baseUrl, newObject)
}

const update = (id, newObject) => {
  return axios.put(`${baseUrl}/${id}`, newObject)
}

export default { 
  getAll: getAll, 
  create: create, 
  update: update 
}
```

该模块返回一个对象，对象的属性是三个处理笔记的函数（<i>getAll</i>、<i>create</i> 和 <i>update</i>）。这些函数直接返回 axios 方法返回的 Promise。

<i>App</i> 组件通过 <em>import</em> 使用这个模块：

```js
import noteService from './services/notes' // highlight-line

const App = () => {
```

模块中的函数可以直接通过导入的变量 _noteService_ 使用，如下：

```js
const App = () => {
  // ...

  useEffect(() => {
    // highlight-start
    noteService
      .getAll()
      .then(response => {
        setNotes(response.data)
      })
    // highlight-end
  }, [])

  const toggleImportanceOf = id => {
    const note = notes.find(n => n.id === id)
    const changedNote = { ...note, important: !note.important }

    // highlight-start
    noteService
      .update(id, changedNote)
      .then(response => {
        setNotes(notes.map(note => note.id === id ? response.data : note))
      })
    // highlight-end
  }

  const addNote = (event) => {
    event.preventDefault()
    const noteObject = {
      content: newNote,
      important: Math.random() > 0.5
    }

// highlight-start
    noteService
      .create(noteObject)
      .then(response => {
        setNotes(notes.concat(response.data))
        setNewNote('')
      })
// highlight-end
  }

  // ...
}

export default App
```

实现还可以再进一步。<i>App</i> 组件调用这些函数时，拿到的是一个包含整个 HTTP 请求响应的对象：

```js
noteService
  .getAll()
  .then(response => {
    setNotes(response.data)
  })
```

而 <i>App</i> 组件只用到了响应对象的 <i>response.data</i> 属性。

如果模块只返回响应数据，而不是整个 HTTP 响应，用起来会舒服得多。那样使用模块的代码就是这样：

```js
noteService
  .getAll()
  .then(initialNotes => {
    setNotes(initialNotes)
  })
```

要做到这一点，可以把模块代码改成下面这样（现在的代码里有些复制粘贴，暂且容忍一下）：

```js
import axios from 'axios'
const baseUrl = 'http://localhost:3001/notes'

const getAll = () => {
  const request = axios.get(baseUrl)
  return request.then(response => response.data)
}

const create = newObject => {
  const request = axios.post(baseUrl, newObject)
  return request.then(response => response.data)
}

const update = (id, newObject) => {
  const request = axios.put(`${baseUrl}/${id}`, newObject)
  return request.then(response => response.data)
}

export default { 
  getAll: getAll, 
  create: create, 
  update: update 
}
```

我们不再直接返回 axios 返回的 Promise，而是把 Promise 赋给变量 <em>request</em>，再调用它的 <em>then</em> 方法：

```js
const getAll = () => {
  const request = axios.get(baseUrl)
  return request.then(response => response.data)
}
```

函数的最后一行不过是下面这段代码的更紧凑写法：

```js
const getAll = () => {
  const request = axios.get(baseUrl)
  // highlight-start
  return request.then(response => {
    return response.data
  })
  // highlight-end
}
```

修改后的 <em>getAll</em> 函数仍然返回一个 Promise，因为 Promise 的 <em>then</em> 方法同样[返回一个 Promise](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference/Global_Objects/Promise/then)。

让 <em>then</em> 方法的参数直接返回 <i>response.data</i> 之后，<em>getAll</em> 函数就按我们期望的方式工作了。HTTP 请求成功时，这个 Promise 返回后端在响应中发回的数据。

模块改了，<i>App</i> 组件也要跟着更新。作为参数传给 <em>noteService</em> 对象各方法的回调函数需要改一改，让它们直接使用返回的响应数据：

```js
const App = () => {
  // ...

  useEffect(() => {
    noteService
      .getAll()
      // highlight-start      
      .then(initialNotes => {
        setNotes(initialNotes)
      // highlight-end
      })
  }, [])

  const toggleImportanceOf = id => {
    const note = notes.find(n => n.id === id)
    const changedNote = { ...note, important: !note.important }

    noteService
      .update(id, changedNote)
      // highlight-start      
      .then(returnedNote => {
        setNotes(notes.map(note => note.id === id ? returnedNote : note))
      // highlight-end
      })
  }

  const addNote = (event) => {
    event.preventDefault()
    const noteObject = {
      content: newNote,
      important: Math.random() > 0.5
    }

    noteService
      .create(noteObject)
      // highlight-start      
      .then(returnedNote => {
        setNotes(notes.concat(returnedNote))
      // highlight-end
        setNewNote('')
      })
  }

  // ...
}
```

这一切都相当复杂，硬要解释可能反而更难懂。网上有大量讨论这个话题的资料，例如[这篇](https://javascript.info/promise-chaining)。

[You do not know JS](https://github.com/getify/You-Dont-Know-JS/tree/1st-ed) 丛书中的《Async and performance》一书把[这个话题讲得很好](https://github.com/getify/You-Dont-Know-JS/blob/1st-ed/async%20%26%20performance/ch3.md)，不过篇幅有很多页。

Promise 是现代 JavaScript 开发的核心，强烈建议花适当的时间弄懂它。

### 定义对象字面量的更简洁语法

定义笔记相关服务的模块目前导出一个对象，其属性 <i>getAll</i>、<i>create</i> 和 <i>update</i> 分别被赋为处理笔记的函数。

模块的定义是：

```js
import axios from 'axios'
const baseUrl = 'http://localhost:3001/notes'

const getAll = () => {
  const request = axios.get(baseUrl)
  return request.then(response => response.data)
}

const create = newObject => {
  const request = axios.post(baseUrl, newObject)
  return request.then(response => response.data)
}

const update = (id, newObject) => {
  const request = axios.put(`${baseUrl}/${id}`, newObject)
  return request.then(response => response.data)
}

export default { 
  getAll: getAll, 
  create: create, 
  update: update 
}
```

该模块导出下面这个看起来相当奇特的对象：

```js
{ 
  getAll: getAll, 
  create: create, 
  update: update 
}
```

对象定义中，冒号左边的名称是对象的<i>键</i>，右边的则是模块内部定义的<i>变量</i>。

由于键名和赋给它的变量名相同，对象定义可以写成更紧凑的语法：

```js
{ 
  getAll, 
  create, 
  update 
}
```

于是模块定义简化为如下形式：

```js
import axios from 'axios'
const baseUrl = 'http://localhost:3001/notes'

const getAll = () => {
  const request = axios.get(baseUrl)
  return request.then(response => response.data)
}

const create = newObject => {
  const request = axios.post(baseUrl, newObject)
  return request.then(response => response.data)
}

const update = (id, newObject) => {
  const request = axios.put(`${baseUrl}/${id}`, newObject)
  return request.then(response => response.data)
}

export default { getAll, create, update } // highlight-line
```

用这种简写定义对象，利用的是 ES6 引入 JavaScript 的一项[新特性](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference/Operators/Object_initializer#Property_definitions)，它让用变量定义对象的写法稍微更紧凑一些。

为了演示这个特性，假设有下面这些赋了值的变量：

```js
const name = 'Leevi'
const age = 0
```

在旧版 JavaScript 中，对象必须这样定义：

```js
const person = {
  name: name,
  age: age
}
```

但由于对象的属性名和变量名相同，在 ES6 的 JavaScript 中只需这样写：

```js
const person = { name, age }
```

两种写法的结果完全一样，都创建了一个对象，其 <i>name</i> 属性值为 <i>Leevi</i>，<i>age</i> 属性值为 <i>0</i>。

### Promise 与错误

如果应用允许用户删除笔记，就可能出现这种情况：用户试图修改某条笔记的重要性，而这条笔记已经从系统中删除了。

我们来模拟这种情况：让笔记服务的 <em>getAll</em> 函数返回一条「硬编码」的笔记，它在后端服务器上并不存在：

```js
const getAll = () => {
  const request = axios.get(baseUrl)
  const nonExisting = {
    id: 10000,
    content: 'This note is not saved to server',
    important: true,
  }
  return request.then(response => response.data.concat(nonExisting))
}
```

试图修改这条硬编码笔记的重要性时，控制台会出现下面的错误信息。错误说明后端服务器对我们的 HTTP PUT 请求返回了状态码 404 <i>not found</i>。

![开发者工具中的 404 not found 错误](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/2/23e.png)

应用应当能妥善处理这类错误情况。除非用户恰好开着控制台，否则他们无从知道出了错。在应用里，唯一能看出出错的迹象是点击按钮后笔记的重要性没有变化。

[之前](https://fullstackopen.com/en/part2/getting_data_from_server#axios-and-promises)提到过，Promise 有三种不同的状态。axios 的 HTTP 请求失败时，相应的 Promise 就<i>被拒绝</i>。我们当前的代码完全没有处理这种拒绝。

要[处理](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Guide/Using_promises) Promise 被拒绝的情况，可以给 <em>then</em> 方法提供第二个回调函数，它会在 Promise 被拒绝时调用。

给被拒绝的 Promise 添加处理函数，更常见的方式是使用 [catch](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference/Global_Objects/Promise/catch) 方法。

实际编写时，被拒绝 Promise 的错误处理函数这样定义：

```js
axios
  .get('http://example.com/probably_will_fail')
  .then(response => {
    console.log('success!')
  })
  .catch(error => {
    console.log('fail')
  })
```

如果请求失败，用 <em>catch</em> 方法注册的事件处理函数就会被调用。

<em>catch</em> 方法常常放在 Promise 链的更靠后位置使用。

把多个 _.then_ 方法串联起来时，实际上就创建了一条 [Promise 链](https://javascript.info/promise-chaining)：

```js
axios
  .get('http://...')
  .then(response => response.data)
  .then(data => {
    // ...
  })
```

可以用 <em>catch</em> 方法在 Promise 链末尾定义一个处理函数，一旦链上任何一个 Promise 抛出错误、Promise 变为<i>已拒绝</i>，它就会被调用。

```js
axios
  .get('http://...')
  .then(response => response.data)
  .then(data => {
    // ...
  })
  .catch(error => {
    console.log('fail')
  })
```

我们来利用这个特性，把应用的错误处理函数放在 <i>App</i> 组件中：

```js
const toggleImportanceOf = id => {
  const note = notes.find(n => n.id === id)
  const changedNote = { ...note, important: !note.important }

  noteService
    .update(id, changedNote).then(returnedNote => {
      setNotes(notes.map(note => note.id === id ? returnedNote : note))
    })
    // highlight-start
    .catch(error => {
      alert(
        `the note '${note.content}' was already deleted from server`
      )
      setNotes(notes.filter(n => n.id !== id))
    })
    // highlight-end
}
```

错误信息用老朋友 [alert](https://developer.mozilla.org/en-US/docs/Web/API/Window/alert) 弹窗显示给用户，已删除的笔记则从 state 中过滤掉。

从应用 state 中移除已删除的笔记，用数组的 [filter](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference/Global_Objects/Array/filter) 方法完成。它返回一个新数组，只包含原列表中使传入函数返回 true 的项：

```js
notes.filter(n => n.id !== id)
```

在比较正式的 React 应用里，用 alert 大概不是个好主意。我们很快会学到一种更高级的向用户显示消息和通知的方法。不过在某些情况下，像 <em>alert</em> 这样简单、久经考验的方法可以作为起点。只要有时间和精力，以后随时可以换成更高级的方法。

应用当前状态的代码在 [GitHub](https://github.com/fullstack-hy2020/part2-notes-frontend/tree/part2-6) 的 <i>part2-6</i> 分支中。

### 全栈开发者誓言

又到了做练习的时候。应用的复杂度在增加，因为除了照顾前端的 React 组件，我们现在还有一个持久保存应用数据的后端。

为了应对日益增加的复杂度，应当把 Web 开发者誓言扩展为<i>全栈开发者誓言</i>，它提醒我们确认前后端之间的通信如预期发生。

下面是更新后的誓言：

全栈开发<i>极其困难</i>，所以我会用一切可能的办法让它变得容易

- 我会一直开着浏览器的开发者控制台
- <i>我会用浏览器开发者工具的网络标签页，确认前端和后端按我预期的方式通信</i>
- <i>我会时刻留意服务器的状态，确认前端发过去的数据按我预期的方式保存在那里</i>
- 我会小步前进
- 我会写大量 _console.log_ 语句，确保自己理解代码的行为，并帮助定位问题
- 如果代码不工作，我不会继续写更多代码，而是开始删代码直到它能工作，或者直接退回到一切还正常的状态
- 在课程 Discord 频道或其他地方求助时，我会把问题表述清楚，提问方法见[这里](https://fullstackopen.com/en/part0/general_info#how-to-get-help-in-discord)

<div class="tasks">

<h3>练习 2.12.-2.15.</h3>

<h4>2.12: 电话簿，第 7 步</h4>

回到电话簿应用。

目前添加到电话簿的号码没有保存到后端服务器上。请解决这个问题。

<h4>2.13: 电话簿，第 8 步</h4>

参照本部分教材前面展示的例子，把处理后端通信的代码提取到单独的模块中。

<h4>2.14: 电话簿，第 9 步</h4>

让用户可以从电话簿中删除条目。可以为电话簿列表中的每个人提供一个专门的删除按钮。可以用 [window.confirm](https://developer.mozilla.org/en-US/docs/Web/API/Window/confirm) 方法让用户确认操作：

![练习 2.17 中 window confirm 功能的截图](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/2/24e.png)

后端中某个人对应的资源，可以通过向该资源的 URL 发送 HTTP DELETE 请求来删除。比如要删除 <i>id</i> 为 2 的人，就要向 URL <i>localhost:3001/persons/2</i> 发送 HTTP DELETE 请求。该请求不携带任何数据。

用 [axios](https://github.com/axios/axios) 库发送 HTTP DELETE 请求，方式和发送其他请求一样。

**注意：**不能把 <em>delete</em> 用作变量名，因为它是 JavaScript 的保留字。例如下面的写法是不行的：

```js
// use some other name for variable!
const delete = (id) => {
  // ...
}
```

<h4>2.15*: 电话簿，第 10 步</h4>

<i>练习为什么带星号？解释见[这里](https://fullstackopen.com/en/part0/general_info#taking-the-course)。</i>

修改功能：如果给一个已经存在的用户添加号码，新号码将替换旧号码。建议用 HTTP PUT 方法更新电话号码。

如果此人的信息已经在电话簿中，应用可以请用户确认操作：

![练习 2.18 的确认弹窗截图](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/teht/16e.png)

</div>
