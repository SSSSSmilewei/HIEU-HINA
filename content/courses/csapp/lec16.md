> 本讲义由海纳协会依据 CMU 15-213/18-213 Fall 2015 官方幻灯片与《深入理解计算机系统（Computer Systems: A Programmer's Perspective，第 3 版）》自编，用于站内双语教学；概念与例题版权归原课程组与教材作者所有，仅限本校非商业学习交流使用。

## 第 16 讲：系统级 I/O

前面几讲一直在进程内部打转：指令如何被表示与执行、程序如何被编译链接、进程如何被创建与调度。本讲把视线移到进程的边界上，讨论任何程序都无法回避的一件事——输入/输出（Input/Output，I/O）。在 Unix 的设计中，I/O 不是一堆互不相干的接口，而是被统一收纳在「文件」这一个抽象之下，这就是著名的「一切皆文件」哲学。本讲从文件抽象与文件描述符讲起，依次覆盖 open/close、read/write 的返回值语义与短计数、健壮的 Rio 读写包、文件元数据与目录、dup2 与重定向，最后把 C 标准库的标准 I/O 放回同一张地图，讲清两层缓冲如何相互作用、什么样的场景该用哪一套接口。本讲也是后面网络编程两讲与各次实验的共同地基。

### 一切皆文件：Unix I/O 的统一模型

一个 Unix 文件就是一个字节序列，仅此而已：文件本身没有记录、没有类型、没有内部结构，所有结构都是应用程序之间自行约定并维护的。要访问第 $k$ 个字节，就给出偏移量 $k$；`ls -l` 显示的文件大小，数的正是这个字节序列的长度。内核也不区分「文本文件」与「二进制文件」——这只是一种习惯说法：前者指内容只含 ASCII 或 Unicode 字符、按换行符（0xa）分行的普通文件，后者指其余一切；对内核而言两者完全等价。与之配套的一条约定是行结束符：Linux 与现代 macOS 用单个换行符 `\n`，Windows 与互联网文本协议用回车加换行 `\r\n`，跨平台程序必须自己换算。

「一切皆文件」的真正含义在设备层：磁盘上的普通文件只是众多「文件」中的一种，同样的「打开—读写—关闭」接口同样适用于目录、网络套接字（socket）、管道（pipe）乃至终端和内核虚拟设备。I/O 的操作序列对所有文件类型都一样：先 open 得到一个文件描述符，再 read/write 若干字节，最后 close；对程序而言，读写套接字与读写普通文件的代码长得一模一样，差别只在打开的方式。常见的文件类型有：

- 普通文件（regular file）：磁盘上的字节序列，文本与二进制都算。
- 目录（directory）：内容为「文件名 → 文件」链接表的特殊文件；每个目录至少包含指向自身的 `.` 与指向父目录的 `..` 两个链接，目录因此组成以根目录 `/` 为根的树。
- 套接字（socket）：进程间或跨网络双向通信的端点，是后面网络编程两讲的主角。
- 管道（pipe）：有名字或匿名的单向数据通道，shell 里 `a | b` 的竖线就是它。
- 设备文件（device file）：终端、磁盘等硬件在文件系统里的化身，例如 `/dev/tty`。

Linux 还把「一切皆文件」推进到了 `/proc`、`/sys` 这样的伪文件系统：它们不占磁盘空间，却在普通文件名之下实时暴露进程与内核的状态，例如 `/proc/self/maps` 就是读它的那个进程自己的内存映射表——后面实验的排查工具会反复用到它们。

### 文件描述符：进程的 I/O 门牌号

打开一个文件后，内核给进程返回一个小的非负整数，称为文件描述符（file descriptor，fd）。此后对该文件的一切操作都用这个整数指称；内核在进程自己的描述符表（descriptor table）里把每个 fd 与一个具体的打开文件关联起来。描述符是进程私有的：两个进程中的 fd 5 完全可能指向不同的文件。描述符表有上限（Linux 默认常为 1024，可用 `ulimit -n` 查看），所以长期运行的程序必须记得及时 close。

每个 Unix 进程启动时都带着三个已经打开的描述符，它们连接的通常是终端：

| 描述符 | C 标准流 | 习惯称呼 |
|---|---|---|
| 0 | stdin | 标准输入 |
| 1 | stdout | 标准输出 |
| 2 | stderr | 标准错误 |

