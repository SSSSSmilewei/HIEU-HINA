> 本页由海纳协会依据 MIT 6.1810 2024 秋官方实验说明（pdos.csail.mit.edu/6.828/2024/labs/）编写，用于站内双语教学；实验内容版权归 MIT 课程组所有，仅限本校非商业学习交流使用。

## 实验 8：文件系统——大文件与符号链接

本实验给 xv6 文件系统加两个特性：其一「大文件」——给 inode 加二级间接（doubly-indirect）寻址，把单文件上限从 268 块提到 65803 块；其二「符号链接」（symbolic link，软链接）——新增 symlink 系统调用，按路径引用另一个文件，并让 open 能逐层跟随链接。两个改动都落在磁盘格式与元数据层面，动的是 kernel/fs.h、kernel/fs.c 这些「文件系统本系统」，是全课程里离持久化数据最近的一次动手。本实验在站内不做自动判题，需要在本地用 QEMU 跑真实 xv6 内核完成。

### 实验目标与背景

大文件部分：xv6 的 inode 用 12 个直接块号加 1 个一级间接块号（间接块里再存 256 个块号）寻址，上限 12+256=268 块（每块 1024 字节，约 268KB）。本实验在 inode 里腾出一个直接块号的位置放二级间接块号：二级间接块存 256 个一级间接块的地址，每个一级间接块再存 256 个数据块地址。上限变成 11+256+256×256=65803 块。注意约束：磁盘上 inode 的大小不许变——等于拿一个直接块去换二级间接位。这个分支的文件系统总块数 FSSIZE 提到 200000（kernel/param.h），mkfs 构建镜像时会打印一行元数据统计，要能看懂。

符号链接部分：软链接按路径名引用目标，打开时内核去解析目标路径；硬链接则只能指向同一磁盘上的 inode、不能指目录、绑死在具体 inode 上——软链接指「此刻这个名字下的东西」，目标甚至可以不存在。这组语义只有 open 需要会跟随软链，link、unlink 等其他系统调用操作的都是链接本身。官方注明此练习源自华盛顿大学 CSEP551（2019 秋）的课程组。

动手前先分清两层 inode：磁盘上的 struct dinode（kernel/fs.h）是持久的真身，运行时的 struct inode（kernel/file.h）只是内核 inode 缓存里的在内存副本；iupdate() 写回时用 memmove 按大小整块拷贝 addrs 数组，ialloc/mkfs 建盘时也按 fs.h 的宏来。这意味着改一处常量会牵连三个地方：磁盘布局（mkfs 与 dinode）、内存副本（inode）、读写两头的代码——它们必须始终一致，这是本实验最容易栽跟头的隐性约束。

### 前置

动代码之前先读材料，站内讲义与官方教材的对应关系如下：

- 教材第 8 章《文件系统》（站内 book-10，第 13 讲）通读；8.1–8.3 与 inode 层重点精读，图 8-3 是标准 inode 寻址示意。
- 源码：kernel/fs.h（struct dinode、NDIRECT、NINDIRECT、MAXFILE、addrs[]）、kernel/fs.c（bmap、itrunc、balloc、bfree、ialloc、iupdate）、kernel/file.h（struct inode，其 addrs[] 必须与 dinode 一致）、kernel/stat.h（文件类型 T_DIR/T_FILE…）、kernel/fcntl.h（O_ 标志）、kernel/sysfile.c（sys_open、namei 一族）、kernel/param.h（FSSIZE）、mkfs/mkfs.c（构建文件系统镜像）。
- user/bigfile.c、user/symlinktest.c（本分支自带测试）。

### 准备

官方九个实验共用一个仓库的九个分支，本实验切到 fs 分支：

```bash
git fetch
git checkout fs
make clean
make qemu
```

构建时留意 make 输出里 mkfs/mkfs 打印的这一行，它说明镜像里有 70 个元数据块、199930 个数据块，共 200000 块：

```text
nmeta 70 (boot, super, log blocks 30 inode blocks 13, bitmap blocks 25) blocks 199930 total 200000
```

