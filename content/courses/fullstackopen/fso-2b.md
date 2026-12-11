> 本页是 Full Stack Open 官方教材（© University of Helsinki，CC BY-NC-SA 3.0）对应章节的官方中文翻译，按原样收录，仅供本校内部非商业学习交流；右侧/下方英文为同一章节的官方英文原文。

让我们继续扩展我们的应用，允许用户添加新的笔记。你可以在[这里](https://github.com/fullstack-hy2020/part2-notes-frontend/tree/part2-1)找到我们当前应用的代码。

### 在组件状态中保存笔记

为了让我们的页面在添加新的笔记时得到更新，最好将笔记存储在<i>App</i>组件的状态中。让我们导入[useState](https://react.dev/reference/react/useState)函数，用它来定义一个状态片段，并将其初始化为props传递的初始笔记数组。

```js
import { useState } from 'react' // highlight-line
import Note from './components/Note'

const App = (props) => { // highlight-line
  const [notes, setNotes] = useState(props.notes) // highlight-line

  return (
    <div>
      <h1>Notes</h1>
      <ul>
        {notes.map(note =>
          <Note key={note.id} note={note} />
        )}
      </ul>
    </div>
  )
}

export default App
```

组件使用<em>useState</em>函数来将存储在<em>notes</em>中的状态片段初始化为props传递的笔记数组：

```js
const App = (props) => {
  const [notes, setNotes] = useState(props.notes)

  // ...
}
```

我们还可以用React开发者工具看到事实确实如此：

![browser showing dev react tools window](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/2/30.png)

如果我们想从一个空的笔记列表开始，我们会把初始值设置为一个空的数组，这样props就用不到了，于是我们可以从函数定义中省略<em>props</em>参数：

```js
const App = () => {
  const [notes, setNotes] = useState([])

  // ...
}
```

让我们先继续使用props中传递的初始值。

接下来，让我们在组件中添加一个HTML[表单](https://developer.mozilla.org/en-US/docs/Learn/HTML/Forms)，用来添加新的笔记。

```js
const App = (props) => {
  const [notes, setNotes] = useState(props.notes)

// highlight-start
  const addNote = (event) => {
    event.preventDefault()
    console.log('button clicked', event.target)
  }
  // highlight-end

  return (
    <div>
      <h1>Notes</h1>
      <ul>
        {notes.map(note =>
          <Note key={note.id} note={note} />
        )}
      </ul>
      // highlight-start
      <form onSubmit={addNote}>
        <input />
        <button type="submit">save</button>
      </form>
      // highlight-end
    </div>
  )
}
```

我们将_addNote_函数作为事件处理函数添加到表单元素中，当点击提交按钮时，就会提交表单，同时调用该函数。

我们使用在[第1章节](https://fullstackopen.com/zh/part1/组件状态，事件处理#事件处理)中讨论的方法来定义我们的事件处理函数：

```js
const addNote = (event) => {
  event.preventDefault()
  console.log('button clicked', event.target)
}
```

<em>event</em>参数是触发调用事件处理函数的[事件](https://react.dev/learn/responding-to-events)。

事件处理函数立即调用<em>event.preventDefault()</em>方法，防止提交表单的默认动作。默认动作会导致页面重新加载，[以及其他一些事情](https://developer.mozilla.org/en-US/docs/Web/API/HTMLFormElement/submit_event)。

存储在_event.target_中的事件目标被记录到控制台。

![](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/2/6e.png)

本例中的目标是我们在组件中定义的表单。

那么我们如何访问表单的<i>input</i>元素中包含的数据呢？

### 受控组件

可以通过很多方法；我们要看的第一个方法是通过使用所谓的[受控组件](https://react.dev/reference/react-dom/components/input#controlling-an-input-with-a-state-variable)。

让我们添加一个用来存储用户提交输入的新状态片段，叫做<em>newNote</em>，**然后**让我们把它设为<i>input</i>元素的<i>value</i>属性：

```js
const App = (props) => {
  const [notes, setNotes] = useState(props.notes)
  // highlight-start
  const [newNote, setNewNote] = useState(
    'a new note...'
  )
  // highlight-end

  const addNote = (event) => {
    event.preventDefault()
    console.log('button clicked', event.target)
  }

  return (
    <div>
      <h1>Notes</h1>
      <ul>
        {notes.map(note =>
          <Note key={note.id} note={note} />
        )}
      </ul>
      <form onSubmit={addNote}>
        <input value={newNote} /> //highlight-line
        <button type="submit">save</button>
      </form>
    </div>
  )
}
```

存储为<em>newNote</em>状态初始值的占位符文本出现在了<i>input</i>元素中，但输入框中的文本不能编辑。控制台显示了一个警告，提示了我们哪里可能出错：

![](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/2/7e.png)

因为我们将<i>App</i>组件的一个状态片段赋值给input元素的<i>value</i>属性，<i>App</i>组件现在[控制](https://reactjs.org/docs/forms.html#controlled-components)了input元素的行为。

为了实现对输入框元素的编辑，我们必须注册一个<i>事件处理函数</i>来将输入框的发生变化同步到组件的状态：

```js
const App = (props) => {
  const [notes, setNotes] = useState(props.notes)
  const [newNote, setNewNote] = useState(
    'a new note...'
  )

  // ...

// highlight-start
  const handleNoteChange = (event) => {
    console.log(event.target.value)
    setNewNote(event.target.value)
  }
// highlight-end

  return (
    <div>
      <h1>Notes</h1>
      <ul>
        {notes.map(note =>
          <Note key={note.id} note={note} />
        )}
      </ul>
      <form onSubmit={addNote}>
        <input
          value={newNote}
          onChange={handleNoteChange} // highlight-line
        />
        <button type="submit">save</button>
      </form>
    </div>
  )
}
```

我们现在已经为表单的<i>input</i>元素的<i>onChange</i>属性注册了一个事件处理函数：

```js
<input
  value={newNote}
  onChange={handleNoteChange}
/>
```

每当<i>input元素发生变化时</i>都会调用事件处理函数。事件处理函数接收事件对象作为其<em>event</em>参数：

```js
const handleNoteChange = (event) => {
  console.log(event.target.value)
  setNewNote(event.target.value)
}
```

事件对象的<em>target</em>属性现在对应于被控制的<i>input</i>元素，而<em>event.target.value</em>指的是该元素的输入值。

注意我们不需要像在<i>onSubmit</i>的事件处理函数中那样调用_event.preventDefault()_方法。这是因为在输入框变化时没有默认动作，这与提交表单时不同。

你可以盯着控制台，看看事件处理函数是如何被调用的：

![](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/2/8e.png)

记得安装[React devtools](https://chrome.google.com/webstore/detail/react-developer-tools/fmkadmapgofadopljbjfkapdkoienihi)了吧？很好。你可以直接在React Devtools标签页中查看状态是如何变化的。

![](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/2/9ea.png)

现在<i>App</i>组件的<em>newNote</em>状态反映了输入框的当前值，这意味着我们可以完成创建新笔记的<em>addNote</em>功能了：

```js
const addNote = (event) => {
  event.preventDefault()
  const noteObject = {
    content: newNote,
    important: Math.random() < 0.5,
    id: String(notes.length + 1),
  }

  setNotes(notes.concat(noteObject))
  setNewNote('')
}
```

首先，我们为笔记创建一个新对象<em>noteObject</em>，它将从组件的<em>newNote</em>状态接收其内容。唯一标识符<i>id</i>是根据笔记的总数生成的。这种方法适用于我们的应用，因为笔记永远不会被删除。在<em>Math.random()</em>函数的帮助下，我们的笔记有50%的几率被标记为重要的。

新笔记通过[第1章节](https://fullstackopen.com/zh/part1/java_script#数组)中介绍过的[concat](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference/Global_Objects/Array/concat)数组方法添加到笔记列表中：

```js
setNotes(notes.concat(noteObject))
```

该方法并不改变原始的<em>notes</em>数组，而是创建<i>一个新的数组副本，将新项添加到最后</i>。这很重要，因为在React中我们必须[永远不要直接改变状态](https://react.dev/learn/updating-objects-in-state#why-is-mutating-state-not-recommended-in-react)！

事件处理函数也通过调用<em>newNote</em>状态的<em>setNewNote</em>函数来重置受控input元素的值：

```js
setNewNote('')
```

你可以在[这个GitHub仓库](https://github.com/fullstack-hy2020/part2-notes-frontend/tree/part2-2)的<i>part2-2</i>分支中找到我们当前应用的全部代码。

### 筛选展示的元素

让我们为我们的应用添加一些新功能，让我们可以选择只查看重要的笔记。

让我们向<i>App</i>组件中添加一个状态片段来跟踪哪些笔记应该被显示：

```js
const App = (props) => {
  const [notes, setNotes] = useState(props.notes)
  const [newNote, setNewNote] = useState('')
  const [showAll, setShowAll] = useState(true) // highlight-line

  // ...
}
```

让我们改变这个组件，让它在<em>notesToShow</em>变量中存储一个要显示的所有笔记的列表。列表的内容取决于组件的状态：

```js
import { useState } from 'react'
import Note from './components/Note'

const App = (props) => {
  const [notes, setNotes] = useState(props.notes)
  const [newNote, setNewNote] = useState('')
  const [showAll, setShowAll] = useState(true)

  // ...

// highlight-start
  const notesToShow = showAll
    ? notes
    : notes.filter(note => note.important === true)
// highlight-end

  return (
    <div>
      <h1>Notes</h1>
      <ul>
        {notesToShow.map(note => // highlight-line
          <Note key={note.id} note={note} />
        )}
      </ul>
      // ...
    </div>
  )
}
```

<em>notesToShow</em>变量的定义相当紧凑：

```js
const notesToShow = showAll
  ? notes
  : notes.filter(note => note.important === true)
```

该定义使用了[条件](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference/Operators/Conditional_Operator)运算符，在许多其他编程语言中也有。

该运算符的功能如下。如果我们有：

```js
const result = condition ? val1 : val2
```

如果<em>condition</em>为true，<em>result</em>变量将被设为<em>val1</em>的值。如果<em>condition</em>为false，<em>result</em>变量将被设为<em>val2</em>的值。

如果<em>showAll</em>的值为false，<em>notesToShow</em>变量将被赋值为一个只包含<em>important</em>属性为true的笔记的列表。筛选的过程是借助数组方法[filter](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference/Global_Objects/Array/filter)完成的：

```js
notes.filter(note => note.important === true)
```

比较运算符实际上是多余的，因为<em>note.important</em>的值不是<i>true</i>就是<i>false</i>，这意味着我们可以简写成：

```js
notes.filter(note => note.important)
```

我们之所以先展示比较运算符，是为了强调一个重要的细节：在JavaScript中，<em>val1 == val2</em>并不是在所有情况下都与预期一样。因此，只用<em>val1 === val2</em>进行比较会更安全。你可以在[这里](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Equality_comparisons_and_sameness)阅读更多关于这个主题的内容。

你可以通过改变<em>showAll</em>状态的初始值来测试筛选的功能。

接下来，让我们添加让用户能够从用户界面上切换应用的<em>showAll</em>状态的功能。

相关的改变如下：

```js
import { useState } from 'react'
import Note from './components/Note'

const App = (props) => {
  const [notes, setNotes] = useState(props.notes)
  const [newNote, setNewNote] = useState('')
  const [showAll, setShowAll] = useState(true)

  // ...

  return (
    <div>
      <h1>Notes</h1>
// highlight-start
      <div>
        <button onClick={() => setShowAll(!showAll)}>
          show {showAll ? 'important' : 'all' }
        </button>
      </div>
// highlight-end
      <ul>
        {notesToShow.map(note =>
          <Note key={note.id} note={note} />
        )}
      </ul>
      // ...
    </div>
  )
}
```

显示的笔记（所有的或者重要的）是用一个按钮控制的。这个按钮的事件处理函数非常简单，所以就直接在按钮元素的属性中定义了。该事件处理函数将_showAll_的值从true切换到false，或者反过来，从false切换回true。

```js
() => setShowAll(!showAll)
```

按钮的文本取决于<em>showAll</em>状态的值：

```js
show {showAll ? 'important' : 'all'}
```

你可以在[这个GitHub仓库](https://github.com/fullstack-hy2020/part2-notes-frontend/tree/part2-3)的<i>part2-3</i>分支中找到我们当前应用的全部代码。

<div class="tasks">

<h3>练习 2.6.~2.10.</h3>

在第一道练习中，我们将开始一个将在后面的练习中进一步开发的应用。在相关的练习集中，只要上交你应用的最终版本即可。你也可以在完成练习集的每一部分后就在git中提交一次，但不强求。

<h4>2.6：电话簿 第1步</h4>

我们来创建一个简单的电话簿。<i>**在这一部分，我们只会向电话簿中添加名字。**</i>

让我们从实现在电话簿中添加人的功能开始。

你可以用下面的代码作为你应用的<i>App</i>组件的起点：

```js
import { useState } from 'react'

const App = () => {
  const [persons, setPersons] = useState([
    { name: 'Arto Hellas' }
  ])
  const [newName, setNewName] = useState('')

  return (
    <div>
      <h2>Phonebook</h2>
      <form>
        <div>
          name: <input />
        </div>
        <div>
          <button type="submit">add</button>
        </div>
      </form>
      <h2>Numbers</h2>
      ...
    </div>
  )
}

export default App
```

<em>newName</em>状态是用来控制表单的input元素的。

有时为了调试的目的，把状态和其他变量渲染成文本是很有用的。你可以暂时在渲染的组件中加入以下元素：

```html
<div>debug: {newName}</div>
```

好好利用我们在第一章节[调试React应用](https://fullstackopen.com/zh/part1/复杂状态，调试_react应用)一章中学到的东西也很重要。[React开发者工具](https://chrome.google.com/webstore/detail/react-developer-tools/fmkadmapgofadopljbjfkapdkoienihi)扩展对于跟踪应用的状态变化<i>非常</i>有用。

在完成这道练习后，你的应用应该如下所示：

![](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/2/10e.png)

注意上图中React开发者工具扩展的使用！

**注意：**

- 你可以用人的名字作为<i>key</i>属性的值

- 记得防止提交HTML表单的默认动作！

<h4>2.7：电话簿 第2步</h4>

防止用户添加已经存在于电话簿中的名字。JavaScript数组有许多合适的[方法](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference/Global_Objects/Array)来完成这个任务。记住在Javascript中[是怎么比较对象是否相等的](https://www.joshbritz.co/posts/why-its-so-hard-to-check-object-equality/)。

当用户试图向电话簿中添加已存在的名字时，用[alert](https://developer.mozilla.org/en-US/docs/Web/API/Window/alert)命令发出警告：

![](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/2/11e.png)

**提示：**当你在构建包含变量值的字符串时，建议使用[模板字符串](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference/Template_literals)：

```js
`${newName} is already added to phonebook`
```

如果<em>newName</em>变量的值是<i>Arto Hellas</i>，模板字符串表达式返回字符串

```js
`Arto Hellas is already added to phonebook`
```

同样的事也可以用更像Java的方式通过加号运算符完成：

```js
newName + ' is already added to phonebook'
```

使用模板字符串是更符合语言习惯的选择，也是真正的JavaScript专家的标志。

<h4>2.8：电话簿 第3步</h4>

扩展你的应用，允许用户向电话簿中添加电话号码。你需要在表单中添加第二个<i>input</i>元素（以及它自己的事件处理函数）：

```js
<form>
  <div>name: <input /></div>
  <div>number: <input /></div>
  <div><button type="submit">add</button></div>
</form>
```

现在该应用可能如下所示。图片中还借助[React开发者工具](https://chrome.google.com/webstore/detail/react-developer-tools/fmkadmapgofadopljbjfkapdkoienihi)显示了应用的状态：

![](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/2/12e.png)

<h4>2.9*：电话簿 第4步</h4>

实现一个搜索字段，可以用来按名字筛选人的列表：

![](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/2/13e.png)

你可以将搜索字段实现为一个<i>input</i>元素，放在HTML表单之外。图片中显示筛选的逻辑是<i>大小写不敏感的</i>，意味着搜索<i>arto</i>也会返回包含大写A的Arto的结果。

**注意：**当你开发新的功能时，在你的应用中“硬编码”一些样本数据往往是有用的，例如：

```js
const App = () => {
  const [persons, setPersons] = useState([
    { name: 'Arto Hellas', number: '040-123456', id: 1 },
    { name: 'Ada Lovelace', number: '39-44-5323523', id: 2 },
    { name: 'Dan Abramov', number: '12-43-234345', id: 3 },
    { name: 'Mary Poppendieck', number: '39-23-6423122', id: 4 }
  ])

  // ...
}
```

这可以使你在测试新功能时不必手动将数据输入到你的应用中。

<h4>2.10：电话簿 第5步</h4>

如果你是在单个组件中实现你的应用的，通过提取合适部分到新的组件中来重构应用。在<i>App</i>根组件中维护应用的状态和所有事件处理函数。

从应用中提取<i>**三个**</i>组件即可。提取这些组件都是不错的选择，例如，搜索筛选器、向电话簿添加新人的表单、显示电话簿中所有人的组件，以及显示一个人详细资料的组件。

在重构之后，应用的根组件可能看起来类似下面。下面这个重构后的根组件只渲染标题，其余的部分则让提取的组件来处理。

```js
const App = () => {
  // ...

  return (
    <div>
      <h2>Phonebook</h2>

      <Filter ... />

      <h3>Add a new</h3>

      <PersonForm
        ...
      />

      <h3>Numbers</h3>

      <Persons ... />
    </div>
  )
}
```

**注意**：如果你在“错误的地方”定义你的组件，你就可能会在这道练习中遇到问题。现在是实践一下上一章节的[不要在组件中定义组件](https://fullstackopen.com/zh/part1/复杂状态，调试_react应用#不要在组件中定义组件)章节的好时机。

</div>
