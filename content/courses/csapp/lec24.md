> 本讲义由海纳协会依据 CMU 15-213/18-213 Fall 2015 官方幻灯片与《深入理解计算机系统（Computer Systems: A Programmer's Perspective，第 3 版）》自编，用于站内双语教学；概念与例题版权归原课程组与教材作者所有，仅限本校非商业学习交流使用。

## 第 24 讲：同步：基础

badcnt 的教训是：共享变量的多步操作会被任意打断。治本的办法是给「一整段操作」加一道门，让任何时刻至多一个线程待在门里——同步（synchronization）研究的就是怎么造这道门。本讲的主角是信号量（semaphore）：先讲清它的 P/V 原子操作与互斥锁用法，再用它解三道经典题——有界缓冲区（生产者-消费者）、读者-写者锁，以及把它整个套进并发服务器的 sbuf 包；最后归纳使用信号量的顺序规则。

### 信号量：P 与 V

信号量 s 是一个非负整数，配两个原子操作，由 Dijkstra 于 1965 年提出。P（源自荷兰语 proberen，「测试」）：等 s 大于 0 就减 1 后返回；s 等于 0 就把当前线程挂起排队，直到别人 V 了它才能减 1 通过。V（verhogen，「增加」）：把 s 加 1；若有线程在排队等它，唤醒一个。P 和 V 都是原子的——内核保证加减与「检查、睡觉、唤醒」不会互相穿插，多个线程同时 P 同一个信号量时，它们被串行化，谁先谁后由内核定，但不会撕裂。

为什么 P 与 V 必须原子？设想两个线程同时对一个值为 1 的信号量 P：若「检查大于 0、减 1」这两步可以被打断，两个线程都看到 1、都减成功、一起挤进门——badcnt 原样复发在信号量自己身上，同步工具反而成了竞态现场。内核用关中断、自旋锁等手段把这段极短代码做成不可分割的整体；同步工具自身的正确性，是一切并发推理的地基。

Posix 接口与初始化、销毁如下（信号量是内核对象，多个线程共享同一个 sem_t）：

```c
sem_t s;
sem_init(&s, 0, 1);   /* 0: shared between threads, 1: initial value */
sem_wait(&s);         /* P(s): decrement or sleep */
sem_post(&s);         /* V(s): increment and wake one waiter */
sem_destroy(&s);      /* free resources */
```

把信号量初始化为 1，它就是一把互斥锁（mutex）：P 进门、V 出门，中间的代码段就是临界区（critical section）——任何时刻至多一个线程在内。用两行给 badcnt 止血：

```c
void *count(void *arg) {
    int i;
    for (i = 0; i < 10000000; i++) {
        P(&mutex);            /* enter the critical section */
        cnt++;
        V(&mutex);            /* leave the critical section */
    }
    return NULL;
}
```

为什么这样就不丢更新了？P(&mutex) 之后，做加法的线程拿到了门内唯一的席位，load/add/store 三条指令作为一个整体相对于其他线程执行——其他线程全部堵在 P 上，等门内的人 V 出来才有下一位进。两个 1000 万次循环的最终结果铁定是 2000 万。注意前提：所有会碰 cnt 的线程都必须过同一道门，漏掉一个 P，门就白造了。

### 生产者-消费者：有界缓冲区

并发编程里出镜率最高的场景：生产者线程往缓冲区放条目，消费者线程从缓冲区取条目，缓冲区容量为 n。malloc 的空闲块链表与内核待处理请求队列、上一讲事件服务器的「主线程 accept、工作者处理」、Unix 管道与文件系统缓存——本质全是它。

解法用三个信号量：mutex 初始化为 1，负责「缓冲区任何时刻至多一方操作」；slots 初始化为 n，数还空着的槽位；items 初始化为 0，数已放入的条目。slots 与 items 互为镜像，两者的值加起来恒等于 n。

| 信号量 | 初值 | 语义 |
| --- | --- | --- |
| mutex | 1 | 同时至多一个线程操作缓冲区 |
| slots | n | 还能放几个条目（空位数） |
| items | 0 | 已放进几个条目（占位数） |

```c
sem_t mutex, slots, items;

sem_init(&mutex, 0, 1);
sem_init(&slots, 0, n);        /* buffer capacity n */
sem_init(&items, 0, 0);

void insert_item(int item) {
    P(&slots);                 /* wait for a free slot */
    P(&mutex);                 /* lock the buffer */
    add_item(item);
    V(&mutex);
    V(&items);                 /* announce an item */
}

int remove_item(void) {
    int item;
    P(&items);                 /* wait for an item */
    P(&mutex);                 /* lock the buffer */
    item = take_item();
    V(&mutex);
    V(&slots);                 /* announce a free slot */
    return item;
}
```

正确性靠三条不变式成立：其一，items.value 精确等于缓冲区里的条目数，slots.value 精确等于空位数，两者之和恒为 n——所以条目数永远不会超过容量，生产者想在满仓时硬塞就会睡在 P(&slots) 上。其二，P(&mutex) 与 V(&mutex) 之间是临界区，任何时刻至多一个线程在动缓冲区本体（数组、读写指针），并发访问被串行化。其三，等待的语义正确：消费者在空仓时睡在 P(&items) 上，生产者每放一个条目就 V(&items) 唤醒一个；反之亦然。

