> 本页讲义由海纳协会依据蒋炎岩老师 2026 春季学期第 24 讲的官方幻灯片（jyywiki.cn，CC BY-NC 4.0）与 B 站课堂录播整理编纂成文；幻灯片为提纲，本页补全了讲解与例子，并非官方逐字稿。课程与实验题目版权归南京大学《操作系统》课程组所有，仅限本校非商业学习交流使用。

## 第 24 讲：文件系统 API（一）

### 24.1 从块设备到文件

上一讲把存储设备抽象成「按块随机访问的字节序列」，块设备的接口简单得出奇：read_block(id)、write_block(id, data)，剩下的复杂性由设备内部那台「计算机」（FTL 等）消化。既然如此，能不能让进程直接打开设备文件、自己管理这些字节？技术上没人拦着——open("/dev/mmcblk0p1", O_RDWR) 之后随便 lseek——但只要有两个进程这么做，盘上的数据结构就全乱套了。我们需要一个更高层的抽象，替所有进程「共同地」管理磁盘：文件系统。

交给用户的对象叫文件（file）：一个字节序列，加上一撮元数据，支持 read、write、lseek、ftruncate 等操作。这依然是 virtualization 的思路——内存被虚拟化成地址空间，磁盘被虚拟化成文件。数据结构的视角同样成立：既然能在 RAM 上实现 malloc、list、map，没道理不能在磁盘上实现任何抽象数据类型，区别只是访问粒度从字变成了块。但对人类来说，pid 已经是个很糟糕的抽象；如果文件再以一个裸数字 fid 的面目出现，系统就全乱套了。文件需要名字，名字需要组织——本讲讲的就是这套「人类使用的文件系统 API」。

### 24.2 文件描述符与 read/write/lseek

open(path, flags, mode) 的返回值是文件描述符 fd——进程内的小整数句柄，指向内核「打开的文件表」里的一个表项；表项里最重要的状态是 offset（当前读写位置）。read(fd, buf, n) 从 offset 处搬至多 n 字节并把 offset 前移，write 同理；读到文件末尾时 read 返回 0。lseek(fd, off, whence) 显式移动 offset：SEEK_SET 从文件头数、SEEK_CUR 从当前位置数、SEEK_END 从文件尾数，lseek(fd, 0, SEEK_END) 的返回值恰好就是文件大小；ftruncate(fd, len) 把文件截断或扩展到给定长度。

```c
int fd = open("hello.txt", O_RDWR | O_CREAT, 0644);
off_t size = lseek(fd, 0, SEEK_END);   // offset jumps to end-of-file
write(fd, "!", 1);                     // append one byte at the end
```

语义上最容易踩的坑：offset 属于「打开的文件表项」，不属于文件本身。fork 之后父子进程共享同一个表项——一个进程读到哪里，另一个进程就接着往下读，这对管道与重定向至关重要；而各自独立 open 同一个文件，则各有一份互不干扰的 offset。并发追加时要避免「两个进程互相覆盖对方刚写的字节」，请用 O_APPEND：每次 write 前，内核把 offset 原子地移到文件末尾。这些小规则合起来，就是「文件 = 可寻址字节序列」的完整读写语义。

### 24.3 目录树：组织文件的方法

管理文件的方法是建一座图书馆：把文件组织成层次索引结构（目录树），背后的原理是信息的局部性——相关的文件放在同一个目录里，路径就是在这棵树上的寻址方式。目录里还有两个特殊项：「.」指目录自身，「..」指父目录；以点开头的「隐藏文件」实际存在、API 也访问得到，只是 ls 这类工具默认不显示——这不是操作系统的行为，而是命令行工具约定俗成的偷懒。

