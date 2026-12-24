> 来源：Full Stack Open 官方英文教材（© University of Helsinki，CC BY-NC-SA 3.0）。中文为海纳协会机器辅助翻译的非官方译文，仅抽查校对，按同一协议共享，仅供非商业学习；版权归原作者所有。

接下来，我们实现一个 React 应用，让它使用我们刚做好的 GraphQL 服务器。

服务器目前的代码在 [GitHub](https://github.com/fullstack-hy2020/graphql-phonebook-backend/tree/part8-3) 上，分支为 <i>part8-3</i>。

理论上，我们可以直接用 HTTP POST 请求来使用 GraphQL。下面是用 Postman 做这件事的例子：

![Postman 显示向 localhost:4000 graphql 发送 allPersons 查询](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/8/8x.png)

通信方式是向 <http://localhost:4000/graphql> 发送 HTTP POST 请求。查询本身是一个字符串，作为 <i>query</i> 键的值发送。

我们可以用 Axios 来处理 React 应用与 GraphQL 之间的通信。不过大多数时候这样做并不明智。更好的办法是使用一个更高层的库，由它把通信中不必要的细节封装起来。

目前有两个不错的选择：Facebook 的 [Relay](https://facebook.github.io/relay/)，以及 [Apollo Client](https://www.apollographql.com/docs/react/)，后者是上一节所用那个库的客户端部分。两者中 Apollo 的流行程度远远领先，本节也使用它。

### Apollo 客户端

我们创建一个新的 React 应用，并安装 [Apollo 客户端](https://www.apollographql.com/docs/react/get-started/)所需的依赖。

```bash
npm install @apollo/client graphql
```

把 <i>main.jsx</i> 文件的默认内容替换为下面的程序骨架：

```js
import { StrictMode } from 'react'
import { createRoot } from 'react-dom/client'
import App from './App.jsx'

import { ApolloClient, gql, HttpLink, InMemoryCache } from '@apollo/client'

const client = new ApolloClient({
  link: new HttpLink({
    uri: 'http://localhost:4000',
  }),
  cache: new InMemoryCache(),
})

const query = gql`
  query {
    allPersons {
      name
      phone
      address {
        street
        city
      }
      id
    }
  }
`

client.query({ query }).then((response) => {
  console.log(response.data)
})

createRoot(document.getElementById('root')).render(
  <StrictMode>
    <App />
  </StrictMode>,
)
```

代码开头创建了一个新的 [client](https://www.apollographql.com/docs/react/get-started#step-3-initialize-apolloclient) 对象，随后用它向服务器发送查询：

```js
client.query({ query }).then((response) => {
  console.log(response.data)
})
```

服务器的响应打印到控制台上：

![开发者工具中显示包含 3 个人的 allPersons 数组](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/8/9a.png)

构成查询的模板字面量前面加了一个 _gql_ 标签，它从 @apollo/client 包中导入：

```js
import { ApolloClient, gql, HttpLink, InMemoryCache } from '@apollo/client' // highlight-line

// ...

const query = gql // highlight-line `
  query {
    allPersons {
      name
      phone
      address {
        street
        city
      }
      id
    }
  }
`
```

有了这个标签，VS Code 的 GraphQL 扩展和其他工具就能识别出这段定义是 GraphQL，从而提供编辑器语法高亮等功能。在服务器端，我们是通过在模板字面量前加类型注释来达到同样效果的，因为服务器使用的 @apollo/server 库没有提供对应的 _gql_ 标签。

应用可以通过 *client* 对象与 GraphQL 服务器通信。用 [ApolloProvider](https://www.apollographql.com/docs/react/get-started#step-4-connect-your-client-to-react) 包裹 <i>App</i> 组件，就能让应用里的所有组件都访问到这个客户端。

```js
import { StrictMode } from 'react'
import { createRoot } from 'react-dom/client'
import App from './App.jsx'

import { ApolloClient, gql, HttpLink, InMemoryCache } from '@apollo/client'
import { ApolloProvider } from '@apollo/client/react' // highlight-line

const client = new ApolloClient({
  link: new HttpLink({
    uri: 'http://localhost:4000',
  }),
  cache: new InMemoryCache(),
})

// ...

createRoot(document.getElementById('root')).render(
  <StrictMode>
    <ApolloProvider client={client}> // highlight-line
      <App />
    </ApolloProvider> // highlight-line
  </StrictMode>,
)
```

### 发起查询

现在可以实现应用的主视图了，它显示一个包含姓名和电话号码的联系人列表。

Apollo Client 提供了几种发起[查询](https://www.apollographql.com/docs/react/data/queries/)的方式。目前占主流的做法是使用 hook 函数 [useQuery](https://www.apollographql.com/docs/react/api/react/hooks/#usequery)。

查询由 <i>App</i> 组件发起，代码如下：

```js
import { gql } from '@apollo/client'
import { useQuery } from '@apollo/client/react'

const ALL_PERSONS = gql`
  query {
    allPersons {
      name
      phone
      id
    }
  }
`

const App = () => {
  const result = useQuery(ALL_PERSONS)

  if (result.loading) {
    return <div>loading...</div>
  }

  return (
    <div>
      {result.data.allPersons.map(p => p.name).join(', ')}
    </div>
  )
}

export default App
```

调用 *useQuery* 时，它会执行作为参数传入的查询。它返回一个带有多个[字段](https://www.apollographql.com/docs/react/api/react/hooks/#result)的对象。如果查询还没有收到响应，字段 <i>loading</i> 就是 true。这时渲染下面的代码：

```js
if (result.loading) {
  return <div>loading...</div>
}
```

收到响应后，<i>allPersons</i> 查询的结果可以在 data</i> 字段中找到，于是我们就能把姓名列表渲染到屏幕上。

```js
<div>
  {result.data.allPersons.map(p => p.name).join(', ')}
</div>
```

把联系人的显示部分拆到单独的组件里，放在文件 <i>src/components/Persons.jsx</i> 中：

```js
const Persons = ({ persons }) => {
  return (
    <div>
      <h2>Persons</h2>
      {persons.map(p =>
        <div key={p.id}>
          {p.name} {p.phone}
        </div>  
      )}
    </div>
  )
}

export default Persons
```

*App* 组件仍然负责发起查询，再把结果传给新组件去渲染：

```js
import { gql } from '@apollo/client'
import { useQuery } from '@apollo/client/react'
import Persons from './components/Persons' // highlight-line

// ...

const App = () => {
  const result = useQuery(ALL_PERSONS)

  if (result.loading) {
    return <div>loading...</div>
  }

  return <Persons persons={result.data.allPersons} /> // highlight-line
}

```

### 命名查询与变量

我们来实现查看某个人地址详情的功能。<i>findPerson</i> 查询正适合做这件事。

上一章做的查询，参数是硬编码在查询里的：

```js
query {
  findPerson(name: "Arto Hellas") {
    phone 
    city 
    street
    id
  }
}
```

用程序发起查询时，我们必须能动态地给它们传参数。

GraphQL 的[变量](https://graphql.org/learn/queries/#variables)很适合做这件事。要使用变量，还必须给查询命名。

查询可以这样写：

```js
query findPersonByName($nameToSearch: String!) {
  findPerson(name: $nameToSearch) {
    name
    phone 
    address {
      street
      city
    }
  }
}
```

查询的名字是 <i>findPersonByName</i>，它接收一个字符串参数 <i>$nameToSearch</i>。

在 Apollo Explorer 中也可以执行带参数的查询。参数填写在 <i>Variables</i> 里：

![Apollo Studio 中的 findPersonByName 查询，nameToSearch 为 Arto Hellas 并高亮](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/8/10x.png)

*useQuery* hook 适合组件渲染时就执行查询的场景。可是现在，我们希望只有当用户想看某个人的详情时才发起查询，也就是[按需](https://www.apollographql.com/docs/react/data/queries/#executing-queries-manually)执行。

对这类情况，一种办法是使用 hook 函数 [useLazyQuery](https://www.apollographql.com/docs/react/api/react/useLazyQuery)，它能定义一个<i>等到</i>用户想看某人详情时才执行的查询。

不过在我们这里，继续用 *useQuery* 就行，配合 [skip](https://www.apollographql.com/docs/react/data/queries#skipoptional) 选项，只在设定的条件成立时才执行查询。

改动之后，<i>Persons.jsx</i> 文件如下：

```js
import { useState } from 'react'
import { gql } from '@apollo/client'
import { useQuery } from '@apollo/client/react'

const FIND_PERSON = gql`
  query findPersonByName($nameToSearch: String!) {
    findPerson(name: $nameToSearch) {
      name
      phone
      id
      address {
        street
        city
      }
    }
  }
`

const Person = ({ person, onClose }) => {
  return (
    <div>
      <h2>{person.name}</h2>
      <div>
        {person.address.street} {person.address.city}
      </div>
      <div>{person.phone}</div>
      <button onClick={onClose}>close</button>
    </div>
  )
}

const Persons = ({ persons }) => {
  // highlight-start
  const [nameToSearch, setNameToSearch] = useState(null)
  const result = useQuery(FIND_PERSON, {
    variables: { nameToSearch },
    skip: !nameToSearch,
  })
  // highlight-end

  // highlight-start
  if (nameToSearch && result.data) {
    return (
      <Person
        person={result.data.findPerson}
        onClose={() => setNameToSearch(null)}
      />
    )
  }
  // highlight-end

  return (
    <div>
      <h2>Persons</h2>
      {persons.map((p) => (
        <div key={p.id}>
          {p.name} {p.phone}
          <button onClick={() => setNameToSearch(p.name)}> // highlight-line
            show address // highlight-line
          </button> // highlight-line
        </div>
      ))}
    </div>
  )
}

export default Persons
```

代码改动相当大，而且有些改动并不是一眼就能看出来的。

当按下某个人的 <i>show address</i> 按钮时，这个人的名字会写入 state <i>nameToSearch</i>：

```js
<button onClick={() => setNameToSearch(p.name)}>
  show address
</button>
```

这会让组件重新渲染。渲染时，如果变量 <i>nameToSearch</i> 有值，就执行获取用户详情的查询 <i>FIND_PERSON</i>：

```js
const result = useQuery(FIND_PERSON, {
  variables: { nameToSearch },
  skip: !nameToSearch, // highlight-line
})
```

当用户不想查看任何人的详情时，状态变量 <i>nameToSearch</i> 是 null，查询也就不会执行。

如果 state <i>nameToSearch</i> 有值，并且查询结果已经就绪，组件 <i>Person</i> 就渲染这个人的详细信息：

```js
if (nameToSearch && result.data) {
  return (
    <Person
      person={result.data.findPerson}
      onClose={() => setNameToSearch(null)}
    />
  )
}
```

单个联系人视图如下：

![浏览器显示单个联系人](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/8/11.png)

当用户想返回联系人列表时，就把 *nameToSearch* 状态设为 *null*。

应用目前的代码在 [GitHub](https://github.com/fullstack-hy2020/graphql-phonebook-frontend/tree/part8-1) 上，分支为 <i>part8-1</i>。

### 缓存

当我们执行多次查询，比如查看 Arto Hellas 的地址详情时，会注意到一个有趣的现象：只有第一次会向后端发送查询。之后即使代码再次执行同一个查询，也不会再发给后端。

![浏览器开发者工具的网络标签中显示 graphql 请求的响应](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/8/12.png)

Apollo 客户端把查询的响应保存在[缓存](https://www.apollographql.com/docs/react/caching/overview/)里。为了优化性能，如果某个查询的响应已经在缓存中，就根本不会向服务器发送这个查询。

![Apollo 开发者工具显示 root_query 下的 allPersons](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/8/13x.png)

执行 <i>findPerson</i> 查询之后，缓存中显示出 Arto Hellas 的详细信息：

![Apollo 开发者工具显示第一个人的详细信息](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/8/13z.png)

### 执行变更

我们来实现添加新联系人的功能。

上一章里，变更的参数是硬编码的。现在我们需要一个使用[变量](https://graphql.org/learn/queries/#variables)的 addPerson 变更：

```js
const CREATE_PERSON = gql`
  mutation createPerson(
    $name: String!
    $street: String!
    $city: String!
    $phone: String
  ) {
    addPerson(name: $name, street: $street, city: $city, phone: $phone) {
      name
      phone
      id
      address {
        street
        city
      }
    }
  }
`
```

hook 函数 [useMutation](https://www.apollographql.com/docs/react/api/react/hooks/#usemutation) 提供了执行变更的功能。

创建一个新组件 <i>PersonForm</i>，用来向应用添加新联系人。文件 <i>src/components/PersonForm.jsx</i> 的内容如下：

```js
import { useState } from 'react'
import { gql } from '@apollo/client'
import { useMutation } from '@apollo/client/react'

const CREATE_PERSON = gql`
  mutation createPerson(
    $name: String!
    $street: String!
    $city: String!
    $phone: String
  ) {
    addPerson(name: $name, street: $street, city: $city, phone: $phone) {
      name
      phone
      id
      address {
        street
        city
      }
    }
  }
`

const PersonForm = () => {
  const [name, setName] = useState('')
  const [phone, setPhone] = useState('')
  const [street, setStreet] = useState('')
  const [city, setCity] = useState('')

  const [createPerson] = useMutation(CREATE_PERSON) // highlight-line

  const submit = (event) => {
    event.preventDefault()

    // highlight-start
    createPerson({ variables: { name, phone, street, city } })
    // highlight-end

    setName('')
    setPhone('')
    setStreet('')
    setCity('')
  }

  return (
    <div>
      <h2>create new</h2>
      <form onSubmit={submit}>
        <div>
          name <input value={name}
            onChange={({ target }) => setName(target.value)}
          />
        </div>
        <div>
          phone <input value={phone}
            onChange={({ target }) => setPhone(target.value)}
          />
        </div>
        <div>
          street <input value={street}
            onChange={({ target }) => setStreet(target.value)}
          />
        </div>
        <div>
          city <input value={city}
            onChange={({ target }) => setCity(target.value)}
          />
        </div>
        <button type='submit'>add!</button>
      </form>
    </div>
  )
}

export default PersonForm
```

表单代码很直白，值得注意的几行已经高亮。我们可以用 *useMutation* hook 定义变更函数。这个 hook 返回一个<i>数组</i>，它的第一个元素是触发变更的函数。

```js
const [createPerson] = useMutation(CREATE_PERSON)
```

发起查询时，查询变量获得具体的值：

```js
createPerson({ variables: { name, phone, street, city } })
```

在 <i>App.jsx</i> 文件中启用 <i>PersonForm</i> 组件：

```js
import { gql } from '@apollo/client'
import { useQuery } from '@apollo/client/react'
import PersonForm from './components/PersonForm' // highlight-line
import Persons from './components/Persons'

// ...

const App = () => {
  const result = useQuery(ALL_PERSONS)

  if (result.loading) {
    return <div>loading...</div>
  }

  // highlight-start
  return (
    <div>
      <Persons persons={result.data.allPersons} />
      <PersonForm /> 
    </div>
  )
  // highlight-end
}

export default App
```

新联系人能正常添加，但界面没有更新。这是因为 Apollo Client 无法自动更新应用的缓存，缓存里仍是变更之前的状态。刷新页面可以让界面更新，因为刷新时缓存会清空。不过一定有更好的办法。

### 更新缓存

解决办法有好几种。其中一种是让获取所有人的查询对服务器进行[轮询（poll）](https://www.apollographql.com/docs/react/data/queries/#polling)，也就是反复执行这个查询。

改动很小。我们让查询每两秒轮询一次：

```js
const App = () => {
  const result = useQuery(ALL_PERSONS, {
    pollInterval: 2000 // highlight-line
  })

  if (result.loading)  {
    return <div>loading...</div>
  }

  return (
    <div>
      <Persons persons = {result.data.allPersons}/>
      <PersonForm />
    </div>
  )
}

export default App
```

办法很简单：每当有用户添加新联系人，它就会立即出现在所有用户的屏幕上。

轮询的缺点当然是带来不必要的网络流量。此外页面还可能开始闪烁，因为每次查询更新组件都会重新渲染，而 _result.loading_ 会在一瞬间为 true，于是 <i>loading...</i> 文字在屏幕上一闪而过。

另一个让缓存保持同步的简单办法，是使用 *useMutation* hook 的 [refetchQueries](https://www.apollographql.com/docs/react/data/refetching/) 参数，指定每当创建新联系人时，重新执行一次获取所有人的查询。

```js
// ...

const ALL_PERSONS = gql // highlight-line `
  query { // highlight-line
    allPersons { // highlight-line
      name // highlight-line
      phone // highlight-line
      id // highlight-line
    } // highlight-line
  } // highlight-line
` // highlight-line

const PersonForm = () => {
  const [name, setName] = useState('')
  const [phone, setPhone] = useState('')
  const [street, setStreet] = useState('')
  const [city, setCity] = useState('')

  // highlight-start
  const [createPerson] = useMutation(CREATE_PERSON, {
    refetchQueries: [{ query: ALL_PERSONS }],
  })
  // highlight-end

  // ...
}
```

这种方案的优缺点几乎与前一种相反。它不会为了「以防万一」而反复查询，因此没有多余的网络流量。但是，如果某个用户改变了服务器的状态，这些变化不会立即显示给其他用户。

如果要执行多个查询，可以在 refetchQueries 里传入多个对象。这样就能同时更新应用的不同部分。示例如下：

```js
const [createPerson] = useMutation(CREATE_PERSON, {
  refetchQueries: [
    { query: ALL_PERSONS },
    { query: OTHER_QUERY },
    { query: ANOTHER_QUERY },
  ], // pass as many queries as you need
})
```

更新缓存还有其他方法，本部分后面会讲到。

目前，查询和组件定义在代码的同一个地方。我们把查询定义拆到单独的文件 <i>src/queries.js</i> 中：

```js 
import { gql } from '@apollo/client'

export const ALL_PERSONS = gql`
  query {
    allPersons {
      name
      phone
      id
    }
  }
`

export const FIND_PERSON = gql`
  query findPersonByName($nameToSearch: String!) {
    findPerson(name: $nameToSearch) {
      name
      phone
      id
      address {
        street
        city
      }
    }
  }
`

export const CREATE_PERSON = gql`
  mutation createPerson(
    $name: String!
    $street: String!
    $city: String!
    $phone: String
  ) {
    addPerson(name: $name, street: $street, city: $city, phone: $phone) {
      name
      phone
      id
      address {
        street
        city
      }
    }
  }
`
```

然后每个组件导入它需要的查询：

```js
import { ALL_PERSONS } from './queries'

const App = () => {
  const result = useQuery(ALL_PERSONS)
  // ...
}
```

应用目前的代码在 [GitHub](https://github.com/fullstack-hy2020/graphql-phonebook-frontend/tree/part8-2) 上，分支为 <i>part8-2</i>。

### 处理变更错误

如果尝试创建一个无效的联系人，例如使用应用里已经存在的名字，结果什么也不会发生。这个人没有添加进应用，我们也收不到任何错误信息。

之前我们在服务器上定义了一项检查，阻止添加重名联系人，遇到这种情况就抛出错误。但是前端还没有处理这个错误。利用 _useMutation_ hook 的 _onError_ [选项](https://www.apollographql.com/docs/react/api/react/hooks/#params-2)，可以为变更注册一个错误处理函数。

我们来给变更注册错误处理函数。<i>PersonForm</i> 组件通过 prop 接收一个 _setError_ 函数，用它设置描述错误的消息：

```js
const PersonForm = ({ setError }) => { // highlight-line
  // ... 

  const [ createPerson ] = useMutation(CREATE_PERSON, {
    refetchQueries: [  {query: ALL_PERSONS } ],
    onError: (error) => setError(error.message), // highlight-line
  })

  // ...
}
```

在文件 <i>scr/components/Notify.jsx</i> 中为通知创建一个单独的组件：

```js
const Notify = ({ errorMessage }) => {
  if (!errorMessage) {
    return null
  }
  return (
    <div style={{ color: 'red' }}>
      {errorMessage}
    </div>
  )
}

export default Notify
```

组件通过 prop 接收一条可能存在的错误消息。如果设置了错误消息，就把它渲染到屏幕上。

在 <i>App.jsx</i> 文件中渲染显示错误消息的 <i>Notify</i> 组件：

```js
import Notify from './components/Notify' // highlight-line

// ... 

const App = () => {
  const [errorMessage, setErrorMessage] = useState(null) // highlight-line

  const result = useQuery(ALL_PERSONS)

  if (result.loading)  {
    return <div>loading...</div>
  }

// highlight-start
  const notify = (message) => {
    setErrorMessage(message)
    setTimeout(() => {
      setErrorMessage(null)
    }, 10000)
  }
  // highlight-end

  return (
    <div>
      <Notify errorMessage={errorMessage} />  // highlight-line
      <Persons persons = {result.data.allPersons} />
      <PersonForm setError={notify} />  // highlight-line
    </div>
  )
}
```

现在用户可以通过一条简单的通知得知出错了。

![浏览器用红字显示 name must be unique](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/8/15.png)

应用目前的代码在 [GitHub](https://github.com/fullstack-hy2020/graphql-phonebook-frontend/tree/part8-3) 上，分支为 <i>part8-3</i>。

### 更新电话号码

我们给应用增加修改联系人电话号码的功能。做法和添加新联系人时几乎一样。

这个变更同样需要使用变量。把下面的查询添加到 <i>queries.js</i> 文件中：

```js
export const EDIT_NUMBER = gql`
  mutation editNumber($name: String!, $phone: String!) {
    editNumber(name: $name, phone: $phone) {
      name
      phone
      address {
        street
        city
      }
      id
    }
  }
`
```

在文件 <i>src/components/PhoneForm.jsx</i> 中创建一个新组件 <i>PhoneForm</i>，用来更新电话号码。该组件给应用添加一个表单，可以为选定的联系人输入新号码。值得注意的部分已经高亮：

```js
import { useState } from 'react'
import { useMutation } from '@apollo/client/react'
import { EDIT_NUMBER } from '../queries'

const PhoneForm = () => {
  const [name, setName] = useState('')
  const [phone, setPhone] = useState('')

// highlight-start
  const [ changeNumber ] = useMutation(EDIT_NUMBER)
// highlight-end

  const submit = (event) => {
    event.preventDefault()

// highlight-start
    changeNumber({ variables: { name, phone } })
    // highlight-end

    setName('')
    setPhone('')
  }

  return (
    <div>
      <h2>change number</h2>

      <form onSubmit={submit}>
        <div>
          name <input
            value={name}
            onChange={({ target }) => setName(target.value)}
          />
        </div>
        <div>
          phone <input
            value={phone}
            onChange={({ target }) => setPhone(target.value)}
          />
        </div>
        <button type='submit'>change number</button>
      </form>
    </div>
  )
}

export default PhoneForm
```

<i>PhoneForm</i> 组件很直白：它通过表单询问联系人姓名和新的电话号码。提交表单时，它调用用 _useMutation_ hook 创建的、负责更新的 _changeNumber_ 函数。

在 <i>App.jsx</i> 文件中启用新组件：

```js
import PhoneForm from './components/PhoneForm' // highlight-line

const App = () => {
  // ...

  return (
    <div>
      <Notify errorMessage={errorMessage} />
      <Persons persons={result.data.allPersons} />
      <PersonForm setError={notify} />
      <PhoneForm setError={notify} /> // highlight-line
    </div>
  )
}
```

样子很简陋，但能用：

![浏览器显示主页面，姓名和电话输入框中填有内容](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/8/22a.png)

出人意料的是，当某人的号码修改后，新号码会自动出现在 <i>Persons</i> 组件渲染的联系人列表上。原因是每个人都有一个 <i>ID</i> 类型的标识字段，所以当变更修改了某人的信息时，缓存中保存的这个人的信息会自动更新。

应用还有一个小毛病。如果尝试给一个不存在的名字改号码，看起来什么也没发生。这是因为找不到给定名字的人时，变更的响应是 <i>null</i>：

![开发者工具的网络标签显示向 localhost 的请求，响应中 editNumber 为 null](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/8/23ea.png)

在 GraphQL 看来这并不算错误状态，所以这里注册 _onError_ 错误处理函数没有用。不过我们可以给 _useMutation_ hook 添加一个 _onCompleted_ 回调函数，在里面生成可能需要的错误消息：

```js
const PhoneForm = ({ setError }) => { // highlight-line
  const [name, setName] = useState('')
  const [phone, setPhone] = useState('')

  // highlight-start
  const [changeNumber] = useMutation(EDIT_NUMBER, {
    onCompleted: (data) => {
      if (!data.editNumber) {
        setError('person not found')
      }
    }
  })
  // highlight-end

  // ...
}
```

只要变更成功完成，_onCompleted_ 回调函数就一定会执行。如果没找到这个人，也就是查询结果 _data.editNumber_ 为 _null_，组件就用通过 props 收到的回调函数 _setError_ 设置相应的错误消息。

应用目前的代码在 [GitHub](https://github.com/fullstack-hy2020/graphql-phonebook-frontend/tree/part8-4) 上，分支为 <i>part8-4</i>。

### Apollo Client 与应用状态

在我们的例子中，应用状态的管理基本上交给了 Apollo Client。这是 GraphQL 应用里相当典型的做法。我们的例子只用 React 组件的 state 来管理表单状态和显示错误通知。因此使用 GraphQL 时，可能并没有什么站得住脚的理由再用 Redux 管理应用状态。

必要时，Apollo 支持把应用的本地状态保存到 [Apollo 缓存](https://www.apollographql.com/docs/react/local-state/local-state-management/)中。

<div class="tasks">

### 练习 8.8.-8.12

在这组练习中，我们为 GraphQL 图书馆实现前端。

以[这个项目](https://github.com/fullstack-hy2020/library-frontend)作为应用的起点。

**注意**：如果愿意，也可以用 [React router](https://fullstackopen.com/en/part7/react_router) 来实现应用的导航！

#### 8.8：作者视图

实现一个 Authors 视图，在一个页面上显示所有作者的详细信息，如下所示：

![浏览器显示 5 位作者和按钮](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/8/16.png)

#### 8.9：图书视图

实现一个 Books 视图，显示所有图书除体裁以外的详细信息。

![浏览器显示 7 本书和按钮](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/8/17.png)

#### 8.10：添加图书

为应用实现添加新书的功能。功能可以是这个样子：

![浏览器显示已填好数据的添加图书表单](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/8/18.png)

确保添加新书后，Authors 和 Books 视图的内容保持最新。

如果执行查询或变更时遇到问题，请在开发者控制台查看服务器的响应内容：

![浏览器中未处理的 rejection，开发者工具的网络预览高亮显示错误消息](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/8/42x.png)

Chrome 扩展 [Apollo Client Devtools](https://chrome.google.com/webstore/detail/apollo-client-developer-t/jdkknkkbebbapilgoeccciglkfbmbnfm/related) 对排查这类问题很有帮助。

#### 8.11：作者的出生年份

实现设置作者出生年份的功能。可以新建一个视图来设置出生年份，也可以放在 Authors 视图里：

![浏览器显示出生年份的文本输入框](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/8/20.png)

确保设置出生年份后，Authors 视图的内容保持最新。

#### 8.12：作者出生年份进阶版

改造出生年份表单，使得只能通过下拉菜单为已有作者设置出生年份。例如，可以使用 [select 元素](https://react.dev/reference/react-dom/components/select)，或者 [react-select](https://github.com/JedWatson/react-select) 这样的独立库。

使用 <i>select</i> 元素的实现效果如下：

![浏览器显示为已有作者名设置出生年份的选项](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/8/21a.png)

</div>
