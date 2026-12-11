> 本页上半部分为英文原文、下半部分为中文翻译，或按你的语言设置只显示其一。英文原文来自 UC Berkeley CS161 官方教材 Computer Security（textbook.cs161.org，David Wagner、Nicholas Weaver、Peyrin Kao 等，CC BY-SA 4.0 署名—相同方式共享），由生成脚本自官方源仓库汇编，未作改写；中文翻译由海纳协会借助机器翻译批量完成、经抽查修订，是非官方译文，如有出入以英文原文为准。本站内容仅供本校师生内部非商业学习交流使用，不得对外转载。

# 17. SQL 注入

## 17.1. 代码注入

SQL 注入是更广泛的一类称为代码注入的攻击的特例。

例如，考虑一个计算器网站，它接受用户输入，并在服务器后端调用 Python 中的 `eval` 来执行计算。例如，如果用户在网站中输入 <code class="red">2+3</code>，服务器将运行 <code>eval('<span style="color:red">2+3</span>')</code> 并将结果返回给用户。

如果 Web 服务器不仔细检查用户输入，攻击者就可以提供如下恶意输入

<p style="text-align: center">
  <code class="red">2+3"); os.system("rm -rf /</code>
</p>

当 Web 服务器将其插入 `eval` 函数时，结果如下

<p style="text-align: center">
  <code>eval("<span style="color:red">2+3"); os.system("rm *.*</span>")</code>
</p>

如果被解释为代码，这条语句会导致 Web 服务器删除其所有文件！

这些攻击背后的总体思路是，Web 服务器会将用户输入作为其运行代码的一部分。如果输入没有被正确检查，攻击者就可能构造一种特殊输入，导致服务器上运行非预期的代码。

## 17.2. SQL 注入示例

许多现代 Web 服务器使用 SQL 数据库来存储用户登录信息或上传文件等信息。这些服务器通常允许用户通过 HTTP 请求与数据库交互。

例如，考虑一个网站，它存储了一个名为 `evals` 的课程评价 SQL 表：

| `id` | `course` | `rating` |
| ---- | -------- | -------- |
| 1    | cs61a    | 4.5      |
| 2    | cs61b    | 4.4      |
| 3    | cs161    | 5.0      |

用户可以通过 URL 发起 HTTP GET 请求来获取课程评分：

<p style="text-align: center">
  <code>
    http://www.berkeley.edu/evals?course=<span style="color:red"
    >cs61a</span>
  </code>
</p>

为了处理此请求，服务器执行一条 SQL 查询，以查找与用户所请求课程对应的评分：

<p style="text-align: center">
  <code>
    SELECT rating FROM evals WHERE course = '<span style="color:red"
    >cs61a</span>'
  </code>
</p>

就像代码注入示例一样，如果服务器没有正确检查用户输入，攻击者就可以构造特殊输入，使任意 SQL 代码得以执行。考虑以下恶意输入：

<p style="text-align: center">
  <code class="red">
    garbage'; SELECT password FROM passwords WHERE username = 'admin
  </code>
</p>

当 Web 服务器将其插入 SQL 查询时，生成的查询如下所示

<p style="text-align: center">
  <code>
    SELECT rating FROM evals WHERE course = '<span style="color:red"
    >garbage'; SELECT * FROM passwords WHERE username = 'admin</span>'
  </code>
</p>

如果将其解释为代码，这会使查询返回 `admin` 用户的密码！

## 17.3. SQL 注入策略

编写一个能创建语法有效的 SQL 查询的恶意输入可能很棘手。让我们分解上一个示例中恶意输入的每个部分：

- `garbage` 是提供给预期查询的垃圾输入，使其不返回任何内容。
- `'` 关闭预期查询中的起始引号。如果没有这个关闭引号，我们查询的其余部分将被视为字符串，而不是 SQL 代码。
- `;` 结束预期 SQL 查询，并让我们开始一个新的 SQL 查询。
- `SELECT password FROM passwords WHERE username = 'admin` 是我们想要执行的恶意 SQL 查询。注意，我们没有为 `'admin` 添加关闭引号，因为预期 SQL 查询会自动在我们的输入末尾添加一个关闭引号。

