> 来源：Full Stack Open 官方英文教材（© University of Helsinki，CC BY-NC-SA 3.0）。中文为海纳协会机器辅助翻译的非官方译文，仅抽查校对，按同一协议共享，仅供非商业学习；版权归原作者所有。

本节我们将探索使用关系型数据库（relational database）的 Node 应用。在本节中，我们会为第 3 到第 5 部分中熟悉的笔记应用，构建一个使用关系型数据库的 Node 后端。要完成本部分，你需要对关系型数据库和 SQL 有相当的了解。关于 SQL 数据库的在线课程很多，例如 [SQLbolt](https://sqlbolt.com/) 和
[可汗学院的 Intro to SQL](https://www.khanacademy.org/computing/computer-programming/sql)。

本部分共有 24 个练习，需要全部完成才能完成课程。和前面各部分一样，练习通过[提交系统](https://studies.cs.helsinki.fi/stats/courses/fs-psql)提交，但与第 0 到第 7 部分不同，要提交到另一个「课程实例」。

### 文档数据库的优缺点

在课程前面的所有章节中，我们使用的都是 MongoDB 数据库。Mongo 是一种[文档数据库](https://en.wikipedia.org/wiki/Document-oriented_database)（document database），它最典型的特征之一是<i>无模式</i>（schemaless），也就是说，数据库对集合中存的是什么数据只有非常有限的认识。数据库的模式只存在于程序代码中，由代码按特定方式解释数据，例如认定某些字段是对另一个集合中对象的引用。

在第 3 和第 4 部分的示例应用中，数据库存储笔记和用户。

存储笔记的 <i>notes</i> 集合看起来像下面这样：

```js
[
  {
    "_id": "600c0e410d10256466898a6c",
    "content": "HTML is easy"
    "date": 2021-01-23T11:53:37.292+00:00,
    "important": false
    "__v": 0
  },
  {
    "_id": "600c0edde86c7264ace9bb78",
    "content": "CSS is hard"
    "date": 2021-01-23T11:56:13.912+00:00,
    "important": true
    "__v": 0
  },
]
```

保存在 <i>users</i> 集合中的用户看起来像下面这样：

```js
[
  {
    "_id": "600c0e410d10256466883a6a",
    "username": "mluukkai",
    "name": "Matti Luukkainen",
    "passwordHash" : "$2b$10$Df1yYJRiQuu3Sr4tUrk.SerVz1JKtBHlBOARfY0PBn/Uo7qr8Ocou",
    "__v": 9,
    notes: [
      "600c0edde86c7264ace9bb78",
      "600c0e410d10256466898a6c"
    ]
  },
]
```

MongoDB 确实知道所存实体各字段的类型，但它并不知道用户记录里的 id 指向哪个实体集合。MongoDB 也不关心集合中存储的实体有哪些字段。因此，能否保证数据库里存的是正确的信息，MongoDB 完全交给程序员负责。

没有模式既有优点也有缺点。优点之一是不依赖模式带来的灵活性：由于不需要在数据库层面定义模式，某些情况下应用开发可能更快、更容易，定义和修改模式所花的精力总归更少。没有模式的问题则与容易出错有关：一切都交给了程序员。数据库本身无法检查其中的数据是否<i>诚实</i>，例如所有必填字段是否都有值，引用类型的字段是否确实指向类型正确且存在的实体，等等。

本部分的重点是关系型数据库，它们则非常依赖模式的存在。有模式数据库的优缺点与无模式数据库几乎正好相反。

课程前面的章节之所以使用 MongoDB，正是因为它无模式的特性，让对关系型数据库了解不多的人更容易上手。就本课程的大多数使用场景而言，我个人会选择关系型数据库。

### 应用的数据库

我们的应用需要一个关系型数据库。选择很多，我们使用目前最流行的开源方案 [PostgreSQL](https://www.postgresql.org/)。如果愿意，可以在自己的机器上安装 Postgres（人们常这样称呼这个数据库）。更简单的办法是把 Postgres 当作云服务使用，例如 [ElephantSQL](https://www.elephantsql.com/)。你也可以运用课程[第 12 部分](https://fullstackopen.com/en/part12)学到的知识，用 Docker 在本地使用 Postgres。

不过，我们将利用这一点：可以在第 3 和第 4 部分已经熟悉的 Heroku 云服务平台上，为应用创建一个 Postgres 数据库。

在本节的理论教材中，我们会为第 3 和第 4 部分构建的笔记存储应用后端做一个支持 Postgres 的版本。

现在在 Heroku 应用里创建一个合适的目录，给它添加一个数据库，并用 _heroku config_ 命令获取连接数据库所需的<i>连接字符串</i>（connect string）：

```bash
heroku create
# Returns an app-name for the app you just created in heroku.

heroku addons:create heroku-postgresql:hobby-dev -a <app-name>
heroku config -a <app-name>
=== cryptic-everglades-76708 Config Vars
DATABASE_URL: postgres://<username>:<password>@<host-of-postgres-addon>:5432/<db-name>
```

使用关系型数据库时，直接访问数据库尤其重要。做法有很多，有多种图形用户界面可选，例如 [pgAdmin](https://www.pgadmin.org/)。不过我们使用 Postgres 的 [psql](https://www.postgresql.org/docs/current/app-psql.html) 命令行工具。

可以像下面这样在 Heroku 服务器上运行 _psql_ 命令来访问数据库（注意，命令参数取决于 Heroku 数据库的连接 url）：

```bash
heroku run psql -h <host-of-postgres-addon> -p 5432 -U <username> <dbname> -a <app-name>
```

输入密码后，我们试一下 psql 最主要的命令 _\d_，它显示数据库的内容：

```bash
Password for user <username>:
psql (13.4 (Ubuntu 13.4-1.pgdg20.04+1))
SSL connection (protocol: TLSv1.3, cipher: TLS_AES_256_GCM_SHA384, bits: 256, compression: off)
Type "help" for help.

username=> \d
Did not find any relations.
```

你大概已经猜到，数据库里目前什么也没有。

我们为笔记创建一张表：

```sql
CREATE TABLE notes (
    id SERIAL PRIMARY KEY,
    content text NOT NULL,
    important boolean,
    date time
);
```

说明几点：列 <i>id</i> 被定义为<i>主键</i>（primary key），意思是这一列的值在表中每一行都必须唯一，且不能为空。这一列的类型定义为 [SERIAL](https://www.postgresql.org/docs/9.1/datatype-numeric.html#DATATYPE-SERIAL)，它并不是实际的类型，而是一种缩写，表示一个整数列，创建行时 Postgres 会自动给它分配唯一且递增的值。名为 <i>content</i> 的列类型是 text，定义为必须赋值。

我们从控制台看看现在的情况。首先是 _\d_ 命令，它告诉我们数据库中有哪些表：

```sql
username=> \d
                 List of relations
 Schema | Name | Type | Owner
--------+--------------+----------+----------------
 public | notes | table | username
 public | notes_id_seq | sequence | username
(2 rows)
```

除了 <i>notes</i> 表之外，Postgres 还创建了一个名为 <i>notes\_id\_seq</i> 的子表，它记录着创建下一条笔记时应给 <i>id</i> 列分配什么值。

用命令 _\d notes_ 可以看到 <i>notes</i> 表是如何定义的：

```sql
username=> \d notes;
                                     Table "public.notes"
  Column | Type | Collation | Nullable | Default
-----------+------------------------+-----------+----------+-----------------------------------
 id | integer | not null | nextval('notes_id_seq'::regclass)
 content | text | | not null |
 important | boolean | | | |
 date | time without time zone | | | |
Indexes:
    "notes_pkey" PRIMARY KEY, btree (id)
```

可见，列 <i>id</i> 有一个默认值，它通过调用 Postgres 的内部函数 <i>nextval</i> 获得。

我们给表添加一些内容：

```sql
insert into notes (content, important) values ('Relational databases rule the world', true);
insert into notes (content, important) values ('MongoDB is webscale', false);
```

看看创建出来的内容是什么样的：

```sql
username=> select * from notes;
 id | content | important | date
----+-------------------------------------+-----------+------
  1 | relational databases rule the world | t |
  2 | MongoDB is webscale | f |
(2 rows)
```

如果试图向数据库存入不符合模式的数据，操作不会成功。必填列的值不能缺失：

```sql
username=> insert into notes (important) values (true);
ERROR: null value in column "content" of relation "notes" violates not-null constraint
DETAIL: Failing row contains (9, null, t, null).
```

列的值不能是错误的类型：

```sql
username=> insert into notes (content, important) values ('only valid data can be saved', 1);
ERROR: column "important" is of type boolean but expression is of type integer
LINE 1: ...tent, important) values ('only valid data can be saved', 1); ^
```

模式中不存在的列也不会被接受：

```sql
username=> insert into notes (content, important, value) values ('only valid data can be saved', true, 10);
ERROR: column "value" of relation "notes" does not exist
LINE 1: insert into notes (content, important, value) values ('only ...
```

接下来该从应用中访问数据库了。

### 使用关系型数据库的 Node 应用

像往常一样用 <i>npm init</i> 启动应用项目，把 <i>nodemon</i> 安装为开发依赖，再安装以下运行时依赖：

```bash
npm install express dotenv pg sequelize
```

其中后者 [sequelize](https://sequelize.org/master/) 是我们用来操作 Postgres 的库。Sequelize 是一个所谓的[对象关系映射](https://en.wikipedia.org/wiki/Object%E2%80%93relational_mapping)（Object relational mapping，ORM）库，它让你不必直接使用 SQL 语言就能把 JavaScript 对象存进关系型数据库，类似我们与 MongoDB 搭配使用的 Mongoose。

测试一下能否成功连接。创建文件 <i>index.js</i>，添加以下内容：

```js
require('dotenv').config()
const { Sequelize } = require('sequelize')

const sequelize = new Sequelize(process.env.DATABASE_URL, {
  dialectOptions: {
    ssl: {
      require: true,
      rejectUnauthorized: false
    }
  },
})

const main = async () => {
  try {
    await sequelize.authenticate()
    console.log('Connection has been established successfully.')
    sequelize.close()
  } catch (error) {
    console.error('Unable to connect to the database:', error)
  }
}

main()
```

_heroku config_ 命令显示的数据库<i>连接字符串</i>应存放在 <i>.env</i> 文件中，内容类似下面这样：

```bash
$ cat .env
DATABASE_URL=postgres://<username>:<password>@ec2-54-83-137-206.compute-1.amazonaws.com:5432/<databasename>
```

测试一下连接是否成功：

```bash
$ node index.js
Executing (default): SELECT 1+1 AS result
Connection has been established successfully.
```

连接成功后，就可以运行第一个查询了。我们把程序修改如下：

```js
require('dotenv').config()
const { Sequelize, QueryTypes } = require('sequelize') // highlight-line

const sequelize = new Sequelize(process.env.DATABASE_URL, {
  dialectOptions: {
    ssl: {
      require: true,
      rejectUnauthorized: false
    }
  },
});

const main = async () => {
  try {
    await sequelize.authenticate()
    // highlight-start
    const notes = await sequelize.query("SELECT * FROM notes", { type: QueryTypes.SELECT })
    console.log(notes)
    sequelize.close()
    // highlight-end
  } catch (error) {
    console.error('Unable to connect to the database:', error)
  }
}

main()
```

执行应用应该打印出如下内容：

```js
Executing (default): SELECT * FROM notes
[
  {
    id: 1,
    content: 'Relational databases rule the world',
    important: true,
    date: null
  },
  {
    id: 2,
    content: 'MongoDB is webscale',
    important: false,
    date: null
  }
]
```

尽管 Sequelize 是一个 ORM 库，使用它时基本不需要自己写 SQL，我们刚才还是通过 sequelize 的 [query](https://sequelize.org/master/class/lib/sequelize.js~Sequelize.html#instance-method-query) 方法使用了[直接 SQL](https://sequelize.org/master/manual/raw-queries.html)。

既然一切看起来都正常，我们把应用改成一个 Web 应用。

```js
require('dotenv').config()
const { Sequelize, QueryTypes } = require('sequelize')
const express = require('express') // highlight-line
const app = express() // highlight-line

const sequelize = new Sequelize(process.env.DATABASE_URL, {
  dialectOptions: {
    ssl: {
      require: true,
      rejectUnauthorized: false
    }
  },
});

// highlight-start
app.get('/api/notes', async (req, res) => {
  const notes = await sequelize.query("SELECT * FROM notes", { type: QueryTypes.SELECT })
  res.json(notes)
})

const PORT = process.env.PORT || 3001
app.listen(PORT, () => {
  console.log(`Server running on port ${PORT}`)
})
// highlight-end
```

应用看起来可以工作了。不过，现在我们改为按照 Sequelize 本来的用法来使用它，而不是写 SQL。

### 模型

使用 Sequelize 时，数据库中的每张表由一个[模型](https://sequelize.org/master/manual/model-basics.html)（model）表示，模型实际上就是一个独立的 JavaScript 类。现在我们把代码改成下面的样子，为应用定义与 <i>notes</i> 表对应的模型 <i>Note</i>：

```js
require('dotenv').config()
const { Sequelize, Model, DataTypes } = require('sequelize') // highlight-line
const express = require('express')
const app = express()

const sequelize = new Sequelize(process.env.DATABASE_URL, {
  dialectOptions: {
    ssl: {
      require: true,
      rejectUnauthorized: false
    }
  },
});

// highlight-start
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
// highlight-end

app.get('/api/notes', async (req, res) => {
  const notes = await Note.findAll() // highlight-line
  res.json(notes)
})

const PORT = process.env.PORT || 3001
app.listen(PORT, () => {
  console.log(`Server running on port ${PORT}`)
})
```

对这段代码做几点说明。<i>Note</i> 模型的定义没有什么特别出人意料的地方：每一列都定义了类型，必要时还定义了其他属性，例如它是否是表的主键。模型定义的第二个参数包含 <i>sequelize</i> 属性以及其他配置信息。我们还定义了这张表没有常用的时间戳列（created\_at 和 updated\_at）。

我们还定义了 <i>underscored: true</i>，意思是表名由模型名推导而来，采用复数的[蛇形命名](https://en.wikipedia.org/wiki/Snake_case)（snake case）形式。实际上这意味着：如果模型名像我们这里一样是「Note」，对应的表名就是它首字母小写后的复数形式，即 <i>notes</i>。而如果模型名是「两部分」的，例如 <i>StudyGroup</i>，表名就是 <i>study_groups</i>。除了让 Sequelize 自动推断表名，也可以显式定义表名。

同样的命名策略也适用于列。如果我们定义笔记带有 <i>creationYear</i>，即创建年份的信息，就在模型中这样定义：

```js
Note.init({
  // ...
  creationYear: {
    type: DataTypes.INTEGER,
  },
})
```

数据库中对应列的名称会是 <i>creation_year</i>。在代码中引用该列时，始终使用与模型中相同的格式，即「驼峰命名」（camel case）。

我们还定义了 <i>modelName: 'note'</i>，默认的「模型名」是首字母大写的 <i>Note</i>。不过我们希望首字母小写，这会让后面的一些事情方便一点。

借助模型提供的[查询接口](https://sequelize.org/master/manual/model-querying-basics.html)，数据库操作很容易完成。[findAll](https://sequelize.org/master/class/lib/model.js~Model.html#static-method-findAll) 方法的行为正如它的名字所暗示的那样：

```js
app.get('/api/notes', async (req, res) => {
  const notes = await Note.findAll() // highlight-line
  res.json(notes)
})
```

控制台显示，方法调用 <i>Note.findAll()</i> 产生了下面的查询：

```js
Executing (default): SELECT "id", "content", "important", "date" FROM "notes" AS "note";
```

接下来实现一个创建新笔记的接口地址：

```js
app.use(express.json())

// ...

app.post('/api/notes', async (req, res) => {
  console.log(req.body)
  const note = await Note.create(req.body)
  res.json(note)
})
```

创建新笔记的方法是调用模型 <i>Note</i> 的 [create](https://sequelize.org/master/manual/model-querying-basics.html#simple-insert-queries) 方法，并传入一个定义各列值的对象作为参数。

除了 <i>create</i> 方法，[也可以](https://sequelize.org/master/manual/model-instances.html#creating-an-instance)先用 [build](https://sequelize.org/master/class/lib/model.js~Model.html#static-method-build) 方法根据所需数据创建一个模型对象，再对它调用 [save](https://sequelize.org/master/class/lib/model.js~Model.html#instance-method-save) 方法保存到数据库：

```js
const note = Note.build(req.body)
await note.save()
```

调用 <i>build</i> 方法时对象还没有保存到数据库，所以在真正保存之前仍然可以编辑它：

```js
const note = Note.build(req.body)
note.important = true // highlight-line
await note.save()
```

就示例代码的使用场景而言，[create](https://sequelize.org/master/manual/model-querying-basics.html#simple-insert-queries) 方法更合适，我们就用它。

如果要创建的对象不合法，结果会是一条错误信息。例如，试图创建一条没有内容的笔记时操作会失败，控制台显示原因是 <i>SequelizeValidationError: notNull Violation Note.content cannot be null</i>：

```
(node:39109) UnhandledPromiseRejectionWarning: SequelizeValidationError: notNull Violation: Note.content cannot be null
    at InstanceValidator._validate (/Users/mluukkai/opetus/fs-psql/node_modules/sequelize/lib/instance-validator.js:78:13)
    at processTicksAndRejections (internal/process/task_queues.js:93:5)
```

我们为添加新笔记加上一些简单的错误处理：

```js
app.post('/api/notes', async (req, res) => {
  try {
    const note = await Note.create(req.body)
    return res.json(note)
  } catch(error) {
    return res.status(400).json({ error })
  }
})
```

<div class="tasks">

### 练习 13.1.-13.3.

在本节的练习中，我们将构建一个博客应用后端，类似[第 4 部分](https://fullstackopen.com/en/part4)的练习。除错误处理外，它应当与[第 5 部分](https://fullstackopen.com/en/part5)的前端兼容。我们还会给后端添加各种第 5 部分前端不知道如何使用的功能。

#### 练习 13.1.

为应用创建一个 GitHub 仓库，再为它创建一个新的 Heroku 应用和一个 Postgres 数据库。确保你能与应用数据库建立连接。

#### 练习 13.2.

在命令行上为应用创建一张 <i>blogs</i> 表，包含以下列

- id（唯一、递增的 id）
- author（字符串）
- url（字符串，不能为空）
- title（字符串，不能为空）
- likes（整数，默认值为零）

向数据库中添加至少两篇博客。

把用过的 SQL 命令保存到应用仓库根目录下名为 <i>commands.sql</i> 的文件中

#### 练习 13.3.

在应用中实现一个功能，通过命令行打印数据库中的博客，例如像下面这样：

```bash
$ node cli.js
Executing (default): SELECT * FROM blogs
Dan Abramov: 'On let vs const', 0 likes
Laurenz Albe: 'Gaps in sequences in PostgreSQL', 0 likes
```

</div>

### 自动创建数据库表

我们的应用现在有一个让人不舒服的地方：它假定已经存在一个模式完全正确的数据库，也就是说，<i>notes</i> 表已经用相应的 <i>create table</i> 命令创建好了。

既然程序代码存放在 GitHub 上，把创建数据库的命令也随程序代码一起保存就很合理，这样数据库模式一定与程序代码的预期一致。实际上，Sequelize 能用模型的 [sync](https://sequelize.org/master/manual/model-basics.html#model-synchronization) 方法根据模型定义自动生成模式。

现在我们在控制台输入下面的命令，把数据库毁掉：

```
drop table notes;
```

`\d` 命令显示表已经从数据库中消失：

```
username=> \d
Did not find any relations.
```

应用无法工作了。

在应用中紧接着 <i>Note</i> 模型的定义之后添加下面的命令：

```js
Note.sync()
```

应用启动时，控制台打印出以下内容：

```
Executing (default): CREATE TABLE IF NOT EXISTS "notes" ("id" SERIAL , "content" TEXT NOT NULL, "important" BOOLEAN, "date" TIMESTAMP WITH TIME ZONE, PRIMARY KEY ("id"));
```

也就是说，应用启动时会执行命令 <i>CREATE TABLE IF NOT EXISTS "notes"...</i>，如果 <i>notes</i> 表还不存在就创建它。

### 其他操作

我们再添加几个操作，让应用更完整。

可以用 [findByPk](https://sequelize.org/master/manual/model-querying-finders.html) 方法查找单条笔记，因为它是根据主键 id 获取的：

```js
app.get('/api/notes/:id', async (req, res) => {
  const note = await Note.findByPk(req.params.id)
  if (note) {
    res.json(note)
  } else {
    res.status(404).end()
  }
})
```

获取单条笔记会产生如下 SQL 命令：

```
Executing (default): SELECT "id", "content", "important", "date" FROM "notes" AS "note" WHERE "note". "id" = '1';
```

如果没有找到笔记，该操作返回 <i>null</i>，这时给出相应的状态码。

修改笔记的做法如下。只支持修改 <i>important</i> 字段，因为应用的前端不需要别的：

```js
app.put('/api/notes/:id', async (req, res) => {
  const note = await Note.findByPk(req.params.id)
  if (note) {
    note.important = req.body.important
    await note.save()
    res.json(note)
  } else {
    res.status(404).end()
  }
})
```

先用 <i>findByPk</i> 方法从数据库取出与数据行对应的对象，修改该对象，再调用这个对象的 <i>save</i> 方法保存结果。

应用目前的完整代码见 [GitHub](https://github.com/fullstack-hy/part13-notes/tree/part13-1) 的 <i>part13-1</i> 分支。

### 把 Sequelize 返回的对象打印到控制台

JavaScript 程序员最重要的工具是 <i>console.log</i>，大胆地用它，再棘手的 bug 也能制服。我们在单条笔记的路由中加上控制台打印：

```js
app.get('/api/notes/:id', async (req, res) => {
  const note = await Note.findByPk(req.params.id)
  if (note) {
    console.log(note) // highlight-line
    res.json(note)
  } else {
    res.status(404).end()
  }
})
```

可以看到，最终结果并不完全是我们预期的：

```js
note {
  dataValues: {
    id: 1,
    content: 'Notes are attached to a user',
    important: true,
    date: 2021-10-03T15:00:24.582Z,
  },
  _previousDataValues: {
    id: 1,
    content: 'Notes are attached to a user',
    important: true,
    date: 2021-10-03T15:00:24.582Z,
  },
  _changed: Set(0) {},
  _options: {
    isNewRecord: false,
    _schema: null,
    _schemaDelimiter: '',
    raw: true,
    attributes: [ 'id', 'content', 'important', 'date' ]
  },
  isNewRecord: false
}
```

除了笔记信息，控制台上还打印出各种其他东西。调用模型对象的 [toJSON](https://sequelize.org/master/class/lib/model.js~Model.html#instance-method-toJSON) 方法就能得到想要的结果：

```js
app.get('/api/notes/:id', async (req, res) => {
  const note = await Note.findByPk(req.params.id)
  if (note) {
    console.log(note.toJSON()) // highlight-line
    res.json(note)
  } else {
    res.status(404).end()
  }
})
```

现在结果正是我们想要的。

```js
{ id: 1,
  content: 'MongoDB is webscale',
  important: false,
  date: 2021-10-09T13:52:58.693Z }
```

对于对象集合，toJSON 方法不能直接使用，必须对集合中的每个对象分别调用：

```js
router.get('/', async (req, res) => {
  const notes = await Note.findAll()

  console.log(notes.map(n=>n.toJSON())) // highlight-line

  res.json(notes)
})
```

打印结果如下：

```js
[ { id: 1,
    content: 'MongoDB is webscale',
    important: false,
    date: 2021-10-09T13:52:58.693Z },
  { id: 2,
    content: 'Relational databases rule the world',
    important: true,
    date: 2021-10-09T13:53:10.710Z } ]
```

不过，也许更好的办法是用 [JSON.stringify](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference/Global_Objects/JSON/stringify) 方法把集合转成 JSON 再打印：

```js
router.get('/', async (req, res) => {
  const notes = await Note.findAll()

  console.log(JSON.stringify(notes)) // highlight-line

  res.json(notes)
})
```

这种方式更好，尤其是当集合中的对象还包含其他对象时。把屏幕上的对象排版得更易读一些往往也很有用，可以用下面的命令做到：

```json
console.log(JSON.stringify(notes, null, 2))
```

打印结果如下：

```js
[
  {
    "id": 1,
    "content": "MongoDB is webscale",
    "important": false,
    "date": "2021-10-09T13:52:58.693Z"
  },
  {
    "id": 2,
    "content": "Relational databases rule the world",
    "important": true,
    "date": "2021-10-09T13:53:10.710Z"
  }
]
```

<div class="tasks">

### 练习 13.4.

#### 练习 13.4.

把你的应用改造成支持以下操作的 Web 应用

- GET api/blogs（列出所有博客）
- POST api/blogs（添加一篇新博客）
- DELETE api/blogs/:id（删除一篇博客）

</div>
