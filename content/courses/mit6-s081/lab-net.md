> 本页由海纳协会依据 MIT 6.1810 2024 秋官方实验说明（pdos.csail.mit.edu/6.828/2024/labs/）编写，用于站内双语教学；实验内容版权归 MIT 课程组所有，仅限本校非商业学习交流使用。

## 实验 6：网络——E1000 网卡驱动与 UDP 接收

本实验分两部分：先给 xv6 写真正的设备驱动——QEMU 模拟的 Intel E1000 网卡，把收发两个函数补齐；再给站里现成的 IP/ARP 栈补上接收半边，让用户进程能收到 UDP 数据报。特别提醒：2024 版把本实验从老版本的 TCP socket（connect/listen/accept 那套）改成了 UDP 接收路径，网上流传的中文攻略大多对应老版本，接口对不上，照抄必翻车，请以官方 2024 页面为准。本实验在站内不做自动判题，需要在本地用 QEMU 跑真实 xv6 内核完成。

### 实验目标与背景

QEMU 里 xv6（客户机）的 IP 是 10.0.2.15，宿主机在模拟局域网里是 10.0.2.2，xv6 往 10.0.2.2 发的包会被 QEMU 转交给宿主机上对应的应用——这一切经由「用户模式网络栈」与模拟的 E1000 网卡完成。E1000 对驱动来说就是一块真实硬件：通过内存映射的控制寄存器（全局变量 regs 指向首地址，按数组下标访问）下发命令，通过 DMA（直接内存访问）让网卡自己从内存搬包。收发都靠「描述符环」（descriptor ring）：发送环里驱动摆好「包在哪、多长」，网卡取走发出去；接收环里驱动摆好空缓冲区，网卡把收到的包直接 DMA 进去，再请求一个中断。描述符格式分别由 struct tx_desc、struct rx_desc 描述，环大小由 TX_RING_SIZE、RX_RING_SIZE 定。

第二部分是协议栈：xv6 分支里 kernel/net.c 已写好 IP、UDP、ARP 的发送路径与 ARP 响应，缺接收半边——你要实现 ip_rx()（判断是不是 UDP、端口是否被 bind 过，是就把包存起来）与两个系统调用 sys_recv()、sys_bind()，让用户进程能像「监听某端口」那样收包。recv() 没有包时要能睡眠等待，靠的是内核里的 sleep/wakeup 机制。

### 前置

动代码之前先读材料，站内讲义与官方教材的对应关系如下：

- 教材第 5 章《中断与设备驱动》（站内 book-06，第 9 讲）：中断、PLIC、设备驱动的一般形态。
- 源码：kernel/e1000.c（课程提供的初始化代码与你来补的收发函数）、kernel/e1000_dev.h（寄存器与标志位定义）、kernel/net.c 与 kernel/net.h（协议栈）、kernel/pci.c（开机时在 PCI 总线上找 E1000）、kernel/proc.c（sleep 与 wakeup）。
- Intel E1000 手册（82540EM 型号）：第 2 章设备总览必读；3.2 收包、3.3/3.4 发包；第 13 章寄存器参考、第 14 章帮你看懂课程给的初始化代码；再翻一眼 4.1。其余章节可以不看。
- 网络头格式：以太网头 14 字节、IP 头 20 字节、UDP 头 8 字节，结构体都在 kernel/net.h。

### 准备

官方九个实验共用一个仓库的九个分支，本实验切到 net 分支（Makefile 已配好 QEMU 的用户模式网络栈与 E1000 模拟，并把所有进出包录制到 packets.pcap）：

```bash
git fetch
git checkout net
make clean
make qemu
```

调试网络的两大法宝都要备好：一是宿主机上另开一个窗口跑 python3 nettest.py txone（在 QEMU 运行 xv6 的同时驱动宿主机端配合发包/收包）；二是随时用 tcpdump -XXnr packets.pcap 回放「线上到底跑了什么」。工作节奏固定为两个窗口：一个 make qemu 进 xv6，一个跑 nettest.py 的各档子命令；xv6 里对应执行 nettest txone、nettest rxone、nettest grade。进实验先跑 make grade 看失败清单。

### 任务分解

#### 子任务 1：发送——e1000_transmit()

kernel/e1000.c 里的 e1000_transmit() 由 kernel/net.c 调用：入参指向一块 kalloc 来的缓冲区，里面是完整待发的以太网帧。把包挂上发送环的步骤：

