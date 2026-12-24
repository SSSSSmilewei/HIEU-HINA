> 来源：Full Stack Open 官方英文教材（© University of Helsinki，CC BY-NC-SA 3.0）。中文为海纳协会机器辅助翻译的非官方译文，仅抽查校对，按同一协议共享，仅供非商业学习；版权归原作者所有。

现在这个笔记应用的外观相当朴素。[练习 0.2](https://fullstackopen.com/en/part0/fundamentals_of_web_apps#exercises-0-1-0-6) 的任务是学习 Mozilla 的 [CSS 教程](https://developer.mozilla.org/en-US/docs/Learn/Getting_started_with_the_web/CSS_basics)。

我们来看看怎样给 React 应用添加样式。做法有好几种，其他方法以后再看。首先用老派的方式给应用添加 CSS：写在单个文件里，不使用 [CSS 预处理器](https://developer.mozilla.org/en-US/docs/Glossary/CSS_preprocessor)（不过以后会知道，这话并不完全准确）。

在 <i>src</i> 目录下新建 <i>index.css</i> 文件，然后在 <i>main.jsx</i> 文件里导入它，把它加进应用：

```js
import './index.css'
```

在 <i>index.css</i> 文件中添加下面这条 CSS 规则：

```css
h1 {
  color: green;
}
```

CSS 规则由<i>选择器</i>和<i>声明</i>组成。选择器决定规则应用到哪些元素上。上面的选择器是 <i>h1</i>，会匹配应用中所有的 <i>h1</i> 标题标签。

这条声明把 _color_ 属性的值设为 <i>green</i>。

一条 CSS 规则可以包含任意多个属性。我们修改一下前面的规则，把字体样式定义为 <i>italic</i>，让文字变成斜体：

```css
h1 {
  color: green;
  font-style: italic;  // highlight-line
}
```

借助[各种类型的 CSS 选择器](https://developer.mozilla.org/en-US/docs/Web/CSS/CSS_Selectors)，匹配元素的方式有很多种。

假如想让样式作用到每一条笔记上，可以用选择器 <i>li</i>，因为所有笔记都包在 <i>li</i> 标签里：

```js
const Note = ({ note, toggleImportance }) => {
  const label = note.important 
    ? 'make not important' 
    : 'make important'

  return (
    <li>
      {note.content} 
      <button onClick={toggleImportance}>{label}</button>
    </li>
  )
}
```

在样式表里添加下面这条规则（我对优雅网页设计的了解几乎为零，所以这些样式没什么道理）：

```css
li {
  color: grey;
  padding-top: 3px;
  font-size: 15px;
}
```

用元素类型来定义 CSS 规则有点问题。如果应用里还有其他 <i>li</i> 标签，同样的样式规则也会应用到它们身上。

如果想让样式专门作用于笔记，最好使用[类选择器](https://developer.mozilla.org/en-US/docs/Web/CSS/Class_selectors)。

在普通 HTML 中，类是通过 <i>class</i> 属性的值来指定的：

```html
<li class="note">some text...</li>
```

在 React 里必须用 [className](https://react.dev/learn#adding-styles) 属性代替 class 属性。据此对 <i>Note</i> 组件做如下修改：

```js
const Note = ({ note, toggleImportance }) => {
  const label = note.important 
    ? 'make not important' 
    : 'make important'

  return (
    <li className='note'> // highlight-line
      {note.content} 
      <button onClick={toggleImportance}>{label}</button>
    </li>
  )
}
```

类选择器用 _.classname_ 语法定义：

```css
.note {
  color: grey;
  padding-top: 5px;
  font-size: 15px;
}
```

现在即使给应用添加其他 <i>li</i> 元素，它们也不会受上面这条样式规则影响。

### 改进错误信息

之前，当用户试图切换一条已删除笔记的重要性时，我们用 <em>alert</em> 方法显示错误信息。现在把错误信息做成独立的 React 组件，放在文件 <i>src/components/Notification.jsx</i> 中。

这个组件相当简单：

```js
const Notification = ({ message }) => {
  if (message === null) {
    return null
  }

  return (
    <div className="error">
      {message}
    </div>
  )
}

export default Notification
```

如果 prop <em>message</em> 的值是 <em>null</em>，屏幕上什么都不渲染；否则把消息渲染在一个 div 元素里。

给 <i>App</i> 组件添加一个名为 <i>errorMessage</i> 的 state。先用某条错误信息初始化它，这样可以立即测试组件：

```js
import { useState, useEffect } from 'react'
import Note from './components/Note'
import noteService from './services/notes'
import Notification from './components/Notification' // highlight-line

const App = () => {
  const [notes, setNotes] = useState([]) 
  const [newNote, setNewNote] = useState('')
  const [showAll, setShowAll] = useState(true)
  const [errorMessage, setErrorMessage] = useState('some error happened...') // highlight-line

  // ...

  return (
    <div>
      <h1>Notes</h1>
      <Notification message={errorMessage} /> // highlight-line
      <div>
        <button onClick={() => setShowAll(!showAll)}>
          show {showAll ? 'important' : 'all' }
        </button>
      </div>      
      // ...
    </div>
  )
}
```

再添加一条适合错误信息的样式规则：

```css
.error {
  color: red;
  background: lightgrey;
  font-size: 20px;
  border-style: solid;
  border-radius: 5px;
  padding: 10px;
  margin-bottom: 10px;
}
```

现在可以添加显示错误信息的逻辑了。把 <em>toggleImportanceOf</em> 函数改成这样：

```js
  const toggleImportanceOf = id => {
    const note = notes.find(n => n.id === id)
    const changedNote = { ...note, important: !note.important }

    noteService
      .update(id, changedNote).then(returnedNote => {
        setNotes(notes.map(note => note.id !== id ? note : returnedNote))
      })
      .catch(error => {
        // highlight-start
        setErrorMessage(
          `Note '${note.content}' was already removed from server`
        )
        setTimeout(() => {
          setErrorMessage(null)
        }, 5000)
        // highlight-end
        setNotes(notes.filter(n => n.id !== id))
      })
  }
```

发生错误时，我们把一段描述性的错误信息写入 <em>errorMessage</em> state。同时启动一个定时器，五秒后把 <em>errorMessage</em> state 设为 <em>null</em>。

效果如下：

![应用中「笔记已从服务器删除」的错误提示截图](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/2/26e.png)

应用当前状态的代码在 [GitHub](https://github.com/fullstack-hy2020/part2-notes-frontend/tree/part2-7) 的 <i>part2-7</i> 分支中。

### 内联样式

React 还允许直接在代码里写样式，也就是所谓的[内联样式](https://react-cn.github.io/react/tips/inline-styles.html)。

内联样式的思路极其简单：任何 React 组件或元素都可以通过 [style](https://react.dev/reference/react-dom/components/common#applying-css-styles) 属性，接收一组以 JavaScript 对象表示的 CSS 属性。

CSS 规则在 JavaScript 里的写法和普通 CSS 文件略有不同。假设要让某个元素变成绿色斜体，在 CSS 里是这样写的：

```css
{
  color: green;
  font-style: italic;
}
```

而写成 React 内联样式对象则是这样：

```js
{
  color: 'green',
  fontStyle: 'italic'
}
```

每个 CSS 属性都定义为 JavaScript 对象的一个单独属性。像素的数值可以直接写成整数。和普通 CSS 相比的一个主要区别是：带连字符（kebab case，短横线命名）的 CSS 属性要写成 camelCase（驼峰命名）。

我们给应用添加一个页脚组件 <i>Footer</i>，并为它定义内联样式。组件定义在文件 _components/Footer.jsx_ 中，在文件 _App.jsx_ 里这样使用：

```js
const Footer = () => {
  const footerStyle = {
    color: 'green',
    fontStyle: 'italic'
  }

  return (
    <div style={footerStyle}>
      <br />
      <p>
        Note app, Department of Computer Science, University of Helsinki 2025
      </p>
    </div>
  )
}

export default Footer
```

```js
import { useState, useEffect } from 'react'
import Footer from './components/Footer' // highlight-line
import Note from './components/Note'
import Notification from './components/Notification'
import noteService from './services/notes'

const App = () => {
  // ...

  return (
    <div>
      <h1>Notes</h1>

      <Notification message={errorMessage} />

      // ...  

      <Footer /> // highlight-line
    </div>
  )
}
```

内联样式有一些局限。比如，所谓的[伪类](https://developer.mozilla.org/en-US/docs/Web/CSS/Pseudo-classes)就没法直接使用。

内联样式以及给 React 组件添加样式的另外一些方法，和过去的惯例完全背道而驰。传统上认为，最佳实践是把 CSS 与内容（HTML）和功能（JavaScript）彻底分开。按照这一老派思路，目标是把 CSS、HTML 和 JavaScript 分别写在各自的文件里。

实际上，React 的理念与此截然相反。把 CSS、HTML 和 JavaScript 分到不同文件里，在较大的应用中似乎难以扩展，所以 React 按照应用的逻辑功能单元来划分应用。

构成应用功能单元的结构单位就是 React 组件。一个 React 组件定义了组织内容的 HTML、决定功能的 JavaScript 函数，以及组件的样式，全都在一处。这样做是为了创建尽可能独立、可复用的单个组件。

应用最终版本的代码在 [GitHub](https://github.com/fullstack-hy2020/part2-notes-frontend/tree/part2-8) 的 <i>part2-8</i> 分支中。

<div class="tasks">

<h3>练习 2.16.-2.17.</h3>

<h4>2.16: 电话簿，第 11 步</h4>

参照第 2 部分[改进错误信息](https://fullstackopen.com/en/part2/adding_styles_to_react_app#improved-error-message)的例子，在操作成功执行（添加了联系人或修改了号码）后，显示一条持续几秒钟的通知：

![添加成功的绿色提示截图](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/2/27e.png)

<h4>2.17*: 电话簿，第 12 步</h4>

在两个浏览器中打开你的应用。如果**先在浏览器 1 里删除某个人**，稍后又在浏览器 2 里尝试<i>修改这个人的电话号码</i>，会得到下面的错误信息：

![多个浏览器中修改时出现 404 not found 错误信息](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/2/29b.png)

参照第 2 部分 [Promise 与错误](https://fullstackopen.com/en/part2/altering_data_in_server#promises-and-errors)中展示的例子修复这个问题。修改该例子，让操作不成功时向用户显示一条消息。成功和失败事件显示的消息应当看起来不一样：

![错误信息显示在屏幕上而不是控制台中的扩展功能](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/2/28e.png)

**注意**，即使你处理了异常，第一条「404」错误信息仍会打印到控制台。但不应该再看到「Uncaught (in promise) Error」。

</div>

### 几点重要说明

本部分末尾还有几道更有挑战性的练习。现阶段如果太让人头疼，可以先跳过，以后会再回到这些主题。无论如何，这些内容值得通读一遍。

我们在应用里做过一件事，它掩盖了一个非常典型的错误来源。

我们把 state _notes_ 的初始值设成了空数组：

```js
const App = () => {
  const [notes, setNotes] = useState([])

  // ...
}
```

这是个很自然的初始值，因为笔记是一个集合，也就是说这个 state 要存放很多条笔记。

如果这个 state 只保存「一个东西」，更合适的初始值是 _null_，表示一开始 state 里<i>什么都没有</i>。我们看看用这个初始值会发生什么：

```js
const App = () => {
  const [notes, setNotes] = useState(null) // highlight-line

  // ...
}
```

应用崩溃了：

![控制台 TypeError：App 中调用 map 时无法读取 null 的属性](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/2/31a.png)

错误信息给出了出错的原因和位置。引发问题的代码如下：

```js
  // notesToShow gets the value of notes
  const notesToShow = showAll
    ? notes
    : notes.filter(note => note.important)

  // ...

  {notesToShow.map(note =>  // highlight-line
    <Note key={note.id} note={note} />
  )}
```

错误信息是

```bash
Cannot read properties of null (reading 'map')
```

变量 _notesToShow_ 先被赋为 state _notes_ 的值，接着代码试图在一个不存在的对象上（也就是 _null_ 上）调用 _map_ 方法。

原因是什么呢？

Effect Hook 用 _setNotes_ 函数把 _notes_ 设为后端返回的笔记：

```js
  useEffect(() => {
    noteService
      .getAll()
      .then(initialNotes => {
        setNotes(initialNotes)  // highlight-line
      })
  }, [])
```

然而问题在于，副作用函数要到<i>第一次渲染之后</i>才执行。而由于 _notes_ 的初始值是 null：

```js
const App = () => {
  const [notes, setNotes] = useState(null) // highlight-line

  // ...
```

第一次渲染时执行的是下面的代码：

```js
notesToShow = notes

// ...

notesToShow.map(note => ...)
```

这就让应用崩溃了，因为不能在 _null_ 值上调用 _map_ 方法。

当我们把 _notes_ 初始设为空数组时不会报错，因为对空数组调用 _map_ 是允许的。

所以，state 的初始化「掩盖」了一个问题，这个问题源于数据还没有从后端取回来。

绕开这个问题的另一种办法是使用<i>条件渲染</i>：如果组件的 state 还没有正确初始化，就返回 null：

```js
const App = () => {
  const [notes, setNotes] = useState(null) // highlight-line
  // ... 

  useEffect(() => {
    noteService
      .getAll()
      .then(initialNotes => {
        setNotes(initialNotes)
      })
  }, [])

  // do not render anything if notes is still null
  // highlight-start
  if (!notes) { 
    return null 
  }
  // highlight-end

  // ...
} 
```

这样第一次渲染时什么都不渲染。当笔记从后端到达时，副作用函数用 _setNotes_ 设置 state _notes_ 的值。这使组件重新渲染，第二次渲染时笔记就显示到屏幕上了。

如果无法把 state 定义成可以完成首次渲染的形式，基于条件渲染的方法就很合适。

还需要进一步看看的是 useEffect 的第二个参数：

```js
  useEffect(() => {
    noteService
      .getAll()
      .then(initialNotes => {
        setNotes(initialNotes)  
      })
  }, []) // highlight-line
```

<em>useEffect</em> 的第二个参数用来[指定副作用函数运行的频率](https://react.dev/reference/react/useEffect#parameters)。原则是：副作用函数总在组件第一次渲染之后执行，<i>并且</i>在第二个参数的值发生变化时执行。

如果第二个参数是空数组 <em>[]</em>，它的内容永远不变，副作用函数就只在组件第一次渲染后运行。用服务器数据初始化应用 state 时，我们要的正是这样。

不过，有些场合我们希望在其他时机执行副作用函数，例如组件的 state 以某种特定方式变化时。

看看下面这个从 [Exchange rate API](https://www.exchangerate-api.com/) 查询货币汇率的简单应用：

```js
import { useState, useEffect } from 'react'
import axios from 'axios'

const App = () => {
  const [value, setValue] = useState('')
  const [rates, setRates] = useState({})
  const [currency, setCurrency] = useState(null)

  useEffect(() => {
    console.log('effect run, currency is now', currency)

    // skip if currency is not defined
    if (currency) {
      console.log('fetching exchange rates...')
      axios
        .get(`https://open.er-api.com/v6/latest/${currency}`)
        .then(response => {
          setRates(response.data.rates)
        })
    }
  }, [currency])

  const handleChange = (event) => {
    setValue(event.target.value)
  }

  const onSearch = (event) => {
    event.preventDefault()
    setCurrency(value)
  }

  return (
    <div>
      <form onSubmit={onSearch}>
        currency: <input value={value} onChange={handleChange} />
        <button type="submit">exchange rate</button>
      </form>
      <pre>
        {JSON.stringify(rates, null, 2)}
      </pre>
    </div>
  )
}

export default App
```

应用的用户界面是一个表单，在输入框里填写想查询的货币名称。如果该货币存在，应用就渲染它兑其他货币的汇率：

![浏览器中输入 eur 后显示货币汇率，控制台打印出正在获取汇率](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/2/32new.png)

按下按钮时，应用把表单中输入的货币名称写入 state _currency_。

当 _currency_ 得到新值时，应用在副作用函数里从 API 获取它的汇率：

```js
const App = () => {
  // ...
  const [currency, setCurrency] = useState(null)

  useEffect(() => {
    console.log('effect run, currency is now', currency)

    // skip if currency is not defined
    if (currency) {
      console.log('fetching exchange rates...')
      axios
        .get(`https://open.er-api.com/v6/latest/${currency}`)
        .then(response => {
          setRates(response.data.rates)
        })
    }
  }, [currency]) // highlight-line
  // ...
}
```

现在 useEffect Hook 的第二个参数是 _[currency]_。因此副作用函数在第一次渲染后执行，之后<i>每当</i>作为第二个参数的依赖数组 _[currency]_ 发生变化就再次执行。也就是说，state _currency_ 得到新值时，依赖数组的内容改变，副作用函数随之执行。

变量 _currency_ 选 _null_ 作初始值很自然，因为 _currency_ 代表单个事物。初始值 _null_ 表示 state 里还什么都没有，而且用一个简单的 if 语句就能检查变量是否已经赋值。副作用函数里有如下条件

```js
if (currency) { 
  // exchange rates are fetched
}
```

它可以避免在第一次渲染之后、变量 _currency_ 仍是初始值（即 _null_）时就去请求汇率。

于是，如果用户在搜索框里输入例如 <i>eur</i>，应用就用 Axios 向地址 <https://open.er-api.com/v6/latest/eur> 发送 HTTP GET 请求，并把响应存进 _rates_ state。

当用户接着在搜索框里输入另一个值，例如 <i>usd</i>，副作用函数再次执行，向 API 请求新货币的汇率。

这里展示的发 API 请求的方式可能看起来有点别扭。其实这个应用完全可以不用 useEffect，直接在表单提交处理函数里发 API 请求：

```js
  const onSearch = (event) => {
    event.preventDefault()
    axios
      .get(`https://open.er-api.com/v6/latest/${value}`)
      .then(response => {
        setRates(response.data.rates)
      })
  }
```

不过有些情况下这种办法行不通。例如，你<i>可能</i>在练习 2.20 中遇到这样的情况，而 useEffect 可以提供解决办法。注意这很大程度上取决于你选择的做法，比如参考答案就没有用这个技巧。

<div class="tasks">

<h3>练习 2.18.-2.20.</h3>

<h4>2.18* 各国数据，第 1 步</h4>

[https://studies.cs.helsinki.fi/restcountries/](https://studies.cs.helsinki.fi/restcountries/) 上有一个服务，它通过 REST API，以所谓机器可读的格式提供各国的大量信息。请做一个可以查看各个国家信息的应用。

用户界面非常简单。在搜索框里输入查询词，就能找到要显示的国家。

如果匹配查询的国家太多（超过 10 个），就提示用户把查询写得更具体：

![匹配结果过多时的截图](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/2/19b1.png)

如果匹配的国家不超过十个但多于一个，就显示所有匹配查询的国家：

![以列表显示匹配国家的截图](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/2/19b2.png)

当只有一个国家匹配查询时，显示该国的基本数据（例如首都和面积）、国旗和使用的语言：

![国旗和其他属性的截图](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/2/19c3.png)

**注意**：应用能适用于大多数国家就够了。有些国家比较难支持，比如 <i>Sudan</i>，因为它的国名是另一个国家 <i>South Sudan</i> 国名的一部分。这类边缘情况不必操心。

<h4>2.19*: 各国数据，第 2 步</h4>

**这一部分还有很多要做的事，所以别卡在这道练习上！**

改进上一题的应用：当页面上显示多个国家的名称时，每个国家名旁边有一个按钮，按下后显示该国的详细视图：

![为每个国家添加 show 按钮的功能](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/2/19b4.png)

这道题同样只要应用适用于大多数国家即可。名称出现在另一个国家名称中的国家（比如 <i>Sudan</i>）可以忽略。

<h4>2.20*: 各国数据，第 3 步</h4>

在显示单个国家数据的视图中，加上该国首都的天气预报。提供天气数据的服务商有几十家，推荐使用的一个 API 是 [https://openweathermap.org](https://openweathermap.org)。注意，生成的 API 密钥可能要过几分钟才生效。

![添加天气预报后的功能](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/2/19x.png)

如果使用 Open weather map，获取天气图标的方法见[这里](https://openweathermap.org/weather-conditions#Icon-list)。

**注意：**在某些浏览器（例如 Firefox）中，所选的 API 可能返回错误响应，提示不支持 HTTPS 加密，尽管请求 URL 是以 _http://_ 开头的。改用 Chrome 完成练习可以解决这个问题。

**注意：**几乎所有天气服务都需要 api-key。不要把 api-key 提交到版本控制系统！也不要把 api-key 硬编码在源代码里。本练习请改用[环境变量](https://vitejs.dev/guide/env-and-mode.html)保存密钥。在实际应用中，直接从浏览器发送这些密钥被认为是不安全的，因为任何能打开开发者控制台的人都能截获你的密钥！课程下一部分会重点讲如何实现一个独立的后端。

假设 api-key 是 <i>54l41n3n4v41m34rv0</i>，这样启动应用时：

```bash
export VITE_SOME_KEY=54l41n3n4v41m34rv0 && npm run dev // For Linux/macOS Bash
($env:VITE_SOME_KEY="54l41n3n4v41m34rv0") -and (npm run dev) // For Windows PowerShell
set "VITE_SOME_KEY=54l41n3n4v41m34rv0" && npm run dev // For Windows cmd.exe
```

可以从 _import.meta.env_ 对象中取到密钥的值：

```js
const api_key = import.meta.env.VITE_SOME_KEY
// variable api_key now has the value set in startup
```

**注意：**为防止环境变量意外泄露到客户端，只有以 VITE_ 为前缀的变量才会暴露给 Vite。

还要记住，修改环境变量后需要重启开发服务器，改动才会生效。

这是本课程这一部分的最后一道练习。现在该把代码推送到 GitHub，并在[练习提交系统](https://studies.cs.helsinki.fi/stats/courses/fullstackopen)中标记所有完成的练习了。

</div>
