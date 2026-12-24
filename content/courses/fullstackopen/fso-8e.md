> 来源：Full Stack Open 官方英文教材（© University of Helsinki，CC BY-NC-SA 3.0）。中文为海纳协会机器辅助翻译的非官方译文，仅抽查校对，按同一协议共享，仅供非商业学习；版权归原作者所有。

本部分接近尾声了。最后我们再看几个 GraphQL 的细节。

### 片段（Fragments）

在 GraphQL 中，多个查询返回相似结果是很常见的。例如，查询某个人详细信息的语句

```js
query {
  findPerson(name: "Pekka Mikkola") {
    name
    phone
    address{
      street 
      city
    }
  }
}
```

和查询所有人的语句

```js
query {
  allPersons {
    name
    phone
    address{
      street 
      city
    }
  }
}
```

返回的都是人。在选择要返回的字段时，两个查询必须定义完全相同的字段。

这类情况可以用[片段（fragment）](https://graphql.org/learn/queries/#fragments)来简化。选取一个人全部详细信息的片段如下：

```js
fragment PersonDetails on Person {
  name
  phone 
  address {
    street 
    city
  }
}
```

有了片段，查询就可以写得很简洁：

```js
query {
  allPersons {
    ...PersonDetails // highlight-line
  }
}

query {
  findPerson(name: "Pekka Mikkola") {
    ...PersonDetails // highlight-line
  }
}
```

片段<i><strong>不是</strong></i>在 GraphQL 模式中定义的，而是在客户端定义的。客户端在查询中使用片段时，必须先声明它。

原则上，我们可以在每个查询里都声明一遍片段，像这样：

```js
export const FIND_PERSON = gql`
  query findPersonByName($nameToSearch: String!) {
    findPerson(name: $nameToSearch) {
      ...PersonDetails
    }
  }

  fragment PersonDetails on Person {
    id
    name
    phone
    address {
      street 
      city
    }
  }
`
```

不过，把片段定义一次、存进变量里要合理得多。我们把片段定义加到 <i>queries.js</i> 文件开头：

```js
const PERSON_DETAILS = gql`
  fragment PersonDetails on Person {
    id
    name
    phone 
    address {
      street 
      city
    }
  }
`
```

现在可以用[美元花括号](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference/Template_literals)操作，把片段嵌入所有需要它的查询和变更中：

```js
export const FIND_PERSON = gql`
  query findPersonByName($nameToSearch: String!) {
    findPerson(name: $nameToSearch) {
      ...PersonDetails
    }
  }

  ${PERSON_DETAILS}
`
```

这样，*PERSON_DETAILS* 变量中的模板字面量就插入成为 *FIND_PERSON* 模板字面量的一部分。实际效果与前面那个把片段直接定义在查询旁边的例子完全相同。

### 订阅（Subscriptions）

除了查询和变更类型，GraphQL 还提供第三种操作类型：[订阅（subscription）](https://www.apollographql.com/docs/react/data/subscriptions/)。通过订阅，客户端可以<i>订阅</i>服务器上发生变化的更新通知。

订阅与本课程到目前为止见过的任何东西都截然不同。此前，浏览器和服务器之间的所有交互都是由浏览器中的 React 应用向服务器发送 HTTP 请求引起的。GraphQL 的查询和变更也是这样完成的。订阅的情况则正好相反：应用发起订阅后，就开始监听服务器。当服务器上发生变化时，它向所有<i>订阅者</i>发送通知。

从技术上说，HTTP 协议并不适合服务器向浏览器通信。所以 Apollo 在底层使用 [WebSockets](https://developer.mozilla.org/en-US/docs/Web/API/WebSockets_API) 来完成服务器与订阅者之间的通信。

### expressMiddleware

从 3.0 版本起，Apollo Server 不再直接支持订阅。因此要让订阅工作起来，需要对后端代码做不少改动。

到目前为止，我们一直用易用的 [startStandaloneServer](https://www.apollographql.com/docs/apollo-server/api/standalone/#startstandaloneserver) 函数启动应用，得益于它，应用几乎不需要什么配置：

```js
const { startStandaloneServer } = require('@apollo/server/standalone')

// ...

const startServer = (port) => {
  const server = new ApolloServer({
    typeDefs,
    resolvers,
  })

  startStandaloneServer(server, {
    listen: { port },
    context: async ({ req }) => {
      // ...
    },
  }).then(({ url }) => {
    console.log(`Server ready at ${url}`)
  })
}
```

可惜，startStandaloneServer 不允许给应用添加订阅，所以我们改用更强大的 [expressMiddleware](https://www.apollographql.com/docs/apollo-server/api/express-middleware/) 函数。从名字就能看出，它是一个 Express 中间件，这意味着还必须为应用配置 Express，让 GraphQL 服务器充当中间件。

安装 Express 和 Apollo Server 的集成包：

```bash
npm install express cors @as-integrations/express5
```

并把 <i>server.js</i> 文件改成下面这样：

```js
const { ApolloServer } = require('@apollo/server')
// highlight-start
const {
  ApolloServerPluginDrainHttpServer,
} = require('@apollo/server/plugin/drainHttpServer')
const { expressMiddleware } = require('@as-integrations/express5')
const cors = require('cors')
const express = require('express')
const { makeExecutableSchema } = require('@graphql-tools/schema')
const http = require('http')
// highlight-end
const jwt = require('jsonwebtoken')

const resolvers = require('./resolvers')
const typeDefs = require('./schema')
const User = require('./models/user')

const getUserFromAuthHeader = async (auth) => {
  if (!auth || !auth.startsWith('Bearer ')) {
    return null
  }

  const decodedToken = jwt.verify(auth.substring(7), process.env.JWT_SECRET)
  return User.findById(decodedToken.id).populate('friends')
}

// highlight-start
const startServer = async (port) => {
  const app = express()
  const httpServer = http.createServer(app)
 
  const server = new ApolloServer({
    schema: makeExecutableSchema({ typeDefs, resolvers }),
    plugins: [ApolloServerPluginDrainHttpServer({ httpServer })],
  })
 
  await server.start()
 
  app.use(
    '/',
    cors(),
    express.json(),
    expressMiddleware(server, {
      context: async ({ req }) => {
        const auth = req.headers.authorization
        const currentUser = await getUserFromAuthHeader(auth)
        return { currentUser }
      },
    }),
  )
 
  httpServer.listen(port, () =>
    console.log(`Server is now running on http://localhost:${port}`),
  )
}
// highlight-end

module.exports = startServer
```

现在 *server* 变量中的 GraphQL 服务器通过 *expressMiddleware* 对象挂载到服务器根路径上，也就是监听 */* 路由。已登录用户的信息用我们之前定义的函数设置到 context 中。由于这是 Express 服务器，还需要 express-json 和 cors 两个中间件，这样请求中携带的数据才能被正确解析，也不会出现 CORS 问题。

GraphQL 服务器必须先启动，Express 应用才能开始监听指定端口，所以把 _startServer_ 函数改成了 <i>async 函数</i>，以便等待 GraphQL 服务器启动：

```js
await server.start()
```

按照文档中的建议，给 GraphQL 服务器配置添加了 [ApolloServerPluginDrainHttpServer](https://www.apollographql.com/docs/apollo-server/api/plugin/drain-http-server)：

```js
  const server = new ApolloServer({
    schema: makeExecutableSchema({ typeDefs, resolvers }),
    plugins: [ApolloServerPluginDrainHttpServer({ httpServer })], // highlight-line
  })
```

这个插件保证服务器进程停止时能干净地关闭服务器。比如，它让正在处理中的请求可以处理完，并关闭客户端连接，避免连接一直挂着。

后端代码在 [GitHub](https://github.com/fullstack-hy2020/graphql-phonebook-backend/tree/part8-6) 上，分支为 <i>part8-6</i>。

### 服务器端的订阅

我们来实现订阅功能，让客户端订阅「添加了新联系人」的通知。

模式改动如下：

```js
type Subscription {
  personAdded: Person!
}    
```

这样，每当添加一个新联系人，它的全部详细信息都会发送给所有订阅者。

首先，要安装为 GraphQL 添加订阅所需的包，以及一个 Node.js WebSocket 库：

```bash
npm install graphql-ws ws @graphql-tools/schema
```

<i>server.js</i> 文件改为：

```js
// highlight-start
const { WebSocketServer } = require('ws')
const { useServer } = require('graphql-ws/use/ws')
// highlight-end

// ...

const startServer = async (port) => {
  const app = express()
  const httpServer = http.createServer(app)

  // highlight-start
  const wsServer = new WebSocketServer({
    server: httpServer,
    path: '/',
  })
 
  const schema = makeExecutableSchema({ typeDefs, resolvers })
  const serverCleanup = useServer({ schema }, wsServer)
  // highlight-end

  const server = new ApolloServer({
    // highlight-start
    schema, 
    plugins: [
      ApolloServerPluginDrainHttpServer({ httpServer }),
      {
        async serverWillStart() {
          return {
            async drainServer() {
              await serverCleanup.dispose();
            },
          }
        },
      },
    ],
    // highlight-end
  })

  await server.start()

  // ...
}
```

使用查询和变更时，GraphQL 用 HTTP 协议通信。订阅时，客户端和服务器之间则用 [WebSockets](https://developer.mozilla.org/en-US/docs/Web/API/WebSockets_API) 通信。

上面的配置除了创建 HTTP 请求监听器之外，还创建了一个监听 WebSockets 的服务，并把它绑定到服务器的 GraphQL 模式上。配置的第二部分注册了一个函数，在服务器关闭时关闭 WebSocket 连接。如果想更详细地了解这些配置，Apollo 的[文档](https://www.apollographql.com/docs/apollo-server/data/subscriptions)相当精确地解释了每一行代码的作用。

与 HTTP 不同，使用 WebSockets 时服务器也可以主动发送数据。因此 WebSockets 很适合 GraphQL 订阅：当相应事件（例如创建了一个联系人）发生时，服务器必须能通知所有发起过该订阅的客户端。

订阅 *personAdded* 需要一个解析函数。*addPerson* 的解析函数也要修改，让它向订阅者发送通知。

先安装一个提供[发布订阅](https://en.wikipedia.org/wiki/Publish%E2%80%93subscribe_pattern)功能的库：

```
npm install graphql-subscriptions
```

<i>resolvers.js</i> 文件的改动如下：

```js
const { GraphQLError } = require('graphql')
const { PubSub } = require('graphql-subscriptions') // highlight-line
const jwt = require('jsonwebtoken')

const Person = require('./models/person')
const User = require('./models/user')

const pubsub = new PubSub() // highlight-line

const resolvers = {
  // ...
  Mutation: {
    addPerson: async (root, args, context) => {
        const currentUser = context.currentUser

        if (!currentUser) {
          throw new GraphQLError('not authenticated', {
            extensions: {
              code: 'UNAUTHENTICATED',
            },
          })
        }

        const nameExists = await Person.exists({ name: args.name })

        if (nameExists) {
          throw new GraphQLError(`Name must be unique: ${args.name}`, {
            extensions: {
              code: 'BAD_USER_INPUT',
              invalidArgs: args.name,
            },
          })
        }

      const person = new Person({ ...args })

      try {
        await person.save()
        currentUser.friends = currentUser.friends.concat(person)
        await currentUser.save()
      } catch (error) {
        throw new GraphQLError(`Saving person failed: ${error.message}`, {
          extensions: {
            code: 'BAD_USER_INPUT',
            invalidArgs: args.name,
            error,
          },
        })
      }

      pubsub.publish('PERSON_ADDED', { personAdded: person })  // highlight-line

      return person
    },
    // ...
  },
  // highlight-start
  Subscription: {
    personAdded: {
      subscribe: () => pubsub.asyncIterableIterator('PERSON_ADDED')
    },
  },
  // highlight-end
}
```

订阅的通信遵循发布订阅模式，使用 [PubSub](https://www.apollographql.com/docs/apollo-server/data/subscriptions#the-pubsub-class) 对象。

只增加了几行代码，但底层发生了很多事情。*personAdded* 订阅的解析函数注册并保存所有发起订阅的客户端信息。靠下面这段代码，客户端被保存到一个名为 <i>PERSON\_ADDED</i> 的[「迭代器对象」](https://www.apollographql.com/docs/apollo-server/data/subscriptions/#listening-for-events)中：

```js
Subscription: {
  personAdded: {
    subscribe: () => pubsub.asyncIterableIterator('PERSON_ADDED')
  },
},
```

迭代器名称是任意字符串，但按照惯例用大写字母写订阅名称。

添加新联系人时，用 PubSub 的方法 *publish* 向所有订阅者<i>发布</i>这一操作的通知：

```js
pubsub.publish('PERSON_ADDED', { personAdded: person }) 
```

执行这一行会向迭代器 <i>PERSON\_ADDED</i> 中注册的所有客户端发送一条关于新增联系人的 WebSocket 消息。

可以像这样用 Apollo Explorer 测试订阅：

![Apollo Explorer 显示订阅标签页和响应](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/8/31x.png)

订阅语句为

```js
subscription Subscription {
  personAdded {
    phone
    name
  }
}
```

按下蓝色按钮 <i>PersonAdded</i> 后，Explorer 开始等待添加新联系人。一旦添加，新联系人的信息就显示在 Explorer 右侧。

实现订阅涉及许多不同的配置。就本课程的几道练习而言，不必操心所有细节也能应付得很好。但如果要在面向实际使用的应用里实现订阅，一定要读一读 Apollo 的[订阅文档](https://www.apollographql.com/docs/apollo-server/data/subscriptions)。

后端代码在 [GitHub](https://github.com/fullstack-hy2020/graphql-phonebook-backend/tree/part8-7) 上，分支为 <i>part8-7</i>。

### 客户端的订阅

要在 React 应用中使用订阅，需要做一些改动，尤其是[配置](https://www.apollographql.com/docs/react/data/subscriptions/)方面。

给前端添加 <i>graphql-ws</i> 库依赖。它为 GraphQL 订阅提供 <i>WebSocket</i> 连接：

```bash
npm install graphql-ws
```

<i>main.jsx</i> 中的配置需要这样修改：

```js
import { StrictMode } from 'react'
import { createRoot } from 'react-dom/client'
import App from './App.jsx'

import {
  ApolloClient,
  ApolloLink, // highlight-line
  HttpLink,
  InMemoryCache,
} from '@apollo/client'
import { ApolloProvider } from '@apollo/client/react'
import { SetContextLink } from '@apollo/client/link/context'
// highlight-start
import { GraphQLWsLink } from '@apollo/client/link/subscriptions'
import { getMainDefinition } from '@apollo/client/utilities'
import { createClient } from 'graphql-ws'
// highlight-end

const authLink = new SetContextLink(({ headers }) => {
  const token = localStorage.getItem('phonebook-user-token')
  return {
    headers: {
      ...headers,
      authorization: token ? `Bearer ${token}` : null,
    },
  }
})

const httpLink = new HttpLink({ uri: 'http://localhost:4000' })

// highlight-start
const wsLink = new GraphQLWsLink(
  createClient({
    url: 'ws://localhost:4000',
  }),
)
// highlight-end

// highlight-start
const splitLink = ApolloLink.split(
  ({ query }) => {
    const definition = getMainDefinition(query)
    return (
      definition.kind === 'OperationDefinition' &&
      definition.operation === 'subscription'
    )
  },
  wsLink,
  authLink.concat(httpLink),
)
// highlight-end

const client = new ApolloClient({
  cache: new InMemoryCache(),
  link: splitLink, // highlight-line
})

createRoot(document.getElementById('root')).render(
  <StrictMode>
    <ApolloProvider client={client}>
      <App />
    </ApolloProvider>
  </StrictMode>,
)
```

之所以要用新配置，是因为应用与 GraphQL 服务器之间既要有 HTTP 连接，也要有 WebSocket 连接：

```js
const httpLink = new HttpLink({ uri: 'http://localhost:4000' })

const wsLink = new GraphQLWsLink(
  createClient({
    url: 'ws://localhost:4000',
  }),
)
```

接下来修改应用，让它向服务器订阅新联系人的信息。把定义订阅的代码添加到 <i>queries.js</i> 文件中：

```js
export const PERSON_ADDED = gql`
  subscription {
    personAdded {
      ...PersonDetails
    }
  }

  ${PERSON_DETAILS}
`
```

订阅用 hook 函数 [useSubscription](https://www.apollographql.com/docs/react/api/react/hooks/#usesubscription) 创建。我们在 <i>App</i> 组件中创建一个订阅：

```js
import {
  useApolloClient,
  useQuery,
  useSubscription, // highlight-line
} from '@apollo/client/react'
import { useState } from 'react'
import LoginForm from './components/LoginForm'
import Notify from './components/Notify'
import PersonForm from './components/PersonForm'
import Persons from './components/Persons'
import PhoneForm from './components/PhoneForm'
import { ALL_PERSONS, PERSON_ADDED } from './queries' // highlight-line

const App = () => {
  const [token, setToken] = useState(
    localStorage.getItem('phonebook-user-token'),
  )
  const [errorMessage, setErrorMessage] = useState(null)
  const result = useQuery(ALL_PERSONS)
  const client = useApolloClient()

  // highlight-start
  useSubscription(PERSON_ADDED, {
    onData: ({ data }) => {
      console.log(data)
    },
  })
  // highlight-end

  if (result.loading) {
    return <div>loading...</div>
  }

  // ...
}
```

现在，无论在哪里向电话簿添加新联系人，新联系人的详细信息都会打印到客户端的控制台上：

![开发者工具显示包含 Mainroad 的 personAdded 对象数据](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/8/32e.png)

当列表中新增一个人时，服务器把详细信息发给客户端，作为 <i>useSubscription</i> hook 的 _onData_ 属性值定义的回调函数随即被调用，服务器上新增的那个人作为参数传给它。

添加新联系人时，可以像下面这样向用户显示通知：

```js
const App = () => {
  // ...

  useSubscription(PERSON_ADDED, {
    onData: ({ data }) => {
      const addedPerson = data.data.personAdded // highlight-line
      notify(`${addedPerson.name} added`) // highlight-line
    }
  })

  // ...
}
```

现在，例如通过 Apollo Studio Explorer 添加的联系人，会立即渲染在应用视图中。

不过，这个方案有个小问题。通过应用的表单添加新联系人时，这个人会在缓存里出现两次，因为 _useSubscription_ hook 和 _PersonForm_ 组件都把新联系人添加到缓存。结果就是，新添加的人在屏幕上渲染了两次。

一种可能的解决办法是只在 <i>useSubscription</i> hook 中更新缓存。但不推荐这样做。好的做法是让用户立即看到自己在应用里做出的改动。订阅触发的缓存更新可能有延迟，不能完全依赖。因此我们坚持在 _useSubscription_ hook 和 _PersonForm_ 组件两处都更新缓存的方案。

解决办法是保证只有当某个人还没加进缓存时才添加他。同时，我们把缓存更新操作提取为单独的辅助函数，放在 <i>utils/apolloCache.js</i> 文件中：

```js
import { ALL_PERSONS } from '../queries'

export const addPersonToCache = (cache, personToAdd) => {
  cache.updateQuery({ query: ALL_PERSONS }, ({ allPersons }) => {
    const personExists = allPersons.some(
      (person) => person.id === personToAdd.id,
    )

    if (personExists) {
      return { allPersons }
    }

    return {
      allPersons: allPersons.concat(personToAdd),
    }
  })
}
```

辅助函数 _addPersonToCache_ 用熟悉的 _cache.updateQuery_ 方法更新缓存。在缓存更新逻辑中，首先检查这个人是否已经加进缓存。我们用 JavaScript 数组的 _some_ 方法，在缓存现有的联系人中查找要添加的人：

```js
  const personExists = allPersons.some(
    (person) => person.id === personToAdd.id,
  )
```

_some_ 方法在集合中查找符合给定条件的元素，返回一个布尔值表示是否找到匹配的元素。在我们这里，如果缓存中已经有带那个 <i>id</i> 的人，方法返回 _True_，否则返回 _False_。

如果这个人已经在缓存中，就原样返回缓存内容，不再重复添加。否则，用 _concat_ 方法把新联系人追加进去，返回新的缓存内容：

```js
  if (personExists) {
    return { allPersons }
  }

  return {
    allPersons: allPersons.concat(personToAdd),
  }
```

我们修改 _App_ 组件中的 _useSubscription_ hook，让它用刚创建的辅助函数 _addPersonToCache_ 更新缓存：

```js
import { addPersonToCache } from './utils/apolloCache' // highlight-line

const App = () => {
  const [token, setToken] = useState(
    localStorage.getItem('phonebook-user-token'),
  )
  const [errorMessage, setErrorMessage] = useState(null)
  const result = useQuery(ALL_PERSONS)
  const client = useApolloClient()

  useSubscription(PERSON_ADDED, {
    onData: ({ data }) => {
      const addedPerson = data.data.personAdded
      notify(`${addedPerson.name} added`)
      addPersonToCache(client.cache, addedPerson) // highlight-line
    },
  })

  // ...
}
```

添加新联系人时更新缓存，也同样使用这个函数：

```js
import { addPersonToCache } from '../utils/apolloCache' // highlight-line

const PersonForm = ({ setError }) => {
  const [name, setName] = useState('')
  const [phone, setPhone] = useState('')
  const [street, setStreet] = useState('')
  const [city, setCity] = useState('')

  const [createPerson] = useMutation(CREATE_PERSON, {
    onError: (error) => setError(error.message),
    update: (cache, response) => {
      // highlight-start
      const addedPerson = response.data.addPerson
      addPersonToCache(cache, addedPerson)
      // highlight-end
    },
  })

  // ...
}
```

现在缓存更新在任何情况下都能正确工作：只有当新联系人还没加进缓存时，才会把它添加进去。

客户端的最终代码在 [GitHub](https://github.com/fullstack-hy2020/graphql-phonebook-frontend/tree/part8-6) 上，分支为 <i>part8-6</i>。

### n+1 问题

我们给后端再添点东西。修改模式，让 <i>Person</i> 类型有一个 *friendOf* 字段，表明这个人在哪些用户的好友列表中。

```js
type Person {
  name: String!
  phone: String
  address: Address!
  friendOf: [User!]! // highlight-line
  id: ID!
}
```

应用应当支持下面的查询：

```js
query {
  findPerson(name: "Leevi Hellas") {
    friendOf {
      username
    }
  }
}
```

*friendOf* 并不是数据库中 <i>Person</i> 对象的字段，所以必须为它编写一个解析函数来处理。先写一个返回空列表的解析函数：

```js
Person: {
  address: ({ street, city }) => {
    return {
      street,
      city,
    }
  },
  // highlight-start
  friendOf: async (root) => {
    return []
  }
  // highlight-end
},
```

参数 *root* 是正在为其生成好友列表的那个人对象，所以我们从所有 *User* 对象中查找好友列表里包含 root._id 的那些：

```js
  Person: {
    // ...
    friendOf: async (root) => {
      const friends = await User.find({
        friends: {
          $in: [root._id]
        } 
      })

      return friends
    }
  },
```

现在应用可以工作了。

我们马上就能执行更复杂的查询。例如，可以查出所有用户的好友：

```js
query {
  allPersons {
    name
    friendOf {
      username
    }
  }
}
```

不过应用现在有一个问题：它发出的数据库查询多得离谱。我们在解析函数中执行数据库查询的地方加上控制台日志：

```js
allPersons: async (root, args) => {
  console.log('Person.find') // highlight-line
  if (!args.phone) {
    return Person.find({})
  }

  return Person.find({ phone: { $exists: args.phone === 'YES' } })
}
```

```js
friendOf: async (root) => {
  console.log('User.find') // highlight-line
  const friends = await User.find({
    friends: {
      $in: [root._id],
    },
  })

  return friends
}
```

可以看到，如果数据库里有五个人，前面提到的 _allPersons_ 查询会引发下列数据库查询：

```
Person.find
User.find
User.find
User.find
User.find
User.find
```

也就是说，虽然我们本来只做了一次查询取出所有人，但每个人在解析函数里又引发了一次查询。

这就是著名的 [n+1 问题](https://www.google.com/search?q=n%2B1+problem)的表现。它时不时出现在各种场景中，有时开发者还没察觉就中招了。

n+1 问题的正确解法取决于具体情况。通常需要用某种连接（join）查询代替多次独立查询。

在我们的情况下，最简单的办法是在每个 *Person* 对象上保存它在谁的好友列表里：

```js
const schema = new mongoose.Schema({
  name: {
    type: String,
    required: true,
    minlength: 5
  },
  phone: {
    type: String,
    minlength: 5
  },
  street: {
    type: String,
    required: true,
    minlength: 5
  },  
  city: {
    type: String,
    required: true,
    minlength: 3
  },
  // highlight-start
  friendOf: [
    {
      type: mongoose.Schema.Types.ObjectId,
      ref: 'User'
    }
  ], 
  // highlight-end
})
```

然后在获取 *Person* 对象时做一次「连接查询」，也就是填充（populate）这些人的 *friendOf* 字段：

```js
Query: {
  allPersons: (root, args) => {    
    console.log('Person.find')
    if (!args.phone) {
      return Person.find({}).populate('friendOf') // highlight-line
    }

    return Person.find({ phone: { $exists: args.phone === 'YES' } })
      .populate('friendOf') // highlight-line
  },
  // ...
}
```

改完之后，就不再需要为 *friendOf* 字段单独写解析函数了。

如果只取姓名和电话号码，allPersons 查询<i>不会引发</i> n+1 问题：

```js
query {
  allPersons {
    name
    phone
  }
}
```

如果因为 *allPersons* 有时会引发 n+1 问题，就让它总是做连接查询，那么在不需要关联人员信息时它反而更重了。利用解析函数的[第四个参数](https://www.apollographql.com/docs/apollo-server/data/resolvers/#resolver-arguments)，还可以进一步优化查询。第四个参数可以用来检查查询本身，这样就能只在预计有 n+1 问题风险时才做连接查询。不过，在确定值得之前，不应贸然做到这个程度的优化。

[用 Donald Knuth 的话说](https://en.wikiquote.org/wiki/Donald_Knuth)：

> <i>程序员把大量时间浪费在思考或担心程序中非关键部分的速度上，而考虑到调试和维护，这些追求效率的努力实际上有很强的负面影响。我们应该忘掉那些微小的效率，大约 97% 的情况下都是如此：<strong>过早优化是万恶之源。</strong></i>

GraphQL Foundation 的 [DataLoader](https://github.com/graphql/dataloader) 库为 n+1 问题以及其他一些问题提供了很好的解决方案。关于在 Apollo 服务器中使用 DataLoader，可以看[这里](https://www.robinwieruch.de/graphql-apollo-server-tutorial/#graphql-server-data-loader-caching-batching)和[这里](http://www.petecorey.com/blog/2017/08/14/batching-graphql-queries-with-dataloader/)。

### 尾声

本部分构建的应用，结构并不是最优的。我们把模式和解析函数移到各自的文件里，做了一点整理，但仍有很大的改进空间。网上能找到组织 GraphQL 应用的更好做法，例如服务器端见[这里](https://www.apollographql.com/blog/modularizing-your-graphql-schema-code)，客户端见[这里](https://medium.com/@peterpme/thoughts-on-structuring-your-apollo-queries-mutations-939ba4746cd8)。

GraphQL 已经是一项相当老的技术了：Facebook 从 2012 年起就在内部使用它，可以说久经考验。Facebook 在 2015 年发布了 GraphQL，此后它逐渐站稳脚跟。甚至有人在 2020 年代之前就[在这里](https://www.radiofreerabbit.com/podcast/52-is-2018-the-year-graphql-kills-rest)预言过 REST 的「死亡」，但这并没有发生。REST 仍被广泛使用，在很多场合依然表现出色，GraphQL 也不太可能取代 REST。不过 GraphQL 已经成为构建 API 的另一种选择，绝对值得了解一下。

<div class="tasks">

### 练习 8.23.-8.26

#### 8.23：订阅：服务器端

为订阅 *bookAdded* 做后端实现，它向订阅者返回所有新书的详细信息。

#### 8.24：订阅：客户端，第 1 部分

在客户端开始使用订阅，订阅 *bookAdded*。添加新书时通知用户。任何方式都可以。例如，可以使用 [window.alert](https://developer.mozilla.org/en-US/docs/Web/API/Window/alert) 函数。

#### 8.25：订阅：客户端，第 2 部分

当服务器发出新书通知时，让应用的图书视图保持最新（作者视图可以忽略！）。测试方法是在浏览器的两个标签页中打开应用，在其中一个标签页添加一本新书。添加新书后，两个标签页的视图都应当更新。

#### 8.26：n+1

用任何你喜欢的方法解决下面查询的 n+1 问题。

```js
query {
  allAuthors {
    name 
    bookCount
  }
}
```

### 提交练习与获得学分

本部分的练习和前面几部分一样通过[提交系统](https://studies.cs.helsinki.fi/stats/courses/fs-graphql)提交，但与前面不同的是，提交到另一个「课程实例」。记住，要通过本部分，至少要完成 22 道练习！

完成练习并想拿学分时，请通过练习提交系统告诉我们你已经完成课程：

![提交系统](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/11/21.png)

**注意**：要登记学分，需要先注册对应的课程部分，详见[这里](https://fullstackopen.com/en/part0/general_info#parts-and-completion)。

点击其中一个旗帜图标即可下载完成本部分的证书。旗帜图标对应证书的语言。

</div>