- 先读 E1000_TDT 控制寄存器，得到网卡期望的下一个环下标。
- 检查该下标的描述符有没有 E1000_TXD_STAT_DD 位：没有说明网卡还没发完上一单，环满了，直接返回 -1 让上层（会自己去 kfree 缓冲区）知道失败。
- 有 DD 位则安全：先把上一单遗留的缓冲区指针 kfree 掉（所以你要自己维护一个与发送环平行的指针数组，记每个下标最近一次挂的缓冲区）。
- 填描述符：地址字段填包缓冲区地址、长度字段填包长、cmd 字段按手册 3.3 节置上必要的标志——EOP 与 RS 必须有，否则网卡永远不置 DD 位。
- 更新 regs[E1000_TDT] = (原值 + 1) % TX_RING_SIZE，返回 0。

验收：一个窗口跑 make qemu 进 xv6 执行 nettest txone，另一个窗口 python3 nettest.py txone 打印 txone: OK；tcpdump 回放应能看到发出的 UDP 包（样例节选）：

```text
reading from file packets.pcap, link-type EN10MB (Ethernet)
21:27:31.688123 IP 10.0.2.15.2000 > 10.0.2.2.25603: UDP, length 5
        0x0000:  5255 0a00 0202 5254 0012 3456 0800 4500  RU....RT..4V..E.
        0x0010:  0021 0000 0000 6411 3ebc 0a00 020f 0a00  .!....d.>.......
        0x0020:  0202 07d0 6403 000d 0000 7478 6f6e 65    ....d.....txone
```

#### 子任务 2：接收——e1000_recv()

E1000 收到包就 DMA 进接收环指向的缓冲区，并通过 PLIC 请求中断；分支里的中断处理代码已接好，会调用你的 e1000_recv()。它要做的是轮询接收环、把新包交给协议栈：

- 取 E1000_RDT 寄存器，加一取模 RX_RING_SIZE 得到「下一个可能有包」的下标。
- 看该描述符的 status 是否带 E1000_RXD_STAT_DD：没有就到此为止（没有新包）。
- 有则处理：调 net_rx(缓冲区指针, 长度) 交给协议栈（ARP、IP 都在里头分发）。
- 马上 kalloc 一块新缓冲区挂回这个描述符（addr 字段），status 清零，让网卡下次可以往这里 DMA。
- 更新 regs[E1000_RDT] 为刚处理完的下标；然后回到第一步继续查——一次中断可能带来多个包，别处理一个就返回。

验收：make qemu 与 python3 nettest.py rxone 配合：QEMU 会先向 xv6 发一个 ARP 请求，xv6 的 net.c 已有代码应答，随后 UDP 包到达，xv6 窗口应打印 arp_rx: received an ARP packet 与 ip_rx: received an IP packet；tcpdump 回放里应能看到 ARP, Request、ARP, Reply、UDP 与载荷 "....xyz" 字样。txone 与 rxone 都过了，make grade 的前两项就绿了。

#### 子任务 3：UDP 接收——ip_rx()、sys_recv()、sys_bind()

UDP（用户数据报协议）让不同主机上的进程按「IP 地址 + 端口号」互发数据报。本子任务给 kernel/net.c 补接收半边。用户态接口课程已定义好（send 的内核实现已经提供，不用你写）：

```c
int send(short sport, int dst, short dport, char *buf, int len);
int recv(short dport, int *src, short *sport, char *buf, int maxlen);
int bind(short port);
```

三个调用的语义：bind(port) 先行登记端口，之后 recv(dport, ...) 才可能收到发往该端口的包，未登记端口的包一律丢弃；recv() 返回最早到达的那个等待包——没有就睡到有为止（sleep/wakeup，chan 按端口区分），把包的源 IP 写到 *src、源端口写到 *sport、最多 maxlen 字节载荷拷进 buf，返回拷贝的载荷字节数（出错 -1）；send() 往指定 IP:端口 发包，源端口 sport 随包带出去供对端回信。所有地址、端口都用主机字节序；unbind 不要求实现。

实现要点：