因为 0、1、2 被标准输入（standard input）、标准输出（standard output）、标准错误（standard error）三个流占用，进程自己打开的第一个新文件通常拿到描述符 3。此后内核总是返回当前可用的最小描述符号。这条「最小可用」规则看似琐碎，却是 shell 重定向得以工作的前提之一——后面讲 dup2 时会看到它如何派上用场。

### 打开与关闭：open 与 close

系统调用 open 打开（必要时创建）一个文件并返回其描述符，失败时返回 -1。参数 mode 只在创建新文件时用于设定权限位，权限按「属主-组-其他人」三组、每组读写执行三位书写：0644 表示属主可读可写、组内与其他用户只读。实际落盘的权限还要先与进程的 umask 相与：例如请求 0666、umask 为 0022 时，最终权限是 0644。典型的打开方式：

```c
int fd;

/* Open an existing file for reading */
fd = open("foo.txt", O_RDONLY);

/* Open an existing file for appending */
fd = open("foo.txt", O_WRONLY | O_APPEND);

/* Create a new file; 0644 = rw-r--r-- */
fd = open("new.txt", O_WRONLY | O_CREAT | O_TRUNC, 0644);
```

open 的 flags 用按位或组合，常用的有下面六个：

| 标志 | 含义 |
|---|---|
| O_RDONLY | 只读打开 |
| O_WRONLY | 只写打开 |
| O_RDWR | 可读可写打开 |
| O_CREAT | 文件不存在则创建（此时需给 mode） |
| O_TRUNC | 打开时把已有文件长度截断为 0 |
| O_APPEND | 每次写之前把文件位置原子地移到末尾 |

前三个访问方式标志互斥，其余为修饰位。O_CREAT 与 O_TRUNC 一起常用于「新建或清空」；创建必须独占的新文件时再加上 O_EXCL，若文件已存在则 open 直接失败，可避开「先检查再创建」两步之间的竞态。O_APPEND 则不只是「移到末尾再写」的便利写法：它让「移动文件位置 + 写入」在内核中作为一次原子操作执行，多个进程并发向同一个日志文件追加时才不会互相覆盖。

close 关闭一个打开的文件并释放描述符；进程退出时内核会自动关闭它仍开着的所有文件。即便如此，长期运行的程序仍应显式 close：描述符是有限资源，只开不关的程序终有一天会在 open 上报 EMFILE（描述符表满）。和所有系统调用一样，close 的返回值也该检查。还有一条在多线程程序里尤其要紧的纪律：绝不能关闭一个已经关闭的描述符——「重复关闭」可能恰好关掉别的线程复用该编号新打开的文件，这类错误极难排查。

出错处理也有固定句式，贯穿官方所有示例代码：检查返回值，失败时 perror("open") 打印一句「系统调用名 + errno 译文」（如 open: No such file or directory），再 exit(1) 退出；需要自己组织日志的库代码则改用 strerror(errno) 取回错误串。三行虽小，却保证任何一步失败都不会被无声吞掉。

### 读与写：read 与 write

读文件把字节从内核复制到用户缓冲区，写文件把用户缓冲区的字节复制进内核，方向相反、其余对称。每个打开的文件都带着一个文件位置（file position）：read/write 按它定位起点，并按实际传输的字节数自动前进。两者的原型是：

```c
#include <unistd.h>

ssize_t read(int fd, void *buf, size_t count);
ssize_t write(int fd, const void *buf, size_t count);
```

返回值的语义必须逐个记牢：-1 表示出错，原因放在全局变量 errno 里（如 EBADF：描述符不合法，或不是为读打开的）；0 在 read 里表示已经到达文件末尾（end of file，EOF）——注意 0 不是错误；正值表示实际传输的字节数，write 的正值同样可能小于请求的字节数。汇总成一张表：

| read 的返回值 | 含义 |
|---|---|
| -1 | 出错，errno 指明原因 |
| 0 | 读到文件末尾（EOF） |
| 0 < n < count | 短计数（short count） |
| 等于 count | 缓冲区被填满 |

短计数不是错误，而是 I/O 的常态。请求读 512 字节却只读到 100 字节，可能因为：读到中途碰上了 EOF，文件里本来就只剩这么多；或者数据来自「有多少给多少」的流式来源——网络套接字、管道、终端，内核缓冲区里眼下只有这么多字节可给，比如终端上每按一次回车才产生一行。教材把规律总结为：短计数可能发生在「读时遇 EOF、从终端读文本行、读写网络套接字」这三种情形；相对地，读磁盘文件除了 EOF 不会短读，写磁盘文件也不会短写。

