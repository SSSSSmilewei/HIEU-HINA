> 来源：Full Stack Open 官方英文教材（© University of Helsinki，CC BY-NC-SA 3.0）。中文为海纳协会机器辅助翻译的非官方译文，仅抽查校对，按同一协议共享，仅供非商业学习；版权归原作者所有。

### 迁移

我们继续扩展后端。我们希望实现这样的功能：拥有<i>管理员身份</i>的用户可以把任选的用户设为停用状态，阻止其登录和创建新笔记。为此，需要在数据库的用户表中添加布尔字段，表示用户是否是管理员、是否已停用。

我们可以像之前那样做，即修改定义表的模型，依靠 Sequelize 把改动同步到数据库。这是由文件 <i>models/index.js</i> 中的这几行指定的

```js
const Note = require('./note')
const User = require('./user')

Note.belongsTo(User)
User.hasMany(Note)

Note.sync({ alter: true }) // highlight-line
User.sync({ alter: true }) // highlight-line

module.exports = {
  Note, User
}
```

不过，从长远看这种做法并不合理。我们删掉做同步的那几行，改用一种稳健得多的方式：Sequelize（以及许多其他库）提供的[迁移](https://sequelize.org/master/manual/migrations.html)（migration）。

实际上，一个迁移就是一个描述对数据库做某种修改的 JavaScript 文件。每次单个改动或一批改动都创建一个单独的迁移文件。Sequelize 记录哪些迁移已经执行过，即迁移带来的哪些改动已经同步到数据库模式中。创建新迁移时，Sequelize 随时掌握数据库模式还有哪些改动尚未应用。这样，改动就以受控的方式进行，程序代码也保存在版本控制中。

首先，我们创建一个初始化数据库的迁移。迁移代码如下

```js
const { DataTypes } = require('sequelize')

module.exports = {
  up: async ({ context: queryInterface }) => {
    await queryInterface.createTable('notes', {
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
    })
    await queryInterface.createTable('users', {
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
    })
    await queryInterface.addColumn('notes', 'user_id', {
      type: DataTypes.INTEGER,
      allowNull: false,
      references: { model: 'users', key: 'id' },
    })
  },
  down: async ({ context: queryInterface }) => {
    await queryInterface.dropTable('notes')
    await queryInterface.dropTable('users')
  },
}
```

迁移文件[定义](https://sequelize.org/master/manual/migrations.html#migration-skeleton)了函数 <i>up</i> 和 <i>down</i>，前者规定执行迁移时应如何修改数据库。函数 <i>down</i> 则说明在需要时如何撤销迁移。

我们的迁移包含三个操作：第一个创建 <i>notes</i> 表，第二个创建 <i>users</i> 表，第三个给 <i>notes</i> 表添加一个指向笔记创建者的外键。模式的改动通过调用 [queryInterface](https://sequelize.org/master/manual/query-interface.html) 对象的方法来定义。

定义迁移时务必记住：与模型不同，列名和表名要写成蛇形命名形式：

```js
await queryInterface.addColumn('notes', 'user_id', { // highlight-line
  type: DataTypes.INTEGER,
  allowNull: false,
  references: { model: 'users', key: 'id' },
})
```

也就是说，在迁移中，表名和列名要按它们在数据库中的样子原样书写，而模型使用 Sequelize 默认的驼峰命名约定。

把迁移代码保存到文件 <i>migrations/20211209\_00\_initialize\_notes\_and\_users.js</i>。创建迁移文件时，命名应始终保证按字母顺序排列后，早先的改动总在较新的改动之前。达到这种顺序的一个好办法是在迁移文件名开头写上日期和序号。

我们可以用 [Sequelize 命令行工具](https://github.com/sequelize/cli)从命令行运行迁移。不过我们选择借助 [Umzug](https://github.com/sequelize/umzug) 库，在程序代码中手动执行迁移。安装这个库

```js
npm install umzug
```

把处理数据库连接的 <i>util/db.js</i> 文件改成下面这样：

```js
const Sequelize = require('sequelize')
const { DATABASE_URL } = require('./config')
const { Umzug, SequelizeStorage } = require('umzug') // highlight-line

const sequelize = new Sequelize(DATABASE_URL, {
  dialectOptions: {
    ssl: {
      require: true,
      rejectUnauthorized: false
    }
  },
});

// highlight-start
const runMigrations = async () => {
  const migrator = new Umzug({
    migrations: {
      glob: 'migrations/*.js',
    },
    storage: new SequelizeStorage({ sequelize, tableName: 'migrations' }),
    context: sequelize.getQueryInterface(),
    logger: console,
  })
  
  const migrations = await migrator.up()

  console.log('Migrations up to date', {
    files: migrations.map((mig) => mig.name),
  })
}
// highlight-end

const connectToDatabase = async () => {
  try {
    await sequelize.authenticate()
    // highlight-start
    await runMigrations()
    // highlight-end
    console.log('connected to the database')
  } catch (err) {
    console.log('failed to connect to the database')
    console.log(err)
    return process.exit(1)
  }

  return null
}

module.exports = { connectToDatabase, sequelize }
```

现在，应用每次启动打开数据库连接时，都会运行执行迁移的 <i>runMigrations</i> 函数。Sequelize 记录着哪些迁移已经完成，所以如果没有新迁移，运行 <i>runMigrations</i> 函数什么也不做。

现在我们从头开始，删掉应用中所有现有的数据库表：

```sql
username => drop table notes;
username => drop table users;
username => \d
Did not find any relations.
```

启动应用。日志中打印出一条关于迁移状态的消息

```bash
INSERT INTO "migrations" ("name") VALUES ($1) RETURNING "name";
Migrations up to date { files: [ '20211209_00_initialize_notes_and_users.js' ] }
database connected
```

如果重启应用，日志也会显示迁移没有重复执行。

应用的数据库模式现在是这样

```sql
postgres=# \d
                 List of relations
 Schema |     Name     |   Type   |     Owner
--------+--------------+----------+----------------
 public | migrations   | table    | username
 public | notes        | table    | username
 public | notes_id_seq | sequence | username
 public | users        | table    | username
 public | users_id_seq | sequence | username
```

可见，Sequelize 创建了一张 <i>migrations</i> 表，用它记录已经执行过的迁移。表的内容如下：

```js
postgres=# select * from migrations;
                   name
-------------------------------------------
 20211209_00_initialize_notes_and_users.js
```

我们在数据库里创建几个用户和一些笔记，然后就可以扩展应用了。

应用目前的完整代码见 [GitHub](https://github.com/fullstack-hy/part13-notes/tree/part13-6) 的 <i>part13-6</i> 分支。

### 管理员用户与停用用户

我们要给 <i>users</i> 表添加两个布尔字段

- _admin_ 表示用户是否是管理员
- _disabled_ 表示用户是否被禁止执行操作

我们在文件 <i>migrations/20211209\_01\_admin\_and\_disabled\_to\_users.js</i> 中创建修改数据库的迁移：

```js
const { DataTypes } = require('sequelize')

module.exports = {
  up: async ({ context: queryInterface }) => {
    await queryInterface.addColumn('users', 'admin', {
      type: DataTypes.BOOLEAN,
      default: false
    })
    await queryInterface.addColumn('users', 'disabled', {
      type: DataTypes.BOOLEAN,
      default: false
    })
  },
  down: async ({ context: queryInterface }) => {
    await queryInterface.removeColumn('users', 'admin')
    await queryInterface.removeColumn('users', 'disabled')
  },
}
```

对与 <i>users</i> 表对应的模型做相应修改：

```js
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
  // highlight-start
  admin: {
    type: DataTypes.BOOLEAN,
    defaultValue: false
  },
  disabled: {
    type: DataTypes.BOOLEAN,
    defaultValue: false
  },
  // highlight-end
}, {
  sequelize,
  underscored: true,
  timestamps: false,
  modelName: 'user'
})
```

代码重启、执行新迁移后，模式就按预期改变了：

```sql
username-> \d users
                                     Table "public.users"
  Column  |          Type          | Collation | Nullable |              Default
----------+------------------------+-----------+----------+-----------------------------------
 id       | integer                |           | not null | nextval('users_id_seq'::regclass)
 username | character varying(255) |           | not null |
 name     | character varying(255) |           | not null |
 admin    | boolean                |           |          |
 disabled | boolean                |           |          |
Indexes:
    "users_pkey" PRIMARY KEY, btree (id)
    "users_username_key" UNIQUE CONSTRAINT, btree (username)
Referenced by:
    TABLE "notes" CONSTRAINT "notes_user_id_fkey" FOREIGN KEY (user_id) REFERENCES users(id)
```

现在像下面这样扩展控制器。如果用户的 <i>disabled</i> 字段设为 <i>true</i>，就阻止登录：

```js
loginRouter.post('/', async (request, response) => {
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

// highlight-start
  if (user.disabled) {
    return response.status(401).json({
      error: 'account disabled, please contact admin'
    })
  }
  // highlight-end

  const userForToken = {
    username: user.username,
    id: user.id,
  }

  const token = jwt.sign(userForToken, process.env.SECRET)

  response
    .status(200)
    .send({ token, username: user.username, name: user.name })
})
```

我们用用户的 ID 停用用户 <i>jakousa</i>：

```sql
username => update users set disabled=true where id=3;
UPDATE 1
username => update users set admin=true where id=1;
UPDATE 1
username => select * from users;
 id | username |       name       | admin | disabled
----+----------+------------------+-------+----------
  2 | lynx     | Kalle Ilves      |       |
  3 | jakousa  | Jami Kousa       | f     | t
  1 | mluukkai | Matti Luukkainen | t     |
```

并确认无法再登录

![](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/13/2.png)

我们创建一个路由，让管理员可以修改用户账号的状态：

```js
const isAdmin = async (req, res, next) => {
  const user = await User.findByPk(req.decodedToken.id)
  if (!user.admin) {
    return res.status(401).json({ error: 'operation not allowed' })
  }
  next()
}

router.put('/:username', tokenExtractor, isAdmin, async (req, res) => {
  const user = await User.findOne({
    where: {
      username: req.params.username
    }
  })

  if (user) {
    user.disabled = req.body.disabled
    await user.save()
    res.json(user)
  } else {
    res.status(404).end()
  }
})
```

这里用了两个中间件。第一个叫 <i>tokenExtractor</i>，与创建笔记路由用的那个相同，即把解码后的 token 放到请求对象的 <i>decodedToken</i> 字段中。第二个中间件 <i>isAdmin</i> 检查用户是否是管理员；如果不是，就把请求状态设为 401 并返回相应的错误信息。

注意路由上串联了<i>两个中间件</i>，两者都在实际的路由处理函数之前执行。一个请求可以串联任意数量的中间件。

中间件 <i>tokenExtractor</i> 现在移到了 <i>util/middleware.js</i>，因为多处都要用它。

```js
const jwt = require('jsonwebtoken')
const { SECRET } = require('./config.js')

const tokenExtractor = (req, res, next) => {
  const authorization = req.get('authorization')
  if (authorization && authorization.toLowerCase().startsWith('bearer ')) {
    try {
      req.decodedToken = jwt.verify(authorization.substring(7), SECRET)
    } catch{
      return res.status(401).json({ error: 'token invalid' })
    }
  } else {
    return res.status(401).json({ error: 'token missing' })
  }
  next()
}

module.exports = { tokenExtractor }
```

现在管理员可以向 _/api/users/jakousa_ 发送 PUT 请求重新启用用户 <i>jakousa</i>，请求附带以下数据：

```js
{
    "disabled": false
}
```

正如[第 4 部分末尾](https://fullstackopen.com/en/part4/token_authentication#problems-of-token-based-authentication)指出的，这里实现停用用户的方式是有问题的。用户是否被停用只在_登录_时检查；如果用户在被停用时已经持有 token，他可能仍能继续使用同一个 token，因为 token 没有设置有效期，创建笔记时也不检查用户的停用状态。

继续之前，我们给应用写一个 npm 脚本，用来撤销上一次迁移。毕竟开发迁移时不会总是一次就做对。

我们把文件 <i>util/db.js</i> 改成下面这样：

```js
const Sequelize = require('sequelize')
const { DATABASE_URL } = require('./config')
const { Umzug, SequelizeStorage } = require('umzug')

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
    await runMigrations()
    console.log('connected to the database')
  } catch (err) {
    console.log('failed to connect to the database')
    return process.exit(1)
  }

  return null
}

// highlight-start
const migrationConf = {
  migrations: {
    glob: 'migrations/*.js',
  },
  storage: new SequelizeStorage({ sequelize, tableName: 'migrations' }),
  context: sequelize.getQueryInterface(),
  logger: console,
}
  
const runMigrations = async () => {
  const migrator = new Umzug(migrationConf)
  const migrations = await migrator.up()
  console.log('Migrations up to date', {
    files: migrations.map((mig) => mig.name),
  })
}

const rollbackMigration = async () => {
  await sequelize.authenticate()
  const migrator = new Umzug(migrationConf)
  await migrator.down()
}
// highlight-end

module.exports = { connectToDatabase, sequelize, rollbackMigration } // highlight-line
```

创建文件 <i>util/rollback.js</i>，让 npm 脚本能够执行指定的迁移回滚函数：

```js
const { rollbackMigration } = require('./db')

rollbackMigration()
```

以及脚本本身：

```json
{
  "scripts": {
    "dev": "nodemon index.js",
    "migration:down": "node util/rollback.js" // highlight-line
  },
}
```

现在就可以在命令行运行 _npm run migration:down_ 撤销上一次迁移了。

目前迁移在程序启动时自动执行。在程序开发阶段，有时更合适的做法是关闭迁移的自动执行，改为从命令行手动迁移。

应用目前的完整代码见 [GitHub](https://github.com/fullstack-hy/part13-notes/tree/part13-7) 的 <i>part13-7</i> 分支。

<div class="tasks">

### 练习 13.17-13.18.

#### 练习 13.17.

删除应用数据库中的所有表。

编写一个初始化数据库的迁移。给两张表都添加 <i>created\_at</i> 和 <i>updated\_at</i> [时间戳](https://sequelize.org/master/manual/model-basics.html#timestamps)。记住，这些列需要你自己在迁移中添加。

**注意：**务必从代码中删掉用于同步模型模式的命令 <i>User.sync()</i> 和 <i>Blog.sync()</i>，否则迁移会失败。

**注意 2：**如果你不得不从命令行删表（即不是通过撤销迁移来删除），而又希望程序重新执行迁移，就必须删除 <i>migrations</i> 表的内容。

#### 练习 13.18.

通过迁移扩展应用，使博客带有撰写年份属性，即字段 <i>year</i>，它是一个不小于 1991、不大于当前年份的整数。确保当有人尝试给撰写年份赋错误的值时，应用给出恰当的错误信息。

</div>

### 多对多关系

我们继续扩展应用，让每个用户可以加入一个或多个<i>团队</i>（team）。

由于任意数量的用户可以加入同一个团队，一个用户也可以加入任意数量的团队，这是一种[多对多](https://sequelize.org/master/manual/assocs.html#many-to-many-relationships)（many-to-many）关系，在关系型数据库中传统上用<i>连接表</i>实现。

现在编写团队表和连接表所需的代码。迁移如下：

```js
const { DataTypes } = require('sequelize')

module.exports = {
  up: async ({ context: queryInterface }) => {
    await queryInterface.createTable('teams', {
      id: {
        type: DataTypes.INTEGER,
        primaryKey: true,
        autoIncrement: true
      },
      name: {
        type: DataTypes.TEXT,
        allowNull: false,
        unique: true
      },
    })
    await queryInterface.createTable('memberships', {
      id: {
        type: DataTypes.INTEGER,
        primaryKey: true,
        autoIncrement: true
      },
      user_id: {
        type: DataTypes.INTEGER,
        allowNull: false,
        references: { model: 'users', key: 'id' },
      },
      team_id: {
        type: DataTypes.INTEGER,
        allowNull: false,
        references: { model: 'teams', key: 'id' },
      },
    })
  },
  down: async ({ context: queryInterface }) => {
    await queryInterface.dropTable('teams')
    await queryInterface.dropTable('memberships')
  },
}
```

模型包含的代码与迁移几乎相同。<i>models/team.js</i> 中的团队模型：

```js
const { Model, DataTypes } = require('sequelize')

const { sequelize } = require('../util/db')

class Team extends Model {}

Team.init({
  id: {
    type: DataTypes.INTEGER,
    primaryKey: true,
    autoIncrement: true
  },
  name: {
    type: DataTypes.TEXT,
    allowNull: false,
    unique: true
  },
}, {
  sequelize,
  underscored: true,
  timestamps: false,
  modelName: 'team'
})

module.exports = Team
```

<i>models/membership.js</i> 中连接表的模型：

```js
const { Model, DataTypes } = require('sequelize')

const { sequelize } = require('../util/db')

class Membership extends Model {}

Membership.init({
  id: {
    type: DataTypes.INTEGER,
    primaryKey: true,
    autoIncrement: true
  },
  user_id: {
    type: DataTypes.INTEGER,
    allowNull: false,
    references: { model: 'users', key: 'id' },
  },
  team_id: {
    type: DataTypes.INTEGER,
    allowNull: false,
    references: { model: 'teams', key: 'id' },
  },
}, {
  sequelize,
  underscored: true,
  timestamps: false,
  modelName: 'membership'
})

module.exports = Membership
```

我们给连接表起了一个能很好描述它的名字 <i>membership</i>。连接表并不总能找到贴切的名字，这种情况下可以用被连接的两张表名组合起来命名，例如 <i>user\_teams</i> 就适合我们的情况。

我们在 <i>models/index.js</i> 文件中做一点小补充，用 [belongsToMany](https://sequelize.org/master/manual/assocs.html#implementation-3) 方法在代码层面连接团队和用户。

```js
const Note = require('./note')
const User = require('./user')
// highlight-start
const Team = require('./team')
const Membership = require('./membership')
// highlight-end

Note.belongsTo(User)
User.hasMany(Note)

// highlight-start
User.belongsToMany(Team, { through: Membership })
Team.belongsToMany(User, { through: Membership })
// highlight-end

module.exports = {
  Note, User, Team, Membership // highlight-line
}

```

注意定义外键字段时，连接表的迁移与模型之间的区别。在迁移中，字段用蛇形命名定义：

```js
await queryInterface.createTable('memberships', {
  // ...
  user_id: {
    type: DataTypes.INTEGER,
    allowNull: false,
    references: { model: 'users', key: 'id' },
  },
  team_id: {
    type: DataTypes.INTEGER,
    allowNull: false,
    references: { model: 'teams', key: 'id' },
  }
})
```

在模型中，同样的字段用驼峰命名定义：

```js
Membership.init({
  // ...
  userId: {
    type: DataTypes.INTEGER,
    allowNull: false,
    references: { model: 'users', key: 'id' },
  },
  teamId: {
    type: DataTypes.INTEGER,
    allowNull: false,
    references: { model: 'teams', key: 'id' },
  },
  // ...
})
```

现在从控制台创建几个团队和几条成员关系：

```js
insert into teams (name) values ('toska');
insert into teams (name) values ('mosa climbers');
insert into memberships (user_id, team_id) values (1, 1);
insert into memberships (user_id, team_id) values (1, 2);
insert into memberships (user_id, team_id) values (2, 1);
insert into memberships (user_id, team_id) values (3, 2);
```

然后在获取所有用户的路由中加入用户所属团队的信息

```js
router.get('/', async (req, res) => {
  const users = await User.findAll({
    include: [
      {
        model: Note,
        attributes: { exclude: ['userId'] }
      },
      // highlight-start
      {
        model: Team,
        attributes: ['name', 'id'],
      }
      // highlight-end
    ]
  })
  res.json(users)
})
```

眼尖的读者会注意到，打印到控制台的查询现在合并了三张表。

这个方案相当不错，但有一个漂亮的缺陷：结果中还带着连接表对应行的属性，而我们并不想要：

![](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/13/3.png)

仔细阅读文档可以找到一个[解决办法](https://sequelize.org/master/manual/advanced-many-to-many.html#specifying-attributes-from-the-through-table)：

```js
router.get('/', async (req, res) => {
  const users = await User.findAll({
    include: [
      {
        model: Note,
        attributes: { exclude: ['userId'] }
      },
      {
        model: Team,
        attributes: ['name', 'id'],
        // highlight-start
        through: {
          attributes: []
        }
      // highlight-end
      }
    ]
  })
  res.json(users)
})
```

应用目前的完整代码见 [GitHub](https://github.com/fullstack-hy/part13-notes/tree/part13-8) 的 <i>part13-8</i> 分支。

### 关于 Sequelize 模型对象属性的说明

下面几行给出了我们模型之间的关系定义：

```js
User.hasMany(Note)
Note.belongsTo(User)

User.belongsToMany(Team, { through: Membership })
Team.belongsToMany(User, { through: Membership })
```

有了这些，Sequelize 就能执行这样的查询：例如获取用户的所有笔记，或某个团队的所有成员。

得益于这些定义，我们在代码中也能直接访问例如用户的笔记。下面的代码查找 id 为 1 的用户，并打印与该用户关联的笔记：

```js
const user = await User.findByPk(1, {
  include: {
    model: Note
  }
})

user.notes.forEach(note => {
  console.log(note.content)
})
```

所以 <i>User.hasMany(Note)</i> 定义给 <i>user</i> 对象附加了一个 <i>notes</i> 属性，通过它可以访问该用户写的笔记。<i>User.belongsToMany(Team, { through: Membership }))</i> 定义同样给 <i>user</i> 对象附加了一个 <i>teams</i> 属性，也可以在代码中使用：

```js
const user = await User.findByPk(1, {
  include: {
    model: team
  }
})

user.teams.forEach(team => {
  console.log(team.name)
})
```

假设我们想从单个用户的路由返回一个 JSON 对象，包含用户的 name、username 和创建的笔记数量。可以试试下面的做法：

```js
router.get('/:id', async (req, res) => {
  const user = await User.findByPk(req.params.id, {
    include: {
        model: Note
      }
    }
  )

  if (user) {
    user.note_count = user.notes.length // highlight-line
    delete user.notes // highlight-line
    res.json(user)

  } else {
    res.status(404).end()
  }
})
```

我们试图在 Sequelize 返回的对象上添加 <i>noteCount</i> 字段，并去掉其中的 <i>notes</i> 字段。然而这种做法行不通，因为 Sequelize 返回的对象不是普通对象，添加新字段并不会像我们期望的那样生效。

更好的办法是根据从数据库取出的数据创建一个全新的对象：

```js
router.get('/:id', async (req, res) => {
  const user = await User.findByPk(req.params.id, {
    include: {
        model: Note
      }
    }
  )

  if (user) {
    res.json({
      username: user.username, // highlight-line
      name: user.name, // highlight-line
      note_count: user.notes.length // highlight-line
    })

  } else {
    res.status(404).end()
  }
})
```

### 再谈多对多关系

我们在应用中再做一个多对多关系。每条笔记通过外键与创建它的用户相关联。现在决定让应用还支持：笔记可以与其他用户关联，一个用户也可以关联任意数量的、由其他用户创建的笔记。这样设计的含义是，这些笔记是用户给自己<i>标记</i>过的。

为此我们创建一张连接表 <i>user_notes</i>。迁移很直白：

```js
const { DataTypes } = require('sequelize')

module.exports = {
  up: async ({ context: queryInterface }) => {
    await queryInterface.createTable('user_notes', {
      id: {
        type: DataTypes.INTEGER,
        primaryKey: true,
        autoIncrement: true
      },
      user_id: {
        type: DataTypes.INTEGER,
        allowNull: false,
        references: { model: 'users', key: 'id' },
      },
      note_id: {
        type: DataTypes.INTEGER,
        allowNull: false,
        references: { model: 'notes', key: 'id' },
      },
    })
  },
  down: async ({ context: queryInterface }) => {
    await queryInterface.dropTable('user_notes')
  },
}
```

模型同样没什么特别之处：

```js
const { Model, DataTypes } = require('sequelize')

const { sequelize } = require('../util/db')

class UserNotes extends Model {}

UserNotes.init({
  id: {
    type: DataTypes.INTEGER,
    primaryKey: true,
    autoIncrement: true
  },
  userId: {
    type: DataTypes.INTEGER,
    allowNull: false,
    references: { model: 'users', key: 'id' },
  },
  noteId: {
    type: DataTypes.INTEGER,
    allowNull: false,
    references: { model: 'notes', key: 'id' },
  },
}, {
  sequelize,
  underscored: true,
  timestamps: false,
  modelName: 'user_notes'
})

module.exports = UserNotes
```

另一方面，<i>models/index.js</i> 文件与之前看到的相比略有变化：

```js
const Note = require('./note')
const User = require('./user')
const Team = require('./team')
const Membership = require('./membership')
const UserNotes = require('./user_notes') // highlight-line

Note.belongsTo(User)
User.hasMany(Note)

User.belongsToMany(Team, { through: Membership })
Team.belongsToMany(User, { through: Membership })

// highlight-start
User.belongsToMany(Note, { through: UserNotes, as: 'marked_notes' })
Note.belongsToMany(User, { through: UserNotes, as: 'users_marked' })
// highlight-end

module.exports = {
  Note, User, Team, Membership, UserNotes
}
```

这里又用到了 <i>belongsToMany</i>，它现在通过与连接表对应的 <i>UserNotes</i> 模型把用户和笔记关联起来。不过这次我们用关键字 [as](https://sequelize.org/master/manual/advanced-many-to-many.html#aliases-and-custom-key-names) 给生成的属性起了一个<i>别名</i>，因为默认名称（用户的 <i>notes</i>）会与它原先的含义（用户创建的笔记）重叠。

我们扩展单个用户的路由，返回用户的团队、自己的笔记，以及用户标记的其他笔记：

```js
router.get('/:id', async (req, res) => {
  const user = await User.findByPk(req.params.id, {
    attributes: { exclude: [''] } ,
    include:[{
        model: Note,
        attributes: { exclude: ['userId'] }
      },
      {
        model: Note,
        as: 'marked_notes',
        attributes: { exclude: ['userId']},
        through: {
          attributes: []
        }
      },
      {
        model: Team,
        attributes: ['name', 'id'],
        through: {
          attributes: []
        }
      },
    ]
  })

  if (user) {
    res.json(user)
  } else {
    res.status(404).end()
  }
})
```

在 include 中，现在必须使用刚刚通过 <i>as</i> 属性定义的别名 <i>marked\_notes</i>。

为了测试这项功能，我们在数据库中创建一些测试数据：

```sql
insert into user_notes (user_id, note_id) values (1, 4);
insert into user_notes (user_id, note_id) values (1, 5);
```

最终结果可以正常工作：

![](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/13/5.png)

如果我们希望用户标记的笔记中也包含笔记作者的信息呢？可以给标记笔记添加一个 <i>include</i>：

```js
router.get('/:id', async (req, res) => {
  const user = await User.findByPk(req.params.id, {
    attributes: { exclude: [''] } ,
    include:[{
        model: Note,
        attributes: { exclude: ['userId'] }
      },
      {
        model: Note,
        as: 'marked_notes',
        attributes: { exclude: ['userId']},
        through: {
          attributes: []
        },
        // highlight-start
        include: {
          model: User,
          attributes: ['name']
        }
        // highlight-end
      },
      {
        model: Team,
        attributes: ['name', 'id'],
        through: {
          attributes: []
        }
      },
    ]
  })

  if (user) {
    res.json(user)
  } else {
    res.status(404).end()
  }
})
```

最终结果符合预期：

![](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/13/4.png)

应用目前的完整代码见 [GitHub](https://github.com/fullstack-hy/part13-notes/tree/part13-9) 的 <i>part13-9</i> 分支。

<div class="tasks">

### 练习 13.19.-13.23.

#### 练习 13.19.

让用户能够把系统中的博客加入<i>阅读清单</i>。加入阅读清单时，博客应处于<i>未读</i>状态，之后可以标记为<i>已读</i>。用连接表实现阅读清单。数据库改动通过迁移完成。

在本练习中，添加到阅读清单和显示清单只需直接操作数据库时能成功即可，不要求其他方式。

#### 练习 13.20.

现在给应用添加支持阅读清单的功能。

把博客加入阅读清单的方式是向路径 <i>/api/readinglists</i> 发送 HTTP POST 请求，请求附带博客 id 和用户 id：

```js
{
  "blogId": 10,
  "userId": 3
}
```

另外修改单个用户的路由 _GET /api/users/:id_，除了用户的其他信息外还返回阅读清单，例如采用以下格式：

```js
{
  name: "Matti Luukkainen",
  username: "mluukkai@iki.fi",
  readings: [
    {
      id: 3,
      url: "https://google.com",
      title: "Clean React",
      author: "Dan Abramov",
      likes: 34,
      year: null,
    },
    {
      id: 4,
      url: "https://google.com",
      title: "Clean Code",
      author: "Bob Martin",
      likes: 5,
      year: null,
    }
  ]
}
```

此时不需要提供博客是否已读的信息。

#### 练习 13.21.

扩展单个用户的路由，让阅读清单中的每篇博客还显示是否已读，<i>以及</i>对应连接表行的 id。

例如，信息可以采用以下形式：

```js
{
  name: "Matti Luukkainen",
  username: "mluukkai@iki.fi",
  readings: [
    {
      id: 3,
      url: "https://google.com",
      title: "Clean React",
      author: "Dan Abramov",
      likes: 34,
      year: null,
      readinglists: [
        {
          read: false,
          id: 2
        }
      ]
    },
    {
      id: 4,
      url: "https://google.com",
      title: "Clean Code",
      author: "Bob Martin",
      likes: 5,
      year: null,
      readinglists: [
        {
          read: false,
          id: 3
        }
      ]
    }
  ]
}
```

注意：实现这项功能有多种方式。[这里](https://sequelize.org/master/manual/advanced-many-to-many.html#the-best-of-both-worlds--the-super-many-to-many-relationship)应该有帮助。

另请注意：尽管示例中有一个数组字段 <i>readinglists</i>，它应当始终恰好只包含一个对象，即把这本书与该用户阅读清单连接起来的那条连接表记录。

#### 练习 13.22.

在应用中实现把阅读清单中的博客标记为已读的功能。标记已读的方式是向路径 _PUT /api/readinglists/:id_ 发送请求，请求附带

```js
{ "read": true }
```

用户只能把自己阅读清单中的博客标记为已读。用户照常通过请求附带的 token 识别。

#### 练习 13.23.

修改返回单个用户信息的路由，让请求可以控制返回阅读清单中的哪些博客：

- _GET /api/users/:id_ 返回整个阅读清单
- _GET /api/users/:id?read=true_ 返回已读的博客
- _GET /api/users/:id?read=false_ 返回未读的博客

</div>

### 结语

我们应用的状态开始至少说得过去了。不过在本节结束之前，再看几个要点。

#### 急切加载与延迟加载

当我们使用 <i>include</i> 属性做查询时：

```js
User.findOne({
  include: {
    model: note
  }
})
```

发生的是所谓的[急切加载](https://sequelize.org/master/manual/assocs.html#basics-of-queries-involving-associations)（eager fetch），即通过连接查询，与用户关联的表中的所有行（例子中是用户写的笔记）会同时从数据库取出。这常常是我们想要的，但也有些情况需要所谓的_延迟加载_（lazy fetch），例如只在需要时才查询与用户相关的团队。

现在修改单个用户的路由，只有当请求中设置了查询参数 <i>teams</i> 时才获取用户的团队：

```js
router.get('/:id', async (req, res) => {
  const user = await User.findByPk(req.params.id, {
    attributes: { exclude: [''] } ,
    include:[{
        model: note,
        attributes: { exclude: ['userId'] }
      },
      {
        model: Note,
        as: 'marked_notes',
        attributes: { exclude: ['userId']},
        through: {
          attributes: []
        },
        include: {
          model: user,
          attributes: ['name']
        }
      },
    ]
  })

  if (!user) {
    return res.status(404).end()
  }

  // highlight-start
  let teams = undefined

  if (req.query.teams) {
    teams = await user.getTeams({
      attributes: ['name'],
      joinTableAttributes: []  
    })
  }

  res.json({ ...user.toJSON(), teams })
  // highlight-end
})
```

现在，<i>User.findByPk</i> 查询不再获取团队，需要时由 <i>user</i> 的方法 <i>getTeams</i> 获取，这个方法是 Sequelize 为模型对象自动生成的。在 Sequelize 层面为表定义关联时，还会[自动生成](https://sequelize.org/master/manual/assocs.html#special-methods-mixins-added-to-instances)类似的 <i>get</i> 方法以及其他几个有用的方法。

#### 模型的特性

有些情况下，我们默认不想处理某张表中的所有行。例如，通常我们不想在应用中显示已被<i>停用</i>的用户。这时可以像这样为模型定义默认[作用域](https://sequelize.org/master/manual/scopes.html)（scope）：

```js
class User extends Model {}

User.init({
  // field definition
}, {
  sequelize,
  underscored: true,
  timestamps: false,
  modelName: 'user',
  // highlight-start
  defaultScope: {
    where: {
      disabled: false
    }
  },
  scopes: {
    admin: {
      where: {
        admin: true
      }
    },
    disabled: {
      where: {
        disabled: true
      }
    }
  }
  // highlight-end
})

module.exports = User
```

现在，函数调用 <i>User.findAll()</i> 产生的查询带有以下 WHERE 条件：

```
WHERE "user". "disabled" = false;
```

模型还可以定义其他作用域：

```js
User.init({
  // field definition
}, {
  sequelize,
  underscored: true,
  timestamps: false,
  modelName: 'user',
  defaultScope: {
    where: {
      disabled: false
    }
  },
    // highlight-start
  scopes: {
    admin: {
      where: {
        admin: true
      }
    },
    disabled: {
      where: {
        disabled: true
      }
    },
    name(value) {
      return {
        where: {
          name: {
            [Op.iLike]: value
          }
        }
      }
    },
  }
  // highlight-end
})
```

作用域的用法如下：

```js
// all admins
const adminUsers = await User.scope('admin').findAll()

// all inactive users
const disabledUsers = await User.scope('disabled').findAll()

// users with the string jami in their name
const jamiUsers = User.scope({ method: ['name', '%jami%'] }).findAll()
```

作用域还可以链式组合：

```js
// admins with the string jami in their name
const jamiUsers = User.scope('admin', { method: ['name', '%jami%'] }).findAll()
```

由于 Sequelize 模型是普通的 [JavaScript 类](https://sequelize.org/master/manual/model-basics.html#taking-advantage-of-models-being-classes)，可以给它们添加新方法。

下面是两个例子：

```js
const { Model, DataTypes, Op } = require('sequelize') // highlight-line

const Note = require('./note')
const { sequelize } = require('../util/db')

class User extends Model {
  // highlight-start
  async number_of_notes() {
    return (await this.getNotes()).length
  }

  static async with_notes(limit){
    return await User.findAll({
      attributes: {
        include: [[ sequelize.fn("COUNT", sequelize.col("notes.id")), "note_count" ]]
      },
      include: [
        {
          model: Note,
          attributes: []
        },
      ],
      group: ['user.id'],
      having: sequelize.literal(`COUNT(notes.id) > ${limit}`)
    })
  }
  // highlight-end
}

User.init({
  // ...
})

module.exports = User
```

第一个方法 <i>numberOfNotes</i> 是<i>实例方法</i>，意思是可以在模型的实例上调用它：

```js
const jami = await User.findOne({ name: 'Jami Kousa'})
const cnt = await jami.number_of_notes()
console.log(`Jami has created ${cnt} notes`)
```

因此在实例方法内部，关键字 <i>this</i> 指向实例本身：

```js
async number_of_notes() {
  return (await this.getNotes()).length
}
```

第二个方法返回笔记数量至少为 <i>X</i>（由参数指定的数）的用户，它是<i>类方法</i>，即直接在模型上调用：

```js
const users = await User.with_notes(2)
console.log(JSON.stringify(users, null, 2))
users.forEach(u => {
  console.log(u.name)
})
```

#### 模型与迁移的重复问题

我们注意到，模型和迁移的代码非常重复。例如团队模型

```js
class Team extends Model {}

Team.init({
  id: {
    type: DataTypes.INTEGER,
    primaryKey: true,
    autoIncrement: true
  },
  name: {
    type: DataTypes.TEXT,
    allowNull: false,
    unique: true
  },
}, {
  sequelize,
  underscored: true,
  timestamps: false,
  modelName: 'team'
})

module.exports = Team
```

和迁移包含很多相同的代码

```js
const { DataTypes } = require('sequelize')

module.exports = {
  up: async ({ context: queryInterface }) => {
    await queryInterface.createTable('teams', {
      id: {
        type: DataTypes.INTEGER,
        primaryKey: true,
        autoIncrement: true
      },
      name: {
        type: DataTypes.TEXT,
        allowNull: false,
        unique: true
      },
    })
  },
  down: async ({ context: queryInterface }) => {
    await queryInterface.dropTable('teams')
  },
}
```

能不能优化代码，例如让模型导出迁移所需的共用部分？

然而问题在于，模型的定义可能随时间改变，例如 <i>name</i> 字段可能改名，或它的数据类型可能改变。迁移必须在任何时候都能从头到尾成功执行，如果迁移依赖模型具有特定内容，一个月或一年之后这一点可能已经不成立了。因此，尽管是「复制粘贴」，迁移代码仍应与模型代码完全分开。

一种办法是使用 Sequelize 的[命令行工具](https://sequelize.org/master/manual/migrations.html#creating-the-first-model--and-migration-)，它根据命令行给出的命令同时生成模型和迁移文件。例如，下面的命令会创建一个以 <i>name</i>、<i>username</i> 和 <i>admin</i> 为属性的 <i>User</i> 模型，以及管理数据库表创建的迁移：

```
npx sequelize-cli model:generate --name User --attributes name:string,username:string,admin:boolean
```

从命令行还可以执行回滚，即撤销迁移。遗憾的是命令行的文档并不完整，在本课程中我们决定模型和迁移都手工编写。这个决定也许明智，也许不明智。

<div class="tasks">

### 练习 13.24.

#### 练习 13.24.

压轴大戏：[第 4 部分快结束时](https://fullstackopen.com/en/part4/token_authentication#problems-of-token-based-authentication)提到过一个与 token 相关的严重问题：如果决定撤销某个用户对系统的访问权，该用户仍可能用手中持有的 token 使用系统。

通常的解决办法是在后端数据库中保存发给客户端的每个 token 的记录，并在每次请求时检查访问权是否仍然有效。这样，必要时可以立即作废 token。这种方案常称为<i>服务端会话</i>（server-side session）。

现在扩展系统，让失去访问权的用户无法执行任何需要登录的操作。

实现时你大概至少需要以下内容

- 用户表中的一个布尔列，表示用户是否被停用
  - 直接从数据库停用和启用用户就够了
- 一张存储活动会话的表
  - 用户登录时（即操作 _POST /api/login_）把会话存入该表
  - 用户执行需要登录的操作时，总要检查会话是否存在（以及是否有效）
- 一个让用户从系统「登出」的路由，也就是实际从数据库中删除活动会话，路由可以是例如 _DELETE /api/logout_

记住，需要登录的操作不能用「过期的 token」成功执行，即登出后使用同一个 token。

你也可以选择使用某个专门的 npm 库来处理会话。

本练习所需的数据库改动请用迁移完成。

### 提交练习与领取学分

本部分练习的提交方式和前面各部分一样，但与第 0 到第 7 部分不同，要提交到单独的[课程实例](https://studies.cs.helsinki.fi/stats/courses/fs-psql)。记住，必须完成全部练习才能通过本部分！

当你完成练习并想领取学分时，请通过练习提交系统告诉我们你已经完成了课程：

![提交记录](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/11/21.png)

**注意**：要让学分登记成功，需要先注册对应的课程部分，详见[这里](https://fullstackopen.com/en/part0/general_info#parts-and-completion)。

</div>
