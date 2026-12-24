> 来源：Full Stack Open 官方英文教材（© University of Helsinki，CC BY-NC-SA 3.0）。中文为海纳协会机器辅助翻译的非官方译文，仅抽查校对，按同一协议共享，仅供非商业学习；版权归原作者所有。

本章开始用数据库存储数据，并给应用加上用户管理功能。不过首先，我们要重构后端代码。电话簿后端目前的代码在 [GitHub](https://github.com/fullstack-hy2020/graphql-phonebook-backend/tree/part8-3) 的 <i>part8-3</i> 分支上。

### 重构后端

到目前为止，所有代码都写在 <i>index.js</i> 文件里。随着应用变大，这样做就不合适了：文件越长，可读性和可理解性就越差。把应用的不同职责分到各自的模块里，也是良好的编程实践。

现在我们把后端拆成多个文件来重构。

首先把应用的 GraphQL 模式提取到名为 <i>schema.js</i> 的文件中：

```js
const typeDefs = /* GraphQL */ `
  type Address {
    street: String!
    city: String!
  }

  type Person {
    name: String!
    phone: String
    address: Address!
    id: ID!
  }

  enum YesNo {
    YES
    NO
  }

  type Query {
    personCount: Int!
    allPersons(phone: YesNo): [Person!]!
    findPerson(name: String!): Person
  }

  type Mutation {
    addPerson(
      name: String!
      phone: String
      street: String!
      city: String!
    ): Person
    editNumber(name: String!, phone: String!): Person
  }
`

module.exports = typeDefs
```

接着，把负责解析函数的代码移到单独的模块 <i>resolvers.js</i> 中：

```js
const { GraphQLError } = require('graphql')
const { v1: uuid } = require('uuid')

let persons = [
  {
    name: 'Arto Hellas',
    phone: '040-123543',
    street: 'Tapiolankatu 5 A',
    city: 'Espoo',
    id: '3d594650-3436-11e9-bc57-8b80ba54c431',
  },
  {
    name: 'Matti Luukkainen',
    phone: '040-432342',
    street: 'Malminkaari 10 A',
    city: 'Helsinki',
    id: '3d599470-3436-11e9-bc57-8b80ba54c431',
  },
  {
    name: 'Venla Ruuska',
    street: 'Nallemäentie 22 C',
    city: 'Helsinki',
    id: '3d599471-3436-11e9-bc57-8b80ba54c431',
  },
]

const resolvers = {
  Query: {
    personCount: () => persons.length,
    allPersons: (root, args) => {
      if (!args.phone) {
        return persons
      }
      const byPhone = (person) =>
        args.phone === 'YES' ? person.phone : !person.phone
      return persons.filter(byPhone)
    },
    findPerson: (root, args) => persons.find((p) => p.name === args.name),
  },
  Person: {
    address: ({ street, city }) => {
      return {
        street,
        city,
      }
    },
  },
  Mutation: {
    addPerson: (root, args) => {
      if (persons.find((p) => p.name === args.name)) {
        throw new GraphQLError(`Name must be unique: ${args.name}`, {
          extensions: {
            code: 'BAD_USER_INPUT',
            invalidArgs: args.name,
          },
        })
      }

      const person = { ...args, id: uuid() }
      persons = persons.concat(person)
      return person
    },
    editNumber: (root, args) => {
      const person = persons.find((p) => p.name === args.name)
      if (!person) {
        return null
      }

      const updatedPerson = { ...person, phone: args.phone }
      persons = persons.map((p) => (p.name === args.name ? updatedPerson : p))
      return updatedPerson
    },
  },
}

module.exports = resolvers
```

为简单起见，存放联系人数据的 <i>persons</i> 数组现在和解析函数放在同一个文件里。等改用数据库存储数据后，这个数组很快就会删掉。

最后，把负责启动 Apollo 服务器的代码也移到单独的文件 <i>server.js</i> 中：

```js
const { ApolloServer } = require('@apollo/server')
const { startStandaloneServer } = require('@apollo/server/standalone')

const resolvers = require('./resolvers')
const typeDefs = require('./schema')

const startServer = (port) => {
  const server = new ApolloServer({
    typeDefs,
    resolvers,
  })

  startStandaloneServer(server, {
    listen: { port },
  }).then(({ url }) => {
    console.log(`Server ready at ${url}`)
  })
}

module.exports = startServer
```

启动 Apollo 服务器现在放在我们自己定义的 <i>startServer</i> 函数里。这样就能导出这个函数，在模块外部（即 <i>index.js</i> 文件中）启动服务器。该函数接收一个参数，即 Apollo 服务器要监听的端口。

安装 <i>dotenv</i> 库，这样就能在 <i>.env</i> 文件里定义环境变量：

```bash
npm install dotenv
```

<i>index.js</i> 里只剩下很少的代码。重构后内容如下：

```js
require('dotenv').config()

const startServer = require('./server')

const PORT = process.env.PORT || 4000

startServer(PORT)
```

首先用 <i>dotenv</i> 库从 <i>.env</i> 文件读取环境变量。如果设置了端口环境变量，就从中读取要使用的端口。如果找不到 <i>PORT</i> 环境变量，就使用默认端口 4000，这也是前端目前默认服务器运行的端口。最后调用 startServer 函数启动 Apollo 服务器。

目前 <i>index.js</i> 的内容只是个雏形，随着应用变大，它会包含更多东西。比如，很快我们改用数据库存储数据时，就必须在启动服务器之前建立数据库连接。

现在应用的职责划分得很清楚了：

- <i>index.js</i> 作为主程序，唯一的职责是启动逻辑。它保证应用的各个部分按正确的顺序启动。
- GraphQL 模式定义在 <i>schema.js</i> 模块中。它描述 API 的结构，例如可以通过 API 执行哪些查询和变更，以及各个对象有哪些类型的字段。
- 实际的应用逻辑定义在 <i>resolvers.js</i> 模块中。它的职责是定义不同查询实际发生什么、数据从哪里获取、如何处理。
- 负责配置和启动 Apollo 服务器的代码定义在单独的模块 <i>server.js</i> 中。

### Mongoose 与 Apollo

现在开始在应用中使用 MongoDB 数据库。引入数据库的方式沿用第 [3](https://fullstackopen.com/en/part3/saving_data_to_mongo_db) 和第 [4](https://fullstackopen.com/en/part4/structure_of_backend_application_introduction_to_testing) 部分的做法。

安装 Mongoose：

```bash
npm install mongoose
```

在文件 <i>models/person.js</i> 中定义联系人的模式（schema）如下：

```js
const mongoose = require('mongoose')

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
})

module.exports = mongoose.model('Person', schema)
```

我们还加了几项校验。用来保证值一定存在的 *required: true* 其实是多余的：GraphQL 已经保证这些字段存在。不过在数据库层面也保留校验是件好事。

我们为建立数据库连接的代码创建一个单独的模块 <i>db.js</i>：

```js
const mongoose = require('mongoose')

const connectToDatabase = async (uri) => {
  console.log('connecting to database URI:', uri)

  try {
    await mongoose.connect(uri)
    console.log('connected to MongoDB')
  } catch (error) {
    console.log('error connection to MongoDB:', error.message)
    process.exit(1)
  }
}

module.exports = connectToDatabase
```

该模块定义了函数 _connectToDatabase_，它接收数据库 URI 作为参数，负责连接数据库。

在文件 <i>index.js</i> 中使用这个模块：

```js
require('dotenv').config()

const connectToDatabase = require('./db') // highlight-line
const startServer = require('./server')

const MONGODB_URI = process.env.MONGODB_URI // highlight-line
const PORT = process.env.PORT || 4000

const main = async () => { // highlight-line
  await connectToDatabase(MONGODB_URI) // highlight-line
  startServer(PORT)
}

main()
```

<i>async/await</i> 语法只能在函数内部使用，所以现在定义一个简单的 <i>main</i> 函数来负责启动应用。这样就能用 <i>await</i> 关键字调用建立数据库连接的函数。

*MONGODB_URI* 的值从环境变量中获取，所以需要像[第 3 部分](https://fullstackopen.com/en/osa3/tietojen_tallettaminen_mongo_db_tietokantaan#ymparistomuuttujien-maaritteleminen-kayttaen-dotenv-kirjastoa)那样，在 <i>.env</i> 文件里为它添加合适的值。应用先调用建立数据库连接的函数，连接成功建立后，再启动 GraphQL 服务器。

负责应用逻辑的 <i>resolvers.js</i> 内容几乎要全部改掉。做如下修改，就能让应用大体上工作起来：

```js
const { GraphQLError } = require('graphql')
const Person = require('./models/person')

const resolvers = {
  Query: {
    personCount: async () => Person.collection.countDocuments(),
    allPersons: async (root, args) => {
      // filters missing
      return Person.find({})
    },
    findPerson: async (root, args) => Person.findOne({ name: args.name }),
  },
  Person: {
    address: ({ street, city }) => {
      return {
        street,
        city,
      }
    },
  },
  Mutation: {
    addPerson: async (root, args) => {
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
      return person.save()
    },
    editNumber: async (root, args) => {
      const person = await Person.findOne({ name: args.name })

      if (!person) {
        return null
      }

      person.phone = args.phone
      return person.save()
    },
  },
}

module.exports = resolvers
```

这些改动相当直白，不过有几点值得注意。我们还记得，在 Mongo 中对象的标识字段叫 <i>_id</i>，以前我们得自己把这个字段名转换成 <i>id</i>。现在 GraphQL 能自动完成这件事。

另一个值得注意的地方是，解析函数现在返回 <i>Promise</i>，而之前返回的是普通对象。解析函数返回 Promise 时，Apollo 服务器会[返回](https://www.apollographql.com/docs/apollo-server/data/resolvers#return-values) Promise 解决后得到的值。

例如，如果执行下面这个解析函数，

```js
allPersons: async (root, args) => {
  return Person.find({})
},
```

Apollo 服务器会等 Promise 解决，然后返回结果。所以 Apollo 大致是这样工作的：

```js
allPersons: async (root, args) => {
  const result = await Person.find({})
  return result
}
```

我们补全 *allPersons* 解析函数，让它考虑可选参数 *phone*：

```js
Query: {
  // ..
  allPersons: async (root, args) => {
    if (!args.phone) {
      return Person.find({})
    }

    return Person.find({ phone: { $exists: args.phone === 'YES' } })
  },
},
```

这样，如果查询没有给出参数 *phone*，就返回所有人。如果参数值为 <i>YES</i>，返回下面这个查询的结果

```js
Person.find({ phone: { $exists: true }})
```

也就是字段 *phone* 有值的对象。如果参数值为 <i>NO</i>，查询返回 *phone* 字段没有值的对象：

```js
Person.find({ phone: { $exists: false }})
```

### 校验

除了 GraphQL 之外，现在输入还要经过 mongoose 模式中定义的校验。为了处理模式中可能出现的校验错误，必须给 *save* 方法加上处理错误的 *try/catch* 块。进入 catch 时，抛出带有错误码的 [GraphQLError](https://www.apollographql.com/docs/apollo-server/data/errors/#custom-errors) 异常：

```js
Mutation: {
  addPerson: async (root, args) => {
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

// highlight-start
      try {
        await person.save()
      } catch (error) {
        throw new GraphQLError(`Saving person failed: ${error.message}`, {
          extensions: {
            code: 'BAD_USER_INPUT',
            invalidArgs: args.name,
            error
          }
        })
      }
 
      return person
// highlight-end
  },
    editNumber: async (root, args) => {
      const person = await Person.findOne({ name: args.name })

      if (!person) {
        return null
      }

      person.phone = args.phone

// highlight-start
      try {
        await person.save()
      } catch (error) {
        throw new GraphQLError(`Saving number failed: ${error.message}`, {
          extensions: {
            code: 'BAD_USER_INPUT',
            invalidArgs: args.name,
            error
          }
        })
      }
 
      return person
// highlight-end
    }
}
```

我们还把 Mongoose 错误和引发错误的数据添加到了 <i>extensions</i> 对象中，它用来向调用方传递更多关于错误原因的信息。前端随后可以把这些信息显示给用户，让用户用更合适的输入重试。

后端代码在 [Github](https://github.com/fullstack-hy2020/graphql-phonebook-backend/tree/part8-4) 上，分支为 <i>part8-4</i>。

### 用户与登录

我们来给应用添加用户管理。为简单起见，假设所有用户的密码都相同，并硬编码在系统里。按照[第 4 部分](https://fullstackopen.com/en/part4/user_administration)的原则为每个用户保存单独的密码并不难，但我们的重点是 GraphQL，这次就省掉这些额外的麻烦。

在文件 <i>models/user.js</i> 中创建用户模式：

```js
const mongoose = require('mongoose')

const schema = new mongoose.Schema({
  username: {
    type: String,
    required: true,
    minlength: 3
  },
  friends: [
    {
      type: mongoose.Schema.Types.ObjectId,
      ref: 'Person'
    }
  ],
})

module.exports = mongoose.model('User', schema)
```

每个用户通过 *friends* 字段与系统中的若干其他联系人关联。设想是：当某个用户（比如 <i>mluukkai</i>）把一个人（比如 <i>Arto Hellas</i>）添加到列表时，这个人就加入到他的 *friends* 列表中。这样，登录用户就能在应用里看到自己专属的视图。

登录和识别用户的方式，与[第 4 部分](https://fullstackopen.com/en/part4/token_authentication)使用 REST 时相同，也就是使用 token。

像下面这样扩展 GraphQL 模式：

```js
type User {
  username: String!
  friends: [Person!]!
  id: ID!
}

type Token {
  value: String!
}

type Query {
  // ..
  me: User
}

type Mutation {
  // ...
  createUser(username: String!): User
  login(username: String!, password: String!): Token
}
```

查询 *me* 返回当前登录的用户。新用户通过 *createUser* 变更创建，登录通过 *login* 变更完成。

安装 jsonwebtoken 库：

```bash
npm install jsonwebtoken
```

新增变更的解析函数如下：

```js
const jwt = require('jsonwebtoken')
const User = require('./models/user')

Mutation: {
  // ..
  createUser: async (root, args) => {
    const user = new User({ username: args.username })

    return user.save()
      .catch(error => {
        throw new GraphQLError(`Creating the user failed: ${error.message}`, {
          extensions: {
            code: 'BAD_USER_INPUT',
            invalidArgs: args.username,
            error
          }
        })
      })
  },
  login: async (root, args) => {
    const user = await User.findOne({ username: args.username })

    if ( !user || args.password !== 'secret' ) {
      throw new GraphQLError('wrong credentials', {
        extensions: {
          code: 'BAD_USER_INPUT'
        }
      })        
    }

    const userForToken = {
      username: user.username,
      id: user._id,
    }

    return { value: jwt.sign(userForToken, process.env.JWT_SECRET) }
  },
},
```

创建用户的变更很直白。登录变更检查用户名和密码组合是否有效。如果有效，就返回一个我们在[第 4 部分](https://fullstackopen.com/en/part4/token_authentication)里熟悉的 jwt token。注意必须在 <i>.env</i> 文件中定义 *JWT\_SECRET*。

现在这样创建用户：

```js
mutation {
  createUser (
    username: "mluukkai"
  ) {
    username
    id
  }
}
```

登录的变更如下：

```js
mutation {
  login (
    username: "mluukkai"
    password: "secret"
  ) {
    value
  }
}
```

和之前用 REST 时一样，思路是登录用户在之后的每个请求里都带上登录时拿到的 token。同样像 REST 一样，token 通过 <i>Authorization</i> 请求头附加到 GraphQL 查询上。

在 Apollo Explorer 中，像这样给查询添加请求头：

![Apollo Explorer 高亮显示带 authorization 和 bearer token 的请求头](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/8/24x.png)

在后端，把随请求到达的 token 传给解析函数，最方便的办法是使用 Apollo 服务器的 [context](https://www.apollographql.com/docs/apollo-server/data/context/)。借助 context，我们可以做所有查询和变更都需要的公共工作，例如[识别请求对应的用户](https://www.apollographql.com/blog/authorization-in-graphql/)。

我们修改后端的启动方式，让传给 [startStandaloneServer](https://www.apollographql.com/docs/apollo-server/api/standalone/) 函数的第二个参数对象包含一个 [context](https://www.apollographql.com/docs/apollo-server/data/context/) 字段，并编写辅助函数 _getUserFromAuthHeader_，用来验证 token 是否有效，并从数据库中找到用户：

```js
const { ApolloServer } = require('@apollo/server')
const { startStandaloneServer } = require('@apollo/server/standalone')
const jwt = require('jsonwebtoken') // highlight-line

const resolvers = require('./resolvers')
const typeDefs = require('./schema')
const User = require('./models/user') // highlight-line

// highlight-start
const getUserFromAuthHeader = async (auth) => {
  if (!auth || !auth.startsWith('Bearer ')) {
    return null
  }
 
  const decodedToken = jwt.verify(auth.substring(7), process.env.JWT_SECRET)
  return User.findById(decodedToken.id).populate('friends')
}
// highlight-end

const startServer = (port) => {
  const server = new ApolloServer({
    typeDefs,
    resolvers,
  })

  startStandaloneServer(server, {
    listen: { port },
    // highlight-start
    context: async ({ req }) => {
      const auth = req.headers.authorization
      const currentUser = await getUserFromAuthHeader(auth)
      return { currentUser }
    },
    // highlight-end
  }).then(({ url }) => {
    console.log(`Server ready at ${url}`)
  })
}

module.exports = startServer
```

我们定义的代码首先从请求的 _Authorization_ 请求头中取出 token。辅助函数 _getUserFromAuthHeader_ 解码 token，并从数据库中查找对应的用户。如果 token 无效或找不到用户，函数返回 _null_。

最后，context 字段 _currentUser_ 设为与请求者对应的用户对象；如果没找到用户，就设为 _null_：

```js
context: async ({ req }) => {
  const auth = req.headers.authorization
  const currentUser = await getUserFromAuthHeader(auth)
  return { currentUser } // highlight-line
},
```

context 的值作为_第三个参数_传给解析函数。_me_ 查询的解析函数非常简单：它只是返回当前登录的用户，这个用户从解析函数参数 _context_ 的 _currentUser_ 字段中取得：

```js
Query: {
  // ...
  me: (root, args, context) => {
    return context.currentUser
  }
},
```

如果请求头中包含有效的 token，查询就返回该 token 所标识用户的详细信息。

![Apollo Studio 显示查询响应对象](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/8/50new.png)

### 好友列表

我们来完善后端：添加和编辑联系人需要登录，并且添加的联系人自动加入该用户的好友列表。

首先把数据库中不在任何人好友列表里的联系人全部删除。

*addPerson* 变更改动如下：

```js
Mutation: {
  // highlight-start
  addPerson: async (root, args, context) => {
    const currentUser = context.currentUser
 
    if (!currentUser) {
      throw new GraphQLError('not authenticated', {
        extensions: {
          code: 'UNAUTHENTICATED',
        }
      })
    }
    // highlight-end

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
      currentUser.friends = currentUser.friends.concat(person) // highlight-line
      await currentUser.save() // highlight-line
    } catch (error) {
      throw new GraphQLError(`Saving person failed: ${error.message}`, {
        extensions: {
          code: 'BAD_USER_INPUT',
          invalidArgs: args.name,
          error
        }
      })
    }

    return person
  },
  //...
}
```

如果从 context 中找不到已登录的用户，就抛出带有相应提示信息的 *GraphQLError*。创建新联系人现在用 *async/await* 语法完成，因为操作成功后，要把创建的人添加到该用户的好友列表中。

我们再增加把某人添加到自己好友列表的功能。变更模式如下：

```js
type Mutation {
  // ...
  addAsFriend(name: String!): User // highlight-line
}
```

以及该变更的解析函数：

```js
  addAsFriend: async (root, args, { currentUser }) => {
    if (!currentUser) {
      throw new GraphQLError('not authenticated', {
        extensions: { code: 'UNAUTHENTICATED' },
      })
    }

    const nonFriendAlready = (person) =>
      !currentUser.friends
        .map((f) => f._id.toString())
        .includes(person._id.toString())

    const person = await Person.findOne({ name: args.name })

    if (!person) {
      throw new GraphQLError("The name didn't found", {
        extensions: {
          code: 'BAD_USER_INPUT',
          invalidArgs: args.name,
        },
      })
    }

    if (nonFriendAlready(person)) {
      currentUser.friends = currentUser.friends.concat(person)
    }

    await currentUser.save()

    return currentUser
  },
```

注意解析函数是如何从 context 中<i>解构</i>出登录用户的。也就是说，不需要在函数里把 *currentUser* 存到单独的变量中

```js
addAsFriend: async (root, args, context) => {
  const currentUser = context.currentUser
```

而是直接在函数的参数定义里接收它：

```js
addAsFriend: async (root, args, { currentUser }) => {
```

现在，下面的查询返回用户的好友列表：

```js
query {
  me {
    username
    friends{
      name
      phone
    }
  }
}
```

后端代码在 [Github](https://github.com/fullstack-hy2020/graphql-phonebook-backend/tree/part8-5) 的 <i>part8-5</i> 分支上。

<div class="tasks">

### 练习 8.13.-8.16

下面的练习很可能让你的前端出问题。暂时不用担心，下一章会修复并扩展前端。

#### 8.13：数据库，第 1 部分

像本章开头那样，把图书馆应用代码重构成多个文件。小步前进，让应用始终可以运行。比如，可以用前端来确认重构后所有功能依然正常。

然后修改应用，让它把数据存到数据库里。图书和作者的 <i>mongoose 模式</i>在[这里](https://github.com/fullstack-hy2020/misc/blob/master/library-schema.md)可以找到。

我们稍微修改一下图书的 graphql 模式

```js
type Book {
  title: String!
  published: Int!
  author: Author! // highlight-line
  genres: [String!]!
  id: ID!
}
```  

让图书对象包含作者的全部详细信息，而不只是作者的名字。

可以假定用户不会尝试添加有问题的图书或作者，所以不必处理校验错误。

下列功能暂时<i>不</i>要求能正常工作：

- 带参数的 *allBooks* 查询
- 作者对象的 *bookCount* 字段
- 图书的 *author* 字段
- *editAuthor* 变更

**注意**：尽管现在图书里的作者是一个<i>对象</i>，添加图书的模式仍可保持不变，只需把作者的 <i>name</i> 作为参数传入

```js
type Mutation {
  addBook(
    title: String!
    author: String! // highlight-line
    published: Int!
    genres: [String!]!
  ): Book!
  editAuthor(name: String!, setBornTo: Int!): Author
}
```

#### 8.14：数据库，第 2 部分

完善程序，使所有查询和变更都能正常工作（不要求让 *allBooks* 支持参数 *author*，也不要求作者对象的 *bookCount* 字段）。

至于所有图书查询的 <i>genre</i> 参数，情况要棘手一些。解决办法很简单，但找到它可能让人头疼。[这篇文档](https://www.mongodb.com/docs/manual/tutorial/query-arrays/)可能对你有帮助。

#### 8.15 数据库，第 3 部分

完善程序，合理处理数据库校验错误（例如书名或作者名过短）。也就是说，遇到这类错误时要抛出带有合适错误消息的 [GraphQLError](https://www.apollographql.com/docs/apollo-server/data/errors/#custom-errors)。

#### 8.16 用户与登录

给应用添加用户管理。像下面这样扩展模式：

```js
type User {
  username: String!
  favoriteGenre: String!
  id: ID!
}

type Token {
  value: String!
}

type Query {
  // ..
  me: User
}

type Mutation {
  // ...
  createUser(
    username: String!
    favoriteGenre: String!
  ): User
  login(
    username: String!
    password: String!
  ): Token
}
```

为查询 *me* 以及新变更 *createUser* 和 *login* 编写解析函数。和教材中一样，可以假设所有用户的密码都是同一个硬编码值。

让变更 *addBook* 和 *editAuthor* 只有在请求带有有效 token 时才能执行。

（暂时不用考虑修复前端。）

</div>