考虑另一个存在漏洞的 SQL 查询。这一次，我们有一个 `users` 表，其中包含每个用户的 `username` 和 `password`。

当 Web 服务器收到登录请求时，它会通过插入请求中的用户名和密码来创建 SQL 查询。例如，如果你使用用户名 `alice` 和密码 `password123` 发起登录请求，生成的 SQL 查询将是

<p style="text-align: center">
  <code>
    SELECT username FROM users WHERE username = '<span style="color:red"
    >alice</span>' AND password = '<span style="color:red">password123</span>'
  </code>
</p>

如果查询返回超过 0 行，服务器就会登记一次成功登录。

假设我们想登录服务器，但我们没有账户，也不知道任何人的用户名。我们如何使用 SQL 注入实现这一点？

首先，在用户名字段中，我们应该添加一个虚拟用户名和一个引号，以结束原始查询中的起始引号：

<p style="text-align: center">
  <code>
    SELECT username FROM users WHERE username =
    '<span style="color:red">alice'</span>' AND password =
    '<span style="color:red">password123</span>'
  </code>
</p>

接下来，我们需要添加一些 SQL 语法，使这个查询返回多于 0 行（因为我们不知道 `alice` 是否是有效的用户名）。强制 SQL 查询始终返回一些内容的一个技巧是添加一些始终求值为真的逻辑，例如 `OR 1=1`：

<p style="text-align: center">
  <code>
    SELECT username FROM users WHERE username =
    '<span style="color:red">alice' OR 1=1</span>' AND password =
    '<span style="color:red">_____</span>'
  </code>
</p>

接下来，我们必须添加一些 SQL，使查询的其余部分不会抛出语法错误。一种做法是添加一个分号（结束前一个查询），并编写一个与剩余 SQL 匹配的虚拟查询：

<p style="text-align: center">
  <code>
    SELECT username FROM users WHERE username =
    '<span style="color:red"
      >alice' OR 1=1; SELECT username FROM users WHERE username = 'alice</span
    >' AND password = '<span style="color:red">_____</span>'
  </code>
</p>

第二个查询可能不会返回任何内容，但第一个查询会返回非零数量的条目，这让我们能够执行登录。最后一步是添加一些垃圾内容作为密码：

<p style="text-align: center">
  <code>
    SELECT username FROM users WHERE username =
    '<span style="color:red"
      >alice' OR 1=1; SELECT username FROM users WHERE username = 'alice</span
    >' AND password = '<span style="color:red">garbage</span>'
  </code>
</p>

因此，我们的恶意用户名和密码应该是

<p style="text-align: center">
  <span style="display: inline-block; text-align: left">
    username =
    <code class="red">
      alice' OR 1=1; SELECT username FROM users WHERE username = 'alice
    </code>
    <br />
    password = <code class="red">garbage</code>
  </span>
</p>

另一种让 SQL 注入更容易的技巧是 `--` 语法，它在 SQL 中开始一个注释。这会告诉 SQL 将查询的其余部分作为注释忽略。

在前面的示例中，我们可以改为开始一个注释，以忽略查询中我们不想执行的部分：

<p style="text-align: center">
  <code>
    SELECT username FROM users WHERE username =
    '<span style="color:red">alice' OR 1=1--</span
    ><span style="opacity: 0.5"
      >' AND password = '<span style="color:red">garbage</span>'</span
    >
  </code>
</p>

因此，另一个恶意用户名和密码是

<p style="text-align: center">
  <span style="display: inline-block; text-align: left">
    username = <code class="red">alice' OR 1=1--</code>
    <br />
    password = <code class="red">garbage</code>
  </span>
</p>