还有一条常见误解值得在此澄清：EOF 并不是写在文件末尾的某个字符，也不存在「EOF 标记」这种东西——它是「read 返回 0」这一事件在库层面的抽象；标准 I/O 的 fgets 返回 NULL、getline 返回 -1，都是从那个 0 翻译过来的。判断文件是否读完，唯一可靠的依据就是返回值本身。

write 同样可能短写（例如套接字对端此刻只收得下这么多）。于是任何想把「请求的字节数」真正搬完的程序都必须循环：按每次调用的实际返回值推进指针、递减剩余量，直到搬完、EOF 或出错。「必须循环」不是锦上添花的健壮性，而是语义要求——下一节的 Rio 包把它工程化。

给「必须循环」配一个小算例。要从套接字读一段共 912 字节的数据，缓冲区 512 字节：第一轮 read 请求 512、返回 512，缓冲区装满；第二轮请求 512、只返回 400——短计数，因为对端只剩这么多；第三轮返回 0，宣告 EOF。三次合计恰好 912 字节。若第二轮把 400 当成错误丢弃，或当成「对端少发了」直接停手，数据就缺了一角。循环写法把三种返回值各归其位，不多不少。顺带记住官方口径：rio_readn 只有在撞上 EOF 时才可能短读——所以它只该用在「你已经知道该读多少字节」的场合。

### 健壮读写：Rio 包

CSAPP 提供的 Rio（Robust I/O）包把「必须循环」封装成两组函数：rio_readn、rio_writen 处理无缓冲的定长传输；rio_readlineb、rio_readnb 提供带内部缓冲的按行、按块读取。除非遇到 EOF 或错误，它们保证把 n 个字节完整搬完，调用者再也不会看到短计数。rio_readnb 从带缓冲的流里读最多 n 字节，适合与 rio_readlineb 在同一描述符上交替使用——但别再和 rio_readn 混用，两套机制各有各的账。

```c
#include "csapp.h"

ssize_t rio_readn(int fd, void *usrbuf, size_t n);
ssize_t rio_writen(int fd, void *usrbuf, size_t n);
/* Return: number of bytes transferred if OK,
   0 on EOF (rio_readn only), -1 on error */
```

rio_readn 没有任何魔法，它的实现就是一个忠实的循环：反复调用底层 read，凑够 n 字节为止；中途 EOF 则带着已读字节数返回，出错返回 -1。

```c
ssize_t rio_readn(int fd, void *usrbuf, size_t n)
{
    size_t nleft = n;
    ssize_t nread;
    char *bufp = usrbuf;

    while (nleft > 0) {
        if ((nread = read(fd, bufp, nleft)) < 0)
            return -1;              /* errno set by read() */
        if (nread == 0)
            break;                  /* EOF */
        nleft -= nread;
        bufp += nread;
    }
    return (n - nleft);            /* total bytes read */
}
```

用套接字举一个反例就能看懂为什么必须循环：协议约定对方先发一个 100 字节的头部，你 read 请求 100 字节；对端分两次各发 50 字节，第一次 read 只拿到 50 就返回了。若程序不循环、把「读到的」当成「全部」去解析，协议立刻错位。rio_writen 同理循环 write。两者都允许在同一描述符上交替调用。

rio_readlineb 提供的是另一个能力：按行读取——读入直到换行符（或读满 maxlen-1 字节、遇到 EOF）为止，末尾补 `'\0'`，可直接当 C 字符串用。它内部为每个描述符维护一个私有的读缓冲区（rio_t 结构体里的 rio_fd、rio_cnt、rio_bufptr、rio_buf）：先从内核整块读进缓冲，再逐字节交给调用者。这样一行多段的逐字节小读不会次次陷入内核（一次系统调用上万周期），效率与方便兼得。后面网络编程两讲将以它为主力接口。

```c
#include "csapp.h"

void rio_readinitb(rio_t *rp, int fd);

ssize_t rio_readlineb(rio_t *rp, void *usrbuf, size_t maxlen);
ssize_t rio_readnb(rio_t *rp, void *usrbuf, size_t n);
/* Return: number of bytes read if OK, 0 on EOF, -1 on error */
```

官方 cpfile 例把这几个函数串成了一个完整的程序：把标准输入逐行复制到标准输出。

```c
#include "csapp.h"

int main(int argc, char **argv)
{
    int n;
    rio_t rio;
    char buf[MAXLINE];

    rio_readinitb(&rio, STDIN_FILENO);
    while ((n = rio_readlineb(&rio, buf, MAXLINE)) != 0)
        rio_writen(STDOUT_FILENO, buf, n);
    exit(0);
}
```

