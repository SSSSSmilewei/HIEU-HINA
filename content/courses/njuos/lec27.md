> 本页讲义由海纳协会依据蒋炎岩老师 2026 春季学期第 27 讲的官方幻灯片（jyywiki.cn，CC BY-NC 4.0）与 B 站课堂录播整理编纂成文；幻灯片为提纲，本页补全了讲解与例子，并非官方逐字稿。课程与实验题目版权归南京大学《操作系统》课程组所有，仅限本校非商业学习交流使用。

## 第 27 讲：数据库系统

### 27.1 从文件系统到数据库

文件系统已经解决了「把字节流持久地保存到块设备上」的问题：它在块设备上维护一个精心设计的数据结构，并支持崩溃后的恢复。但站在应用程序的立场，文件系统提供的只是一组「原始」的 API——文件（字节数组）与目录。我们总是通过应用程序访问文件：课件、作业文档、电影，本质上是应用程序自己定义的数据结构，这也解释了为什么应用程序的崩溃一致性同样重要。于是一个自然的问题出现了：有没有比「文件」更好的保存应用程序数据的方法？

软件是物理世界过程在信息世界中的投影，天生带有持久化数据的需求：学籍、订单、支付记录、维护日志……剥开各类应用的外壳，本质都是对持久化数据结构的增删改查（CRUD）。这一讲沿着「怎样把持久化做好」这个问题，从朴素的文件方案一路走到现代数据库系统。

### 27.2 两种朴素方案：目录树与持久化数据结构

最省事的做法是继续用文件，把应用数据组织成目录树。以教务系统为例，「Everything is a File」意味着下面这样一个目录结构，本身就已经是一个可用的数据库：

```text
ehall.nju.edu.cn/teacherJxrwApp/22020230/4
├── enrollment
│   ├── 231220001.md
│   └── ...
├── syllabus
│   ├── 1-intro.md
│   └── ...
└── textbook
    └── 1-ostep.md
```

- UNIX 世界中的工具（find、grep 等）都能直接用上，甚至可以用符号链接实现「引用」（例如 enroll/id 指向学生文件）；
- 数据即文本，天然对自动化工具与 AI Agent 友好——这是一个非常巨大的优势；
- 代价是崩溃一致性要小心实现（最好是 append-only），而且每次操作都要绕一圈文件系统 API，还有隐藏的读写放大，性能稍差。

更激进的做法是绕过文件系统的抽象，直接把数据结构放在文件（虚拟磁盘）上——就像 ELF、BMP 这些文件格式在磁盘上定义结构一样：

```c
struct superblock {
    struct student *s;
    struct course  *c;
};
struct student { char stuid[16]; /* ... */ };
struct course  { char cid[16];   /* ... */ };
```

于是「管理数据」就变成在这些结构上实现 CRUD（expel(s)、enroll(s, c)……）。甚至可以把整个数据结构 mmap 进内存、直接持久化指针：只要总是把结构映射到固定位置，并用一个专用的分配器从固定位置分配。但要小心：mmap 的内存不会自动写回，需要 msync(2)；而 msync 并不保证崩溃一致性，还需要额外的 fdatasync。

沿这条路再往前一步：在超级块里留一小段「日志区」，任何操作都先把全部副作用写进日志并落盘，然后才执行操作、清除日志——你顺手就实现了 write-ahead log。恭喜，你发明了「single-level store」操作系统；在持久化内存时代，这个想法很可能复活。

### 27.3 关系型数据库：Everything is a Table

对「真正好用的持久化」的需求可以总结成三条：好用（能处理几乎任意类型的数据结构，任何人都能上手）；性能（全校一起选课时系统不能崩，不能靠一把大锁保平安）；持久化与一致性（系统故障数据不能丢，数据结构要支持 multi-write——例如批量导入选课信息的 all-or-nothing）。同时满足这些需求的东西真的存在吗？

先反思我们是怎么实现数据结构的：我们的计算机是 pointer machine——实现数据结构甚至不需要「数组」：malloc 一块固定大小的内存，用指针把对象连起来，就能实现任意数据结构。离散数学告诉我们，整个计算机世界都是在二元关系上形式化的：

```c
struct node {
    char value[32];               // Record
    struct node *left, *right;    // Pointers
};
```

关系模型给出的答案出人意料地简单：一切皆表（Everything is a table）。每行是一个对象，对象之间用 id（键）互相引用；struct 就是表的一行；「对象和指针」的查询，用 JOIN 把键「配对」：

```text
SELECT Courses.Title
FROM Student
JOIN Takes_Course
    ON Student.ID = Takes_Course.ID         -- Key
JOIN Courses
    ON Takes_Course.ClassID = Courses.ClassID  -- Key
WHERE Student.Name LIKE '张%'
```

这就是 Codd 在论文《A relational model of data for large shared data banks》中提出的关系模型，他也因此获得 1981 年图灵奖。论文中的一句话可以当作数据库设计哲学的注脚：「Future users of large data banks must be protected from having to know how the data is organized in the machine.」——未来的数据银行用户，不需要知道数据在机器中如何组织。凡是面向最终用户的系统，兜兜转转，最后的设计理念常常都会回到这篇论文。

### 27.4 ACID：学过《操作系统》就很好理解

数据库系统对上述需求的回答浓缩为四个字母——ACID：

| 字母 | 名称 | 一句话解释 |
| --- | --- | --- |
| A | 原子性（Atomicity） | 事务里的所有写要么全部发生，要么全不发生 |
| C | 一致性（Consistency） | 事务把数据库从一个一致状态带到另一个一致状态 |
| I | 隔离性（Isolation） | 并发执行的效果等价于某种串行执行（可串行化） |
| D | 持久性（Durability） | 一旦提交，系统崩溃也不能让数据丢失 |