_进一步阅读：_ [SQL Injection Attacks by Example](http://www.unixwiz.net/techtips/sql-injection.html)

## 17.4. 防御：转义输入

防御 SQL 注入的一种方法是转义任何可能被用于攻击的潜在输入。转义一个字符意味着你告诉 SQL 将该字符视为字符串的一部分，而不是实际的 SQL 语法。

例如，引号 `"` 在 SQL 中用于表示字符串的结束。然而，转义后的引号 `\"` 在 SQL 中被视为字面引号字符，并且不会导致当前字符串结束。

通过正确地将字符替换为其转义版本，诸如我们一直在构造的那些恶意输入将被视为字符串，SQL 解析器不会尝试将它们作为实际的 SQL 命令运行。

例如，在前面的漏洞利用中，如果服务器将引号 `"` 和短横线 `-` 的所有实例替换为转义版本，SQL 解析器将看到

<p style="text-align: center">
  <code>
    SELECT username FROM users WHERE username =
    '<span style="color:red">alice\' OR 1=1\-\-</span>' AND password =
    '<span style="color:red">garbage</span>'
  </code>
</p>

转义后的引号不会导致 `username` 字符串结束，转义后的短横线也不会导致创建注释。解析器将尝试查找用户名为 `alice" OR 1=1--` 的人，但什么也找不到。

然而，我们必须小心处理转义。如果攻击者输入一个反斜杠后跟一个引号 `\"`，转义器可能会“转义转义符”，并将输入 `\\"` 交给 SQL 解析器。解析器会将两个反斜杠 `\\` 视为一个转义后的反斜杠，而引号不会被转义！

这里的关键要点是，构建一个好的转义器可能很棘手，并且有许多边缘情况需要考虑。几乎没有任何情况需要你尝试自己构建转义器；几乎每种编程语言的 SQL 库中都存在安全的 SQL 转义器。然而，如果你使用原始用户输入运行 SQL 语句，转义器通常是一种无效的解决方案，因为你需要确保每次调用都正确转义。一个更健壮的解决方案是使用参数化 SQL。

## 17.5. 防御：参数化 SQL/预编译语句

防御 SQL 注入的更好方法是使用参数化 SQL 或预编译语句。这类 SQL 会先编译查询，然后在查询已被 SQL 解析器解释之后才插入用户输入。由于用户输入是在查询编译和解释之后添加的，攻击者输入绝不可能被当作 SQL 代码处理。参数化 SQL 能防止所有 SQL 注入攻击，因此是防御 SQL 注入的最佳方式！

在大多数 SQL 库中，参数化 SQL 与不安全的非参数化 SQL 作为两个不同的 API 函数提供。你可以通过搜索每一个数据库查询，并将每个 API 调用替换为对参数化 SQL API 函数的调用来确保已消除代码中 _所有_ 潜在的 SQL 漏洞。

参数化 SQL 的最大问题是兼容性。SQL 是一种（基本上）通用的语言，因此为 MySQL 编写的 SQL 可以在 Postgres 或商业数据库上运行。参数化 SQL 需要底层数据库的支持（因为处理本身发生在数据库端），并且没有表达参数化 SQL 的通用标准。大多数 SQL 库会为你处理转换，但改用预编译语句可能会使在数据库之间切换变得更加困难。

在实践中，大多数现代 SQL 库都支持参数化 SQL 和预编译语句。如果你使用的库不支持参数化 SQL，最好换用另一个 SQL 库。

_延伸阅读：_ [OWASP SQL 注入速查表](https://owasp.org/www-community/attacks/SQL_Injection)

## 历年考题

这里我们整理了一份涵盖 SQL 注入的历年考题列表。

- [2024 年春季期末第 7 题：可疑的 SQL](https://assets.cs161.org/exams/sp24/sp24final.pdf#page=13)
- [2023 年秋季期末第 8 题：文字游戏](https://assets.cs161.org/exams/fa23/fa23final.pdf#page=16)
- [2023 年夏季期末第 7 题：Barbenheimer](https://assets.cs161.org/exams/su23/su23final.pdf#page=11)
- [2023 年春季期末第 7 题：Botgram](https://assets.cs161.org/exams/sp23/sp23final.pdf#page=12)
