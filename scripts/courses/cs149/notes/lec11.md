# 第 11 讲：内存一致性

> 本页是海纳协会依据 Stanford CS149（Kayvon Fatahalian、Kunle Olukotun）官方课表主题与 CMU 15-418 官方幻灯片自编的中英双语讲义整理稿。课程内容 © Stanford University 与 Carnegie Mellon University；整理稿仅供本校师生内部非商业学习交流使用，不得对外转载。

第 10 讲解决了「多个核的缓存副本如何对同一个地址保持一致」；但共享内存编程真正要面对的顺序问题更宽：当程序读写**多个不同地址**时，其他处理器看到的这些操作是什么顺序？这就是本讲的内存一致性（memory consistency）问题。我们先分清容易混淆的 coherence 与 consistency，把顺序一致性（SC）当作基准模型，再看真实处理器为什么只承诺更弱的模型，以及 C++ 如何把内存序写成代码。本页是协会自编的非官方整理稿，不能代替正式讲座。

## 先分清：缓存一致性与内存一致性

缓存一致性（coherence）是**单地址**层面的事：对同一个地址，各核副本最终收敛、写不裂开、操作的相对顺序有统一认识；它的承诺不出这个地址，对跨地址的先后只字未提。

内存一致性模型（consistency model）是体系结构与软件之间关于**整个内存**的合同：不管落在哪个地址，模型规定全部访存以怎样的全局顺序「看起来」发生。写缓冲、乱序执行、编译器优化都会扰动实际顺序，模型划定哪些扰动合法。口诀：**coherence 管单地址，consistency 管多地址的全局顺序**。

## 顺序一致性

最直观的基准是 Lamport 的顺序一致性（sequential consistency，SC）：存在一个把全部访存排成一列的全局总序，每个处理器的程序序（program order）在总序中原样保留；任何执行结果都必须等价于按某个这样的总序顺序执行的结果。形式化地：

$$
\exists\, <_{\mathrm{global}} \;\; \text{(a total order of all memory ops)} \;\; \text{s.t.} \;\; <_{\mathrm{po}}^{\,(i)} \subseteq <_{\mathrm{global}} \;\; \text{for every processor } i
$$

直觉图像：所有核经一个单刀开关接内存，一次放行一个访存、放行瞬间全局可见。SC 只要求执行「看起来像」这样一列；每个核自己的读写一定按程序次序出现。

## 经典例子：生产者的 flag 与 data

并发编程里最常见的同步模式是「先写数据、再立旗子」：生产者把结果写进 data，再把 flag 从 0 改成 1；消费者自旋等 flag 变 1，然后读 data。两个变量都是普通 int：

```cpp
int data = 0;
int flag = 0;

// Thread A (producer)                  // Thread B (consumer)
data = 42;                              while (flag == 0) { /* spin */ }
flag = 1;                               printf("%d\n", data);
```

SC 下有一条重要保证：只要 B 的循环退出（读到了 flag == 1），随后读 data **必然**得到 42。写成总序：A 的程序序给了 `W(data) < W(flag)`；B 读到 1 说明 `W(flag) < R(flag)`；B 的程序序又给了 `R(flag) < R(data)`；串起来 `W(data) < W(flag) < R(flag) < R(data)`，B 读到的一定是 42。

在真实的弱序硬件上，这条保证会消失：生产者侧写缓冲可能让 W(flag) 先于 W(data) 可见，消费者侧乱序可能把读 data 提前，B 可能打印 0。注意**每个变量各自的 coherence 都没被破坏**，坏掉的是跨地址顺序；MESI 再正确也代替不了内存一致性模型——两者管的问题不同。

## 弱一致性与释放一致性

处理器为什么不安于 SC？为了性能：写缓冲让后面的写先走，读不等前面不相关的写，相邻的写可合并——访存流水更满，代价是普通访存不再保序。真实指令集因此都弱于 SC：x86 是较强的 TSO（允许读越过写），ARM、POWER 更弱，普通读写几乎可任意相对移动，只对带屏障语义的指令负责。

释放一致性（release consistency）给出折中：普通 load/store 可任意重排，另设两类同步点——**acquire**（拿锁、等旗子）禁止之后的访存提前，**release**（放锁、立旗子）禁止之前的访存滞后；同步点像栅栏划界，之间的普通操作随便飞。锁的正确实现自带这对屏障，规范加锁的临界区内部感知不到重排。

$$
\text{store}_{\mathrm{rel}}(f)=1 \;\;\xrightarrow{\;\text{syncs-with}\;}\;\; \text{load}_{\mathrm{acq}}(f)=1 \;\;\Longrightarrow\;\; \text{store}(d) \prec \text{load}(d)
$$

这条式子读作：release 写与读到新值的 acquire 读之间形成「同步于」边，release 之前的所有写对 acquire 之后可见。回到旗子例子：写旗子用 release、读旗子用 acquire，SC 的推理就重新成立——见到旗子必见数据。

## 编译器也会重排：volatile 不够

一致性模型约束的是**硬件**；重排还有一层在编译器——它可以把循环里对 data 的读提到循环外缓存进寄存器、合并不相干的写、按需交换次序，只要单线程语义不变。只给硬件加 fence，挡不住编译器。

C/C++ 的 `volatile` 只承诺「对该对象的访问不省略、不合并、按程序中出现的次序发出」：它不提供原子性、不生成硬件屏障、也不约束其他变量的重排，挡不住数据竞争。跨线程同步的正确工具是 `std::atomic` 加显式内存序。

## C++ 原子与内存序

C++11 起用 `std::atomic` 与 `memory_order` 把原子性、编译器约束、硬件屏障一次表达清楚：

```cpp
int data = 0;
std::atomic<int> flag{0};

// Thread A (producer)                  // Thread B (consumer)
data = 42;
flag.store(1, std::memory_order_release);
                                        while (flag.load(std::memory_order_acquire) == 0) { }
                                        printf("%d\n", data);   // guaranteed 42
```

`memory_order_relaxed` 只保原子性、不管顺序；`acquire`/`release` 按上文的规则成对使用；默认的 `memory_order_seq_cst` 还让所有 seq_cst 原子操作共享一个全局总序，相当于只对这些操作恢复 SC。实用建议：能用锁就先加锁；无锁代码先用默认 seq_cst 求正确，测出瓶颈再把有把握处降到 acquire/release。

## 本讲小结

- coherence 管单地址的可见性与顺序，consistency 管全部地址的全局顺序，二者不能互相顶替。
- 顺序一致性 = 存在一个保留全部程序序的全局总序；SC 下「见到旗子必见数据」。
- 真实处理器为性能弱于 SC：普通访存可重排，靠 acquire/release 或 fence 划界；锁自带屏障。
- 编译器也会重排，volatile 不解决同步；跨线程用 std::atomic 加显式内存序。

下一讲把「锁」放到放大镜下：锁怎么实现、怎么拆细，以及无锁编程要付出什么思考代价。
