> 本页讲义由海纳协会依据蒋炎岩老师 2026 春季学期第 25 讲的官方幻灯片（jyywiki.cn，CC BY-NC 4.0）与 B 站课堂录播整理编纂成文；幻灯片为提纲，本页补全了讲解与例子，并非官方逐字稿。课程与实验题目版权归南京大学《操作系统》课程组所有，仅限本校非商业学习交流使用。

## 第 25 讲：文件系统 API（二）

### 25.1 从「增删改查」到更强的 API

上一讲把文件系统 API 搭了起来：目录树的管理（mount、umount），目录的增删改查（mkdir、rmdir、getdents），链接（link、symlink），元数据（mode、xattr、ACL）。它们都是「简单的一小步操作」——每次只动一个对象、一个名字。是时候回到那个根本问题了：文件系统作为一个抽象数据类型，还能支持怎样的操作？

数据结构课给过提示：持久化数据结构支持「时间回溯」——旧版本还在，随时翻回去；集合支持「整体操作」——对一棵子树拍照、把两棵树拼成一片。把文件系统看成数据结构，监控（改变时通知我）、快照（把当前状态存下来）、覆盖（把几棵目录树叠成一棵）就都成了顺理成章的 API 设计题。这一讲依次实现它们，最后把文件系统的「定义权」彻底交给应用程序。

### 25.2 监控：文件系统改变以后告诉我

需求很常见：Web server 希望代码一改就自动重新加载，Flask、next.js 的 debug mode 都带这个功能。用现有的 CRUD 也能硬凑——把所有文件的修改时间各列一张表，隔几秒 diff 一下：

```bash
diff <(stat -c '%n %y' **) <(sleep 2; date > a.txt; stat -c '%n %y' **)
```

但目录里要是有几百万个文件，轮询就成了灾难。数据结构明明「知道」每一次修改发生在哪，理应支持 O(d) 的通知，而不是让你反复全表扫描。内核给出了 inotify：

```c
int inotify_init(void);  // returns a watch fd
int inotify_add_watch(int fd, const char *pathname, uint32_t mask);
```

把目录加进 watch 列表，从 fd 里读出来的就是「哪个文件、发生了什么」的事件流；Python 的 watchdog 库在其上封装出跨平台的 Observer——对比 Observer 与轮询版 PollingObserver 的 strace，能直观看到系统调用的差别。再往前一步：「任何监控」本质上都是从「操作系统内核执行」里提取信息，理想形态是往内核里插一个可编程的探针。恭喜，你重新发明了 eBPF：一个内核内的轻量级「只读」虚拟机，RISC 风格的 11 个寄存器，在探针入口执行，helper 函数（取 pid、查 map）的副作用严格受控，验证器只放行有界执行的程序。

耐人寻味的反思：让 AI「只用任意 Linux 机制，高效实现上面那个 diff」，所有模型都会想到 inotify 与 eBPF——尽管你并不知道它们的存在。Specification is all you need：机制与策略彻底分离之后，「即时合成一个恰好够用的系统」正在成为 LLM 时代的新玩法。

### 25.3 原子操作、崩溃一致性与 journal

对照 API 清单会发现一个缺口：几乎没有哪个操作是「跨多个对象的原子操作」——除了 rename。rename 承诺：要么旧名字完整保留，要么新内容完整接管，观察者绝看不到「写了一半」的文件。于是「安全地替换一个文件」有了固定模式：

```text
write a.txt.tmp               # 1. write the new content to a temporary file
fsync(a.txt.tmp)              # 2. force it all the way to stable storage
rename("a.txt.tmp", "a.txt")  # 3. atomically swap the name in
```

为什么非要绕这一步？因为一次逻辑修改往往要写盘上多个位置，而页缓存、请求队列与设备固件会按各自「最佳」的顺序重排落盘（上一讲已经看过这条多层路径），掉电的瞬间任何中间状态都可能出现。要让「多个写」拥有「一个原子操作」的效果，文件系统内部用上了 journal（write-ahead log）的思想：先把要做的事追加进日志、确认落盘，再去真正修改数据结构；崩溃之后按日志重放。妙的是追加写在现代存储设备上恰恰最快——一加一大于二。这套机制的完整展开在第 26 讲；应用程序能直接拿到的，就是上面那个三步模式。

### 25.4 快照：Git 与持久化数据结构

「Random read + append-only write = 持久化数据结构」，Git 深谙此道。.git/objects/ 里以内容寻址存着三类对象：blob（文件内容）、tree（目录结构）、commit（提交），全部压缩存储；分支只是 refs/heads/ 下一个装着 commit 哈希的「指针文件」，HEAD 又是「指针的指针」，内容形如 ref: refs/heads/main。reflog 记下所有历史——只要不 git gc，连 reset --hard 丢掉的工作区都能找回来：快照几乎是免费的。

