> 来源：Full Stack Open 官方英文教材（© University of Helsinki，CC BY-NC-SA 3.0）。中文为海纳协会机器辅助翻译的非官方译文，仅抽查校对，按同一协议共享，仅供非商业学习；版权归原作者所有。

REST 在本课程前面几部分里已经很熟悉了。长期以来，它一直是服务器向浏览器提供接口最常见的方式，也是网络上不同应用彼此集成的主流做法。

近年来，由 Facebook 开发的 [GraphQL](http://graphql.org/) 在 Web 应用与服务器的通信中流行起来。

GraphQL 的设计理念与 REST 大不相同。REST 是<i>基于资源的</i>。每个资源，比如一个<i>用户</i>，都有自己的地址来标识它，例如 <i>/users/10</i>。对资源的所有操作都通过向它的 URL 发送 HTTP 请求来完成。具体做什么操作，取决于使用的 HTTP 方法。

REST 这种基于资源的方式在大多数情况下都很好用。不过，有时候它会显得有点别扭。

看下面这个例子：我们的 bloglist 应用带有某种社交功能，现在想显示一个博客列表。列表里的博客由这样一些用户添加：他们评论过我们所关注的用户的某篇博客。

如果服务器实现的是 REST API，浏览器大概要发送多个 HTTP 请求，才能拿齐想要的数据。这些请求还会返回大量用不上的数据，浏览器端的代码多半也会相当复杂。

如果这个功能经常用到，可以专门为它做一个 REST 接口地址。可是如果类似的场景很多，为每一个都实现 REST 接口地址就会非常费力。

GraphQL 服务器很适合应对这类情况。

GraphQL 的核心原理是：浏览器端的代码构造一个描述所需数据的<i>查询（query）</i>，再用 HTTP POST 请求把它发给 API。与 REST 不同，所有 GraphQL 查询都发往同一个地址，请求类型都是 POST。

上面场景中描述的数据，可以用（大致）如下的查询来获取：

```bash
query FetchBlogsQuery {
  user(username: "mluukkai") {
    followedUsers {
      blogs {
        comments {
          user {
            blogs {
              title
            }
          }
        }
      }
    }
  }
}
```

`FetchBlogsQuery` 的内容可以大致这样理解：找到名为 `"mluukkai"` 的用户，对他的每个 `followedUsers`，找出他们的全部 `blogs`；对每篇博客，找出它的全部 `comments`；对写下每条评论的 `user`，找出他们的 `blogs`，并返回每篇博客的 `title`。

服务器返回的响应大致是下面这样的 JSON 对象：

```bash
{
  "data": {
    "followedUsers": [
      {
        "blogs": [
          {
            "comments": [
              {
                "user": {
                  "blogs": [
                    {
                      "title": "Goto considered harmful"
                    },
                    {
                      "title": "End to End Testing with Cypress is most enjoyable"
                    },
                    {
                      "title": "Navigating your transition to GraphQL"
                    },
                    {
                      "title": "From REST to GraphQL"
                    }
                  ]
                }
              }
            ]
          }
        ]
      }
    ]
  }
}
```

应用逻辑保持简单，浏览器端的代码只用一个查询就能拿到它恰好需要的数据。

### 模式与查询

我们通过为第 2 和第 3 部分的电话簿应用实现一个 GraphQL 版本，来了解 GraphQL 的基础知识。

所有 GraphQL 应用的核心都是[模式（schema）](https://graphql.org/learn/schema/)，它描述客户端和服务器之间传递的数据。我们电话簿的初始模式如下：

```js
type Person {
  name: String!
  phone: String
  street: String!
  city: String!
  id: ID! 
}

type Query {
  personCount: Int!
  allPersons: [Person!]!
  findPerson(name: String!): Person
}
```

这个模式描述了两个[类型](https://graphql.org/learn/schema/#type-system)。第一个类型 <i>Person</i> 规定每个人有五个字段。其中四个字段是 <i>String</i> 类型，它是 GraphQL 的[标量类型（scalar types）](https://graphql.org/learn/schema/#scalar-types)之一。除 <i>phone</i> 外，所有 String 字段都必须有值，模式中用感叹号标明这一点。字段 <i>id</i> 的类型是 <i>ID</i>。<i>ID</i> 字段是字符串，但 GraphQL 保证它们唯一。

第二个类型是 [Query](https://graphql.org/learn/schema/#the-query-and-mutation-types)。几乎每个 GraphQL 模式都会描述一个 Query，用来说明可以向 API 发起哪些查询。

电话簿描述了三个不同的查询。*personCount* 返回一个整数，*allPersons* 返回一组 <i>Person</i> 对象，*findPerson* 接收一个字符串参数，返回一个 <i>Person</i> 对象。

同样，感叹号用来标明哪些返回值和参数是<i>非空的（Non-Null）</i>。*personCount* 一定会返回一个整数。查询 *findPerson* 必须传入一个字符串参数，它返回一个 <i>Person</i> 对象或 <i>null</i>。*allPersons* 返回一组 <i>Person</i> 对象，列表中不含任何 <i>null</i> 值。

也就是说，模式描述了客户端可以向服务器发送哪些查询、查询可以带什么样的参数，以及查询返回什么样的数据。

最简单的查询 *personCount* 如下所示：

```js
query {
  personCount
}
```

假设应用里已经保存了三个人的信息，响应会是这样：

```js
{
  "data": {
    "personCount": 3
  }
}
```

获取所有人信息的查询 *allPersons* 稍微复杂一些。因为它返回一组 <i>Person</i> 对象，所以查询必须说明返回对象的<i>哪些[字段](https://graphql.org/learn/queries/#fields)</i>：

```js
query {
  allPersons {
    name
    phone
  }
}
```

响应可能是这样：

```js
{
  "data": {
    "allPersons": [
      {
        "name": "Arto Hellas",
        "phone": "040-123543"
      },
      {
        "name": "Matti Luukkainen",
        "phone": "040-432342"
      },
      {
        "name": "Venla Ruuska",
        "phone": null
      }
    ]
  }
}
```

查询可以要求返回模式中描述的任意字段。例如，下面这样也可以：

```js
query {
  allPersons{
    name
    city
    street
  }
}
```

最后一个例子是带参数的查询，它返回某一个人的详细信息。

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

可以看到，先在圆括号里写参数，再在花括号里列出返回值对象的字段。

响应如下：

```js
{
  "data": {
    "findPerson": {
      "phone": "040-123543",
      "city": "Espoo",
      "street": "Tapiolankatu 5 A"
      "id": "3d594650-3436-11e9-bc57-8b80ba54c431"
    }
  }
}
```

返回值被标记为可空，所以如果我们查询一个不存在的

```js
query {
  findPerson(name: "Joe Biden") {
    phone 
  }
}
```

返回值就是 <i>null</i>。

```js
{
  "data": {
    "findPerson": null
  }
}
```

可以看到，GraphQL 查询与返回的 JSON 对象之间有直接的对应关系。可以认为，查询描述的就是它希望响应中包含什么样的数据。这和 REST 查询的区别非常明显：在 REST 中，URL 和请求类型与返回数据的形式毫无关系。

GraphQL 查询只描述服务器和客户端之间传递的数据。在服务器端，数据怎么组织、怎么保存都随我们的便。

尽管名字里带 QL，GraphQL 其实和数据库没有任何关系。它不关心数据是怎么保存的。GraphQL API 使用的数据可以存在关系数据库、文档数据库里，也可以存在别的服务器上，由 GraphQL 服务器通过 REST 等方式访问。

### Apollo Server

我们用当下领先的库 [Apollo Server](https://www.apollographql.com/docs/apollo-server/) 来实现一个 GraphQL 服务器。

用 *npm init* 创建一个新的 npm 项目，并安装所需依赖。

```bash
npm install @apollo/server graphql
```

再在项目根目录下创建一个 `index.js` 文件。

初始代码如下：

```js
const { ApolloServer } = require('@apollo/server')
const { startStandaloneServer } = require('@apollo/server/standalone')

let persons = [
  {
    name: "Arto Hellas",
    phone: "040-123543",
    street: "Tapiolankatu 5 A",
    city: "Espoo",
    id: "3d594650-3436-11e9-bc57-8b80ba54c431"
  },
  {
    name: "Matti Luukkainen",
    phone: "040-432342",
    street: "Malminkaari 10 A",
    city: "Helsinki",
    id: '3d599470-3436-11e9-bc57-8b80ba54c431'
  },
  {
    name: "Venla Ruuska",
    street: "Nallemäentie 22 C",
    city: "Helsinki",
    id: '3d599471-3436-11e9-bc57-8b80ba54c431'
  },
]

const typeDefs = `
  type Person {
    name: String!
    phone: String
    street: String!
    city: String! 
    id: ID!
  }

  type Query {
    personCount: Int!
    allPersons: [Person!]!
    findPerson(name: String!): Person
  }
`

const resolvers = {
  Query: {
    personCount: () => persons.length,
    allPersons: () => persons,
    findPerson: (root, args) =>
      persons.find(p => p.name === args.name)
  }
}

const server = new ApolloServer({
  typeDefs,
  resolvers,
})

startStandaloneServer(server, {
  listen: { port: 4000 },
}).then(({ url }) => {
  console.log(`Server ready at ${url}`)
})
```

代码的核心是一个 [ApolloServer](https://www.apollographql.com/docs/apollo-server/api/apollo-server/)，它接收两个参数：

```js
const server = new ApolloServer({
  typeDefs,
  resolvers,
})
```

第一个参数 *typeDefs* 包含 GraphQL 模式。

第二个参数是一个对象，包含服务器的[解析函数（resolver）](https://www.apollographql.com/docs/apollo-server/data/resolvers/)。这些代码定义了<i>如何</i>响应 GraphQL 查询。

解析函数的代码如下：

```js
const resolvers = {
  Query: {
    personCount: () => persons.length,
    allPersons: () => persons,
    findPerson: (root, args) =>
      persons.find(p => p.name === args.name)
  }
}
```

可以看到，解析函数与模式中描述的查询一一对应。

```js
type Query {
  personCount: Int!
  allPersons: [Person!]!
  findPerson(name: String!): Person
}
```

所以，模式中描述的每个查询，在 <i>Query</i> 下都有一个对应的字段。

查询

```js
query {
  personCount
}
```

对应的解析函数是

```js
() => persons.length
```

所以这个查询的响应就是数组 *persons* 的长度。

获取所有人的查询

```js
query {
  allPersons {
    name
  }
}
```

它的解析函数返回 *persons* 数组中的<i>全部</i>对象。

```js
() => persons
```

### Apollo Studio Explorer

在 <i>package.json</i> 中添加下列脚本，用来运行应用：

```json
{
  //...
  "scripts": {
    "start": "node index.js", // highlight-line
    "dev": "node --watch index.js", // highlight-line
    // ...
  }
}
```

Apollo 服务器以开发模式运行时，访问页面 [http://localhost:4000](http://localhost:4000) 会进入 [GraphOS Studio Explorer](https://www.apollographql.com/docs/graphos/platform/explorer)。它对开发者很有用，可以用来向服务器发送查询。

我们来试一下：

![Apollo Studio 中的示例查询，响应为 allPersons](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/8/1x.png)

Explorer 左侧显示的是它根据模式自动生成的 API 文档。

### VS Code 中的模式语法高亮

我们代码里的模式是用模板字面量语法定义的：

```js
const typeDefs = `
  type Person {
    name: String!
    phone: String
    street: String!
    city: String! 
    id: ID!
  }

  type Query {
    personCount: Int!
    allPersons: [Person!]!
    findPerson(name: String!): Person
  }
`
```

模式包含结构信息，但在代码编辑器里整段内容是同一种颜色，Prettier 之类的自动格式化工具也无法格式化它。安装 [GraphQL: Language Feature Support](https://marketplace.visualstudio.com/items?itemName=GraphQL.vscode-graphql) 扩展后，VS Code 就能对 GraphQL 模式做语法高亮，还能提供自动补全等功能。

我们需要用某种方式告诉扩展：_typeDefs_ 里装的是 GraphQL。做法有好几种。这里我们在模板字面量字符串前面加上表明类型的注释 _/* GraphQL */_：

![在模板字面量字符串前加上 /* GraphQL */ 注释后，VS Code 对 GraphQL 模式做语法高亮](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/8/1z.png)

现在语法高亮生效了。这个注释帮助已安装的扩展把字符串识别为 GraphQL，从而提供智能编辑功能，但它不影响应用运行。Prettier 现在也能格式化这个模式了。

### 解析函数的参数

查询单个人的语句

```js
query {
  findPerson(name: "Arto Hellas") {
    phone 
    city 
    street
  }
}
```

对应的解析函数和前面几个不同，因为它接收了<i>两个参数</i>：

```js
(root, args) => persons.find(p => p.name === args.name)
```

第二个参数 *args* 包含查询的参数。解析函数从数组 *persons* 中返回名字与 <i>args.name</i> 相同的那个人。它用不到第一个参数 *root*。

实际上，所有解析函数都会收到[四个参数](https://www.graphql-tools.com/docs/resolvers#resolver-function-signature)。在 JavaScript 中，用不到的参数可以不定义。本部分后面会用到解析函数的第一个和第三个参数。

### 默认解析函数

当我们发起一个查询，例如

```js
query {
  findPerson(name: "Arto Hellas") {
    phone 
    city 
    street
  }
}
```

服务器知道只返回查询要求的那些字段。这是怎么做到的呢？

GraphQL 服务器必须为模式中每个类型的<i>每个</i>字段定义解析函数。到目前为止，我们只给 <i>Query</i> 类型的字段（也就是应用的各个查询）定义了解析函数。

我们没有为 <i>Person</i> 类型的字段定义解析函数，所以 Apollo 为它们定义了[默认解析函数](https://www.graphql-tools.com/docs/resolvers/#default-resolver)。它们的工作方式如下所示：

```js
const resolvers = {
  Query: {
    personCount: () => persons.length,
    allPersons: () => persons,
    findPerson: (root, args) => persons.find(p => p.name === args.name)
  },
  // highlight-start
  Person: {
    name: (root) => root.name,
    phone: (root) => root.phone,
    street: (root) => root.street,
    city: (root) => root.city,
    id: (root) => root.id
  }
  // highlight-end
}
```

默认解析函数返回对象中对应字段的值。对象本身可以通过解析函数的第一个参数 *root* 访问。

如果默认解析函数的功能已经够用，就不必自己定义。也可以只为某个类型的部分字段定义解析函数，其余字段交给默认解析函数处理。

例如，我们可以把下面的代码硬编码到 <i>Person</i> 类型的 street 和 city 字段的解析函数中，让所有人的地址都变成 <i>Manhattan New York</i>：

```js
Person: {
  street: (root) => "Manhattan",
  city: (root) => "New York"
}
```

### 对象中的对象

我们稍微修改一下模式

```js
  // highlight-start
type Address {
  street: String!
  city: String! 
}
  // highlight-end

type Person {
  name: String!
  phone: String
  address: Address!   // highlight-line
  id: ID!
}

type Query {
  personCount: Int!
  allPersons: [Person!]!
  findPerson(name: String!): Person
}
```

现在每个人都有一个 <i>Address</i> 类型的字段，它包含街道和城市。

数组中保存的对象并没有 <i>address</i> 字段，所以默认解析函数不够用了。我们为 <i>Person</i> 类型的 <i>address</i> 字段添加一个解析函数：

```js
const resolvers = {
  Query: {
    personCount: () => persons.length,
    allPersons: () => persons,
    findPerson: (root, args) =>
      persons.find(p => p.name === args.name)
  },
  // highlight-start
  Person: {
    address: (root) => {
      return { 
        street: root.street,
        city: root.city
      }
    }
  }
  // highlight-end
}
```

这样，每次返回 <i>Person</i> 对象时，字段 <i>name</i>、<i>phone</i> 和 <i>id</i> 由默认解析函数返回，而字段 <i>address</i> 由我们自己定义的解析函数生成。解析函数的参数 *root* 就是这个人对象，所以地址的街道和城市可以从它的字段中取得。

需要地址的查询变成

```js
query {
  findPerson(name: "Arto Hellas") {
    phone 
    address {
      city 
      street
    }
  }
}
```

响应现在是一个人对象，其中<i>包含</i>一个地址对象。

```js
{
  "data": {
    "findPerson": {
      "phone": "040-123543",
      "address":  {
        "city": "Espoo",
        "street": "Tapiolankatu 5 A"
      }
    }
  }
}
```

服务器里保存人的方式和之前一样。

```js
let persons = [
  {
    name: "Arto Hellas",
    phone: "040-123543",
    street: "Tapiolankatu 5 A",
    city: "Espoo",
    id: "3d594650-3436-11e9-bc57-8b80ba54c431"
  },
  // ...
]
```

服务器里保存的人对象，与模式中描述的 GraphQL 类型 <i>Person</i> 的对象并不完全相同。

与 <i>Person</i> 类型不同，<i>Address</i> 类型没有 <i>id</i> 字段，因为地址没有在服务器里单独保存为独立的数据结构。

我们修改 _address_ 字段的解析函数，让它从收到的参数中解构出需要的字段：

```js
const resolvers = {
  Query: {
    personCount: () => persons.length,
    allPersons: () => persons,
    findPerson: (root, args) => persons.find((p) => p.name === args.name),
  },
  Person: {
    address: ({ street, city }) => { // highlight-line
      return {
        street, // highlight-line
        city, // highlight-line
      }
    },
  },
}
```

应用目前的代码在 [Github](https://github.com/fullstack-hy2020/graphql-phonebook-backend/tree/part8-1) 上，分支为 <i>part8-1</i>。

### 变更（Mutations）

我们来给电话簿增加添加新联系人的功能。在 GraphQL 中，所有引起数据改变的操作都通过[变更（mutation）](https://graphql.org/learn/mutations)完成。变更在模式中写作 <i>Mutation</i> 类型的键。

添加新联系人的变更模式如下：

```js
type Mutation {
  addPerson(
    name: String!
    phone: String
    street: String!
    city: String!
  ): Person
}
```

这个 Mutation 以参数形式接收人的详细信息，其中只有 <i>phone</i> 可以为空。Mutation 还有返回值，类型是 <i>Person</i>：操作成功就返回新添加的人的信息，否则返回 null。<i>id</i> 字段的值不作为参数传入，生成 id 这件事最好交给服务器。

变更同样需要解析函数：

```js
const { v1: uuid } = require('uuid') // highlight-line

// ...

const resolvers = {
  Query: {
    // ...
  },
  Person: {
    // ...
  },
  // highlight-start
  Mutation: {
    addPerson: (root, args) => {
      const person = { ...args, id: uuid() }
      persons = persons.concat(person)
      return person
    }
  }
  // highlight-end
}

// ...
```

这个变更把作为参数 *args* 传入的对象添加到数组 *persons* 中，并返回刚添加的对象。

<i>id</i> 字段的唯一值用 [uuid](https://github.com/kelektiv/node-uuid#readme) 库生成。

可以用下面的变更添加一个新联系人

```js
mutation {
  addPerson(
    name: "Pekka Mikkola"
    phone: "045-2374321"
    street: "Vilppulantie 25"
    city: "Helsinki"
  ) {
    name
    phone
    address {
      city
      street
    }
    id
  }
}
```

注意，这个人保存到 *persons* 数组中的形式是

```js
{
  name: "Pekka Mikkola",
  phone: "045-2374321",
  street: "Vilppulantie 25",
  city: "Helsinki",
  id: "2b24e0b0-343c-11e9-8c2a-cb57c2bf804f"
}
```

但变更返回的响应是

```js
{
  "data": {
    "addPerson": {
      "name": "Pekka Mikkola",
      "phone": "045-2374321",
      "address": {
        "city": "Helsinki",
        "street": "Vilppulantie 25"
      },
      "id": "2b24e0b0-343c-11e9-8c2a-cb57c2bf804f"
    }
  }
}
```

也就是说，<i>Person</i> 类型 <i>address</i> 字段的解析函数把响应对象整理成了正确的格式。

### 错误处理

如果我们尝试创建一个新联系人，但参数与模式描述不符，服务器会给出错误信息：

![Apollo 显示 addPerson 的 GRAPHQL VALIDATION FAILED 错误](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/8/5x.png)

可见，一部分错误处理可以由 GraphQL 的[校验](https://graphql.org/learn/validation/)自动完成。

不过，GraphQL 不能自动处理一切。比如，对传给 Mutation 的数据的更严格规则需要手动添加。处理错误的办法是抛出带有合适[错误码](https://www.apollographql.com/docs/apollo-server/data/errors/#built-in-error-codes)的 [GraphQLError](https://www.apollographql.com/docs/apollo-server/data/errors/#custom-errors)。

我们来阻止同一个名字被重复添加到电话簿：

```js
const { GraphQLError } = require('graphql') // highlight-line

// ...

const resolvers = {
  // ..
  Mutation: {
    addPerson: (root, args) => {
      // highlight-start
      if (persons.find(p => p.name === args.name)) {
        throw new GraphQLError(`Name must be unique: ${args.name}`, {
          extensions: {
            code: 'BAD_USER_INPUT',
            invalidArgs: args.name
          }
        })
      }
      // highlight-end

      const person = { ...args, id: uuid() }
      persons = persons.concat(person)
      return person
    }
  }
}
```

这样，如果要添加的名字已经在电话簿里，就抛出 *GraphQLError* 错误。

![Apollo 显示 BAD_USER_INPUT 错误](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/8/6new.png)

应用目前的代码在 [GitHub](https://github.com/fullstack-hy2020/graphql-phonebook-backend/tree/part8-2) 上，分支为 <i>part8-2</i>。

### 枚举（Enum）

我们给返回所有人的查询加上一个参数 <i>phone</i> 用来过滤，使它只返回有电话号码的人

```js
query {
  allPersons(phone: YES) {
    name
    phone 
  }
}
```

或只返回没有电话号码的人

```js
query {
  allPersons(phone: NO) {
    name
  }
}
```

模式改动如下：

```js
// highlight-start
enum YesNo {
  YES
  NO
}
// highlight-end

type Query {
  personCount: Int!
  allPersons(phone: YesNo): [Person!]! // highlight-line
  findPerson(name: String!): Person
}
```

类型 <i>YesNo</i> 是一个 GraphQL [枚举（enum）](https://graphql.org/learn/schema/#enumeration-types)类型，只有两个可能的值：<i>YES</i> 和 <i>NO</i>。在查询 *allPersons* 中，参数 *phone* 的类型是 <i>YesNo</i>，但可以为空。

解析函数改动如下：

```js
Query: {
  personCount: () => persons.length,
  // highlight-start
  allPersons: (root, args) => {
    if (!args.phone) {
      return persons
    }

    const byPhone = (person) =>
      args.phone === 'YES' ? person.phone : !person.phone

    return persons.filter(byPhone)
  },
  // highlight-end
  findPerson: (root, args) =>
    persons.find(p => p.name === args.name)
},
```

### 修改电话号码

我们添加一个修改某人电话号码的变更。它的模式如下：

```js
type Mutation {
  addPerson(
    name: String!
    phone: String
    street: String!
    city: String!
  ): Person
  // highlight-start
  editNumber(
    name: String!
    phone: String!
  ): Person
  // highlight-end
}
```

它由下面的解析函数完成：

```js
Mutation: {
  // ...
  editNumber: (root, args) => {
    const person = persons.find(p => p.name === args.name)
    if (!person) {
      return null
    }

    const updatedPerson = { ...person, phone: args.phone }
    persons = persons.map(p => p.name === args.name ? updatedPerson : p)
    return updatedPerson
  }   
}
```

这个变更通过 <i>name</i> 字段找到要更新的人。

应用目前的代码在 [Github](https://github.com/fullstack-hy2020/graphql-phonebook-backend/tree/part8-3) 上，分支为 <i>part8-3</i>。

### 再谈查询

在 GraphQL 中，可以把 <i>Query</i> 类型的多个字段（即多个「独立的查询」）合并到一个查询里。例如，下面的查询同时返回电话簿中的人数和他们的名字：

```js
query {
  personCount
  allPersons {
    name
  }
}
```

响应如下：

```js
{
  "data": {
    "personCount": 3,
    "allPersons": [
      {
        "name": "Arto Hellas"
      },
      {
        "name": "Matti Luukkainen"
      },
      {
        "name": "Venla Ruuska"
      }
    ]
  }
}
```

合并查询还可以多次使用同一个查询，不过必须像下面这样给它们起别名：

```js
query {
  havePhone: allPersons(phone: YES){
    name
  }
  phoneless: allPersons(phone: NO){
    name
  }
}
```

响应如下：

```js
{
  "data": {
    "havePhone": [
      {
        "name": "Arto Hellas"
      },
      {
        "name": "Matti Luukkainen"
      }
    ],
    "phoneless": [
      {
        "name": "Venla Ruuska"
      }
    ]
  }
}
```

有些情况下给查询命名是有好处的，尤其是当查询或变更带有[参数](https://graphql.org/learn/queries/#variables)时。参数很快就会讲到。

<div class="tasks">

### 练习 8.1.-8.7

在这组练习中，我们为一个小型图书馆实现 GraphQL 后端。从[这个文件](https://github.com/fullstack-hy2020/misc/blob/master/library-backend.js)开始。记得执行 *npm init* 并安装依赖！

#### 8.1：图书和作者的数量

实现查询 *bookCount* 和 *authorCount*，分别返回图书数量和作者数量。

查询

```js
query {
  bookCount
  authorCount
}
```

应当返回

```js
{
  "data": {
    "bookCount": 7,
    "authorCount": 5
  }
}
```

#### 8.2：所有图书

实现查询 *allBooks*，返回所有图书的详细信息。

最终，用户应当能执行下面的查询：

```js
query {
  allBooks { 
    title 
    author
    published 
    genres
  }
}
```

#### 8.3：所有作者

实现查询 *allAuthors*，返回所有作者的详细信息。响应应包含一个字段 *bookCount*，表示该作者写的图书数量。

例如查询

```js
query {
  allAuthors {
    name
    bookCount
  }
}
```

应当返回

```js
{
  "data": {
    "allAuthors": [
      {
        "name": "Robert Martin",
        "bookCount": 2
      },
      {
        "name": "Martin Fowler",
        "bookCount": 1
      },
      {
        "name": "Fyodor Dostoevsky",
        "bookCount": 2
      },
      {
        "name": "Joshua Kerievsky",
        "bookCount": 1
      },
      {
        "name": "Sandi Metz",
        "bookCount": 1
      }
    ]
  }
}
```

#### 8.4：某位作者的图书

修改 *allBooks* 查询，让用户可以传入可选参数 <i>author</i>。响应应当只包含该作者写的书。

例如查询

```js
query {
  allBooks(author: "Robert Martin") {
    title
  }
}
```

应当返回

```js
{
  "data": {
    "allBooks": [
      {
        "title": "Clean Code"
      },
      {
        "title": "Agile software development"
      }
    ]
  }
}
```

#### 8.5：按体裁查找图书

修改查询 *allBooks*，让用户可以传入可选参数 <i>genre</i>。响应应当只包含该体裁的图书。

例如查询

```js
query {
  allBooks(genre: "refactoring") {
    title
    author
  }
}
```

应当返回

```js
{
  "data": {
    "allBooks": [
      {
        "title": "Clean Code",
        "author": "Robert Martin"
      },
      {
        "title": "Refactoring, edition 2",
        "author": "Martin Fowler"
      },
      {
        "title": "Refactoring to patterns",
        "author": "Joshua Kerievsky"
      },
      {
        "title": "Practical Object-Oriented Design, An Agile Primer Using Ruby",
        "author": "Sandi Metz"
      }
    ]
  }
}
```

两个可选参数同时给出时，查询也必须能正常工作：

```js
query {
  allBooks(author: "Robert Martin", genre: "refactoring") {
    title
    author
  }
}
```

#### 8.6：添加图书

实现变更 *addBook*，它的用法如下：

```js
mutation {
  addBook(
    title: "NoSQL Distilled",
    author: "Martin Fowler",
    published: 2012,
    genres: ["database", "nosql"]
  ) {
    title,
    author
  }
}
```

即使作者还没有保存到服务器上，这个变更也能正常工作：

```js
mutation {
  addBook(
    title: "Pimeyden tango",
    author: "Reijo Mäki",
    published: 1997,
    genres: ["crime"]
  ) {
    title,
    author
  }
}
```

如果作者尚未保存到服务器上，系统就添加一个新作者。服务器目前还没有保存作者的出生年份，所以查询

```js
query {
  allAuthors {
    name
    born
    bookCount
  }
}
```

返回

```js
{
  "data": {
    "allAuthors": [
      // ...
      {
        "name": "Reijo Mäki",
        "born": null,
        "bookCount": 1
      }
    ]
  }
}
```

#### 8.7：更新作者的出生年份

实现变更 *editAuthor*，用来设置作者的出生年份。这个变更这样使用：

```js
mutation {
  editAuthor(name: "Reijo Mäki", setBornTo: 1958) {
    name
    born
  }
}
```

如果找到了对应的作者，操作返回修改后的作者：

```js
{
  "data": {
    "editAuthor": {
      "name": "Reijo Mäki",
      "born": 1958
    }
  }
}
```

如果系统中没有这位作者，则返回 <i>null</i>：

```js
{
  "data": {
    "editAuthor": null
  }
}
```

</div>
