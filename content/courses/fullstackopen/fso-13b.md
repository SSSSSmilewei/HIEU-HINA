> 来源：Full Stack Open 官方英文教材（© University of Helsinki，CC BY-NC-SA 3.0）。中文为海纳协会机器辅助翻译的非官方译文，仅抽查校对，按同一协议共享，仅供非商业学习；版权归原作者所有。

### 组织应用结构

到目前为止，我们把所有代码写在同一个文件里。现在让应用的结构更合理一些。我们创建如下目录结构和文件：

```
index.js
util
  config.js
  db.js
models
  index.js
  note.js
controllers
  notes.js
```

各文件内容如下。<i>util/config.js</i> 文件负责处理环境变量：

```js
require('dotenv').config()

module.exports = {
  DATABASE_URL: process.env.DATABASE_URL,
  PORT: process.env.PORT || 3001,
}
```

<i>index.js</i> 文件的作用是配置并启动应用：

```js
const express = require('express')
const app = express()

const { PORT } = require('./util/config')
const { connectToDatabase } = require('./util/db')

const notesRouter = require('./controllers/notes')

app.use(express.json())

app.use('/api/notes', notesRouter)

const start = async () => {
  await connectToDatabase()
  app.listen(PORT, () => {
    console.log(`Server running on port ${PORT}`)
  })
}

start()
```

启动应用的方式和我们之前见过的略有不同，因为我们想在实际启动之前确保数据库连接已经成功建立。

<i>util/db.js</i> 文件包含初始化数据库的代码：

```js
const Sequelize = require('sequelize')
const { DATABASE_URL } = require('./config')

const sequelize = new Sequelize(DATABASE_URL, {
  dialectOptions: {
    ssl: {
      require: true,
      rejectUnauthorized: false
    }
  },
});

const connectToDatabase = async () => {
  try {
    await sequelize.authenticate()
    console.log('connected to the database')
  } catch (err) {
    console.log('failed to connect to the database')
    return process.exit(1)
  }

  return null
}

module.exports = { connectToDatabase, sequelize }
```

与待存储的表相对应的模型中，笔记保存在文件 <i>models/note.js</i> 里

```js
const { Model, DataTypes } = require('sequelize')

const { sequelize } = require('../util/db')

class Note extends Model {}

Note.init({
  id: {
    type: DataTypes.INTEGER,
    primaryKey: true,
    autoIncrement: true
  },
  content: {
    type: DataTypes.TEXT,
    allowNull: false
  },
  important: {
    type: DataTypes.BOOLEAN
  },
  date: {
    type: DataTypes.DATE
  }
}, {
  sequelize,
  underscored: true,
  timestamps: false,
  modelName: 'note'
})

module.exports = Note
```

<i>models/index.js</i> 文件目前几乎没什么用，因为应用里只有一个模型。当我们开始往应用里添加其他模型时，它会变得更有用，因为应用其余部分就不必导入定义各个模型的文件了。

```js
const Note = require('./note')

Note.sync()

module.exports = {
  Note
}
```

与笔记相关的路由处理在文件 <i>controllers/notes.js</i> 中：

```js
const router = require('express').Router()

const { Note } = require('../models')

router.get('/', async (req, res) => {
  const notes = await Note.findAll()
  res.json(notes)
})

router.post('/', async (req, res) => {
  try {
    const note = await Note.create(req.body)
    res.json(note)
  } catch(error) {
    return res.status(400).json({ error })
  }
})

router.get('/:id', async (req, res) => {
  const note = await Note.findByPk(req.params.id)
  if (note) {
    res.json(note)
  } else {
    res.status(404).end()
  }
})

router.delete('/:id', async (req, res) => {
  const note = await Note.findByPk(req.params.id)
  if (note) {
    await note.destroy()
  }
  res.status(204).end()
})

router.put('/:id', async (req, res) => {
  const note = await Note.findByPk(req.params.id)
  if (note) {
    note.important = req.body.important
    await note.save()
    res.json(note)
  } else {
    res.status(404).end()
  }
})

module.exports = router
```

现在应用的结构很好了。不过我们注意到，处理单条笔记的路由处理函数里有一些重复代码，因为它们都以查找待处理笔记的那一行开头：