两处细节值得看：写回用 rio_writen 而不是裸 write，把可能出现的短写也一并料理了；循环以「返回 0」为终止条件，恰好利用了「0 即 EOF」这条语义。这个「读一行、回一行」的骨架，正是网络编程里处理请求-响应的雏形。

### 文件元数据：stat 与 fstat

文件除了内容，还有「关于文件的数据」——元数据（metadata）：设备号、inode 号、类型与权限、链接数、属主、大小、各时间戳。应用通过 stat（按路径）或 fstat（按描述符）把元数据填进 struct stat：

```c
struct stat {
    dev_t     st_dev;      /* Device */
    ino_t     st_ino;      /* inode */
    mode_t    st_mode;     /* Protection and file type */
    nlink_t   st_nlink;    /* Number of hard links */
    uid_t     st_uid;      /* User ID of owner */
    gid_t     st_gid;      /* Group ID of owner */
    off_t     st_size;     /* Total size, in bytes */
    blksize_t st_blksize;  /* Block size for filesystem I/O */
    blkcnt_t  st_blocks;   /* Number of blocks allocated */
    time_t    st_atime;    /* Time of last access */
    time_t    st_mtime;    /* Time of last modification */
    time_t    st_ctime;    /* Time of last change */
};
```

其中 st_ino 是文件的 inode 号——同一文件系统内标识文件的唯一编号，两个硬链接共享同一个 inode。最常用的是 st_mode 与 st_size。st_mode 是一组位：低 9 位是「属主/组/其他人」各自的读写执行权限，更高的几位编码文件类型。判断类型不必手工拆位，用一组宏；权限则常用位与测试：

```c
S_ISREG(m)    /* is this a regular file? */
S_ISDIR(m)    /* directory? */
S_ISSOCK(m)   /* socket? */
```

官方 statcheck 例的骨架展示了套路：先用 S_ISREG/S_ISDIR 判断类型，再用 `st_mode & S_IRUSR` 判断属主是否可读，即可打印「type: regular, read: yes」这样的结论。文件大小 st_size 则是网络编程里「先 stat 求大小、再按块发送文件」的标准做法。顺带一提：st_blocks 乘 512 才是磁盘上的真实占用量，稀疏文件的 st_size 可以很大而 st_blocks 很小。第 8 讲讲过进程的凭证（uid/gid），内核正是拿它与这 9 个权限位核对每次 open 的合法性。

### 读取目录：opendir 与 readdir

目录不能像普通文件那样 open 之后 read，只能用专门的 opendir/readdir 家族遍历：opendir 打开目录返回 `DIR *`，readdir 每次返回一个指向 dirent 结构的指针，其中 d_name 是文件名；读完返回 NULL。路径分绝对路径（从 `/` 出发）与相对路径（从进程的当前工作目录出发），内核为每个进程记住自己的当前工作目录。

```c
#include <dirent.h>

DIR *dp;
struct dirent *ent;

dp = opendir(".");
while ((ent = readdir(dp)) != NULL)
    printf("Found file: %s\n", ent->d_name);
closedir(dp);
```

两点提醒：readdir 返回的条目顺序未定义，且遍历期间其他进程可能增删文件；需要稳定列表的程序应先把名字收集齐再处理。另外每个目录自身至少有两个链接（`.` 与 `..`），再加上父目录里指向它的链接，因此目录的 st_nlink 至少为 2——这也是删除目录要用专门的 rmdir 的原因：它比普通文件多一层链接账目要收。

### 重定向：dup2 与 shell 的原理

shell 里最寻常的一句 `linux> ls > foo.txt`，内核里发生了什么？shell 先 fork 出子进程；子进程在 exec 之前，先把标准输出（描述符 1）改接到 foo.txt 上；随后 exec 换入 ls 的代码，而 ls 对发生在自己身后的调包毫不知情——它只是老老实实往「描述符 1」写。完成改接的系统调用是 dup2：

```c
#include <unistd.h>

int dup2(int oldfd, int newfd);
/* Copy oldfd onto newfd (closing newfd's old target first).
   Returns newfd on success, -1 on error. */
```

dup2(oldfd, newfd) 把描述符表的第 oldfd 项复制到第 newfd 项：若 newfd 原本开着，先关闭其旧目标；此后两个描述符指向同一个打开文件表项、共享文件位置。配合「最小可用」规则看：open 先后拿到 fd 3 与 fd 4，close(fd3) 之后再 open 会复用编号 3——所以重定向代码的固定节奏是 open、dup2(fd, 1)、close(fd)，一气呵成：