P 的先后顺序在这里有讲究：insert 里先 P(&slots) 再 P(&mutex)——「先占名额，再进屋」。如果反过来先拿锁再等空位，缓冲区满时生产者会抱着 mutex 睡在 P(&slots) 上，消费者进不去 remove，也就永远没有人腾出空位或 V(&mutex)——整组线程互相等待，谁也动不了，这就是死锁（deadlock）。一句话：绝不能在持锁的时候做可能睡觉的事。

### 读者-写者锁

互斥锁一刀切地「一个门里只准一个人」。但很多访问其实是只读的：读与读不冲突，读与写、写与写才冲突。读者-写者锁（readers-writer lock）细化了这条规则：读共享，写独占。数据库、缓存这类「大量查询、少量修改」的结构用它能把并行度放大很多。

用信号量实现：写门 w 是一把二元信号量；读者们要共享地进门，需要互相配合——用 mutex 保护一个计数器 readers，第一个进门的读者替全体锁上写门，最后一个出门的读者把写门还回去：

```c
int readers = 0;                  /* readers currently inside */
sem_t mutex, w;                   /* mutex protects readers, w gates writers */

void reader(void) {
    P(&mutex);
    readers++;
    if (readers == 1)              /* first reader locks out writers */
        P(&w);
    V(&mutex);

    /* ... reading happens here ... */

    P(&mutex);
    readers--;
    if (readers == 0)              /* last reader lets writers in */
        V(&w);
    V(&mutex);
}

void writer(void) {
    P(&w);
    /* ... writing happens here ... */
    V(&w);
}
```

这个基础版本先到先得，但两种极端都会出事。若给写者优先——写者一到，后续读者都得排到它后面——读者流足够密时读者会被无限推后，饿死。若完全不管顺序——读者源源不断、写门一次次被新读者抢先续上——写者同样饿死。工程上的折中是按到达顺序排队：写者已在等时，新来的读者不许插到它前面（近似先来先服务 FCFS），两类角色都有机会轮到。教训：任何锁策略都要明说「谁可能等多久」，否则饿死只是时间问题。

### 基于信号量的并发服务器：sbuf 包

把生产者-消费者整个套到网络服务器上：主线程 accept 到新连接，把连接描述符「生产」进缓冲区；一组预先创建的工作者线程从缓冲区「消费」描述符去服务。教材把这块缓冲区做成 sbuf 包（slot buffer）——一个环形数组加三个信号量，和上一节的解法逐字对应：

```c
typedef struct {
    int *buf;          /* buffer array */
    int n;             /* maximum number of slots */
    int front;         /* buf[(front+1)%n] is the first item */
    int rear;          /* buf[rear%n] is the last item */
    sem_t mutex;       /* protects accesses to buf */
    sem_t slots;       /* counts available slots */
    sem_t items;       /* counts items in buf */
} sbuf_t;

void sbuf_insert(sbuf_t *sp, int item) {
    P(&sp->slots);
    P(&sp->mutex);
    sp->buf[(++sp->rear) % (sp->n)] = item;
    V(&sp->mutex);
    V(&sp->items);
}

int sbuf_remove(sbuf_t *sp) {
    int item;
    P(&sp->items);
    P(&sp->mutex);
    item = sp->buf[(++sp->front) % (sp->n)];
    V(&sp->mutex);
    V(&sp->slots);
    return item;
}
```

服务器主循环与工作者线程的分工一目了然：主线程只干 accept 与 sbuf_insert，工作者线程 detach 自己后循环 sbuf_remove、echo、close。accept 与服务解耦之后，慢客户端至多占用一个工作者，主线程永远响应新连接——这正是 Proxy Lab 把串行代理升级为并发的现成模板：

```c
while (1) {
    connfd = accept(listenfd, ...);    /* main thread: the producer */
    sbuf_insert(&sbuf, connfd);
}

void *worker(void *vargp) {            /* worker threads: consumers */
    pthread_detach(pthread_self());
    while (1) {
        int connfd = sbuf_remove(&sbuf);
        echo(connfd);
        close(connfd);
    }
}
```

### 信号量的使用规则

- 同一临界区必须 P 在前、V 在后、严格配对；每个可能触碰共享数据的线程都要走同一道门，漏一个就全盘皆输。
- 计数型信号量（slots、items 这类「资源名额」）的 P 要放在互斥锁的 P 之前——先占名额，再进屋；V 的顺序相对自由。
- 绝不能在持锁时做可能睡觉的事：临界区里只做内存操作，不调用 read/write/P 这类可能阻塞的函数，否则极易死锁；持锁时间越短越好。
- P 失败没有「重试」一说：P 要么通过要么睡觉，代码里不要写「先检查再 P」的试探——检查与 P 之间的窗口正是竞态本身。
- 排查死锁的通用思路：把所有锁编号，画出每个线程「已持有、正等待」的关系，找环路（下一讲展开）。

### 本讲小结

- 信号量 = 非负整数 + 原子的 P（减/睡）与 V（加/唤）；初始 1 即互斥锁，P 进 V 出构成临界区。
- 生产者-消费者三信号量：mutex（1）管互斥、slots（n）数空位、items（0）数条目；不变式「items + slots = n」「至多一方动缓冲区」保证有界与安全。
- P 的顺序规则：先占名额再进屋；持锁时绝不睡眠——满仓时抱着锁睡就是教科书级死锁。
- 读写锁读共享写独占；写优先与纯先到先得各有饿死风险，排队（写者等时读者不插队）是折中。
- sbuf 包把生产者-消费者封装成环形缓冲区；主线程 accept 生产、工作者线程消费，是并发服务器与 Proxy Lab 的通用骨架。