```js
const note = await Note.findByPk(req.params.id)
```

我们把这部分重构成自己的<i>中间件</i>，并在路由处理函数中使用它：

```js
const noteFinder = async (req, res, next) => {
  req.note = await Note.findByPk(req.params.id)
  next()
}

router.get('/:id', noteFinder, async (req, res) => {
  if (req.note) {
    res.json(req.note)
  } else {
    res.status(404).end()
  }
})

router.delete('/:id', noteFinder, async (req, res) => {
  if (req.note) {
    await req.note.destroy()
  }
  res.status(204).end()
})

router.put('/:id', noteFinder, async (req, res) => {
  if (req.note) {
    req.note.important = req.body.important
    await req.note.save()
    res.json(req.note)
  } else {
    res.status(404).end()
  }
})
```

现在路由处理函数接收<i>三个</i>参数：第一个是定义路由的字符串，第二个是我们刚才定义的中间件 <i>noteFinder</i>，它从数据库取出笔记并放到 <i>req</i> 对象的 <i>note</i> 属性中。少了一点复制粘贴，我们很满意！

应用目前的完整代码见 [GitHub](https://github.com/fullstack-hy/part13-notes/tree/part13-2) 的 <i>part13-2</i> 分支。

<div class="tasks">

### 练习 13.5.-13.7.

#### 练习 13.5.

修改你的应用结构，使其与上面的示例一致，或者遵循其他类似的清晰约定。

#### 练习 13.6.

另外，在应用中实现修改博客点赞数的功能，即如下操作

_PUT /api/blogs/:id_（修改博客的点赞数）

更新后的点赞数随请求一起传来：

```js
{
  likes: 3
}
```

#### 练习 13.7.

像[第 3 部分](https://fullstackopen.com/en/part3/saving_data_to_mongo_db#moving-error-handling-into-middleware)那样，把应用的错误处理集中到中间件中。你也可以像[第 4 部分](https://fullstackopen.com/en/part4/testing_the_backend#eliminating-the-try-catch)那样启用中间件 [express-async-errors](https://github.com/davidbanham/express-async-errors)。

错误信息中返回什么数据并不太重要。

目前需要应用处理错误的情形是创建新博客和修改博客点赞数。确保错误处理函数能恰当地处理这两种情况。

</div>

### 用户管理

接下来，我们给应用添加一张数据库表 <i>users</i>，用来存储应用的用户。此外，还要像[第 4 部分](https://fullstackopen.com/en/part4/token_authentication)那样添加创建用户和基于 token 的登录功能。为简单起见，我们调整实现，让所有用户使用相同的密码 <i>secret</i>。

在文件 <i>models/user.js</i> 中定义用户的模型很直白

```js
const { Model, DataTypes } = require('sequelize')

const { sequelize } = require('../util/db')

class User extends Model {}

User.init({
  id: {
    type: DataTypes.INTEGER,
    primaryKey: true,
    autoIncrement: true
  },
  username: {
    type: DataTypes.STRING,
    unique: true,
    allowNull: false
  },
  name: {
    type: DataTypes.STRING,
    allowNull: false
  },
}, {
  sequelize,
  underscored: true,
  timestamps: false,
  modelName: 'user'
})

module.exports = User
```

username 字段设为唯一。用户名本来可以直接用作表的主键，不过我们决定另外用一个整数字段 <i>id</i> 作为主键。

<i>models/index.js</i> 文件略有扩充：

```js
const Note = require('./note')
const User = require('./user') // highlight-line

Note.sync()
User.sync() // highlight-line

module.exports = {
  Note, User // highlight-line
}
```

<i>controllers/users.js</i> 文件中负责创建新用户和显示所有用户的路由处理函数没有什么特别之处

```js
const router = require('express').Router()

const { User } = require('../models')

router.get('/', async (req, res) => {
  const users = await User.findAll()
  res.json(users)
})

router.post('/', async (req, res) => {
  try {
    const user = await User.create(req.body)
    res.json(user)
  } catch(error) {
    return res.status(400).json({ error })
  }
})

router.get('/:id', async (req, res) => {
  const user = await User.findByPk(req.params.id)
  if (user) {
    res.json(user)
  } else {
    res.status(404).end()
  }
})

module.exports = router
```

处理登录的路由处理函数（文件 <i>controllers/login.js</i>）如下：

```js
const jwt = require('jsonwebtoken')
const router = require('express').Router()

const { SECRET } = require('../util/config')
const User = require('../models/user')

router.post('/', async (request, response) => {
  const body = request.body

  const user = await User.findOne({
    where: {
      username: body.username
    }
  })

  const passwordCorrect = body.password === 'secret'

  if (!(user && passwordCorrect)) {
    return response.status(401).json({
      error: 'invalid username or password'
    })
  }

  const userForToken = {
    username: user.username,
    id: user.id,
  }

  const token = jwt.sign(userForToken, SECRET)

  response
    .status(200)
    .send({ token, username: user.username, name: user.name })
})

module.exports = router
```

POST 请求会附带用户名和密码。首先用 <i>User</i> 模型的 [findOne](https://sequelize.org/master/manual/model-querying-finders.html#-code-findone--code-) 方法从数据库取出与该用户名对应的对象：

```js
const user = await User.findOne({
  where: {
    username: body.username
  }
})
```

从控制台可以看到与这个方法调用对应的 SQL 语句

```sql
SELECT "id", "username", "name"
FROM "users" AS "User"
WHERE "User". "username" = 'mluukkai';
```

如果找到了用户且密码正确（即所有用户都是 _secret_），响应中会返回一个包含用户信息的 <i>jsonwebtoken</i>。为此我们安装依赖

```js
npm install jsonwebtoken
```

<i>index.js</i> 文件略有扩充

```js
const notesRouter = require('./controllers/notes')
const usersRouter = require('./controllers/users')
const loginRouter = require('./controllers/login')

app.use(express.json())

app.use('/api/notes', notesRouter)
app.use('/api/users', usersRouter)
app.use('/api/login', loginRouter)
```

应用目前的完整代码见 [GitHub](https://github.com/fullstack-hy/part13-notes/tree/part13-3) 的 <i>part13-3</i> 分支。

### 表与表之间的关联

现在可以向应用添加用户，用户也可以登录了，但这本身还算不上很有用的功能。我们希望增加这样的特性：只有已登录用户才能添加笔记，并且每条笔记都与创建它的用户相关联。为此需要给 <i>notes</i> 表添加一个<i>外键</i>（foreign key）。

使用 Sequelize 时，可以像下面这样修改 <i>models/index.js</i> 文件来定义外键

```js
const Note = require('./note')
const User = require('./user')

// highlight-start
User.hasMany(Note)
Note.belongsTo(User)

Note.sync({ alter: true })
User.sync({ alter: true })
// highlight-end

module.exports = {
  Note, User
}
```

这就是我们[定义](https://sequelize.org/master/manual/assocs.html#one-to-many-relationships) <i>users</i> 与 <i>notes</i> 条目之间存在_一对多_（one-to-many）关系的方式。我们还修改了 <i>sync</i> 调用的选项，使数据库中的表与模型定义的改动保持一致。从控制台看，数据库模式如下：

```js
postgres=# \d users
                                     Table "public.users"
  Column | Type | Collation | Nullable | Default
----------+------------------------+-----------+----------+-----------------------------------
 id | integer | not null | nextval('users_id_seq'::regclass)
 username | character varying(255) | | not null |
 name | character varying(255) | | not null |
Indexes:
    "users_pkey" PRIMARY KEY, btree (id)
Referenced by:
    TABLE "notes" CONSTRAINT "notes_user_id_fkey" FOREIGN KEY (user_id) REFERENCES users(id) ON UPDATE CASCADE ON DELETE SET NULL

postgres=# \d notes
                                      Table "public.notes"
  Column | Type | Collation | Nullable | Default
-----------+--------------------------+-----------+----------+-----------------------------------
 id | integer | not null | nextval('notes_id_seq'::regclass)
 content | text | | not null |
 important | boolean | | | |
 date | timestamp with time zone | | | |
 user_id | integer | | | |
Indexes:
    "notes_pkey" PRIMARY KEY, btree (id)
Foreign-key constraints:
    "notes_user_id_fkey" FOREIGN KEY (user_id) REFERENCES users(id) ON UPDATE CASCADE ON DELETE SET NULL
```

<i>notes</i> 表中创建了外键 <i>user_id</i>，它引用 <i>users</i> 表中的行。

现在让每次插入新笔记都关联到一个用户。在正式实现（把笔记与已登录用户的 token 关联起来）之前，我们先用硬编码把笔记挂到数据库中找到的第一个用户上：

```js

router.post('/', async (req, res) => {
  try {
    // highlight-start
    const user = await User.findOne()
    const note = await Note.create({...req.body, userId: user.id})
    // highlight-end
    res.json(note)
  } catch(error) {
    return res.status(400).json({ error })
  }
})
```

注意，现在数据库层面的 notes 表中有一个 <i>user\_id</i> 列。Sequelize 按它的命名约定引用每个数据库行对应的对象，而不是像源代码里写的那样用驼峰命名（<i>userId</i>）。

做连接查询（join query）非常容易。我们修改返回所有用户的路由，让每个用户的笔记也一并显示：

```js
router.get('/', async (req, res) => {
  // highlight-start
  const users = await User.findAll({
    include: {
      model: Note
    }
  })
  // highlight-end
  res.json(users)
})
```

可见，连接查询是通过把 [include](https://sequelize.org/master/manual/assocs.html#eager-loading-example) 选项作为查询参数实现的。

由该查询生成的 SQL 语句可以在控制台看到：

```
SELECT "User". "id", "User". "username", "User". "name", "Notes". "id" AS "Notes.id", "Notes". "content" AS "Notes.content", "Notes". "important" AS "Notes.important", "Notes". "date" AS "Notes.date", "Notes". "user_id" AS "Notes.UserId"
FROM "users" AS "User" LEFT OUTER JOIN "notes" AS "Notes" ON "User". "id" = "Notes". "user_id";
```

最终结果也和你预期的一样

![](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/13/1.png)

### 正确地插入笔记

我们修改笔记的插入方式，让它像[第 4 部分](https://fullstackopen.com/en/part4)那样工作：只有当创建请求附带登录得到的有效 token 时，笔记才能创建成功。然后，笔记会存入 token 所标识用户创建的笔记列表中：

```js
// highlight-start
const tokenExtractor = (req, res, next) => {
  const authorization = req.get('authorization')
  if (authorization && authorization.toLowerCase().startsWith('bearer ')) {
    try {
      req.decodedToken = jwt.verify(authorization.substring(7), SECRET)
    } catch{
      res.status(401).json({ error: 'token invalid' })
    }
  }  else {
    res.status(401).json({ error: 'token missing' })
  }
  next()
}
// highlight-end

router.post('/', tokenExtractor, async (req, res) => {
  try {
    // highlight-start
    const user = await User.findByPk(req.decodedToken.id)
    const note = await Note.create({...req.body, userId: user.id, date: new Date()})
    // highlight-end
    res.json(note)
  } catch(error) {
    return res.status(400).json({ error })
  }
})
```

token 从请求头中取出、解码，再由 <i>tokenExtractor</i> 中间件放到 <i>req</i> 对象上。创建笔记时还会给出 <i>date</i> 字段，表示创建时间。

### 微调

除了错误处理以外，我们的后端现在与第 4 部分的同一应用几乎以相同方式工作。在对后端做几项扩展之前，我们先稍微修改一下获取所有笔记和所有用户的路由。

我们给每条笔记加上添加它的用户的信息：

```js
router.get('/', async (req, res) => {
  const notes = await Note.findAll({
    attributes: { exclude: ['userId'] },
    include: {
      model: User,
      attributes: ['name']
    }
  })
  res.json(notes)
})
```

我们还[限定](https://sequelize.org/master/manual/model-querying-basics.html#specifying-attributes-for-select-queries)了需要哪些字段的值。对每条笔记，返回所有字段，包括关联用户的 <i>name</i>，但不包括 <i>userId</i>。

对获取所有用户的路由做类似修改，从用户关联的笔记中去掉不需要的字段 <i>userId</i>：

```js
router.get('/', async (req, res) => {
  const users = await User.findAll({
    include: {
      model: Note,
      attributes: { exclude: ['userId'] } // highlight-line
    }
  })
  res.json(users)
})
```

应用目前的完整代码见 [GitHub](https://github.com/fullstack-hy/part13-notes/tree/part13-4) 的 <i>part13-4</i> 分支。

### 留意模型的定义

眼尖的读者会注意到：虽然增加了 <i>user_id</i> 列，我们并没有修改定义笔记的模型，却仍然可以给笔记对象添加用户：

```js
const user = await User.findByPk(req.decodedToken.id)
const note = await Note.create({ ...req.body, userId: user.id, date: new Date() })
```

原因是我们在文件 <i>models/index.js</i> 中指定了用户与笔记之间存在一对多关系：

```js
const Note = require('./note')
const User = require('./user')

User.hasMany(Note)
Note.belongsTo(User)

// ...
```

Sequelize 会自动在 <i>Note</i> 模型上创建一个名为 <i>userId</i> 的属性，引用它就可以访问数据库列 <i>user_id</i>。

记住，我们也可以像下面这样用 [build](https://sequelize.org/master/class/lib/model.js~Model.html#static-method-build) 方法创建笔记：

```js
const user = await User.findByPk(req.decodedToken.id)

// create a note without saving it yet
const note = Note.build({ ...req.body, date: new Date() })
 // put the user id in the userId property of the created note
note.userId = user.id
// store the note object in the database
await note.save()
```

这样就能明确看出 <i>userId</i> 是 notes 对象的一个属性。

我们也可以像下面这样定义模型，得到同样的结果：

```js
Note.init({
  id: {
    type: DataTypes.INTEGER,
    primaryKey: true,
    autoIncrement: true
  },
  content: {
    type: DataTypes.TEXT,
    allowNull: false
  },
  important: {
    type: DataTypes.BOOLEAN
  },
  date: {
    type: DataTypes.DATE
  },
  // highlight-start
  userId: {
    type: DataTypes.INTEGER,
    allowNull: false,
    references: { model: 'users', key: 'id' },
  }
  // highlight-end
}, {
  sequelize,
  underscored: true,
  timestamps: false,
  modelName: 'note'
})

module.exports = Note
```

像上面这样在模型的类层面做定义通常没有必要

```js
User.hasMany(Note)
Note.belongsTo(User)
```

我们可以改用这种写法达到同样效果。两种方法必须使用其一，否则 Sequelize 在代码层面不知道如何把这些表彼此连接起来。

<div class="tasks">

### 练习 13.8.-13.12.

#### 练习 13.8.

给应用添加用户支持。除 ID 外，用户还有以下字段：

- name（字符串，不能为空）
- username（字符串，不能为空）

与教材不同，现在不要阻止 Sequelize 为用户创建[时间戳](https://sequelize.org/master/manual/model-basics.html#timestamps) <i>created\_at</i> 和 <i>updated\_at</i>

所有用户可以像教材中一样使用相同的密码。你也可以选择像[第 4 部分](https://fullstackopen.com/en/part4/user_administration)那样正确地实现密码功能。

实现以下路由

- _POST api/users_（添加新用户）
- _GET api/users_（列出所有用户）
- _PUT api/users/:username_（修改用户名，注意参数不是 id 而是 username）

确保 Sequelize 自动设置的时间戳 <i>created\_at</i> 和 <i>updated\_at</i> 在创建新用户和修改用户名时都正确工作。

#### 练习 13.9.

Sequelize 为模型字段提供了一组预定义的[校验](https://sequelize.org/master/manual/validations-and-constraints.html)，在把对象存入数据库之前执行。

现在决定修改用户创建规则：只有有效的电子邮件地址才能作为用户名。实现校验，在创建用户时检查这一点。

修改错误处理中间件，让它对这种情况给出更具描述性的错误信息（例如使用 Sequelize 的错误信息），例如

```js
{
    "error": [
        "Validation isEmail on username failed"
    ]
}
```

#### 练习 13.10.

扩展应用，使每篇新添加的博客都与 token 标识的当前登录用户关联起来。为此还需要实现一个返回 token 的登录接口地址 _POST /api/login_。

#### 练习 13.11.

让博客只能由添加它的用户删除。

#### 练习 13.12.

修改获取所有博客和所有用户的路由，让每篇博客显示添加它的用户，每个用户显示自己添加的博客。

</div>

### 更多查询

到目前为止，应用的查询非常简单：要么用 [findByPk](https://sequelize.org/master/class/lib/model.js~Model.html#static-method-findByPk) 方法按主键查找单行，要么用 [findAll](https://sequelize.org/master/class/lib/model.js~Model.html#static-method-findAll) 方法查找表中所有行。这对第 5 部分做的应用前端来说足够了，但我们要扩展后端，顺便练习做一些稍复杂的查询。

首先实现只获取重要或不重要笔记的功能。我们用[查询参数](http://expressjs.com/en/5x/api.html#req.query) important 来实现：

```js
router.get('/', async (req, res) => {
  const notes = await Note.findAll({
    attributes: { exclude: ['userId'] },
    include: {
      model: user,
      attributes: ['name']
    },
    // highlight-start
    where: {
      important: req.query.important === "true"
    }
    // highlight-end
  })
  res.json(notes)
})
```

现在后端可以通过请求 http://localhost:3001/api/notes?important=true 获取重要笔记，通过请求 http://localhost:3001/api/notes?important=false 获取不重要的笔记

Sequelize 生成的 SQL 查询包含一个 WHERE 子句，用来过滤原本会返回的行：

```sql
SELECT "note". "id", "note". "content", "note". "important", "note". "date", "user". "id" AS "user.id", "user". "name" AS "user.name"
FROM "notes" AS "note" LEFT OUTER JOIN "users" AS "user" ON "note". "user_id" = "user". "id"
WHERE "note". "important" = true;
```

遗憾的是，如果请求不关心笔记是否重要，即请求发到 http://localhost:3001/api/notes，这个实现就行不通了。有几种办法可以修正。其中一种（或许不是最好的）修法如下：

```js
const { Op } = require('sequelize')

router.get('/', async (req, res) => {
  // highlight-start
  let important = {
    [Op.in]: [true, false]
  }

  if ( req.query.important ) {
    important = req.query.important === "true"
  }
  // highlight-end

  const notes = await Note.findAll({
    attributes: { exclude: ['userId'] },
    include: {
      model: user,
      attributes: ['name']
    },
    where: {
      important // highlight-line
    }
  })
  res.json(notes)
})
```

现在 <i>important</i> 对象保存查询条件。默认查询是

```js
where: {
  important: {
    [Op.in]: [true, false]
  }
}
```

即 <i>important</i> 列可以是 <i>true</i> 或 <i>false</i>，这里用到了 Sequelize 众多运算符之一 [Op.in](https://sequelize.org/master/manual/model-querying-basics.html#operators)。如果指定了查询参数 <i>req.query.important</i>，查询会变为以下两种形式之一

```js
where: {
  important: true
}
```

或者

```js
where: {
  important: false
}
```

取决于查询参数的值。

这项功能还可以进一步扩展，让用户在获取笔记时指定必须包含的关键词。例如，请求 http://localhost:3001/api/notes?search=database 返回所有提到 <i>database</i> 的笔记，请求 http://localhost:3001/api/notes?search=javascript&important=true 返回所有标记为重要且提到 <i>javascript</i> 的笔记。实现如下

```js
router.get('/', async (req, res) => {
  let important = {
    [Op.in]: [true, false]
  }

  if ( req.query.important ) {
    important = req.query.important === "true"
  }

  const notes = await Note.findAll({
    attributes: { exclude: ['userId'] },
    include: {
      model: user,
      attributes: ['name']
    },
    where: {
      important,
      // highlight-start
      content: {
        [Op.substring]: req.query.search ? req.query.search : ''
      }
      // highlight-end
    }
  })

  res.json(notes)
})
```

Sequelize 的 [Op.substring](https://sequelize.org/master/manual/model-querying-basics.html#operators) 使用 SQL 中的 LIKE 关键字生成我们想要的查询。例如，向 http://localhost:3001/api/notes?search=database&important=true 发起查询，可以看到生成的 SQL 查询与预期完全一致。

```sql
SELECT "note". "id", "note". "content", "note". "important", "note". "date", "user". "id" AS "user.id", "user". "name" AS "user.name"
FROM "notes" AS "note" LEFT OUTER JOIN "users" AS "user" ON "note". "user_id" = "user". "id"
WHERE "note". "important" = true AND "note". "content" LIKE '%database%';
```

应用里还有一个漂亮的缺陷：如果请求 http://localhost:3001/api/notes，即想要全部笔记，我们的实现会在查询中产生一个多余的 WHERE，它可能（取决于数据库引擎的实现）不必要地影响查询效率：

```sql
SELECT "note". "id", "note". "content", "note". "important", "note". "date", "user". "id" AS "user.id", "user". "name" AS "user.name"
FROM "notes" AS "note" LEFT OUTER JOIN "users" AS "user" ON "note". "user_id" = "user". "id"
WHERE "note". "important" IN (true, false) AND "note". "content" LIKE '%%';
```

我们优化代码，只在需要时使用 WHERE 条件：

```js
router.get('/', async (req, res) => {
  const where = {}

  if (req.query.important) {
    where.important = req.query.important === "true"
  }

  if (req.query.search) {
    where.content = {
      [Op.substring]: req.query.search
    }
  }

  const notes = await Note.findAll({
    attributes: { exclude: ['userId'] },
    include: {
      model: user,
      attributes: ['name']
    },
    where
  })

  res.json(notes)
})
```

如果请求带有搜索条件，例如 http://localhost:3001/api/notes?search=database&important=true，就会构成一个包含 WHERE 的查询

```sql
SELECT "note". "id", "note". "content", "note". "important", "note". "date", "user". "id" AS "user.id", "user". "name" AS "user.name"
FROM "notes" AS "note" LEFT OUTER JOIN "users" AS "user" ON "note". "user_id" = "user". "id"
WHERE "note". "important" = true AND "note". "content" LIKE '%database%';
```

如果请求 http://localhost:3001/api/notes 不带搜索条件，查询中就没有多余的 WHERE

```sql
SELECT "note". "id", "note". "content", "note". "important", "note". "date", "user". "id" AS "user.id", "user". "name" AS "user.name"
FROM "notes" AS "note" LEFT OUTER JOIN "users" AS "user" ON "note". "user_id" = "user". "id";
```

应用目前的完整代码见 [GitHub](https://github.com/fullstack-hy/part13-notes/tree/part13-5) 的 <i>part13-5</i> 分支。

<div class="tasks">

### 练习 13.13.-13.16

#### 练习 13.13.

在返回所有博客的路由上实现按关键词过滤。过滤应按如下方式工作

- _GET /api/blogs?search=react_ 返回 <i>title</i> 字段中含有搜索词 <i>react</i> 的所有博客，搜索词不区分大小写
- _GET /api/blogs_ 返回所有博客

[这里](https://sequelize.org/master/manual/model-querying-basics.html#operators)的内容对本练习和下一个练习应该有用。

#### 练习 13.14.

扩展过滤器，在 <i>title</i> 或 <i>author</i> 字段中搜索关键词，即

_GET /api/blogs?search=jami_ 返回 <i>title</i> 字段或 <i>author</i> 字段中含有搜索词 <i>jami</i> 的博客

#### 练习 13.15.

修改博客路由，让它按点赞数降序返回博客。排序的做法请查阅[文档](https://sequelize.org/master/manual/model-querying-basics.html)。

#### 练习 13.16.

为应用创建路由 _/api/authors_，返回每位作者的博客数量和点赞总数。请直接在数据库层面实现该操作。你很可能需要用到 [group by](https://sequelize.org/master/manual/model-querying-basics.html#grouping) 功能和聚合函数 [sequelize.fn](https://sequelize.org/master/manual/model-querying-basics.html#specifying-attributes-for-select-queries)。

该路由返回的 JSON 可能类似下面这样：

```
[
  {
    author: "Jami Kousa",
    articles: "3",
    likes: "10"
  },
  {
    author: "Kalle Ilves",
    articles: "1",
    likes: "2"
  },
  {
    author: "Dan Abramov",
    articles: "1",
    likes: "4"
  }
]
```

附加任务：按点赞数对返回数据排序，并在数据库查询中完成排序。

</div>