```c
pid_t pid;
int fd;

if ((pid = fork()) == 0) {              /* child */
    fd = open("out.txt", O_WRONLY | O_CREAT | O_TRUNC, 0644);
    dup2(fd, STDOUT_FILENO);             /* fd becomes stdout */
    close(fd);                           /* one reference is enough */
    execve("/bin/ls", argv, environ);
    exit(1);                             /* only if execve fails */
}
waitpid(pid, NULL, 0);                   /* parent reaps the child */
```

execve 替换代码但不替换描述符表（除非描述符带 FD_CLOEXEC 标志），子进程里的 ls 因此继承了一切改接结果——重定向对应用程序完全透明。shell 的 `2>&1` 同样是 dup2 的直接应用：把描述符 2 改接到描述符 1 当前的目标上，书写顺序决定结果——`> file 2>&1` 把两个流都指到文件，`2>&1 > file` 则仍把错误留在终端。管道 `a | b` 同理：父进程先建好管道拿到两个描述符，fork 后把 a 的描述符 1、b 的描述符 0 分别 dup2 到管道两端。掌握了 dup2，你就掌握了 shell 的全部「魔法」。

### 两层缓冲：标准 I/O 与系统级 I/O

C 标准库在系统调用之上又包了一层：标准 I/O 库是 libc 里一组更高层的现成函数（K&R 附录 B 有完整清单），常用的有：

- fopen/fclose：打开与关闭流。
- fread/fwrite：按字节块读写。
- fgets/fputs：按文本行读写。
- fscanf/fprintf：格式化读写。
- fflush/fseek：冲刷缓冲、调整流位置。

这层库把打开的文件建模为流（stream），类型是 `FILE *`，内部替你维护一块应用级缓冲。缓冲有三种策略：全缓冲（缓冲写满才冲刷）、行缓冲（见到换行就冲刷，连终端的 stdout 常是行缓冲）、不缓冲（stderr 默认不缓冲，保证错误第一时间可见）。需要时可用 setvbuf 调整流的缓冲策略与缓冲区大小，但绝大多数程序用默认即可。重要的是：stdout 的缓冲策略取决于它连在哪里——连终端时行缓冲，重定向到文件时全缓冲。同一行 printf 代码，行为可以不同。

不必尽信课本，这层缓冲自己就能看见。官方演示把五个只打印一个字母的 printf 拼成 hello，再用 strace 跟踪程序发出的系统调用：直到 fflush 之前，进程没有为任何单个字母进过内核，攒齐六个字节后只有一次 write(1, "hello\n", 6)。

```c
#include <stdio.h>

int main()
{
    printf("h");
    printf("e");
    printf("l");
    printf("l");
    printf("o");
    printf("\n");
    fflush(stdout);
    exit(0);
}
```

在 `strace ./hello` 的输出里，这次 write 紧挨着 exit_group(0)——六个字节攒在一起出城，这就是应用级缓冲的意义：省下五次陷入内核的开销。

这层用户态缓冲在 fork 时有一个经典的坑。fork 把整个用户地址空间原样复制，包括 stdio 缓冲区里尚未写出的字节：

```c
printf("before fork\n");   /* may still sit in the stdio buffer */
fork();
printf("after fork\n");
/* With stdout fully buffered (redirected to a file), the buffered
   "before fork\n" is inherited by BOTH processes and flushed twice. */
```

当输出被重定向到文件时（全缓冲），第一行 printf 之后数据还躺在缓冲区里；fork 之后父与子各持有一份内容相同的缓冲区；两个进程退出时各自冲刷，文件里出现两份 before fork 与两份 after fork。而连到终端时第一行被立即冲刷，before fork 只出现一次。修法很直接：fork 之前对要紧的流 fflush(stdout)；或者干脆用 write 这类不带应用层缓冲的接口。调试时常见的「printf 输出凭空少了一截」多半也是这层缓冲在作怪，用 fflush 或 stderr 打调试信息可以绕开。这也解释了第 8 讲的规矩——信号处理函数里不许用 printf：处理函数与主程序并发操纵同一份 stdio 缓冲，同样会写花输出，处理函数里只该用异步信号安全的 write。

