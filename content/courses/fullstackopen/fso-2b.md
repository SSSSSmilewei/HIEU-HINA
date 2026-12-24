> 来源：Full Stack Open 官方英文教材（© University of Helsinki，CC BY-NC-SA 3.0）。中文为海纳协会机器辅助翻译的非官方译文，仅抽查校对，按同一协议共享，仅供非商业学习；版权归原作者所有。

我们继续扩展应用，让用户可以添加新笔记。当前应用的代码见[这里](https://github.com/fullstack-hy2020/part2-notes-frontend/tree/part2-1)。

### 把笔记保存到组件 state 中

要让页面在添加新笔记时更新，最好把笔记存到 <i>App</i> 组件的 state 里。我们导入 [useState](https://react.dev/reference/react/useState) 函数，用它定义一个 state，初始值设为通过 props 传入的初始笔记数组。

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

组件用 <em>useState</em> 函数把 <em>notes</em> 这个 state 初始化为 props 传入的笔记数组：

```js
const App = (props) => { 
  const [notes, setNotes] = useState(props.notes) 

  // ...
}
```

还可以用 React Developer Tools 确认事实确实如此：

![显示 React 开发者工具窗口的浏览器](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/2/30.png)

如果想从一个空的笔记列表开始，就把初始值设为空数组；这样就用不到 props，可以从函数定义里省掉 <em>props</em> 参数：

```js
const App = () => { 
  const [notes, setNotes] = useState([]) 

  // ...
}  
```

我们暂时还是用 props 传入的初始值。

接下来给组件添加一个用于新增笔记的 HTML [表单](https://developer.mozilla.org/en-US/docs/Learn/HTML/Forms)。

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

我们给表单元素添加了事件处理函数 _addNote_，点击提交按钮提交表单时会调用它。

我们用[第 1 部分](https://fullstackopen.com/en/part1/component_state_event_handlers#event-handling)讨论过的方法来定义事件处理函数：

```js
const addNote = (event) => {
  event.preventDefault()
  console.log('button clicked', event.target)
}
```

<em>event</em> 参数就是触发事件处理函数调用的那个[事件](https://react.dev/learn/responding-to-events)：

事件处理函数一上来就调用 <em>event.preventDefault()</em> 方法，阻止表单提交的默认行为。默认行为会导致页面重新加载，[以及其他一些事情](https://developer.mozilla.org/en-US/docs/Web/API/HTMLFormElement/submit_event)。

保存在 _event.target_ 中的事件目标会打印到控制台：

![点击按钮后控制台打印出表单对象](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/2/6e.png)

这里的目标就是我们在组件中定义的那个表单。

那么怎样访问表单里 <i>input</i> 元素中的数据呢？

### 受控组件

做法有很多种；我们先看第一种：使用所谓的[受控组件（controlled component）](https://react.dev/reference/react-dom/components/input#controlling-an-input-with-a-state-variable)。

我们添加一个名为 <em>newNote</em> 的 state 来保存用户提交的输入，**并**把它设为 <i>input</i> 元素的 <i>value</i> 属性：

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

作为 <em>newNote</em> state 初始值的占位文字出现在 <i>input</i> 元素里，但输入框中的文字无法编辑。控制台显示了一条警告，提示了可能的问题：

![提供了 value 属性却没有 onChange 的控制台错误](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/2/7e.png)

我们把 <i>App</i> 组件的一个 state 赋给了输入框的 <i>value</i> 属性，所以现在由 <i>App</i> 组件来[控制](https://react.dev/reference/react-dom/components/input#controlling-an-input-with-a-state-variable)输入框的行为。

要让输入框可以编辑，必须注册一个<i>事件处理函数</i>，把输入框的变化同步到组件的 state：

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

现在我们给表单 <i>input</i> 元素的 <i>onChange</i> 属性注册了一个事件处理函数：

```js
<input
  value={newNote}
  onChange={handleNoteChange}
/>
```

每当<i>输入框发生变化</i>，事件处理函数就会被调用。它通过 <em>event</em> 参数接收事件对象：

```js
const handleNoteChange = (event) => {
  console.log(event.target.value)
  setNewNote(event.target.value)
}
```

事件对象的 <em>target</em> 属性现在对应受控的 <i>input</i> 元素，<em>event.target.value</em> 就是该元素的输入值。

注意，这里不需要像在 <i>onSubmit</i> 事件处理函数里那样调用 _event.preventDefault()_ 方法。因为和提交表单不同，输入框内容变化没有默认行为。

可以在控制台里观察事件处理函数是怎样被调用的：

![输入文字时控制台出现多次打印](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/2/8e.png)

你肯定记得装 [React devtools](https://chrome.google.com/webstore/detail/react-developer-tools/fmkadmapgofadopljbjfkapdkoienihi) 了吧？很好。在 React Devtools 标签页里可以直接看到 state 是怎么变化的：

![React devtools 中的 state 也随输入变化](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/2/9ea.png)

现在 <i>App</i> 组件的 <em>newNote</em> state 反映了输入框的当前值，这样就可以写完用于创建新笔记的 <em>addNote</em> 函数了：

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

首先创建一个新的笔记对象 <em>noteObject</em>，它的内容来自组件的 <em>newNote</em> state。唯一标识 <i>id</i> 根据笔记总数生成。这种方法在我们的应用里可行，因为笔记永远不会被删除。借助 <em>Math.random()</em> 函数，笔记有 50% 的概率被标记为重要。

新笔记用 [concat](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference/Global_Objects/Array/concat) 数组方法添加到笔记列表中，这个方法在[第 1 部分](https://fullstackopen.com/en/part1/java_script#arrays)介绍过：

```js
setNotes(notes.concat(noteObject))
```

该方法不会修改原来的 <em>notes</em> 数组，而是创建<i>一个在末尾添加了新元素的数组副本</i>。这一点很重要，因为在 React 中[绝对不要直接修改 state](https://react.dev/learn/updating-objects-in-state#why-is-mutating-state-not-recommended-in-react)！

事件处理函数还调用 <em>newNote</em> state 的 <em>setNewNote</em> 函数，把受控输入框的值重置：

```js
setNewNote('')
```

当前应用的完整代码在[这个 GitHub 仓库](https://github.com/fullstack-hy2020/part2-notes-frontend/tree/part2-2)的 <i>part2-2</i> 分支中。

### 筛选要显示的元素

我们给应用增加一个新功能：可以只查看重要的笔记。

给 <i>App</i> 组件添加一个 state，记录应该显示哪些笔记：

```js
const App = (props) => {
  const [notes, setNotes] = useState(props.notes) 
  const [newNote, setNewNote] = useState('')
  const [showAll, setShowAll] = useState(true) // highlight-line
  
  // ...
}
```

我们修改组件，让它把所有要显示的笔记组成列表存到 <em>notesToShow</em> 变量中。列表中有哪些项取决于组件的 state：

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

<em>notesToShow</em> 变量的定义相当紧凑：

```js
const notesToShow = showAll
  ? notes
  : notes.filter(note => note.important === true)
```

这个定义用到了[条件](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference/Operators/Conditional_Operator)运算符，很多其他编程语言里也有。

这个运算符的工作方式如下。假设有：

```js
const result = condition ? val1 : val2
```

如果 <em>condition</em> 为 true，<em>result</em> 变量就被赋为 <em>val1</em> 的值；如果 <em>condition</em> 为 false，<em>result</em> 变量就被赋为 <em>val2</em> 的值。

如果 <em>showAll</em> 的值为 false，<em>notesToShow</em> 变量就会得到一个只包含 <em>important</em> 属性为 true 的笔记的列表。筛选借助数组的 [filter](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference/Global_Objects/Array/filter) 方法完成：

```js
notes.filter(note => note.important === true)
```

这里的比较运算符是多余的，因为 <em>note.important</em> 的值要么是 <i>true</i>，要么是 <i>false</i>，所以可以直接写成：

```js
notes.filter(note => note.important)
```

先展示比较运算符的写法，是为了强调一个重要细节：在 JavaScript 中，<em>val1 == val2</em> 并不总是按预期工作。因此做比较时，只用 <em>val1 === val2</em> 更安全。关于这个话题的更多内容见[这里](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Equality_comparisons_and_sameness)。

修改 <em>showAll</em> state 的初始值，就可以测试筛选功能。

接下来增加功能，让用户能在界面上切换应用的 <em>showAll</em> state。

相关改动如下：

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
          show {showAll ? 'important' : 'all'}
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

显示哪些笔记（全部还是只看重要的）由一个按钮控制。按钮的事件处理函数非常简单，所以直接定义在按钮元素的属性里。它把 _showAll_ 的值在 true 和 false 之间来回切换：

```js
() => setShowAll(!showAll)
```

按钮上的文字取决于 <em>showAll</em> state 的值：

```js
show {showAll ? 'important' : 'all'}
```

当前应用的完整代码在[这个 GitHub 仓库](https://github.com/fullstack-hy2020/part2-notes-frontend/tree/part2-3)的 <i>part2-3</i> 分支中。

<div class="tasks">

<h3>练习 2.6.-2.10.</h3>

第一道练习里，我们开始做一个应用，后面的练习会继续完善它。对于相互关联的一组练习，只需提交应用的最终版本即可。你也可以每完成其中一步就单独提交一个 commit，但并非必须。

<h4>2.6: 电话簿，第 1 步</h4>

我们来做一个简单的电话簿。<i>**在这一部分，我们只往电话簿里添加名字。**</i>

先从实现「向电话簿添加联系人」开始。

可以用下面的代码作为应用 <i>App</i> 组件的起点：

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

<em>newName</em> state 用于控制表单中的输入框。

有时为了调试，把 state 和其他变量渲染成文本会很有用。可以临时在渲染的组件里加上下面这个元素：

```html
<div>debug: {newName}</div>
```

把我们在第 1 部分[调试 React 应用](https://fullstackopen.com/en/part1/a_more_complex_state_debugging_react_apps)一节学到的东西用起来也很重要。要追踪应用 state 中发生的变化，[React 开发者工具](https://chrome.google.com/webstore/detail/react-developer-tools/fmkadmapgofadopljbjfkapdkoienihi)扩展<i>极其</i>有用。

完成这道练习后，应用应该大致是这样：

![练习 2.6 完成后的截图](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/2/10e.png)

注意上图中用到了 React 开发者工具扩展！

**注意：**

- 可以用联系人的名字作为 <i>key</i> 属性的值
- 记得阻止 HTML 表单提交的默认行为！

<h4>2.7: 电话簿，第 2 步</h4>

阻止用户添加电话簿中已经存在的名字。JavaScript 数组有很多合适的[方法](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference/Global_Objects/Array)可以完成这个任务。别忘了 JavaScript 中[对象相等性是如何判断的](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Equality_comparisons_and_sameness)。

当用户尝试这样做时，用 [alert](https://developer.mozilla.org/en-US/docs/Web/API/Window/alert) 命令发出警告：

![浏览器弹窗：该用户已存在于电话簿中](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/2/11e.png)

**提示：**拼接包含变量值的字符串时，推荐使用[模板字符串](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference/Template_literals)：

```js
`${newName} is already added to phonebook`
```

如果 <em>newName</em> 变量的值是 <i>Arto Hellas</i>，这个模板字符串表达式返回的字符串是

```js
`Arto Hellas is already added to phonebook`
```

也可以用加号运算符，以更像 Java 的方式做到同样的事：

```js
newName + ' is already added to phonebook'
```

使用模板字符串是更地道的做法，也是真正 JavaScript 专业人士的标志。

<h4>2.8: 电话簿，第 3 步</h4>

扩展应用，让用户可以向电话簿添加电话号码。需要在表单中加第二个 <i>input</i> 元素（以及它自己的事件处理函数）：

```js
<form>
  <div>name: <input /></div>
  <div>number: <input /></div>
  <div><button type="submit">add</button></div>
</form>
```

到这一步，应用大致是这个样子。图中还借助 [React 开发者工具](https://chrome.google.com/webstore/detail/react-developer-tools/fmkadmapgofadopljbjfkapdkoienihi)显示了应用的 state：

![练习 2.8 示例截图](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/2/12e.png)

<h4>2.9*: 电话簿，第 4 步</h4>

实现一个搜索框，可以按名字筛选联系人列表：

![练习 2.9 的搜索框](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/2/13e.png)

搜索框可以实现为放在 HTML 表单之外的一个 <i>input</i> 元素。图中展示的筛选逻辑<i>不区分大小写</i>，也就是说，搜索词 <i>arto</i> 也会返回包含大写 A 的 Arto 的结果。

**注意：**开发新功能时，在应用里「硬编码」一些假数据往往很有用，例如：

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

这样测试新功能时就不用手动往应用里录入数据了。

<h4>2.10: 电话簿，第 5 步</h4>

如果你把应用写在了单个组件里，请重构它，把合适的部分提取成新组件。应用的 state 和所有事件处理函数保留在根组件 <i>App</i> 中。

从应用中提取出<i>**三个**</i>组件就够了。适合独立成组件的例如：搜索筛选框、向电话簿添加新联系人的表单、渲染电话簿中所有联系人的组件，以及渲染单个联系人详情的组件。

重构之后，应用的根组件可以类似下面这样。下面这个重构后的根组件只渲染标题，其余交给提取出来的组件处理。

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

**注意**：如果你把组件定义在「错误的地方」，做这道练习时可能会遇到问题。现在正好复习一下上一部分的[不要在组件内部定义组件](https://fullstackopen.com/en/part1/a_more_complex_state_debugging_react_apps#do-not-define-components-within-components)一节。

</div>
