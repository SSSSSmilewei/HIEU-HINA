> 来源：Full Stack Open 官方英文教材（© University of Helsinki，CC BY-NC-SA 3.0）。中文为海纳协会机器辅助翻译的非官方译文，仅抽查校对，按同一协议共享，仅供非商业学习；版权归原作者所有。

我们想给应用添加用户身份认证（authentication）和授权（authorization）。用户应当存储在数据库中，每条笔记都应关联到创建它的用户。只有创建笔记的用户才能删除和编辑它。

我们先向数据库添加用户信息。用户（<i>User</i>）和笔记（<i>Note</i>）之间是一对多关系：

![用户与笔记的关联图](https://yuml.me/a187045b.png)

如果用的是关系型数据库，实现起来很直接。两种资源各有自己的数据库表，创建笔记的用户 id 作为外键存在笔记表中。

使用文档数据库时情况有点不同，因为有很多不同的建模方式。

现有方案把每条笔记保存在数据库的 <i>notes 集合</i>中。如果不想改动这个现有集合，自然的选择是把用户保存到他们自己的集合里，例如 <i>users</i>。

和所有文档数据库一样，在 Mongo 中可以用对象 ID 引用其他集合中的文档。这类似于关系型数据库中使用外键。

传统上，像 Mongo 这样的文档数据库不支持关系型数据库中用来聚合多张表数据的<i>连接查询（join query）</i>。不过从 3.2 版本起，Mongo 支持 [lookup 聚合查询](https://docs.mongodb.com/manual/reference/operator/aggregation/lookup/)。本课程不会涉及这个功能。

如果需要类似连接查询的功能，我们会在应用代码中通过多次查询来实现。在某些情况下，Mongoose 可以帮我们完成连接和聚合数据，看起来就像连接查询。但即使在这些情况下，Mongoose 在后台也是向数据库发出多次查询。

### 跨集合引用（References across collections）

如果用的是关系型数据库，笔记会包含一个指向创建它的用户的<i>引用键</i>。在文档数据库中也可以这样做。

假设 <i>users</i> 集合中有两个用户：

```js
[
  {
    username: 'mluukkai',
    _id: 123456,
  },
  {
    username: 'hellas',
    _id: 141414,
  },
]
```

<i>notes</i> 集合中有三条笔记，它们都有一个 <i>user</i> 字段，引用 <i>users</i> 集合中的某个用户：

```js
[
  {
    content: 'HTML is easy',
    important: false,
    _id: 221212,
    user: 123456,
  },
  {
    content: 'The most important operations of HTTP protocol are GET and POST',
    important: true,
    _id: 221255,
    user: 123456,
  },
  {
    content: 'A proper dinosaur codes with Java',
    important: false,
    _id: 221244,
    user: 141414,
  },
]
```

文档数据库并不要求外键必须存在笔记资源里，它<i>也</i>可以存在 users 集合中，甚至两边都存：

```js
[
  {
    username: 'mluukkai',
    _id: 123456,
    notes: [221212, 221255],
  },
  {
    username: 'hellas',
    _id: 141414,
    notes: [221244],
  },
]
```

由于用户可以有很多笔记，相关的 id 以数组形式存放在 <i>notes</i> 字段中。

文档数据库还提供了一种截然不同的数据组织方式：在某些情况下，把整个笔记数组嵌套为 users 集合文档的一部分可能更有利：

```js
[
  {
    username: 'mluukkai',
    _id: 123456,
    notes: [
      {
        content: 'HTML is easy',
        important: false,
      },
      {
        content: 'The most important operations of HTTP protocol are GET and POST',
        important: true,
      },
    ],
  },
  {
    username: 'hellas',
    _id: 141414,
    notes: [
      {
        content:
          'A proper dinosaur codes with Java',
        important: false,
      },
    ],
  },
]
```

在这种模式中，笔记会紧密嵌套在用户之下，数据库不会为它们生成 id。

数据库的结构和模式不像关系型数据库那样不言自明。所选的模式必须最大程度地支持应用的使用场景。这并不是一个简单的设计决定，因为做决定时，应用的所有使用场景还无法全部知晓。

矛盾的是，相比带模式的关系型数据库，像 Mongo 这样的无模式数据库反而要求开发者在项目开始时就对数据组织做出激进得多的设计决定。总体来说，关系型数据库为许多应用提供了一种大体合适的数据组织方式。

### 用户的 Mongoose 模式（Mongoose schema for users）

在本例中，我们决定把用户创建的笔记的 id 存在用户文档里。在 <i>models/user.js</i> 文件中定义表示用户的模型：

```js
const mongoose = require('mongoose')

const userSchema = new mongoose.Schema({
  username: String,
  name: String,
  passwordHash: String,
  notes: [
    {
      type: mongoose.Schema.Types.ObjectId,
      ref: 'Note'
    }
  ],
})

userSchema.set('toJSON', {
  transform: (document, returnedObject) => {
    returnedObject.id = returnedObject._id.toString()
    delete returnedObject._id
    delete returnedObject.__v
    // the passwordHash should not be revealed
    delete returnedObject.passwordHash
  }
})

const User = mongoose.model('User', userSchema)

module.exports = User
```

笔记的 id 以 Mongo id 数组的形式存在用户文档中。定义如下：

```js
{
  type: mongoose.Schema.Types.ObjectId,
  ref: 'Note'
}
```

该字段类型是 <i>ObjectId</i>，表示它引用另一个文档。<i>ref</i> 字段指定被引用模型的名称。Mongo 本身并不知道这是一个引用笔记的字段，这套语法完全与 Mongoose 有关，由 Mongoose 定义。

我们扩展 <i>models/note.js</i> 文件中定义的笔记模式，让笔记包含创建它的用户信息：

```js
const noteSchema = new mongoose.Schema({
  content: {
    type: String,
    required: true,
    minlength: 5
  },
  important: Boolean,
  // highlight-start
  user: {
    type: mongoose.Schema.Types.ObjectId,
    ref: 'User'
  }
  // highlight-end
})
```

与关系型数据库的惯例截然不同，现在<i>两边的文档中都存了引用</i>：笔记引用创建它的用户，用户则有一个数组，引用自己创建的所有笔记。

### 创建用户（Creating users）

我们来实现创建新用户的路由。用户有唯一的 <i>username</i>、一个 <i>name</i>，以及一个叫做 <i>passwordHash</i> 的东西。密码哈希是对用户密码应用[单向哈希函数](https://en.wikipedia.org/wiki/Cryptographic_hash_function)得到的输出。把未加密的明文密码存进数据库永远是不明智的！

安装用于生成密码哈希的 [bcrypt](https://github.com/kelektiv/node.bcrypt.js) 包：

```bash
npm install bcrypt
```

按照[第 3 部分](https://fullstackopen.com/en/part3/node_js_and_express#rest)讨论的 RESTful 约定，向 <i>users</i> 路径发送 HTTP POST 请求来创建新用户。

我们在新文件 <i>controllers/users.js</i> 中定义一个单独的处理用户的<i>路由器</i>。在 <i>app.js</i> 文件中启用它，让它处理发往 <i>/api/users</i> url 的请求：

```js
// ...
const notesRouter = require('./controllers/notes')
const usersRouter = require('./controllers/users') // highlight-line

// ...

app.use('/api/notes', notesRouter)
app.use('/api/users', usersRouter) // highlight-line

// ...
```

定义该路由器的 <i>controllers/users.js</i> 文件内容如下：

```js
const bcrypt = require('bcrypt')
const usersRouter = require('express').Router()
const User = require('../models/user')

usersRouter.post('/', async (request, response) => {
  const { username, name, password } = request.body

  const saltRounds = 10
  const passwordHash = await bcrypt.hash(password, saltRounds)

  const user = new User({
    username,
    name,
    passwordHash,
  })

  const savedUser = await user.save()

  response.status(201).json(savedUser)
})

module.exports = usersRouter
```

请求中发来的密码<i>不会</i>存进数据库。我们存储的是用 _bcrypt.hash_ 函数生成的密码<i>哈希</i>。

[存储密码](https://bytebytego.com/guides/how-to-store-passwords-in-the-database/)的基本原理超出了本教材的范围。我们不讨论赋给 [saltRounds](https://github.com/kelektiv/node.bcrypt.js/#a-note-on-rounds) 变量的神秘数字 10 是什么意思，你可以在链接的资料中了解更多。

目前的代码没有任何错误处理或输入校验来确认用户名和密码是否符合要求的格式。

新功能可以、也应该先用 Postman 之类的工具手动测试。不过手动测试很快就会变得过于繁琐，尤其是当我们实现了强制用户名唯一的功能之后。

编写自动化测试花的力气少得多，而且会让应用开发轻松很多。

我们最初的测试可以是这样：

```js
const bcrypt = require('bcrypt')
const User = require('../models/user')

//...

describe('when there is initially one user in db', () => {
  beforeEach(async () => {
    await User.deleteMany({})

    const passwordHash = await bcrypt.hash('sekret', 10)
    const user = new User({ username: 'root', passwordHash })

    await user.save()
  })

  test('creation succeeds with a fresh username', async () => {
    const usersAtStart = await helper.usersInDb()

    const newUser = {
      username: 'mluukkai',
      name: 'Matti Luukkainen',
      password: 'salainen',
    }

    await api
      .post('/api/users')
      .send(newUser)
      .expect(201)
      .expect('Content-Type', /application\/json/)

    const usersAtEnd = await helper.usersInDb()
    assert.strictEqual(usersAtEnd.length, usersAtStart.length + 1)

    const usernames = usersAtEnd.map(u => u.username)
    assert(usernames.includes(newUser.username))
  })
})
```

这些测试使用了我们在 <i>tests/test_helper.js</i> 文件中实现的辅助函数 <i>usersInDb()</i>。这个函数帮助我们在创建用户后核对数据库的状态：

```js
const User = require('../models/user')

// ...

const usersInDb = async () => {
  const users = await User.find({})
  return users.map(u => u.toJSON())
}

module.exports = {
  initialNotes,
  nonExistingId,
  notesInDb,
  usersInDb,
}
```

<i>beforeEach</i> 块向数据库添加一个用户名为 <i>root</i> 的用户。我们可以写一个新测试，验证无法创建同名的新用户：

```js
describe('when there is initially one user in db', () => {
  // ...

  test('creation fails with proper statuscode and message if username already taken', async () => {
    const usersAtStart = await helper.usersInDb()

    const newUser = {
      username: 'root',
      name: 'Superuser',
      password: 'salainen',
    }

    const result = await api
      .post('/api/users')
      .send(newUser)
      .expect(400)
      .expect('Content-Type', /application\/json/)

    const usersAtEnd = await helper.usersInDb()
    assert(result.body.error.includes('expected `username` to be unique'))

    assert.strictEqual(usersAtEnd.length, usersAtStart.length)
  })
})
```

这个测试用例现在显然无法通过。我们实际上是在实践[测试驱动开发（test-driven development，TDD）](https://en.wikipedia.org/wiki/Test-driven_development)，即在实现功能之前先为新功能写测试。

Mongoose 校验没有提供直接检查字段值唯一性的办法。不过，可以通过为字段定义[唯一性索引](https://mongoosejs.com/docs/schematypes.html)来实现唯一性。定义方法如下：

```js
const mongoose = require('mongoose')

const userSchema = mongoose.Schema({
  // highlight-start
  username: {
    type: String,
    required: true,
    unique: true // this ensures the uniqueness of username
  },
  // highlight-end
  name: String,
  passwordHash: String,
  notes: [
    {
      type: mongoose.Schema.Types.ObjectId,
      ref: 'Note'
    }
  ],
})

// ...
```

不过使用唯一性索引时要小心。如果数据库中已经存在违反唯一性条件的文档，[索引就不会被创建](https://dev.to/akshatsinghania/mongoose-unique-not-working-16bf)。所以添加唯一性索引时，要确保数据库处于健康状态！上面的测试两次向数据库添加了用户名为 _root_ 的用户，必须删掉它们，索引才能建立，代码才能工作。

Mongoose 校验检测不到索引冲突，它返回的不是 _ValidationError_，而是 _MongoServerError_ 类型的错误。因此需要为这种情况扩展错误处理函数：

```js
const errorHandler = (error, request, response, next) => {
  if (error.name === 'CastError') {
    return response.status(400).send({ error: 'malformatted id' })
  } else if (error.name === 'ValidationError') {
    return response.status(400).json({ error: error.message })
// highlight-start
  } else if (error.name === 'MongoServerError' && error.message.includes('E11000 duplicate key error')) {
    return response.status(400).json({ error: 'expected `username` to be unique' })
  }
  // highlight-end

  next(error)
}
```

做完这些改动后，测试就能通过了。

我们还可以在创建用户时实现其他校验。可以检查用户名是否够长、是否只包含允许的字符，或密码是否足够强。这些功能留作选做练习。

继续之前，我们先添加一个返回数据库中所有用户的路由处理函数的初步实现：

```js
usersRouter.get('/', async (request, response) => {
  const users = await User.find({})
  response.json(users)
})
```

要在生产或开发环境中创建新用户，可以用 Postman 或 REST Client 向 ```/api/users/``` 发送如下格式的 POST 请求：

```js
{
    "username": "root",
    "name": "Superuser",
    "password": "salainen"
}
```

列表看起来是这样：

![浏览器中 api/users 显示带 notes 数组的 JSON 数据](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/4/9.png)

当前应用的完整代码可以在[这个 GitHub 仓库](https://github.com/fullstack-hy2020/part3-notes-backend/tree/part4-7)的 <i>part4-7</i> 分支中找到。

### 创建新笔记（Creating a new note）

创建新笔记的代码需要更新，让笔记归属到创建它的用户。

我们扩展 <i>controllers/notes.js</i> 中的现有实现，让创建笔记的用户信息通过请求体的 <i>userId</i> 字段发送：

```js
const notesRouter = require('express').Router()
const Note = require('../models/note')
const User = require('../models/user') //highlight-line

//...

notesRouter.post('/', async (request, response) => {
  const body = request.body

  const user = await User.findById(body.userId)// highlight-line

  // highlight-start
  if (!user) {
    return response.status(400).json({ error: 'userId missing or not valid' })
  }
  // highlight-end

  const note = new Note({
    content: body.content,
    important: body.important || false,
    user: user._id //highlight-line
  })

  const savedNote = await note.save()
  user.notes = user.notes.concat(savedNote._id) //highlight-line
  await user.save()  //highlight-line

  response.status(201).json(savedNote)
})

// ...
```

首先用请求中提供的 <i>userId</i> 在数据库中查询用户。如果找不到用户，响应状态码为 400（<i>Bad Request</i>），错误消息为：<i>"userId missing or not valid"</i>。

值得注意的是，<i>user</i> 对象也发生了变化。笔记的 <i>id</i> 存进了 <i>user</i> 对象的 <i>notes</i> 字段：

```js
const user = await User.findById(body.userId)

// ...

user.notes = user.notes.concat(savedNote._id)
await user.save()
```

我们试着创建一条新笔记

![用 Postman 创建新笔记](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/4/10e.png)

操作看起来能正常工作。我们再添加一条笔记，然后访问获取所有用户的路由：

![api/users 返回用户及其笔记数组的 JSON](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/4/11e.png)

可以看到这个用户有两条笔记。

同样，访问获取所有笔记的路由时，可以看到创建笔记的用户 id：

![api/notes 的 JSON 中显示用户 id](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/4/12e.png)

由于我们做了改动，测试不再通过了，不过修复测试留作选做练习。前端也还没有适配这些改动，所以创建笔记功能不再工作。我们将在课程第 5 部分修复前端。

### Populate

我们希望 API 这样工作：向 <i>/api/users</i> 路由发送 HTTP GET 请求时，用户对象也包含该用户笔记的内容，而不只是笔记 id。在关系型数据库中，这个功能会用<i>连接查询</i>实现。

前面提到过，文档数据库并不真正支持跨集合的连接查询，但 Mongoose 库可以帮我们做一些这样的连接。Mongoose 通过执行多次查询来完成连接，这和关系型数据库中的连接查询不同：后者是<i>事务性（transactional）</i>的，即查询进行期间数据库状态不会改变。而用 Mongoose 做连接查询时，无法保证被连接的集合之间状态一致，也就是说，如果我们发出一个连接 users 和 notes 集合的查询，查询期间集合的状态可能发生变化。

Mongoose 的连接用 [populate](http://mongoosejs.com/docs/populate.html) 方法完成。我们先更新 <i>controllers/users.js</i> 文件中返回所有用户的路由：

```js
usersRouter.get('/', async (request, response) => {
  const users = await User  // highlight-line
    .find({}).populate('notes') // highlight-line

  response.json(users)
})
```

[populate](http://mongoosejs.com/docs/populate.html) 方法链接在发起初始查询的 <i>find</i> 方法之后。传给 populate 方法的参数指定：<i>user</i> 文档的 <i>notes</i> 字段中引用 <i>note</i> 对象的 <i>id</i> 将被替换为所引用的 <i>note</i> 文档。Mongoose 先查询 <i>users</i> 集合得到用户列表，然后根据给定的对象 id，在 users 模式中 <i>ref</i> 属性指定的模型对象所对应的集合里查询数据。

结果几乎正是我们想要的：

![JSON 数据显示填充后的笔记和用户数据，有重复](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/4/13new.png)

我们可以用 populate 方法选择要从文档中包含哪些字段。除了 <i>id</i> 字段外，现在我们只关心 <i>content</i> 和 <i>important</i>。

字段的选择用 Mongo 的[语法](https://www.mongodb.com/docs/manual/tutorial/project-fields-from-query-results/#return-the-specified-fields-and-the-_id-field-only)完成：

```js
usersRouter.get('/', async (request, response) => {
  const users = await User
    .find({}).populate('notes', { content: 1, important: 1 })

  response.json(users)
})
```

现在结果和我们想要的完全一样：

![合并后的数据，没有重复](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/4/14new.png)

我们再在 <i>controllers/notes.js</i> 文件中给笔记添加合适的用户信息填充：

```js
notesRouter.get('/', async (request, response) => {
  const notes = await Note
    .find({}).populate('user', { username: 1, name: 1 })

  response.json(notes)
})
```

现在用户信息被添加到了笔记对象的 <i>user</i> 字段中。

![notes 的 JSON 现在也嵌入了用户信息](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/4/15new.png)

需要理解的是，数据库并不知道 notes 集合的 <i>user</i> 字段中存储的 id 引用的是 user 集合中的文档。

Mongoose 的 <i>populate</i> 方法之所以能工作，是因为我们在 Mongoose 模式中用 <i>ref</i> 选项为引用定义了「类型」：

```js
const noteSchema = new mongoose.Schema({
  content: {
    type: String,
    required: true,
    minlength: 5
  },
  important: Boolean,
  user: {
    type: mongoose.Schema.Types.ObjectId,
    ref: 'User'
  }
})
```

当前应用的完整代码可以在[这个 GitHub 仓库](https://github.com/fullstack-hy2020/part3-notes-backend/tree/part4-8)的 <i>part4-8</i> 分支中找到。