更重要的是，数据库支持任意长、允许混合任意计算的事务——这个特性太重要了：

```c
tx_begin();
if (user1.balance < m) tx_abort();  // SQL
user1.balance -= m;                 // SQL
user2.balance += m;                 // SQL
tx_commit();
```

学过《操作系统》，ACID 就一点也不神秘：并发控制做到极端，就是「一把大锁保平安」的串行执行，而数据库的性能远优于粗粒度加锁；崩溃恢复完全自动；把应用数据交给数据库等于一劳永逸——甚至在应用程序有 bug 的时候，都还能靠事务强行抢救。

关系数据库的底下是海量的实现优化：查询优化（语义等价的重写）、索引（B+ 树等数据结构）、缓存、分库分表、并发控制、读写分离……只要不是大到「国民级」的应用，数据库都能搞定。

### 27.5 数据库系统的实现：一个超级复杂的并发程序

从模型到实现，数据库系统正是这门课「持久化」知识的集大成。实现查询相当于实现编译优化——把用户写下的 SQL 重写成语义等价但更高效的形式。每一个 SQL 语句都在操作「磁盘上的数据结构」的一部分：Write(x)、Read(y)……就像文件系统一样，靠 write-ahead logging 保证崩溃一致性。

更困难的是并发控制。考虑这样两个事务：

```text
T_1: tx_begin(); x = 1; may_crash(); y = 2; tx_commit()
T_2: tx_begin(); y = 1; sleep(100000); x = 2; tx_commit()
```

因为事务可以执行任意代码，数据库只能「边执行边上锁」：两阶段锁（2PL）在访问对象前加锁，配合死锁检测，遇到死锁就回滚，提交时释放；MVCC 则把每次修改写成新的版本（copy-on-write），提交时合并、检测到冲突就回滚——相当于每次都开一个新的 git branch，commit 时向 main 合并。

磁盘上的数据结构同样全是学过的东西。B+ 树把有序的键组织在页大小的节点上，用极低的树高同时支持精确查找与范围扫描，是索引的教科书实现；LSM-Tree 把随机写转换为顺序写，先在内存攒批、再逐层合并（见 27.6）。无处不在的 SQLite 是这些技术的极好样本：一个基于文件、支持 SQL 的「数据结构」，被 Android、iOS、macOS、Chrome 广泛内嵌，零配置（发行版自带 libsqlite3.so），非常适合「年轻人的第一个应用」。

### 27.6 从 SQL 到 NoSQL、NewSQL 与向量数据库

「透明」的 SQL 在国民级应用面前就有些吃力了。聊天软件查最近十条会话，写出下面的查询是正确的，但压力全部给到了数据库引擎：

```text
SELECT *
FROM chat_records
WHERE (sender_id = @user_id1 AND receiver_id = @user_id2)
   OR (sender_id = @user_id2 AND receiver_id = @user_id1)
ORDER BY timestamp DESC
LIMIT 10
```

分库、分表、读写分离、索引、缓存、查询优化……数据库永远无法预知程序员会写出怎样的 query；提供了功能就等于提供了被滥用的可能，性能问题随之而来。这是任何「Systems」都无法避免的技术债，fork() 就是一个先例。

解决的办法是做减法：只支持一个「够用」但可以横向扩展（scale out）的子集——Key-Value store。应用全靠 key 管理数据（user:{uid}、user:{uid}:like_history 这类命名），value 可以是支持 append/pop/range 的 list；给 key 做哈希就能把负载均衡到多台机器上。关键的性能优化是 Everything is append-only：对存储设备（尤其是 SSD）而言，顺序写远比随机写友好；这个思路恰好对应了键值存储「最近写入的数据使用更频繁」的真实负载。

这条路线上的代表很多。Redis 把整个 key-value store 放进内存（支持 String、List、Set、Hash、Sorted Set、Stream 等结构，甚至支持 MULTI/WATCH/EXEC 事务），典型应用是高性能缓存；NoSQL 数据库提供 SQL 的一个子集——MongoDB（文档模型，value 是 Binary JSON）、Cassandra（列模型，CQL 依然是表——以此限制滥用）；NewSQL 干脆提供完整的 SQL：Google Spanner、TiDB、CockroachDB。

最后是 AI 应用带来的新基础设施：向量数据库。Embedding 模型把上下文映射为高维向量——距离越近、语义越近；向量数据库负责存储与检索这些向量，用近似最近邻（ANN）查找返回「最近」的文档。你会看到它与这门课的知识仍然同源：还是一个磁盘上的数据结构，只是查询换成了向量距离。

### 27.7 Takeaways

- 数据库系统是操作系统「持久化」问题的集大成者：并发控制（互斥与同步）、崩溃一致性（WAL）、磁盘数据结构（B+ 树、LSM-Tree）与 API 设计，全部用上了这门课的知识；
- ACID 中，原子性与持久性靠 WAL 与 fsync，隔离性靠 2PL 或 MVCC——都是课程讲过的机制在数据库里的化身；
- 关系模型的核心是「一切皆表」与「用键配对」，把数据组织从指针中解放出来；
- 当通用性成为负担时，做减法（key-value、append-only、LSM）是系统设计的一贯思路；
- M9 实验（libkvdb）会让你亲手写出 WAL 的最小形态。

### 27.8 阅读材料

- OSTEP「Crash Consistency: FSCK and Journaling」一章（与 WAL 同源）；
- CMU 15-445《Database Systems》（Andy Pavlo）——数据库系统实现最好的公开课之一；
- SQLite 官方文档：一个真实、可读的数据库实现；
- 本站 M9 实验页《[M9] 键值数据库 libkvdb》：把本讲的 WAL 写成代码。