系统里往往不止一个存储设备：每个设备、每个分区都是一棵目录树，操作系统首先要解决「怎么把它们放进世界」。mount 把块设备上的目录树「接」到某个目录上——`mount -t iso9660 /dev/cdrom /mnt/cdrom` 把光盘挂进来；util-linux 的 mount 命令读取设备上的超级块、识别文件系统类型，最终调用 mount 系统调用。要挂载的不是设备而是镜像文件 fs.img？先创建 loopback（回环）设备——驱动把「设备的读写」翻译成「文件的读写」。Windows 把同样的机制藏在 `\??\` 命名空间与盘符 `C:\` 背后，为用户隐藏了巨量的复杂性；而 Linux 发行版里各目录的摆放位置由 Filesystem Hierarchy Standard（FHS）约定——macOS 虽是 UNIX 血统的 BSD 内核，就不遵循 Linux 的 FHS。

目录树自身的「增删改查」也有一组 API：

```c
int mkdirat(int dirfd, const char *pathname, mode_t mode);
int unlinkat(int fd, const char *path, int flag);
ssize_t getdents64(int fd, void *dirp, size_t count);
```

getdents64 按批读出目录里的目录项，是「目录遍历」的地基：ls、find、fzf 以及 bash 的 `echo /etc/**/*` 都建立在它之上，C 标准库的 glob() 则把通配符模式翻译成一串路径。Globbing 也是 AI Agent 的「四大技能」（Read、Write、Grep、Glob）之一——加上 Bash 几乎可以完成全部运维工作；M2 实验里，我们正是靠遍历 /proc 目录把整棵进程树拼出来的。

### 24.4 链接：inode 与目录项

文件系统内部，每个文件有一个编号——UNIX 世界称之为 inode 编号（ls -i 可以看到）；目录本身则是一张「名字 → inode」的目录项表。名字与文件体是分离的，所以同一个文件完全可以被多个目录项引用：这就是硬链接。系统里同时存在 libc-2.26.so、libc-2.27.so 等多个版本的运行库，还要一个「当前版本的 libc」时，不需要第二份拷贝。

硬链接的规则：不能链接目录（否则树就成了图，遍历会出乱子）、不能跨文件系统（inode 编号只在单个文件系统内有意义）；也因此，「删除文件」的系统调用名叫 unlink——把一个目录项摘掉、引用计数减一，减到零才真正释放数据块。今天的系统调用家族统一用「万能」的 unlinkat，还能顺带删除空目录。

软（符号）链接走了另一条路：它本身就是一个文件，内容是「另一个文件的路径」——引用它时，操作系统转而去打开路径指向的文件。它几乎没有限制：可以跨文件系统、可以链接目录，类似「快捷方式」；但快捷方式比想象中复杂得多：目标被重命名、移动、换盘之后还能不能找到，全是边角情形——为了解决一个问题，带来了更多问题。符号链接可以拼出近乎任意的目录结构（包括环），操作系统都能正确解析——各种「Symlink Game」的玩法即源于此。

Nix 包管理器把它用到了极致：所有软件包的所有版本集中存进 /nix/store（路径由内容的哈希决定，完全可复现），再用符号链接「拼」出一个完全虚拟的环境，随时回滚、随地构建——`nix-shell -p python3 nodejs` 一句话就得到带 Python 和 Node 的环境。/nix/store 只增不减、符号链接提供随机读，「random read + append-only write = 任意数据结构」再次应验——这正是持久化数据结构的模样；对比 apt 这类就地修改的包管理器，Nix 可以随时回到任何一个历史世代。

两种链接的对比：

| | 硬链接 | 软（符号）链接 |
| --- | --- | --- |
| 本质 | 同一个 inode 的多个目录项 | 内容是另一文件路径的文件 |
| 跨文件系统 | 不能 | 能 |
| 链接目录 | 不能 | 能 |
| 删除「原文件」后 | 还有链接在，数据就还在 | 目标没了，成为悬空链接 |

### 24.5 文件的元数据

文件不只是一个字节序列，还带着自己的「个性」——元数据。ls -l 的一行输出就能看到大部分：

```text
$ ls -l example.txt
-rw-r--r-- 1 alice staff 1024 Mar 10 12:34 example.txt
mode       links owner group size modified      name
```

- 首字符是类型：d 目录、l 链接、p 管道、c 字符设备、b 块设备；其后是三组 rwx 权限位（user、group、other），例如 0o755 对应 rwxr-xr-x；Links 列是硬链接计数（目录的链接数里还包含它的「.」与子目录的「..」）；再往后是属主、属组、大小与修改时间。
- Extended Attributes（xattr）给每个文件挂一个任意的 key-value 字典，例如 macOS 用它记录每个互联网下载文件的来源 URL。它「好用不火」：作为后来追加的特性，并非所有文件系统都支持，兼容性也差——cp 要加 --preserve=xattr 才会保留这些属性。
- Access Control List（ACL）提供比 user/group/other 更精细的访问控制：setfacl 与 getfacl 管理，格式形如 u:jyy:rw。想实现「飞书文档」式的细粒度分享，ACL 就是现成的机制；即便暂时用不上，知道 fine-grained access control 是可以做到的，需要时就能启发 AI 想到它。

### 24.6 Takeaways

- 文件 = 字节序列 + 元数据，目录 = 名字到文件的映射；「对象 + API」的视角从进程延伸到了存储；
- offset 属于打开文件表项：read/write 推进它，lseek 移动它，O_APPEND 让并发追加变得安全；
- mount 把多棵目录树拼成一个世界；getdents 是目录遍历与 globbing 的地基；
- 目录项与 inode 分离，硬链接与符号链接各有边界，Nix 用它们「伪造」出整个环境；
- 元数据（mode、xattr、ACL）让字节序列带上「个性」，也为未来的应用留好了接口。

### 24.7 阅读材料

- OSTEP 第 37 章 Files and Directories；
- OSTEP 第 53 章 Intro Security、第 54 章 Authentication（不在考试范围）；
- OSTEP 第 55 章 Access Control。