两个镜像纪律：make qemu 每次都会重建 fs.img（旧镜像自动备份成 fs.img.bk），想沿用旧镜像跑 make qemu-fs；改坏文件系统后（比如实验内核写花磁盘），从宿主机上删掉 fs.img 再 make，即可得到干净镜像——不要在 xv6 里修。进实验先跑 make grade 看清单。

### 任务分解

#### 子任务 1：大文件——给 inode 加二级间接块

改动集中在 inode 寻址，涉及文件：

- kernel/fs.h：NDIRECT 从 12 改 11，新增二级间接相关常量，MAXFILE 改为 11+NINDIRECT+NINDIRECT*NINDIRECT；struct dinode 的 addrs[] 长度改为 NDIRECT+2（11 个直接、第 12 个一级间接、第 13 个二级间接），数组总长不变、磁盘 inode 尺寸不变。
- kernel/file.h：struct inode 的 addrs[] 与 dinode 同步改，两边元素个数必须一致。
- kernel/fs.c 的 bmap()：逻辑块号 bn 分三段处理——bn<11 走直接块；bn<11+256 走一级间接；再往上走二级间接：先把 bn 减去 267 得到二级偏移，除以 256 得外层索引、取余得内层索引，二级间接块与各一级间接块都按需惰性分配（balloc），数据块同前。注意 bmap 里 bn 是「文件内逻辑块号」，addrs[] 和 bread() 用的是「磁盘块号」，别混。
- kernel/fs.c 的 itrunc()：截断时要释放直接块、一级间接块及其指向的所有块、二级间接块及其指向的所有一级间接块与它们指向的所有数据块；中途未分配的指针（0）要跳过；每个 bread 过的块记得 brelse。

bigfile 现在会以 268 块收场并抱怨 file is too small；改完后要能写满 65803 块：

```text
$ bigfile
wrote 65803 blocks
done; ok
$ usertests -q
...
ALL TESTS PASSED
```

验收：bigfile 打印 wrote 65803 blocks、done; ok（官方提示这一步至少要跑一分半，别中途杀掉）；usertests -q 全绿（本实验的 usertests 因 FSSIZE 更大也变慢，属正常）。

#### 子任务 2：符号链接——symlink 与 open 跟随

实现 symlink(target, path) 系统调用与 open 的跟随逻辑：

- 照例走系统调用四件套：kernel/syscall.h 顺延取号新增 SYS_symlink、kernel/syscall.c 表与原型、user/usys.pl 加 entry("symlink");、user/user.h 加原型；kernel/sysfile.c 先写个空壳 sys_symlink。
- kernel/stat.h 加文件类型 T_SYMLINK。
- kernel/fcntl.h 加 O_NOFOLLOW 标志（用不与现有 O_RDONLY/O_WRONLY/O_RDWR/O_CREATE/O_TRUNC 重叠的位，例如 0x800）；有了它 user/symlinktest.c 才编译得过——记得把它加进 Makefile。
- sys_symlink()：创建类型为 T_SYMLINK 的 inode（参考 create()/ialloc 的现有写法），把目标路径写进该 inode 的数据块（路径不超过一个块，无需复杂布局），目标不存在也照样成功；返回 0 或 -1。
- sys_open()：解析路径后发现是 T_SYMLINK 且未带 O_NOFOLLOW 时，读出目标路径递归跟随，直到落到非链接文件；深度到 10 层仍全是链接就按环返回错误；目标最终不存在则 open 失败。带 O_NOFOLLOW 时直接打开链接本身。其余系统调用（link、unlink 等）一律不跟随，操作链接文件自身。
- 解析循环里注意 inode 锁的规矩：namei 返回的 inode 持锁，递归解析前要么用完释放、要么 idup 后再放，别拿着锁再调 namei 造成死锁。

验收（把 symlinktest 加进 Makefile）：

```text
$ symlinktest
Start: test symlinks
test symlinks: ok
Start: test concurrent symlinks
test concurrent symlinks: ok
$ usertests -q
...
ALL TESTS PASSED
```

