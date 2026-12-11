> 本页讲义由海纳协会依据蒋炎岩老师 2026 春季学期第 28 讲的官方幻灯片（jyywiki.cn，CC BY-NC 4.0）与 B 站课堂录播整理编纂成文；幻灯片为提纲，本页补全了讲解与例子，并非官方逐字稿。课程与实验题目版权归南京大学《操作系统》课程组所有，仅限本校非商业学习交流使用。

## 第 28 讲：计算机系统安全

### 28.1 什么是计算机安全

先回到「美好的裸奔时代」：8086 实模式里，16 位的 CS 与 IP 组合出 1 MB 的寻址空间，固件代码直接映射在地址空间中，一条 int $x 指令就是 16 位时代的「系统调用」——它直接跳到中断向量表里的函数指针。那个年代完全没有任何安全可言：任何程序都可以访问任何硬件；病毒可以复制自己、感染更多的计算机，CIH 病毒甚至能破坏硬件。

今天我们讲「安全」，指的是信息安全的三个要素（CIA 三要素）：

- 保密性（Confidentiality）：不想给别人看的，别人就看不到；
- 完整性（Integrity）：不想让别人改的，别人就改不了；
- 可用性（Availability）：我的服务，别人不能让我用不了。

每个要素都有鲜活的攻击例子。攻击可用性的方式五花八门：分布式拒绝服务（DDoS）；fork bomb——一行 shell 就能榨干进程表；算法复杂度攻击——给哈希表喂精心构造的键，让它从常数时间退化成线性（Java、Python、PHP、Ruby、Node.js 都中过招）。

顺带用一分钟补一点密码学：单向函数是「正向好算、逆向难算」的函数，密码学哈希（SHA-256 等）表现得近乎完全随机；陷门单向函数多了一个「后门」t，有了 t 之后逆向又变得好算。正向使用得到保密性（公钥加密），反向使用得到完整性与身份认证（数字签名）。区块链不过是这些原语之上一个全球共享的 append-only log——去中心化带来了可用性，但没有保密性。

### 28.2 访问控制：一张巨大的表

好消息是，操作系统的基本功已经为我们实现了隔离：进程只能以 ELF 规定的权限访问自己的虚拟地址空间，一切对操作系统世界里「共享」对象的访问都要经过系统调用（前提是内核本身没有被攻破）。剩下的问题是访问控制——限制程序对操作系统对象的访问。拒绝越权读，就有了保密性；拒绝越权写，就有了完整性；公平地实现系统调用，就有了可用性。

访问控制的原理是一张表：主体（进程）、客体（对象）、访问方式，映射到允许与否——「谁能怎么访问什么」。越权访问直接返回 EACCES（Permission denied）。这张表非常巨大，而且很难维护；能不能做一个「低秩分解」，把它压缩成几个小机制？

| 进程 | 对象 | 访问 | 允许 |
| --- | --- | --- | --- |
| 1 | /etc/passwd | read | 允许 |
| 1 | /etc/passwd | write | 允许 |
| 4132 | /etc/passwd | write | 拒绝 |
| 4132 | /tmp/hello.txt | write | 允许 |

### 28.3 UNIX：用整数表示身份

UNIX 的答案是「低秩分解」：用整数表示身份——uid、gid 与 mode。uid 为 0 就是 root，可以访问所有对象，也可以 setuid；子进程继承父进程的 uid；一个用户可以属于多个组；mode 给出属主、组与其他用户的 rwx 权限位。操作系统内核完全看不到「用户名」，它只管整数；访问控制通过 setuid、setgid、chmod 等系统调用实现（Android 上每个 App 都是不同的 uid）。/etc/passwd 每行一个用户，字段依次是 username:password:uid:gid:comment:home:shell；现代系统把密码哈希放进 shadow 文件，chsh、passwd 这些命令不过是直接修改这个文件。

uid 本身也没有那么简单——没有哪个系统抽象能逃过历史包袱的堆积。内核为每个进程维护 real uid、saved uid（为「恢复权限」而设计）、effective uid（实际访问控制使用的 uid），还有独立控制文件系统访问的 fsuid。setuid 机制（chmod +s）让 /bin/passwd 这类程序以文件属主的身份运行，是「临时提权」的经典实现：

```bash
ls -l /bin/passwd                       # -rwsr-xr-x: 's' marks setuid
getcap /usr/bin/ping                    # inspect capabilities
capsh --drop=cap_net_raw -- -c 'ping 127.0.0.1'   # fails without CAP_NET_RAW
```

回到访问控制矩阵：uid/gid/mode 只是其中一种「切片」。从矩阵里可以切出各种粒度的机制：ACL（以文件为单位、为用户和组分别设置权限，基于 xattr 实现）；SELinux 与 AppArmor（更细粒度的对象级访问控制）；capabilities（按「行为」切片，例如丢弃 CAP_NET_RAW 后连 ping 都会失败，getcap 可查看程序的能力）；seccomp 与 LSM BPF（干脆直接写一个「访问控制函数」，为进程裁剪允许的系统调用集合）。

