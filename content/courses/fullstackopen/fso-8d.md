> 来源：Full Stack Open 官方英文教材（© University of Helsinki，CC BY-NC-SA 3.0）。中文为海纳协会机器辅助翻译的非官方译文，仅抽查校对，按同一协议共享，仅供非商业学习；版权归原作者所有。

服务器更新之后，应用前端仍能正常显示电话簿。但如果要添加新联系人，就必须给前端加上登录功能。

### 用户登录

首先在文件 <i>src/queries.js</i> 中定义登录用的变更：

```js
export const LOGIN = gql`
  mutation login($username: String!, $password: String!) {
    login(username: $username, password: $password)  {
      value
    }
  }
`
```

我们在文件 <i>src/components/LoginForm.jsx</i> 中定义负责登录的 _LoginForm_ 组件。它的工作方式与之前处理变更的组件大体相同。代码中值得注意的几行已经高亮：

```js
import { useState } from 'react'
import { useMutation } from '@apollo/client/react'
import { LOGIN } from '../queries'

const LoginForm = ({ setError, setToken }) => { // highlight-line
  const [username, setUsername] = useState('')
  const [password, setPassword] = useState('')

  // highlight-start
  const [ login ] = useMutation(LOGIN, {
    onCompleted: (data) => {
      const token = data.login.value
      setToken(token)
      localStorage.setItem('phonebook-user-token', token)
    },
    onError: (error) => {
      setError(error.message)
    }
  })
  // highlight-end

  // highlight-start
  const submit = (event) => {
    event.preventDefault()
    login({ variables: { username, password } })
  }
  // highlight-end

  return (
    <div>
      <form onSubmit={submit}>
        <div>
          username <input
            value={username}
            onChange={({ target }) => setUsername(target.value)}
          />
        </div>
        <div>
          password <input
            type='password'
            value={password}
            onChange={({ target }) => setPassword(target.value)}
          />
        </div>
        <button type='submit'>login</button>
      </form>
    </div>
  )
}

export default LoginForm
```

组件通过 props 接收函数 _setError_ 和 _setToken_，用它们来改变应用状态。状态管理的定义留给 _App_ 组件。

给执行登录的 _useMutation_ 函数定义了一个 _onCompleted_ 回调函数，在变更成功执行时调用。回调中从响应数据里读出 token 值，然后存入应用状态和浏览器的 localStorage。

现在在 <i>App.jsx</i> 文件中使用 <i>LoginForm</i> 组件。我们给应用状态添加一个 _token_ 变量，用来保存用户登录后得到的 token。如果 _token_ 未定义，就只渲染登录表单：

```js
import LoginForm from './components/LoginForm' // highlight-line
// ...

const App = () => {
  const [token, setToken] = useState(localStorage.getItem('phonebook-user-token')) // highlight-line
  const [errorMessage, setErrorMessage] = useState(null)
  const result = useQuery(ALL_PERSONS)

  if (result.loading) {
    return <div>loading...</div>
  }

  const notify = (message) => {
    setErrorMessage(message)
    setTimeout(() => {
      setErrorMessage(null)
    }, 10000)
  }

  // highlight-start
  if (!token) {
    return (
      <div>
        <Notify errorMessage={errorMessage} />
        <h2>Login</h2>
        <LoginForm
          setToken={setToken}
          setError={notify}
        />
      </div>
    )
  }
  // highlight-end

  return (
    // ...
  )
}
```

现在 token 的初始值取自 localStorage 中可能存在的值：

```js
const [token, setToken] = useState(localStorage.getItem('phonebook-user-token'))
```

这样，刷新页面时 token 也会恢复，用户保持登录状态。如果 localStorage 中没有键 <i>phonebook-user-token</i> 对应的值，token 值就是 _null_。

我们还添加一个按钮，让已登录的用户可以登出。在按钮的点击处理函数中，把 _token_ 设为 _null_，从 localStorage 中删除 token，并重置 Apollo Client 缓存：

```js
import { useApolloClient, useQuery } from '@apollo/client/react' // highlight-line
//...

const App = () => {
  const [token, setToken] = useState(null)
  const [errorMessage, setErrorMessage] = useState(null)
  const result = useQuery(ALL_PERSONS)
  const client = useApolloClient() // highlight-line
  
  if (result.loading)  {
    return <div>loading...</div>
  }

  // highlight-start
  const onLogout = () => {
    setToken(null)
    localStorage.clear()
    client.resetStore()
  }
  // highlight-end

  // ...

  return (
    <>
      <Notify errorMessage={errorMessage} />
      <button onClick={onLogout}>logout</button> // highlight-line
      <Persons persons={result.data.allPersons} />
      <PersonForm setError={notify} />
      <PhoneForm setError={notify} />
    </>
  )
}
```