symlinktest 的并发项会多进程同时建链、开链，专测你锁的纪律。符号链接指目录的情形本实验不要求。

### 评分与提交

评分脚本 grade-lab-fs 依次检查下列内容（分数细则以 Gradescope 为准，MIT 学员最终成绩以线上评测为准）：

| 测试项 | 检查内容 |
| --- | --- |
| bigfile | 单文件写满 65803 块 |
| symlinktest | 建链、跟随、O_NOFOLLOW、环检测、并发场景全部 ok |
| usertests -q | 回归：文件系统其余路径未破坏 |
| time.txt | 一行整数：本实验花的小时数 |

提交流程与官方一致：改动先提交进 git（git add 具体文件，不要 add -A），写好 time.txt，然后：

```bash
make grade      # full local self-check until every test is OK
git commit -am "my solution for lab fs"
make zipball    # produces lab.zip (MIT students upload to Gradescope)
```

协会学员不用交 Gradescope，把 make grade 的完整输出留存即可。官方挑战题：支持三级间接块。

### 常见坑与调试技巧

- 改了 fs.h 忘了改 file.h（或反过来）：struct inode 与 struct dinode 的 addrs[] 元素数不一致，轻则编译报错，重则静默错位；两边必须同步改。
- 改 NDIRECT 后没重建镜像：mkfs 是按 NDIRECT 建镜像的，旧 fs.img 结构与新内核对不上；make clean 或删 fs.img 重来。
- bmap 没先检查 bn 上界：越界索引读进内核地址就坏了；bn ≥ MAXFILE 必须报错返回 0。
- 二级间接的索引算错一位：11+256=267 之后才轮到二级区，外层除 256、内层取余，写几个小数字手动验算再上 bigfile；bigfile 一跑一分半，算错重跑很贵。
- itrunc 漏释放：截断后位图块不归还，跑几次就把磁盘「写满」；一级/二级间接块为 0（从未分配）时要跳过。
- bread 之后忘了 brelse：bcache 引用计数泄漏，后面谁也拿不到那个缓冲区，系统卡死。
- O_NOFOLLOW 位与现有标志重叠：open 的模式位被误读，出现「带 NOFOLLOW 反而建文件」之类的灵异现象；先列出现有位的值再选。
- 跟随深度没设上限：symlink 指自己就无限递归，内核栈溢出 panic；官方建议阈值 10。
- open 跟随时目标不存在却建了新文件：语义要求失败——没带 O_CREATE 的 open 找不到目标就是失败，带了 O_CREATE 的行为也要想清楚再写。
- 递归 namei 时攥着 inode 锁不放：并发测试直接死锁；规矩是「要么用完就放，要么 idup 之后放」。
- 目标路径写进 inode 数据块时的越界：路径最长 MAXPATH，一个块绰绰有余；但 writei 的返回值要检查，别假装写成功。
- link/unlink 也去跟随软链：官方明说不跟随，它们操作的是链接本身；跟随了并发测试会抓到你。
- fs.img.bk 混淆：make qemu 每次重建镜像，make qemu-fs 才沿用；排查「改了没生效」先想清楚跑的是哪个镜像。
- bigfile 慢是设计使然（65803 次 bread/bwrite），usertests 在本实验也更慢；别把「慢」当「死机」，更别中途强杀把镜像弄成半新半旧——让它跑完。
- iupdate 用 memmove 按整块大小拷贝 addrs：两边数组尺寸不一致时，写回会静默越界踩到同一个 dinode 里 type、size 等相邻字段，症状远在天边（别的文件莫名损坏），排查看这里。
- 只测了读路径：官方明说 bmap 在读文件和写文件时都会被调，写路径同样要靠它分配新块；itrunc 改坏了一般在写满 65803 块之后才显形。
- 带 O_NOFOLLOW 打开链接本身后，read 到的应当是存进数据块的目标路径字符串；别把「打开链接」误实现成「打开目标」，符号链接的两种 open 语义要分家。