这一切背后的原则是最小权限（principle of least privilege）：每个进程只应持有完成任务所必需的最小能力。uid 是粗粒度的实现，capability 与 seccomp 是更细的实现；权限越小，攻击面越小。

### 28.4 软件系统安全：攻击面

现实世界的程序里隐藏着万千「无人理解」的执行路径。你永远无法预期用户会如何使用你的产品——更不用说「恶意」的使用。自动化地找「意外行为」的手段是 Fuzz Testing：生成大量非预期输入，观察程序是否进入异常状态；一旦找到 memory corruption，也许就捡到可以利用的漏洞。AFL 是经典工具；Google 的 OSS-Fuzz 对开源项目持续 fuzz，已发现上万个漏洞，Linux kernel、OpenSSL、Python、Chromium 都在其中。

攻破一个进程的经典路径是栈缓冲区溢出：read(fd, buf, size) 读入超过缓冲区大小的数据，如果没有 Segmentation Fault，程序就带着被破坏的状态「活」了下来——未定义行为不是在和我们开玩笑。1996 年的《Smashing the Stack for Fun and Profit》开启了全新的世界：覆盖返回地址、注入可执行代码；当 NX 位让数据页不可执行后，ROP（Return-Oriented Programming）接着登场——可执行内存里有大量以 ret 结尾的 gadgets，pop rdi; ret 控制第一个参数，pop rsi; ret 控制第二个参数……最后一次返回到 execve，攻击完成。内存错误贡献了巨量的计算机系统漏洞。

防御的思路是减少攻击面、增加利用难度：访问控制禁止越权访问；执行保护包括地址空间随机化（ASLR）、栈保护 Canary、NX 位与控制流完整性 CFI/Intel CET（endbr64 即间接分支追踪）；审计与阻断工具（auditd、Tetragon）确保程序只按「预期」的方式访问对象。

但防了，没有完全防住：所有看起来「合法」的访问，也可能泄露信息。教科书案例是 Tenex 操作系统——校验密码的系统调用在逐字节比较失败时 sleep，于是攻击者测量系统调用的耗时，一个字节一个字节地猜出密码（timing side channel）：

```c
int check_password(__user char *given_pass) {
    // ...
    for (i = 0; i <= strlen(correct_pass); i++)
        if (correct_pass[i] != given_pass[i]) {
            sleep(3);
            return EACCES;   // access denied
        }
    return 0;
}
```

现代处理器把侧信道玩到了极致：Meltdown 之后还有 Downfall（Intel 的 gather 指令优化漏洞，跨用户、内核、虚拟机泄露数据）、Inception（AMD Zen 的分支预测器攻击）、GhostRace（利用投机执行中的竞态）——为了堵住这类漏洞，操作系统只能付出页表隔离（PTI）的性能代价。还有更物理的：隔着墙用天线拾取显示器的电磁辐射、把内存条冷冻后拆下来读取密钥（冷启动攻击）。安全是一场不对称的博弈：攻击者只需要找到一个缺口，防御者必须堵住所有缺口。

### 28.5 Agent 时代的新安全威胁

当软件开始「自己决定做什么」，安全的边界又移动了。Prompt Injection（越狱）是大模型时代的经典问题：模型已被微调成「安全」，但总有「忽略之前的所有指令」式的诱导。在 Agent 能调用工具时，这个问题变得严重：像 ROP 一样，每次注入一点点，最后串成一条可以遵循的恶意指令链。prompt injection 无法绝对防御，只能退回到操作系统的答案——沙箱与访问控制，限制 Agent 的能力半径。

另一个新威胁是供应链攻击：你甚至不能信任自己的软件。攻击者通过社会工程学获得代码仓库的访问权：直接推送带攻击的版本；创建一个新的 npm 包（在 installation hook 里藏恶意代码）；发布「新功能 + 恶意依赖」。最惊心动魄的案例是 xz-utils 后门：攻击者以「Jia Tan」的身份花了两三年建立贡献者信任，在 liblzma 的构建系统中注入混淆的恶意代码，经由 systemd 影响 sshd，植入 Ed448 私钥实现远程代码执行——若非一个性能 bug 引起注意，后果不堪设想。

最小权限原则依然是总答案：给每一层依赖、每一个 Agent 尽可能小的权限，用沙箱（下一讲的虚拟机与容器）约束它们能触达的世界。

### 28.6 Takeaways

- 安全三要素是保密性、完整性、可用性，访问控制矩阵是它们的统一模型；
- UNIX 用整数身份（uid/gid/mode）压缩这张表；ACL、SELinux/AppArmor、capability、seccomp 是不同粒度的切片，最小权限是总原则；
- 攻击面比想象中大：栈溢出与 ROP、侧信道、供应链、prompt injection——防御者必须堵住所有缺口；
- Fuzz testing 用魔法打败魔法，是发现「意外行为」的工程手段；
- 沙箱与隔离（下一讲）是限制攻击面的工程答案。

### 28.7 阅读材料

- 经典文章《Smashing the Stack for Fun and Profit》（1996）；
- AFL 与 OSS-Fuzz 的文档；
- xz-utils 后门事件的公开调查报告；
- 本站第 29 讲《虚拟机和容器》：沙箱与隔离边界的实现。
