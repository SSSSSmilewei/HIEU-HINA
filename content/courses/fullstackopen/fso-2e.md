> 本页是 Full Stack Open 官方教材（© University of Helsinki，CC BY-NC-SA 3.0）对应章节的官方中文翻译，按原样收录，仅供本校内部非商业学习交流；右侧/下方英文为同一章节的官方英文原文。

我们目前的笔记应用的外观是相当简陋的。在[练习0.2](https://fullstackopen.com/zh/part0/web_应用的基础设施#练习-0-1-0-6)中，作业是阅读Mozilla的[CSS教程](https://developer.mozilla.org/en-US/docs/Learn/Getting_started_with_the_web/CSS_basics)。

让我们看一下如何在React应用中添加样式。有几种不同的方法，我们将在后面看一下其他的方法。首先，我们将以传统的方式向我们的应用添加CSS；把CSS写入单个文件中，不使用[CSS预处理器](https://developer.mozilla.org/en-US/docs/Glossary/CSS_preprocessor)（尽管我们将在后面学习到，实际上我们并非完全没有使用）。

让我们在<i>src</i>目录下添加一个新的<i>index.css</i>文件，然后在<i>main.jsx</i>文件中导入它来将其添加到应用：

```js
import './index.css'
```

让我们在<i>index.css</i>文件中添加以下CSS规则：

```css
h1 {
  color: green;
}
```

CSS规则包括<i>选择器</i>和<i>声明</i>。选择器定义了规则应该应用于哪些元素。上面的选择器是<i>h1</i>，因此选择器将匹配我们应用中所有<i>h1</i>标题的标签。

声明将_color_属性设为值<i>green</i>。

一条CSS规则可以包含任意数量的属性。让我们修改前面的规则，通过定义字体样式为<i>italic</i>，把文字变成草体。

```css
h1 {
  color: green;
  font-style: italic;  // highlight-line
}
```

通过使用[不同类型的CSS选择器](https://developer.mozilla.org/en-US/docs/Web/CSS/CSS_Selectors)，可以实现许多匹配元素的方法。

如果我们想把我们的样式应用于，比方说，每一条笔记，我们可以使用选择器<i>li</i>，因为所有的笔记都被包裹在<i>li</i>标签里：

```js
const Note = ({ note, toggleImportance }) => {
  const label = note.important
    ? 'make not important'
    : 'make important';

  return (
    <li>
      {note.content}
      <button onClick={toggleImportance}>{label}</button>
    </li>
  )
}
```

让我们在我们的样式表中加入以下规则（因为我对优雅的网页设计的知识接近于零，所以这些样式并没有什么意义）：

```css
li {
  color: grey;
  padding-top: 3px;
  font-size: 15px;
}
```

使用元素类型来定义CSS规则是有点问题的。如果我们的应用包含其他的<i>li</i>标签，它们也会应用同样的样式规则。

如果我们想把我们的样式专门应用于笔记，那么最好使用[类选择器](https://developer.mozilla.org/en-US/docs/Web/CSS/Class_selectors)。

在通常的HTML中，类的定义是<i>class</i>属性的值：

```html
<li class="note">some text...</li>
```

在React中，我们必须使用[className](https://react.dev/learn#adding-styles)属性而不是class属性。考虑到这一点，让我们对我们的<i>Note</i>组件做如下修改：

```js
const Note = ({ note, toggleImportance }) => {
  const label = note.important
    ? 'make not important'
    : 'make important';

  return (
    <li className='note'> // highlight-line
      {note.content}
      <button onClick={toggleImportance}>{label}</button>
    </li>
  )
}
```

类选择器是用_.classname_语法定义的：

```css
.note {
  color: grey;
  padding-top: 5px;
  font-size: 15px;
}
```

现在如果你在应用中添加其他<i>li</i>元素，它们就不会受上述样式规则的影响了。

### 改进错误信息

我们之前用<em>alert</em>方法实现了当用户试图切换已删除笔记的重要性时显示的错误信息。让我们把这个错误信息实现为它自己的React组件。

组件很简单：

```js
const Notification = ({ message }) => {
  if (message === null) {
    return null
  }

  return (
    <div className='error'>
      {message}
    </div>
  )
}
```

如果<em>message</em> props的值是<em>null</em>，那么就不会在屏幕上渲染信息，而在其他情况下，会把信息渲染到一个div元素中。

让我们向<i>App</i>组件中添加一个叫做<i>errorMessage</i>的新状态片段。让我们用一些错误信息来初始化它，这样我们就可以立即测试我们的组件：

```js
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

然后让我们添加一个适合错误信息的样式规则：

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

现在我们准备添加显示错误信息的逻辑。让我们将<em>toggleImportanceOf</em>函数改成：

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

当发生错误时，我们把错误信息的描述添加到<em>errorMessage</em>状态中。同时，我们启动一个定时器，在五秒后将<em>errorMessage</em>状态设为<em>null</em>。

结果看起来是这样的：

![](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/2/26e.png)

我们应用当前状态的代码可以在[GitHub](https://github.com/fullstack-hy2020/part2-notes-frontend/tree/part2-7)上的<i>part2-7</i>分支找到。

### 内联样式

在React中也可以直接在代码中编写样式，即所谓的[内联样式](https://react-cn.github.io/react/tips/inline-styles.html)。

定义内联样式的想法非常简单。可以将一组CSS属性作为JavaScript对象通过[style](https://reactjs.org/docs/dom-elements.html#style)属性提供给任何React组件或元素。

JavaScript中的CSS规则定义与普通的CSS文件略有不同。比方说，我们想给某个元素加上绿色和斜体。CSS中会是这样的：

```css
{
  color: green;
  font-style: italic;
}
```

但定义成React内联样式的对象是这样的：

```js
{
  color: 'green',
  fontStyle: 'italic'
}
```

每个CSS属性都被定义为JavaScript对象的一个单独的属性。像素的数字值可以简单地用整数定义。和普通CSS相比的一个主要区别是，CSS属性是用连字符*-*连接的（烤串命名法），JavaScript对象的属性是用驼峰式命名法（camelCase）的。

让我们向我们的应用中添加一个脚注组件，<i>Footer</i>，并为其定义内联样式。组件像下面定义在文件_components/Footer.jsx_中，并在_App.jsx_文件中使用：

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

内联样式有某些限制。例如，不能直接使用所谓的[伪类](https://developer.mozilla.org/en-US/docs/Web/CSS/Pseudo-classes)。

内联样式以及一些其他为React组件添加样式的方法完全违背了旧的惯例。传统上，人们认为最好的做法是将CSS与内容（HTML）和功能（JavaScript）完全分开。根据这一传统的思想，我们要将CSS、HTML和JavaScript分开写成单独的文件。

React的哲学事实上与此截然相反。由于将CSS、HTML和JavaScript分离到不同的文件中，似乎会使大型应用不能很好地扩展，所以React将应用的划分建立在其逻辑功能实体的基础上。

构成应用功能实体的结构单元是React组件。一个React组件定义了构造内容的HTML，决定功能的JavaScript函数，以及组件的样式；所有内容都在一个地方定义。这是为了创建尽可能独立和可重复使用的单个组件。

我们应用的最终版本的代码可以在[GitHub](https://github.com/fullstack-hy2020/part2-notes-frontend/tree/part2-8)上的<i>part2-8</i>分支中找到。

<div class="tasks">

<h3>练习 2.16.~2.17.</h3>

<h4>2.16：电话簿 第11步</h4>

参考第2章节中[改进错误信息](https://fullstackopen.com/zh/part2/给_react应用加点样式#改进错误信息)的例子，在执行了成功的操作（添加了一个人或更改了一个号码）后，显示一个持续几秒钟的通知：

![](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/2/27e.png)

<h4>2.17*：电话簿 第12步</h4>

在两个浏览器中打开你的应用。**如果你在浏览器1中删除一个人**，然后又在浏览器2中尝试<i>更改这个人的电话号码</i>，你会得到以下错误信息：

![](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/2/29b.png)

按照第2章节中[Promise和错误](https://fullstackopen.com/zh/part2/修改服务端的数据#promise和错误)所示的例子来修复这个问题。修改这个例子，使用户在操作不成功时显示一条信息。操作不成功时显示的信息应与操作成功时的看起来不同：

![](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/2/28e.png)

**注意**即使你处理了异常，第一个“404”的错误信息也会打印到控制台。但你应该看不到“Uncaught (in promise) Error”了。

</div>

### 一些重要的注意事项

在本部分的最后，有一些更具挑战性的练习。如果这些练习让你感到头疼，可以先跳过，我们后面会再次回到这些主题。无论如何，这部分的材料都值得阅读。

在我们的应用中，我们做的一件事掩盖了一个非常典型的错误来源。

我们将状态_notes_的初始值设为一个空数组：

```js
const App = () => {
  const [notes, setNotes] = useState([])

  // ...
}
```

这是一个非常自然的初始值，因为_notes_是一组笔记，也就是说，状态将存储许多笔记。

如果状态只保存“一个东西”，更合适的初始值是 _null_，表示一开始状态中<i>什么都没有</i>。让我们看看如果使用_null_为初始值会发生什么：

```js
const App = () => {
  const [notes, setNotes] = useState(null) // highlight-line

  // ...
}
```

应用崩溃了：

![](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/2/31a.png)

错误信息给出了错误的原因和位置。导致问题的代码如下：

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

变量_notesToShow_首先被赋值为状态_notes_的值，然后代码尝试对一个不存在的对象，也就是_null_，调用_map_方法。

这是什么原因呢？

Effect Hook使用函数_setNotes_将_notes_设为后端返回的笔记：

```js
  useEffect(() => {
    noteService
      .getAll()
      .then(initialNotes => {
        setNotes(initialNotes)  // highlight-line
      })
  }, [])
```

然而，问题在于Effect只在<i>第一次渲染之后</i>执行。

并且因为_notes_的初始值是null：

```js
const App = () => {
  const [notes, setNotes] = useState(null) // highlight-line

  // ...
```

在第一次渲染时，以下代码被执行：

```js
notesToShow = notes

// ...

notesToShow.map(note => ...)
```

这导致应用崩溃，因为我们不能对_null_值调用_map_方法。

当我们将_notes_的初始值设为空数组时，就不会出现错误，因为空数组是可以调用_map_的。

因此，状态的初始化“掩盖”了由于数据尚未从后端获取而导致的问题。

另一种解决问题的方法是使用<i>条件渲染</i>，如果组件状态未被正确初始化，则返回null：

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

因此，在第一次渲染时，不会渲染任何内容。当笔记从后端到达时，Effect使用函数_setNotes_来设状态_notes_的值。这会导致组件再次渲染，于是在第二次渲染时，笔记会被渲染到屏幕上。

基于条件渲染的方法适用于无法定义状态以致无法首次渲染的情况。

另一件我们还需要进一步观察的事情是useEffect的第二个参数：

```js
  useEffect(() => {
    noteService
      .getAll()
      .then(initialNotes => {
        setNotes(initialNotes)
      })
  }, []) // highlight-line
```

<em>useEffect</em>的第二个参数用于[指定Effect的运行频率](https://react.dev/reference/react/useEffect#parameters)。原则是Effect总是在组件第一次渲染后<i>以及</i>第二个参数的值发生变化时执行。

如果第二个参数是一个空数组<em>[]</em>，它的内容永远不会改变，于是Effect只会在组件第一次渲染后运行。这正是我们在从服务端初始化应用状态时所需要的。

然而，有些情况下我们还希望在其他时候执行 Effect，例如当组件的状态以特定方式发生变化时。

考虑以下用于从[Exchange rate API](https://www.exchangerate-api.com/)查询货币汇率的简单应用：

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

该应用的用户界面有一个表单，用户可以在输入框中输入想要查询的货币的名称。如果货币存在，应用会渲染该货币和其他货币的汇率：

![](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/2/32new.png)

在按下按钮时，应用将表单中输入的货币名称设为状态_currency_。

当_currency_得到新值时，应用会在Effect函数中从API获取其汇率：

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

现在useEffect Hook的第二个参数是_[currency]_。因此，Effect函数会在第一次渲染后执行，并且<i>总是</i>在表发生变化，也就是函数的第二个参数_[currency]_的值发生变化时执行。也就是说，每当状态_currency_获得新值时，表的内容发生变化，Effect函数被执行。

选择_null_作为变量_currency_的初始值是很自然的，因为_currency_只代表一件物品。初始值_null_表示状态中尚无任何内容，并且可以简单通过if语句检查变量是否已被赋值。Effect有以下条件：

```js
if (currency) {
  // exchange rates are fetched
}
```

这可以防止首次渲染后在变量_currency_仍然是初始值_null_的时候立即请求汇率。

所以如果用户在搜索框中输入例如<i>eur</i>，应用会使用axios向地址<https://open.er-api.com/v6/latest/eur>发送HTTP GET请求，并将响应存储在_rates_状态中。

当用户随后在搜索框中输入另一个值，例如<i>usd</i>，Effect函数会再次执行，并通过API请求新货币的汇率。

这里展示的进行API请求的方法可能看起来有点不方便。

这个特定的应用完全可以不使用useEffect，而直接在表单的提交处理函数中进行API请求：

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

然而在有些情况下，这种方法是行不通的。例如，你<i>可能</i>会在练习2.20中遇到这种行不通的情况，此时可以使用useEffect来解决。注意这在很大程度上取决于你选择的方法，例如，model solution就没有使用这一技巧。

<div class="tasks">

<h3>练习2.18.~2.20.</h3>

<h4>2.18*：各国数据，第1步</h4>

你可以在[https://studies.cs.helsinki.fi/restcountries/](https://studies.cs.helsinki.fi/restcountries/)找到一个服务，它通过REST API以所谓机器可读的格式提供关于不同国家的许多信息。做一个可以让你查看不同国家信息的应用。

用户界面非常简单。通过在搜索框里输入一个搜索查询来找到要显示的国家。

如果有太多（超过10个）国家符合查询条件，则提示用户查得再具体些：

![](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/2/19b1.png)

如果有十个及以下，但超过一个国家，那么就会显示所有符合查询条件的国家：

![](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/2/19b2.png)

如果只有一个国家符合查询条件，则显示该国的基本数据（如首都和面积）、国旗和使用的语言：

![](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/2/19c3.png)

**注意**：你的应用对大多数国家都有效就可以了。有些国家，如<i>苏丹（Sudan）</i>，可能很难支持，因为这个国家的名字是另一个国家<i>南苏丹（South Sudan）</i>名字的一部分。你不需要担心这些边缘情况。

<h4>2.19*：各国数据，第2步</h4>

**这部分还有很多事情要做，所以不要在这道练习上卡住！**

改进前一道练习中的应用，使得当页面上显示多个国家的名字时，在国名旁边有一个按钮，按下后会展示该国家：

![](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/2/19b4.png)

在这道练习中，也只要让你的应用对大多数国家都有效就足够了。可以忽略那些名字出现在另一个国家名字中的国家，如<i>苏丹</i>。

<h4>2.20*：各国数据，第3步</h4>

在显示单个国家数据的界面中，添加该国首都的天气预报。有许多提供天气数据的API。一个建议的API是[https://openweathermap.org](https://openweathermap.org)。注意生成的API密钥可能需要过一段时间才会有效。

![](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/2/19x.png)

如果你使用Open weather map，[这里](https://openweathermap.org/weather-conditions#Icon-list)描述了如何获取天气图标。

**注意：**在某些浏览器（比如Firefox）中，你选用的API可能会发送一个错误响应，这表明不支持HTTPS加密，尽管请求的URL以_http://_ 开头。这个问题可以通过使用Chrome完成练习来解决。

**注意：**几乎所有的气象服务都需要你有api密钥才能使用。不要把api密钥保存到源代码管理（如git）中！也不要在你的源代码中硬编码api密钥。而是用[环境变量](https://vitejs.dev/guide/env-and-mode.html)来保存这道练习中使用的密钥。在实际的应用中，直接在浏览器中发送这些密钥是不安全的，因为任何能打开开发者控制台的人都可以窃取你的密钥！我们将在课程的下一章节集中实现独立的后端。

假设api密钥是<i>54l41n3n4v41m34rv0</i>，这么启动应用后：

```bash
export VITE_SOME_KEY=54l41n3n4v41m34rv0 && npm run dev // For Linux/macOS Bash
($env:VITE_SOME_KEY="54l41n3n4v41m34rv0") -and (npm run dev) // For Windows PowerShell
set "VITE_SOME_KEY=54l41n3n4v41m34rv0" && npm run dev // For Windows cmd.exe
```

你就可以通过_import.meta.env_对象来访问密钥的值：

```js
const api_key = import.meta.env.VITE_SOME_KEY
// variable api_key now has the value set in startup
```

**注意：**为了防止环境变量意外泄露到客户端，只有以VITE_开头的变量才对Vite可见。

同时记得如果你更改了环境变量，你需要重启开发服务端来使更改生效。

这是课程中这一章节的最后一道练习。是时候把你的代码推送到GitHub，并在[练习上交系统](https://studies.cs.helsinki.fi/stats/courses/fullstackopen)中标记你所有完成的练习了。

</div>