- 建一个「已绑定端口表」结构体数组：端口、等待队列、配套的锁与唤醒通道；每个端口的队列最多存 16 个包，满了就丢新包——这是防快发方把内核内存吃光的保险丝，而且一个端口丢包不能影响别的端口。
- ip_rx() 由 net_rx() 对每个 IP 包调用：看 IP 头的 ip_p 是不是 UDP、UDP 头的 dport 有没有被 bind 过，两者都满足才把整个 mbuf 挂进对应队列并 wakeup 等待者；否则丢弃。需要的字段：IP 头的 ip_p、ip_src，UDP 头的 dport、sport、ulen。
- 字节序：以太网/IP/UDP 头里的多字节整数都是网络序（大端），RISC-V 是小端，取字段要用 ntohs()（16 位）与 ntohl()（32 位）——参考 net_rx() 里读以太网类型字段的写法。
- sys_recv() 的目的地址是用户进程的虚拟地址：内核侧要用 copyout() 把源 IP、源端口、载荷拷过去；拷完把包内存释放，丢弃路径同样要释放，否则内存只出不进。
- 包缓冲含 14 字节以太网头 + 20 字节 IP 头 + 8 字节 UDP 头，然后才是载荷；头结构体都在 kernel/net.h，别手抠偏移。

验收：一个窗口 make qemu 进 xv6 执行 nettest grade，另一个窗口 python3 nettest.py grade，期望输出（dns 一项是真的去解析了 pdos.csail.mit.edu）：

```text
$ nettest grade
txone: sending one packet
arp_rx: received an ARP packet
ip_rx: received an IP packet
ping0: starting
ping0: OK
ping1: starting
ping1: OK
ping2: starting
ping2: OK
ping3: starting
ping3: OK
dns: starting
DNS arecord for pdos.csail.mit.edu. is 128.52.129.126
dns: OK
```

### 评分与提交

评分脚本 grade-lab-net 依次检查下列内容（分数细则以 Gradescope 为准，MIT 学员最终成绩以线上评测为准）：

| 测试项 | 检查内容 |
| --- | --- |
| txone | e1000_transmit 挂环、发包，宿主侧 txone: OK |
| rxone | e1000_recv 轮询交包，ARP 应答与 UDP 接收链路通 |
| ping0–ping3 | UDP 接收、排队、按序送达，丢包规则正确 |
| dns | 经 QEMU 虚拟网络完成一次真实 DNS 查询 |
| time.txt | 一行整数：本实验花的小时数 |

提交流程与官方一致：改动先提交进 git（git add 具体文件，不要 add -A），写好 time.txt，然后：

```bash
make grade      # full local self-check until every test is OK
git commit -am "my solution for lab net"
make zipball    # produces lab.zip (MIT students upload to Gradescope)
```

协会学员不用交 Gradescope，把 make grade 的完整输出留存即可。官方还留了一串挑战题：软件发送队列、完整 ARP 缓存、多环多核、ICMP 错误上报、硬件校验和卸载、接收活锁治理，乃至「实现最小 TCP 栈下载一张网页」。

### 常见坑与调试技巧

- txone 过、ping 全挂：典型是环形下标没取模，前 16 个包一切正常，之后环一绕回就崩——ping 系列发的包多，最先暴露越界。
- 描述符 cmd 标志没置 EOP 与 RS：网卡永远不给你置 DD 位，环「看起来」永远是空的或满的，发送静默失败。
- 发送环的缓冲区泄漏：忘了在 DD 位出现后 kfree 上一单的缓冲区，跑几轮 kalloc 就没了；注意要自己另存一份指针，描述符里的地址网卡要写。
- 接收忘了回填新缓冲区：网卡把下一个包 DMA 进你还没处理完的旧缓冲区，包「神秘损坏」。
- E1000_RDT 更新错位：必须写成刚处理完的下标，写早了网卡会复用你还没读的槽位。
- 锁：网卡驱动会同时被多个进程和中断上下文碰到，收发路径都要加自旋锁；临界区尽量短，持锁时绝不 sleep。
- recv 等待用错 chan：每个端口自己的通道，wakeup 也要按端口来；否则 ping 多进程并发时互相叫不醒或叫错人。
- 端口与 IP 没做字节序转换：写进用户态的是网络序原始字节，对端口号一比较全错；ntohs/ntohl 走起。
- 队列上限 16 没实现：快发方把内存打爆，或者丢包丢到别的端口头上（各端口队列必须独立）。
- 未 bind 的端口来包没丢：队列越积越多；丢弃路径也要 free 缓冲区。
- sys_recv 直接解引用用户指针：xv6 内核没有用户页直接映射那回事，必须 copyout。
- 别信老攻略：老版本实验是 TCP socket 栈，函数名、测试名（nettests、netcat）全都不同；本页与官方 2024 页面才是准绳。
- 调试顺序建议：先 printf 确认 e1000_transmit 被调用了，再 tcpdump 看包有没有真的上线；线上没有的包在内核里怎么查都是白查。
- packets.pcap 每次启动重新录制，别拿上一次运行的现象排查这一轮的 bug。