重置缓存使用 Apollo _client_ 对象的 [resetStore](https://www.apollographql.com/docs/react/api/core/ApolloClient#resetstore) 方法，而客户端本身可以用 [useApolloClient](https://www.apollographql.com/docs/react/api/react/useApolloClient) hook 获取。清空缓存[很重要](https://www.apollographql.com/docs/react/networking/authentication/#reset-store-on-logout)，因为有些查询可能已经把只有通过认证的用户才能访问的数据取到了缓存里。

### 在请求头中添加 token

后端改动之后，创建新联系人要求请求里带上有效的用户 token。这需要修改 <i>main.jsx</i> 文件中的 Apollo Client 配置：

```js
import { StrictMode } from 'react'
import { createRoot } from 'react-dom/client'
import App from './App.jsx'

import { ApolloClient, HttpLink, InMemoryCache } from '@apollo/client'
import { ApolloProvider } from '@apollo/client/react'
import { SetContextLink } from '@apollo/client/link/context' // highlight-line

// highlight-start
const authLink  = new SetContextLink(({ headers }) => {
  const token = localStorage.getItem('phonebook-user-token')
  return {
    headers: {
      ...headers,
      authorization: token ? `Bearer ${token}` : null,
    }
  }
})
// highlight-end

const httpLink = new HttpLink({ uri: 'http://localhost:4000' }) // highlight-line

// highlight-start
const client = new ApolloClient({
  cache: new InMemoryCache(),
  link: authLink.concat(httpLink)
})
// highlight-end

createRoot(document.getElementById('root')).render(
  <StrictMode>
    <ApolloProvider client={client}>
      <App />
    </ApolloProvider>
  </StrictMode>,
)
```

和之前一样，用 [HttpLink](https://www.apollographql.com/docs/react/api/link/apollo-link-http) 构造函数包装服务器 URL，创建出合适的 _httpLink_ 对象。不过这次要用 _authLink_ 对象定义的 [context](https://www.apollographql.com/docs/react/api/link/apollo-link-context/#overview) 来修改它，使每个请求的 <i>authorization</i> 请求头都[设置](https://www.apollographql.com/docs/react/networking/authentication/#header)为 localStorage 中可能保存的 token。

添加新联系人和修改号码又能正常工作了。

### 修复校验

在应用里，添加一个没有电话号码的联系人应该是可以的。但现在如果这样做，却行不通：

![浏览器显示 person 校验失败](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/8/25e.png)

校验失败是因为前端把空字符串作为 *phone* 的值发送出去了。

我们修改创建新联系人的函数：如果用户没有填值，就把 *phone* 设为 *undefined*：

```js
const PersonForm = ({ setError }) => {
  // ...
  const submit = async (event) => {
    event.preventDefault()

    // highlight-start
    createPerson({
      variables: {
        name,
        street,
        city,
        phone: phone.length > 0 ? phone : undefined,
      },
    })
    // highlight-end

    setName('')
    setPhone('')
    setStreet('')
    setCity('')
  }

  // ...
}
```

这样，如果用户把该字段留空，从后端和数据库的角度看 <i>phone</i> 属性就没有值。添加没有电话号码的联系人又可以了。

修改电话号码的功能也有问题。数据库校验要求电话号码长度至少为 5 个字符，但如果把现有联系人的号码改得太短，看起来什么也没发生。号码没有更新，可是也没有显示任何错误消息。

在控制台的 <i>Network</i> 标签里可以看到，请求得到的响应是一条错误消息：

![控制台的 Network 标签显示响应中返回的错误消息](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/8/43.png)

我们修改应用，让修改电话号码时的校验错误也能显示出来：

```js
const PhoneForm = ({ setError }) => {
  // ...

  const submit = async (event) => {
    event.preventDefault()

    // highlight-start
    try {
      await changeNumber({ variables: { name, phone } })
    } catch (error) {
      setError(error.message)
    }
    // highlight-end

    setName('')
    setPhone('')
  }

  // ...
}
```

现在更新号码的请求 _changeNumber_ 放在 <i>try</i> 块中执行。如果数据库校验失败，执行流程进入 <i>catch</i> 块，在这里用 _setError_ 函数给应用设置相应的错误消息：

![电话号码少于 5 个字符时应用显示错误消息](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/8/44.png)

### 再谈更新缓存

创建新联系人时，我们必须[更新](https://fullstackopen.com/en/part8/react_and_graph_ql#updating-the-cache) Apollo 客户端的缓存。可以用变更的 *refetchQueries* 选项来指定重新执行 <em>ALL\_PERSONS</em> 查询。

```js 
const PersonForm = ({ setError }) => {
  // ...

  const [createPerson] = useMutation(CREATE_PERSON, {
    onError: (error) => setError(error.message),
    refetchQueries: [{ query: ALL_PERSONS }], // highlight-line
  })

// ...
}
```

这种做法相当不错，缺点是每次更新都要重新执行查询。

可以通过手动更新缓存来优化：不使用 _refetchQueries_ 属性，而是为变更定义一个合适的 [update](https://www.apollographql.com/docs/react/data/mutations/#the-update-function) 回调。变更完成后，Apollo 会执行这个回调：

```js
const PersonForm = ({ setError }) => {
  // ...

  const [createPerson] = useMutation(CREATE_PERSON, {
    onError: (error) => setError(error.message),
    // highlight-start
    update: (cache, response) => {
      cache.updateQuery({ query: ALL_PERSONS }, ({ allPersons }) => {
        return {
          allPersons: allPersons.concat(response.data.addPerson),
        }
      })
    },
    // highlight-end
  })
 
  // ..
}  
```

回调函数的参数是缓存的引用和变更返回的数据。在我们这个例子里，数据就是新创建的联系人。

代码使用 [updateQuery](https://www.apollographql.com/docs/react/caching/cache-interaction/#using-updatequery-and-updatefragment) 函数，把新联系人加到缓存数据中，从而更新缓存里的 ALLPERSONS 查询。

有些情况下，让缓存保持最新的唯一合理办法就是使用 *update* 回调。

必要时，可以为整个应用或[单个查询](https://www.apollographql.com/docs/react/api/react/hooks/#options)禁用缓存，做法是把控制缓存使用方式的字段 [fetchPolicy](https://www.apollographql.com/docs/react/data/queries#setting-a-fetch-policy) 设为 <em>no-cache</em>。

使用缓存要小心。缓存里的旧数据会导致难以发现的 bug。众所周知，让缓存保持最新非常有挑战性。程序员中有句谚语：

> <i>计算机科学里只有两件难事：缓存失效和命名。</i>更多内容见[这里](https://martinfowler.com/bliki/TwoHardThings.html)。

应用目前的代码在 [Github](https://github.com/fullstack-hy2020/graphql-phonebook-frontend/tree/part8-5) 上，分支为 <i>part8-5</i>。

<div class="tasks">

### 练习 8.17.-8.22

#### 8.17 列出图书

后端改动之后，图书列表不能用了。修好它。

#### 8.18 登录

添加新书和修改作者出生年份都无法进行，因为它们要求用户已登录。

实现登录功能，修复这些变更。

暂时还不需要处理校验错误。

登录在界面上做成什么样由你决定。一种可行方案是把登录表单做成单独的视图，通过导航菜单进入：

![浏览器中的图书页面，登录按钮高亮](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/8/26.png)

登录表单：

![浏览器显示登录表单](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/8/27.png)

用户登录后，导航栏随之改变，显示只有登录用户才能使用的功能：

![浏览器显示添加图书和登出按钮](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/8/28.png)

#### 8.19 按体裁查看图书，第 1 部分

完善应用，实现按体裁过滤图书列表。你的方案可能像这样：

![浏览器显示图书页面底部的按钮](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/8/30.png)

本练习中的过滤可以只用 React 完成。

#### 8.20 按体裁查看图书，第 2 部分

实现一个视图，根据登录用户最喜欢的体裁显示所有相应图书。

![浏览器显示两本体裁为 patterns 的书](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/8/29.png)

#### 8.21 用 GraphQL 按体裁查看图书

前两个练习中的过滤可以只用 React 完成。要完成本练习，你需要把（练习 8.19 中实现的）按所选体裁过滤图书的功能，改用向服务器发送 GraphQL 查询来实现。如果你当时已经这么做了，就什么都不用做。

本练习和下一个练习相当**有挑战性**，课程进行到这么靠后，本来就该如此。在做 8.21 和 8.22 之前，先完成[下一部分](https://fullstackopen.com/en/part8/fragments_and_subscriptions)里较容易的练习可能会有帮助。

#### 8.22 最新的缓存与图书推荐

如果你完成了上一个练习，也就是用 GraphQL 获取某个体裁的图书，请想办法保证图书视图保持最新。这样添加新书后，图书视图**至少**应在按下某个体裁选择按钮时得到更新。

<i>在没有进行新的体裁选择时，视图不必更新。</i>

</div>
