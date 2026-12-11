> 本页是 Full Stack Open 官方教材（© University of Helsinki，CC BY-NC-SA 3.0）对应章节的官方中文翻译，按原样收录，仅供本校内部非商业学习交流；右侧/下方英文为同一章节的官方英文原文。

本章节的练习与前几部分的练习有些不同。前面部分的练习和这部分的练习[是关于这部分介绍的理论](https://fullstackopen.com/en/part7/custom_hooks#exercises-7-4-7-8) 。

本章节还包含一个[系列练习](https://fullstackopen.com/en/part7/exercises_extending_the_bloglist)，其中我们修改了第4和第5章节中的Bloglist应用，以演练和应用我们所学的技能。

### Hooks

React提供了10种不同的[内置钩子](https://reactjs.org/docs/hooks-reference.html)，其中最常用的是我们已经广泛使用的[useState](https://reactjs.org/docs/hooks-reference.html#usestate)和[useEffect](https://reactjs.org/docs/hooks-reference.html#useeffect)钩子。

在[第五章节](https://fullstackopen.com/en/part5/props_children_and_proptypes#references-to-components-with-ref)中，我们使用了[useImperativeHandle](https://reactjs.org/docs/hooks-reference.html#useimperativehandle)钩子，它允许组件向其他组件提供其功能。

在过去几年中，许多React库已经开始提供基于钩子的apis。[在第6章节](https://fullstackopen.com/en/part6/flux_architecture_and_redux)中，我们使用了来自react-redux库的[useSelector](https://react-redux.js.org/api/hooks#useselector)和[useDispatch](https://react-redux.js.org/api/hooks#usedispatch)钩子来分享我们的redux-store和调度功能到我们的组件。Redux's hook-based api比其旧的、仍然可用的[connect](https://fullstackopen.com/en/part6/connect)API容易使用得多。

我们在[前一部分](https://fullstackopen.com/en/part7/react_router)中介绍的[React Router's](https://reactrouter.com/en/main/start/tutorial)api也是部分基于[hook](https://reacttraining.com/react-router/web/api/Hooks)。它的钩子可以用来访问url参数和_navigation_对象，这允许以编程方式操纵浏览器的url。

正如在[第一章节](https://fullstackopen.com/en/part1/a_more_complex_state_debugging_react_apps#rules-of-hooks)中提到的，钩子不是普通的函数，在使用这些钩子时，我们必须遵守某些[规则或限制](https://reactjs.org/docs/hooks-rules.html)。让我们回顾一下使用钩子的规则，这些规则是逐字复制自React官方文档。

**不要在循环、条件或嵌套函数中调用钩子。**相反，总是在React函数的顶层使用钩子。

**不要从普通的JavaScript函数中调用Hooks。**相反，你可以。

- 从React函数组件调用Hooks。

- 从自定义Hooks中调用Hooks

有一个现有的[ESlint](https://www.npmjs.com/package/eslint-plugin-react-hooks)规则，可以用来验证应用是否正确使用钩子。

Create-react-app有一个现成的规则[eslint-plugin-react-hooks](https://www.npmjs.com/package/eslint-plugin-react-hooks)，如果钩子被以非法的方式使用就会被投诉。

![](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/7/60ea.png)

### Custom hooks

React提供了创建我们自己的[自定义](https://reactjs.org/docs/hooks-custom.html)挂钩的选项。根据React的说法，自定义钩子的主要目的是促进组件中使用的逻辑的重用。

> <i>建立你自己的钩子让你将组件逻辑提取为可重用的函数。</i>

自定义钩子是普通的JavaScript函数，可以使用任何其他钩子，只要它们遵守[钩子规则](https://fullstackopen.com/en/part1/a_more_complex_state_debugging_react_apps#rules-of-hooks)。此外，自定义钩子的名称必须以_use_这个词开头。

我们在[第一章节](https://fullstackopen.com/en/part1/component_state_event_handlers#event-handling)中实现了一个计数器应用，它的值可以递增、递减或重置。该应用的代码如下。

```js
import { useState } from 'react'
const App = (props) => {
  const [counter, setCounter] = useState(0)

  return (
    <div>
      <div>{counter}</div>
      <button onClick={() => setCounter(counter + 1)}>
        plus
      </button>
      <button onClick={() => setCounter(counter - 1)}>
        minus
      </button>
      <button onClick={() => setCounter(0)}>
        zero
      </button>
    </div>
  )
}
```

让我们把计数器的逻辑提取到它自己的自定义钩子中。该钩子的代码如下。

```js
const useCounter = () => {
  const [value, setValue] = useState(0)

  const increase = () => {
    setValue(value + 1)
  }

  const decrease = () => {
    setValue(value - 1)
  }

  const zero = () => {
    setValue(0)
  }

  return {
    value,
    increase,
    decrease,
    zero
  }
}
```

我们的自定义钩子在内部使用_useState_钩子来创建自己的状态。该钩子返回一个对象，其属性包括计数器的值以及操作该值的函数。

React组件可以使用这个钩子，如下图所示。

```js
const App = (props) => {
  const counter = useCounter()

  return (
    <div>
      <div>{counter.value}</div>
      <button onClick={counter.increase}>
        plus
      </button>
      <button onClick={counter.decrease}>
        minus
      </button>
      <button onClick={counter.zero}>
        zero
      </button>
    </div>
  )
}
```

通过这样做，我们可以将_App_组件的状态和它的操作完全提取到_useCounter_钩子中。管理计数器的状态和逻辑现在是自定义钩子的责任。

同样的钩子可以<i>重复使用</i>在应用中记录对左右按钮的点击量。

```js

const App = () => {
  const left = useCounter()
  const right = useCounter()

  return (
    <div>
      {left.value}
      <button onClick={left.increase}>
        left
      </button>
      <button onClick={right.increase}>
        right
      </button>
      {right.value}
    </div>
  )
}
```

应用创建了<i>两个</i>完全独立的计数器。第一个被分配到变量_left_，另一个被分配到变量_right_。

在React中处理表单是有些棘手的。下面的应用向用户展示了一个表单，要求用户输入他们的名字、生日和身高。

```js
const App = () => {
  const [name, setName] = useState('')
  const [born, setBorn] = useState('')
  const [height, setHeight] = useState('')

  return (
    <div>
      <form>
        name:
        <input
          type='text'
          value={name}
          onChange={(event) => setName(event.target.value)}
        />
        <br/>
        birthdate:
        <input
          type='date'
          value={born}
          onChange={(event) => setBorn(event.target.value)}
        />
        <br />
        height:
        <input
          type='number'
          value={height}
          onChange={(event) => setHeight(event.target.value)}
        />
      </form>
      <div>
        {name} {born} {height}
      </div>
    </div>
  )
}
```

表单的每个字段都有自己的状态。为了使表单的状态与用户提供的数据保持同步，我们必须为每个<i>输入</i>元素注册一个适当的<i>onChange</i>处理程序。

让我们定义自己的自定义_useField_钩子，简化表单的状态管理。

```js
const useField = (type) => {
  const [value, setValue] = useState('')

  const onChange = (event) => {
    setValue(event.target.value)
  }

  return {
    type,
    value,
    onChange
  }
}
```

该钩子函数接收输入字段的类型作为参数。该函数返回<i>输入</i>所需的所有属性：其类型、值和onChange处理程序。

这个钩子可以用以下方式使用。

```js
const App = () => {
  const name = useField('text')
  // ...

  return (
    <div>
      <form>
        <input
          type={name.type}
          value={name.value}
          onChange={name.onChange}
        />
        // ...
      </form>
    </div>
  )
}
```

### Spread attributes

我们可以把事情再简化一下。因为_name_对象正好拥有<i>input</i>元素期望接收的所有属性作为props，我们可以用[spread syntax](https://reactjs.org/docs/jsx-in-depth.html#spread-attributes)以如下方式将props传递给该元素。

```js
<input {...name} />
```

正如React文档中的[示例](https://reactjs.org/docs/jsx-in-depth.html#spread-attributes)所说，以下两种向组件传递props的方式达到的结果完全相同。

```js
<Greeting firstName='Arto' lastName='Hellas' />

const person = {
  firstName: 'Arto',
  lastName: 'Hellas'
}

<Greeting {...person} />
```

应用被简化成以下格式。

```js
const App = () => {
  const name = useField('text')
  const born = useField('date')
  const height = useField('number')

  return (
    <div>
      <form>
        name:
        <input  {...name} />
        <br/>
        birthdate:
        <input {...born} />
        <br />
        height:
        <input {...height} />
      </form>
      <div>
        {name.value} {born.value} {height.value}
      </div>
    </div>
  )
}
```

当与同步表单状态有关的令人不快的细枝末节被封装在我们的自定义钩子中时，处理表单的工作就被大大简化。

自定义钩子显然不仅仅是一个重用的工具，它们还提供了一个更好的方法来将我们的代码划分为更小的模块化部分。

### More about hooks

互联网开始充斥着越来越多与钩子有关的有用材料。下面这些资料值得一看。

* [Awesome React Hooks Resources](https://github.com/rehooks/awesome-react-hooks)

* [Gabe Ragland的易懂的React Hook食谱](https://usehooks.com/)

* [为什么React Hooks要依靠调用顺序？](https://overreacted.io/why-do-hooks-rely-on-call-order/)

<div class="tasks">

### Exercises 7.4.-7.8.

我们将继续使用[react router](https://fullstackopen.com/en/part7/react_router#exercises-7-1-7-3)一章中的应用。

#### 7.4: anecdotes and hooks step1

用我们之前定义的_useField_自定义钩子简化你的应用的名言警句创建形式。

保存你的应用的自定义钩子的一个自然位置是在<i>/src/hooks/index.js</i>文件。

如果你使用[命名导出](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference/Statements/export#Description)而不是默认导出。

```js
import { useState } from 'react'

export const useField = (type) => { // highlight-line
  const [value, setValue] = useState('')

  const onChange = (event) => {
    setValue(event.target.value)
  }

  return {
    type,
    value,
    onChange
  }
}

// modules can have several named exports
export const useAnotherHook = () => { // highlight-line
  // ...
}
```

那么[导入](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference/Statements/import)会以如下方式发生。

```js
import  { useField } from './hooks'

const App = () => {
  // ...
  const username = useField('text')
  // ...
}
```

#### 7.5: anecdotes and hooks step2

在表单中添加一个按钮，你可以用它来清除所有的输入字段。

![](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/7/61ea.png)

扩展<i>useField</i>钩子的功能，使其提供一个新的<i>reset</i>操作来清除字段。

根据你的解决方案，你可能会在你的控制台看到以下警告。

![](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/7/62ea.png)

我们将在下一个练习中回到这个警告。

#### 7.6: anecdotes and hooks step3

如果你的解决方案没有导致控制台中出现警告，你已经完成了这个练习。

如果你在控制台中看到了警告，请进行必要的修改，以摆脱_prop `reset\` on \<input\> tag_控制台的无效值警告。

这个警告的原因是，在对你的应用进行修改后，以下表达式。

```js
<input {...content}/>
```

本质上，与此相同。

```js
<input
  value={content.value}
  type={content.type}
  onChange={content.onChange}
  reset={content.reset} // highlight-line
/>
```

<i>input</i>元素不应该被赋予一个<i>reset</i>属性。

一个简单的修复方法是不使用传播语法，把所有的表单都写成这样。

```js
<input
  value={username.value}
  type={username.type}
  onChange={username.onChange}
/>
```

如果我们这样做，我们会失去<i>useField</i>钩子所提供的大部分好处。取而代之的是，想出一个既能解决这个问题，又能方便使用传播语法的方案。

#### 7.7: country hook

让我们回到练习[2.12-14](https://fullstackopen.com/en/part2/getting_data_from_server#exercises-2-11-2-14)。

使用https://github.com/fullstack-hy2020/country-hook 中的代码作为你的出发点。

该应用可用于从https://restcountries.com/ 界面搜索一个国家的详细信息。如果找到一个国家，就会显示这个国家的详细信息。

![](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/7/69ea.png)

如果没有找到国家，会向用户显示一条信息。

![](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/7/70ea.png)

该应用在其他方面是完整的，但在这个练习中，你必须实现一个自定义钩子_useCountry_，它可以用来搜索作为参数给钩子的国家的细节。

使用api端点[全名](https://restcountries.com/#api-endpoints-v2-full-name)在你的自定义钩子的_useEffect_钩子中获取一个国家的详细信息。

注意在这个练习中，使用useEffect's [第二个参数](https://reactjs.org/docs/hooks-reference.html#conditionally-firing-an-effect)数组来控制效果函数的执行时间是很重要的。

#### 7.8: ultimate hooks

负责与前面部分的笔记应用的后端通信的应用的代码如下所示：

```js
import axios from 'axios'
const baseUrl = '/api/notes'

let token = null

const setToken = newToken => {
  token = `bearer ${newToken}`
}

const getAll = async () => {
  const response = await axios.get(baseUrl)
  return response.data
}

const create = async newObject => {
  const config = {
    headers: { Authorization: token },
  }

  const response = await axios.post(baseUrl, newObject, config)
  return response.data
}

const update = async (id, newObject) => {
  const response = await axios.put(`${ baseUrl } /${id}`, newObject)
  return response.data
}

export default { getAll, create, update, setToken }
```

我们注意到，这段代码绝不是针对我们的应用处理笔记的事实。除去_baseUrl_变量的值，同样的代码可以在博文程序中重复使用，用于处理与后端的通信。

将与后端通信的代码提取到它自己的_useResource_钩中。它足以实现获取所有资源和创建一个新的资源。

你可以为https://github.com/fullstack-hy2020/ultimate-hooks 仓库中的项目做练习。这个项目的<i>App</i>组件如下。

```js
const App = () => {
  const content = useField('text')
  const name = useField('text')
  const number = useField('text')

  const [notes, noteService] = useResource('http://localhost:3005/notes')
  const [persons, personService] = useResource('http://localhost:3005/persons')

  const handleNoteSubmit = (event) => {
    event.preventDefault()
    noteService.create({ content: content.value })
  }

  const handlePersonSubmit = (event) => {
    event.preventDefault()
    personService.create({ name: name.value, number: number.value})
  }

  return (
    <div>
      <h2>notes</h2>
      <form onSubmit={handleNoteSubmit}>
        <input {...content} />
        <button>create</button>
      </form>
      {notes.map(n => <p key={n.id}>{n.content}</p>)}

      <h2>persons</h2>
      <form onSubmit={handlePersonSubmit}>
        name <input {...name} /> <br/>
        number <input {...number} />
        <button>create</button>
      </form>
      {persons.map(n => <p key={n.id}>{n.name} {n.number}</p>)}
    </div>
  )
}
```

_useResource_自定义钩子像状态钩子一样返回一个包含两个项目的数组。数组的第一项包含所有单独的资源，数组的第二项是一个对象，可用于操作资源集合，如创建新的资源。

如果你正确地实现了这个钩子，它可以同时用于笔记和电话号码（用_npm run server_命令启动服务器，端口为3005）。

![](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/5/21e.png)

</div>