日常的分支与提交全是数据结构操作：checkout -b 是新建一个指针文件；commit 是创建新的 tree/commit 对象后移动指针；stash 是一个挂在 HEAD 与上一条 stash 之间、有两个 parent 的临时 commit。历史分叉时，merge 新增一个合并节点；rebase 把本地提交「摘下来」重放到远端历史上——cherry-pick 的本质就是 git diff X Y | git apply——本地没有新提交时还可以 fast-forward。变基是危险操作：自动 cherry-pick 一旦冲突基本只能放弃；即便成功，也要回头 review，它可能埋下逻辑冲突的炸弹。

Git 是为「单线程」设计的：一个工作区、一个 HEAD。可我们总被要求「紧急切到优先级更高的分支修 bug」——git stash 地狱。Worktree（Git 2.5 起）在另一个目录再挂一份工作区：

```bash
git worktree add ../experiment   # check out branch "experiment" in another dir
```

持久化数据结构管理的本来就是快照，多挂一份毫不费力。这在 Agent Swarm（test-time scaling）时代是刚需：子代理在干净的分支上提交，主代理负责 merge。文件系统级的快照同样存在：btrfs 用一个 ioctl 就能对子卷拍照，随时回滚。

### 25.5 覆盖：OverlayFS

一个神奇的想法：你看到的目录可以是「拼」出来的——把 lower/ 与 upper/ 叠在一起，形成一个虚拟目录；所有写入都落到 upper/，重名文件以 upper/ 为准。两个杀手级应用立刻出现：刻盘工具要为同一份 lower 打包出 CD-Key 各不相同的多张光盘（十六台刻录机、同一个 lower、不同的 verify-key.exe）；「试升级」——把整个系统放进 overlay 里试运行，满意后 rsync 提交——网吧管理与考试机的「一键还原」也顺带解决。

```bash
mount -t overlay overlay \
    -o lowerdir=L1:L2,upperdir=U,workdir=W \
    /mnt/merged
```

细节：workdir 是文件系统内部使用的临时空间，用于实现原子性；lower 可以有多个、upper 只能有一个；在 merged 里删除 lower 的文件，会在 upper 里创建一个 whiteout 把它「盖住」。Docker 把每条 Dockerfile 指令都做成一层 overlay：每次 RUN 工作在 upper 上，完成后这个 upper 又变成下一次 RUN 的 lower——所以「想再加一个包」应该加一条新的 RUN，而不是修改旧的 RUN。

### 25.6 终极的虚拟化：FUSE 与 mmap

最后一层窗户纸：文件系统本来就是数据结构，凭什么不能直接写一个 fs.c？FUSE（Filesystem in Userspace）让内核把 lookup、readdir、write、setxattr 等 VFS 调用统统转发给用户态进程——只要实现 struct fuse_operations，你就拥有一个文件系统；从此文件系统不再是 CRUD，而是「任意数据结构」：

```c
// The kernel forwards VFS calls to your user-space daemon;
// implement whichever operations you care about.
struct fuse_operations {
    int (*getattr) (const char *, struct stat *);
    int (*readdir) (const char *, void *, off_t);
    int (*read)    (const char *, char *, size_t, off_t);
    /* ... write, lookup, setxattr, ... */
};
```

FUSE 的玩法无穷无尽：sshfs 把远程目录变成本地目录；dbfs 用数据库存文件；ffs 把任何 JSON「数据库」变成文件系统——一瞬间 UNIX 世界的一切命令行工具都能用了；甚至可以实现 getdents 看不见、cd 却进得去的「真正隐藏」目录。这是 Everything is a file 的终极实现。另一个方向是 mmap：把文件直接映射进地址空间，磁盘镜像映射进来之后就真的成了内存里的数据结构，只是有些「指针」要经过换算——第 26 讲的 readfat 演示与 M8 实验都靠它。

### 25.7 Takeaways

- 摆脱「块设备」的固有印象，把文件系统看作数据结构，就能不受约束地设计操作系统的机制；
- 监控（inotify、eBPF）、原子替换（write + fsync + rename）、快照（Git、worktree、btrfs）、覆盖（OverlayFS）、定制（FUSE）——每一层都是「random read + append-only write」这个母题的变奏；
- crash-safe 的文件替换模式：写临时文件、fsync、rename——这是 journal 思想在应用程序里的最小形态，第 26 讲将展开它的完整实现。