那么到底该用哪套 I/O？教材的建议是：一般情形用你能用的最高层接口——多数程序用标准 I/O 就够了；在磁盘与终端文件上，标准 I/O 的缓冲与自动处理短计数既高效又省心。例外有三：信号处理函数里只能用系统级 I/O（它是异步信号安全的）；需要读文件元数据（stat）或做重定向（dup2）时只能用系统调用；在套接字上读写建议改用 Rio——标准 I/O 与套接字的一些限制互相纠缠（教材 10.11 节），避开为妙。最后一条硬纪律：同一个打开文件不要把标准 I/O 与系统级 I/O 混用，两层各自的文件位置与缓冲不同步，数据会重复或丢失。

### 内核里的三张表：共享与隔离的真相

要真正理解重定向、fork 与文件共享，得看内核为打开文件维护的三张表：

| 表 | 归属 | 内容 |
|---|---|---|
| 描述符表 | 每个进程一张 | fd → 打开文件表项 |
| 打开文件表 | 全内核共享 | 文件位置、引用计数、打开方式 |
| v-node 表 | 全内核共享 | 文件元数据（类型、大小、inode） |

fork 之后：子进程复制父进程的描述符表，父子两个 fd 指向同一批打开文件表项，各表项的引用计数加一。于是父子进程共享同一个文件位置。close 只把引用计数减一，减到 0 内核才真正释放表项；所以「父进程关了 fd」并不意味着子进程那份失效。官方演示（文件内容为 abcde）把这个现象演得清清楚楚：

```c
int fd1 = open(fname, O_RDONLY, 0);
read(fd1, &c1, 1);
if (fork()) {                     /* parent */
    sleep(1);
    read(fd1, &c2, 1);
    printf("Parent: c1 = %c, c2 = %c\n", c1, c2);
} else {                          /* child */
    read(fd1, &c2, 1);
    printf("Child: c1 = %c, c2 = %c\n", c1, c2);
}
```

逐步走一遍：fork 之前父进程已读了 1 字节，c1 为 `'a'`，位置指向第 2 字节；fork 之后父子共享这个位置——先运行的子进程读到 c2 为 `'b'`，位置前进到第 3 字节；sleep 醒来的父进程再读，得到的 c2 是 `'c'` 而不是 `'b'`。于是输出是 Child: c1=a, c2=b 与 Parent: c1=a, c2=c。

对照一下「不共享」的情形：如果父子不是继承同一个 fd，而是各自独立 open 同一个文件，两边的位置互不相干，都会从 `'a'` 之后的 `'b'` 读起。可见判断共享与否，看的从来不是文件本身，而是两个 fd 是否指向同一个打开文件表项；三张表把这一点变成了可推演的机械操作。

引用计数是这套机制的另一半。父进程 close(fd1) 之后，打开文件表项仍在，子进程照常可读；等子进程也 close，计数归零，表项才连同它那份位置一起释放。而文件是否真的从磁盘消失由文件系统按链接数另行记账——描述符引用计数与目录链接数是两本独立的账，各管各的撤场时机。

与之相对的推论是：多个进程各自独立 open 同一文件，会得到两个不同的打开文件表项、两份独立的文件位置：A 写完自己的 100 字节，B 从自己的位置写起，两段数据互相覆盖、互相不知情。这正是多个进程向同一个日志文件并发追加时必须统一用 O_APPEND 的原因——只有 O_APPEND 的「移位加写入」是原子的。至此三张表把前面所有现象收拢成一句话：fork 与 dup2 复制的是「描述符 → 表项」的指针，从不复制表项本身。

### 小结

- Unix 把一切 I/O 统一为文件的「打开—读写—关闭」；描述符是进程私有的小整数，0/1/2 固定给标准输入/输出/错误，新描述符从最小可用值起。
- read/write 的返回值有三种语义：-1 出错、0 读到 EOF、正值可能短于请求；短计数是常态，循环搬完是语义要求，Rio 包把它工程化，后面的实验与网络编程都将直接复用。
- stat/fstat 读取元数据，S_ISREG 等宏判类型；目录只能用 readdir 遍历，fstat 直接拿描述符当参数，省去一次路径查找。
- dup2 在 fork 与 exec 之间改接描述符，是 shell 重定向、`2>&1` 与管道的全部原理。
- 标准 I/O 有自己的应用级缓冲：fork 前不冲刷会重复输出，信号处理函数里不可用；同一文件上别把两套 I/O 混用。
- 描述符表、打开文件表、v-node 表三张表解释了一切共享与隔离：fork 共享位置，独立 open 各走各路，O_APPEND 保证并发追加安全；把三张表画在纸上，任何共享与重定向问题都能按图索骥。
