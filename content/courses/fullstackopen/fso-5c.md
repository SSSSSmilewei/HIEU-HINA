> 来源：Full Stack Open 官方英文教材（© University of Helsinki，CC BY-NC-SA 3.0）。中文为海纳协会机器辅助翻译的非官方译文，仅抽查校对，按同一协议共享，仅供非商业学习；版权归原作者所有。

测试 React 应用有很多种方式。下面来看看。

本课程以前用 Facebook 开发的 [Jest](http://jestjs.io/) 库测试 React 组件。现在我们改用 Vite 开发者推出的新一代测试工具 [Vitest](https://vitest.dev/)。除了配置之外，两个库提供相同的编程接口，所以测试代码几乎没有区别。

先安装 Vitest 和模拟 Web 浏览器的 [jsdom](https://github.com/jsdom/jsdom) 库：

```
npm install --save-dev vitest jsdom
```

除了 Vitest，我们还需要另一个测试库，帮我们为测试目的渲染组件。目前最好的选择是 [react-testing-library](https://github.com/testing-library/react-testing-library)，它近来人气增长很快。用 [jest-dom](https://github.com/testing-library/jest-dom) 库来增强测试的表达能力也很值得。

用下面的命令安装这些库：

```js
npm install --save-dev @testing-library/react @testing-library/jest-dom
```

写第一个测试之前，需要做一些配置。

在 <i>package.json</i> 文件中添加一个运行测试的脚本：

```js 
{
  "scripts": {
    // ...
    "test": "vitest run"
  }
  // ...
}
```

在项目根目录创建文件 _testSetup.js_，内容如下

```js
import { afterEach } from 'vitest'
import { cleanup } from '@testing-library/react'
import '@testing-library/jest-dom/vitest'

afterEach(() => {
  cleanup()
})
```

现在，每个测试之后都会执行 _cleanup_ 函数，重置用来模拟浏览器的 jsdom。

把 _vite.config.js_ 文件扩展成这样

```js
export default defineConfig({
  // ...
  test: {
    environment: 'jsdom',
    globals: true,
    setupFiles: './testSetup.js', 
  }
})
```

有了 _globals: true_，测试中就不需要导入 _describe_、_test_ 和 _expect_ 这类关键字了。

先为负责渲染笔记的组件写测试：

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

注意，<i>li</i> 元素的 [CSS](https://react.dev/learn#adding-styles) 属性 className 值为 <i>note</i>，测试中可以用它来访问这个组件。

### 在测试中渲染组件

测试写在 <i>src/components/Note.test.jsx</i> 文件中，它和组件本身在同一个目录。

第一个测试验证组件渲染出了笔记的内容：

```js
import { render, screen } from '@testing-library/react'
import Note from './Note'

test('renders content', () => {
  const note = {
    content: 'Component testing is done with react-testing-library',
    important: true
  }

  render(<Note note={note} />)

  const element = screen.getByText('Component testing is done with react-testing-library')
  expect(element).toBeDefined()
})
```

完成初始配置后，测试用 react-testing-library 提供的 [render](https://testing-library.com/docs/react-testing-library/api#render) 函数渲染组件：

```js
render(<Note note={note} />)
```

通常 React 组件渲染到 [DOM](https://developer.mozilla.org/en-US/docs/Web/API/Document_Object_Model)。我们用的 render 方法以适合测试的形式渲染组件，而不把它渲染到 DOM 上。

可以用 [screen](https://testing-library.com/docs/queries/about#screen) 对象访问渲染出的组件。我们用 screen 的 [getByText](https://testing-library.com/docs/queries/bytext) 方法查找包含笔记内容的元素，并确认它存在：

```js
  const element = screen.getByText('Component testing is done with react-testing-library')
  expect(element).toBeDefined()
```

元素是否存在用 Vitest 的 [expect](https://vitest.dev/api/expect.html#expect) 命令检查。expect 为它的参数生成一个断言，可以用各种条件函数检验这个断言是否成立。这里用的是 [toBeDefined](https://vitest.dev/api/expect.html#tobedefined)，它检查 expect 的参数 _element_ 是否存在。

用 _npm test_ 命令运行测试：

```js
$ npm test

> notes-frontend@0.0.0 test
> vitest run

 RUN  v3.2.3 /home/vejolkko/repot/fullstack-examples/notes-frontend

 ✓ src/components/Note.test.jsx (1 test) 19ms
   ✓ renders content 18ms

 Test Files  1 passed (1)
      Tests  1 passed (1)
   Start at  14:31:54
   Duration  874ms (transform 51ms, setup 169ms, collect 19ms, tests 19ms, environment 454ms, prepare 87ms)
```

Eslint 对测试中的关键字 _test_ 和 _expect_ 有意见。在 <i>eslint.config.js</i> 文件中添加如下配置就能解决：

```js
// ...

export default [
  // ...
  // highlight-start
  {
    files: ['**/*.test.{js,jsx}'],
    languageOptions: {
      globals: {
        ...globals.vitest
      }
    }
  }
  // highlight-end
]
```

这样就告诉了 ESLint，Vitest 的关键字在测试文件中是全局可用的。

### 测试文件的位置

React 中关于测试文件放哪里（至少）有[两种不同的约定](https://medium.com/@JeffLombardJr/organizing-tests-in-jest-17fc431ff850)。我们按当前的标准创建测试文件，把它们放在被测组件所在的目录。

另一种约定是把测试文件「正常地」存放在单独的 _test_ 目录里。无论选哪种约定，几乎可以保证总有人认为它是错的。

我不喜欢把测试和应用代码放在同一个目录里。不过我们暂时还是这样做，因为这是小项目中最常见的做法。

### 在组件中查找内容

react-testing-library 包提供了很多种检查被测组件内容的方式。实际上，我们测试里的 _expect_ 根本不需要：

```js
import { render, screen } from '@testing-library/react'
import Note from './Note'

test('renders content', () => {
  const note = {
    content: 'Component testing is done with react-testing-library',
    important: true
  }

  render(<Note note={note} />)

  const element = screen.getByText('Component testing is done with react-testing-library')

  expect(element).toBeDefined() // highlight-line
})
```

如果 _getByText_ 找不到要找的元素，测试就会失败。

_getByText_ 命令默认查找只包含**作为参数传入的文本**、别无其他内容的元素。假设某个组件像下面这样把文本渲染到一个 HTML 元素中：

```js
const Note = ({ note, toggleImportance }) => {
  const label = note.important
    ? 'make not important' : 'make important'

  return (
    <li className='note'>
      Your awesome note: {note.content} // highlight-line
      <button onClick={toggleImportance}>{label}</button>
    </li>
  )
}

export default Note
```

测试所用的 _getByText_ 方法<i>找不到</i>这个元素：

```js
test('renders content', () => {
  const note = {
    content: 'Does not work anymore :(',
    important: true
  }

  render(<Note note={note} />)

  const element = screen.getByText('Does not work anymore :(')

  expect(element).toBeDefined()
})
```

如果想查找<i>包含</i>该文本的元素，可以用一个额外的选项：

```js
const element = screen.getByText(
  'Does not work anymore :(', { exact: false }
)
```

或者用 _findByText_ 方法：

```js
const element = await screen.findByText('Does not work anymore :(')
```

要注意，与其他 _ByText_ 方法不同，_findByText_ 返回的是 Promise！

有些场合，这类方法的另一种形式 _queryByText_ 很有用。它返回元素，但找不到时<i>不会抛出异常</i>。

例如，可以用它来确认某个内容<i>没有渲染</i>到组件中：

```js
test('does not render this', () => {
  const note = {
    content: 'This is a reminder',
    important: true
  }

  render(<Note note={note} />)

  const element = screen.queryByText('do not want this thing to be rendered')
  expect(element).toBeNull()
})
```

还有其他方法，比如 [getByTestId](https://testing-library.com/docs/queries/bytestid/)，它根据专为测试而设的 id 字段查找元素。

也可以用 [CSS 选择器](https://developer.mozilla.org/en-US/docs/Web/CSS/CSS_Selectors)查找渲染出的元素，方法是使用 [container](https://testing-library.com/docs/react-testing-library/api/#container-1) 对象的 [querySelector](https://developer.mozilla.org/en-US/docs/Web/API/Document/querySelector) 方法。container 是 render 返回的字段之一：

```js
import { render, screen } from '@testing-library/react'
import Note from './Note'

test('renders content', () => {
  const note = {
    content: 'Component testing is done with react-testing-library',
    important: true
  }

  const { container } = render(<Note note={note} />) // highlight-line

// highlight-start
  const div = container.querySelector('.note')
  expect(div).toHaveTextContent(
    'Component testing is done with react-testing-library'
  )
  // highlight-end
})
```

不过，建议优先使用 <i>container</i> 对象和 CSS 选择器以外的方法来查找元素。CSS 属性经常可以在不影响应用功能的情况下改动，而用户并不知道它们的存在。最好根据用户可见的特征查找元素，例如用 _getByText_ 方法。这样测试能更好地模拟组件的实际性质，以及用户在屏幕上找元素的方式。

### 调试测试

编写测试时，通常会遇到各种各样的问题。

_screen_ 对象有一个 [debug](https://testing-library.com/docs/dom-testing-library/api-debugging#screendebug) 方法，可以把组件的 HTML 打印到终端。如果把测试改成这样：

```js
import { render, screen } from '@testing-library/react'
import Note from './Note'

test('renders content', () => {
  const note = {
    content: 'Component testing is done with react-testing-library',
    important: true
  }

  render(<Note note={note} />)

  screen.debug() // highlight-line

  // ...

})
```

HTML 就会打印到控制台：

```js
console.log
  <body>
    <div>
      <li
        class="note"
      >
        Component testing is done with react-testing-library
        <button>
          make not important
        </button>
      </li>
    </div>
  </body>
```

也可以用同一个方法把指定的元素打印到控制台：

```js
import { render, screen } from '@testing-library/react'
import Note from './Note'

test('renders content', () => {
  const note = {
    content: 'Component testing is done with react-testing-library',
    important: true
  }

  render(<Note note={note} />)

  const element = screen.getByText('Component testing is done with react-testing-library')

  screen.debug(element)  // highlight-line

  expect(element).toBeDefined()
})
```

现在打印出的是指定元素的 HTML：

```js
  <li
    class="note"
  >
    Component testing is done with react-testing-library
    <button>
      make not important
    </button>
  </li>
```

### 在测试中点击按钮

除了显示内容，<i>Note</i> 组件还要保证：按下笔记对应的按钮时，事件处理函数 _toggleImportance_ 会被调用。

安装一个让模拟用户输入更方便一些的库 [user-event](https://testing-library.com/docs/user-event/intro)：

```bash
npm install --save-dev @testing-library/user-event
```

测试这个功能可以这样做：

```js
import { render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event' // highlight-line
import Note from './Note'

// ...

test('clicking the button calls event handler once', async () => {
  const note = {
    content: 'Component testing is done with react-testing-library',
    important: true
  }
  
  const mockHandler = vi.fn()  // highlight-line

  render(
    <Note note={note} toggleImportance={mockHandler} />  // highlight-line
  )

  const user = userEvent.setup()  // highlight-line
  const button = screen.getByText('make not important')  // highlight-line
  await user.click(button)  // highlight-line

  expect(mockHandler.mock.calls).toHaveLength(1)  // highlight-line
})
```

这个测试中有几点很有意思。事件处理函数是用 Vitest 定义的[模拟（mock）](https://vitest.dev/api/mock)函数：

```js
const mockHandler = vi.fn()
```

启动一个 [session](https://testing-library.com/docs/user-event/setup/) 与渲染出的组件交互：

```js
const user = userEvent.setup()
```

测试<i>根据文本</i>在渲染出的组件中找到按钮，并点击该元素：

```js
const button = screen.getByText('make not important')
await user.click(button)
```

点击用 userEvent 库的 [click](https://testing-library.com/docs/user-event/convenience/#click) 方法完成。

测试的期望用 [toHaveLength](https://vitest.dev/api/expect.html#tohavelength) 验证<i>模拟函数</i>恰好被调用了一次：

```js
expect(mockHandler.mock.calls).toHaveLength(1)
```

对模拟函数的调用保存在模拟函数对象的 [mock.calls](https://vitest.dev/api/mock#mock-calls) 数组中。

[模拟对象和模拟函数](https://en.wikipedia.org/wiki/Mock_object)是测试中常用的[桩（stub）](https://en.wikipedia.org/wiki/Method_stub)组件，用来替换被测组件的依赖。借助 mock，可以返回写死的响应，也可以验证模拟函数被调用了几次、用了什么参数。

在我们的例子里，模拟函数是绝佳选择，因为用它很容易验证该方法恰好被调用了一次。

### <i>Togglable</i> 组件的测试

我们为 <i>Togglable</i> 组件写几个测试，如下所示：

```js
import { render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import Togglable from './Togglable'

describe('<Togglable />', () => {
  beforeEach(() => {
    render(
      <Togglable buttonLabel="show...">
        <div>togglable content</div>
      </Togglable>
    )
  })

  test('renders its children', () => {
    screen.getByText('togglable content')
  })

  test('at start the children are not displayed', () => {
    const element = screen.getByText('togglable content')
    expect(element).not.toBeVisible()
  })

  test('after clicking the button, children are displayed', async () => {
    const user = userEvent.setup()
    const button = screen.getByText('show...')
    await user.click(button)

    const element = screen.getByText('togglable content')
    expect(element).toBeVisible()
  })
})
```

_beforeEach_ 函数在每个测试之前调用，它渲染出 <i>Togglable</i> 组件。

第一个测试验证 <i>Togglable</i> 组件渲染了它的子组件

```js
<div>
  togglable content
</div>
```

其余测试用 _toBeVisible_ 方法验证 <i>Togglable</i> 组件的子组件起初不可见，也就是 <i>div</i> 元素的样式包含 _{ display: 'none' }_。另一个测试验证按下按钮后组件可见，也就是说用来隐藏它的样式<i>不再</i>赋给组件。

再添加一个测试，验证点击组件的第二个按钮可以隐藏已显示的内容：

```js
describe('<Togglable />', () => {

  // ...

  test('toggled content can be closed', async () => {
    const user = userEvent.setup()
    const button = screen.getByText('show...')
    await user.click(button)

    const closeButton = screen.getByText('cancel')
    await user.click(closeButton)

    const element = screen.getByText('togglable content')
    expect(element).not.toBeVisible()
  })
})
```

### 测试表单

之前的测试里，我们已经用 [user-event](https://testing-library.com/docs/user-event/intro) 的 _click_ 函数点击按钮。

```js
const user = userEvent.setup()
const button = screen.getByText('show...')
await user.click(button)
```

也可以用 <i>userEvent</i> 模拟文本输入。

我们为 <i>NoteForm</i> 组件写一个测试。组件代码如下。

```js
import { useState } from 'react'

const NoteForm = ({ createNote }) => {
  const [newNote, setNewNote] = useState('')

  const addNote = event => {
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

表单的工作方式是调用作为 props 接收的函数 _createNote_，并传入新笔记的详细内容。

测试如下：

```js
import { render, screen } from '@testing-library/react'
import NoteForm from './NoteForm'
import userEvent from '@testing-library/user-event'

test('<NoteForm /> updates parent state and calls onSubmit', async () => {
  const createNote = vi.fn()
  const user = userEvent.setup()

  render(<NoteForm createNote={createNote} />)

  const input = screen.getByRole('textbox')
  const sendButton = screen.getByText('save')

  await user.type(input, 'testing a form...')
  await user.click(sendButton)

  expect(createNote.mock.calls).toHaveLength(1)
  expect(createNote.mock.calls[0][0].content).toBe('testing a form...')
})
```

测试用 [getByRole](https://testing-library.com/docs/queries/byrole) 函数获取输入框。

userEvent 的 [type](https://testing-library.com/docs/user-event/utility#type) 方法用来向输入框写入文本。

测试的第一个期望确保提交表单会调用 _createNote_ 方法。
第二个期望检查事件处理函数是用正确的参数调用的，也就是填写表单后创建出了内容正确的笔记。

值得一提的是，老朋友 _console.log_ 在测试里照常工作。例如，如果想看看模拟对象保存的调用是什么样子，可以这样做

```js
test('<NoteForm /> updates parent state and calls onSubmit', async() => {
  const user = userEvent.setup()
  const createNote = vi.fn()

  render(<NoteForm createNote={createNote} />)

  const input = screen.getByRole('textbox')
  const sendButton = screen.getByText('save')

  await user.type(input, 'testing a form...')
  await user.click(sendButton)

  console.log(createNote.mock.calls) // highlight-line
})
```

测试运行过程中，控制台会打印出如下内容：

```
[ [ { content: 'testing a form...', important: true } ] ]
```

### 关于查找元素

假设表单有两个输入框

```js
const NoteForm = ({ createNote }) => {
  // ...

  return (
    <div>
      <h2>Create a new note</h2>

      <form onSubmit={addNote}>
        <input
          value={newNote}
          onChange={event => setNewNote(event.target.value)}
        />
        // highlight-start
        <input
          value={...}
          onChange={...}
        />
        // highlight-end
        <button type="submit">save</button>
      </form>
    </div>
  )
}
```

那么我们测试中查找输入框的写法

```js
const input = screen.getByRole('textbox')
```

会导致错误：

![node 错误显示使用 getByRole 时有两个 textbox 元素](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/5/40.png)

错误信息建议使用 <i>getAllByRole</i>。测试可以这样修复：

```js
const inputs = screen.getAllByRole('textbox')

await user.type(inputs[0], 'testing a form...')
```

<i>getAllByRole</i> 方法现在返回一个数组，正确的输入框是数组的第一个元素。不过这种做法有点可疑，因为它依赖输入框的顺序。

如果给输入框定义了 <i>label</i>，就可以用 getByLabelText 方法通过它定位输入框。例如给输入框加一个 label：

```js
  // ...
  <label> // highlight-line
    content // highlight-line
    <input
      value={newNote}
      onChange={event => setNewNote(event.target.value)}
    />
  </label> // highlight-line
  // ...
```

测试就可以这样定位输入框：

```js
test('<NoteForm /> updates parent state and calls onSubmit', async () => {
  const user = userEvent.setup()
  const createNote = vi.fn()

  render(<NoteForm createNote={createNote} />) 

  const input = screen.getByLabelText('content') // highlight-line
  const sendButton = screen.getByText('save')

  await user.type(input, 'testing a form...')
  await user.click(sendButton)

  expect(createNote.mock.calls).toHaveLength(1)
  expect(createNote.mock.calls[0][0].content).toBe('testing a form...')
})
```

输入框经常带有 <i>placeholder</i> 占位文字，提示用户应该输入什么。给我们的表单加一个 placeholder：

```js
const NoteForm = ({ createNote }) => {
  // ...

  return (
    <div>
      <h2>Create a new note</h2>

      <form onSubmit={addNote}>
        <input
          value={newNote}
          onChange={event => setNewNote(event.target.value)}
          placeholder='write note content here' // highlight-line 
        />
        <input
          value={...}
          onChange={...}
        />    
        <button type="submit">save</button>
      </form>
    </div>
  )
}
```

现在用 [getByPlaceholderText](https://testing-library.com/docs/queries/byplaceholdertext) 方法很容易找到正确的输入框：

```js
test('<NoteForm /> updates parent state and calls onSubmit', async () => {
  const user = userEvent.setup()
  const createNote = vi.fn()

  render(<NoteForm createNote={createNote} />) 

  const input = screen.getByPlaceholderText('write note content here') // highlight-line 
  const sendButton = screen.getByText('save')

  await user.type(input, 'testing a form...')
  await user.click(sendButton)

  expect(createNote.mock.calls).toHaveLength(1)
  expect(createNote.mock.calls[0][0].content).toBe('testing a form...')
})
```

有时候，用上述方法找到正确的元素会比较困难。这种情况下，另一个选择是 _render_ 返回的 _container_ 对象的 <i>querySelector</i> 方法，[本部分前面](https://fullstackopen.com/en/part5/testing_react_apps#searching-for-content-in-a-component)提到过。在测试中可以用它配合任意 CSS 选择器查找元素。

比如，我们给输入框定义一个唯一的 _id_：

```js
const NoteForm = ({ createNote }) => {
  // ...

  return (
    <div>
      <h2>Create a new note</h2>

      <form onSubmit={addNote}>
        <input
          value={newNote}
          onChange={event => setNewNote(event.target.value)}
          id='note-input' // highlight-line 
        />
        <input
          value={...}
          onChange={...}
        />    
        <button type="submit">save</button>
      </form>
    </div>
  )
}
```

在测试中就可以这样找到输入元素：

```js
const { container } = render(<NoteForm createNote={createNote} />)

const input = container.querySelector('#note-input')
```

不过，测试里我们还是坚持用 _getByPlaceholderText_。

### 测试覆盖率

用下面的命令运行测试，就能轻松得知测试的[覆盖率（coverage）](https://vitest.dev/guide/coverage.html#coverage)。

```js
npm test -- --coverage
```

第一次运行该命令时，Vitest 会询问是否要安装所需的库 _@vitest/coverage-v8_。安装它，然后再运行一次命令：

![终端中的测试覆盖率输出](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/5/18new.png)

<i>coverage</i> 目录中会生成一份 HTML 报告。
报告会告诉我们每个组件中哪些代码行没有被测试：

![测试覆盖率的 HTML 报告](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/5/19newer.png)

把目录 <i>coverage/</i> 添加到 <i>.gitignore</i> 文件，让它的内容不纳入版本控制：

```js
//...

coverage/
```

当前应用的完整代码可以在[这个 GitHub 仓库](https://github.com/fullstack-hy2020/part2-notes-frontend/tree/part5-8)的 <i>part5-8</i> 分支中找到。

<div class="tasks">

### 练习 5.13.-5.16.

#### 5.13：博客列表测试，第 1 步

编写一个测试，检查显示博客的组件默认渲染博客的标题和作者，但不渲染其 URL 和点赞数。

按需给组件添加 CSS 类来辅助测试。

#### 5.14：博客列表测试，第 2 步

编写一个测试，检查点击控制详情显示的按钮后，会显示博客的 URL 和点赞数。

#### 5.15：博客列表测试，第 3 步

编写一个测试，确保点击两次 <i>like</i> 按钮时，组件作为 props 接收的事件处理函数被调用两次。

#### 5.16：博客列表测试，第 4 步

为新建博客表单编写测试。测试应检查：创建新博客时，表单用正确的详细信息调用它作为 props 接收的事件处理函数。

</div>

### 前端集成测试

在教材的上一部分，我们为后端编写了集成测试，通过后端提供的 API 测试它的逻辑并连接数据库。编写这些测试时，我们有意决定不写单元测试，因为那个后端的代码相当简单，应用中的 bug 很可能出现在更复杂的场景里，单元测试并不擅长应对。

到目前为止，我们的前端测试都是单元测试，验证各个组件单独工作正确。单元测试有时很有用，但即使是一套全面的单元测试，也不足以验证应用作为整体能正常工作。

我们也可以为前端编写集成测试。集成测试检验多个组件之间的协作。它比单元测试难得多，因为比如需要模拟来自服务器的数据。
我们选择把精力放在编写端到端测试上，用它测试整个应用。本部分下一章将讲解端到端测试。

### 快照测试

Vitest 提供了一种与「传统」测试完全不同的方式，叫做[快照（snapshot）](https://vitest.dev/guide/snapshot)测试。快照测试的有趣之处在于开发者不需要自己定义任何测试，采用起来非常简单。

基本原理是：把组件改动之后定义的 HTML 代码，与改动之前的 HTML 代码做比较。

如果快照发现组件定义的 HTML 有变化，那么要么是新功能，要么是意外造成的「bug」。组件的 HTML 代码发生变化时，快照测试会通知开发者。开发者必须告诉 Vitest 这个变化是有意的还是无意的。如果 HTML 代码的变化出乎意料，这强烈暗示存在 bug，而借助快照测试，开发者能轻松发现这类潜在问题。
