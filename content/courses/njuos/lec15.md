> 本页讲义由海纳协会依据蒋炎岩老师 2026 春季学期第 15 讲的官方幻灯片（jyywiki.cn，CC BY-NC 4.0）与 B 站课堂录播整理编纂成文；幻灯片为提纲，本页补全了讲解与例子，并非官方逐字稿。课程与实验题目版权归南京大学《操作系统》课程组所有，仅限本校非商业学习交流使用。

## 第 15 讲：并发控制：同步（一）

### 15.1 从互斥到同步

上一讲的互斥实现了「不并发」：A → B 或 B → A 都可以；但它没有给确定性的机制——我们要的是「只能 A → B」。一个直接的证据：join() 还实现不了——所有线程结束之后，main 才能继续。线程天生是异步的，「各管各的」：点好外卖就不管了，送到了自然有通知。同步（synchronization）研究的就是这件事：「两个或两个以上随时间变化的量，在变化过程中保持一定的相对关系」。同步电机靠磁锁定、同步电路靠时钟信号、上课靠「10:10 整」的墙钟；时钟同步可以依托天体周期（给人用），也可以依托原子振动（高精度）；顺带一提，反人类的夏令时中国也实行过——人为拨动一小时，所有的「相对关系」跟着乱套。

把直觉写成代码，三件日常事物是同一个形状：

```c
// a synchronous circuit: state moves on the clock edge
while (!posedge(clk)) ;            // await posedge(clk)
ff_out = ff_in;

// thread join: wait until every thread has finished
spawn(T_1); spawn(T_2); /* ... */
while (!all_threads_done()) ;     // await all_threads_done()

// "see you at the gate, 23:59:59, don't be late"
study_until(23, 50, 00); goto("gate");
while (!friend_arrived()) ;       // await friend_arrived()
```

它们的共性是「握手」：等到某个条件发生，再继续分叉执行；条件现在还没发生，就一定存在某个操作会使它发生。握手的瞬间是一个全局同步点：上升沿到来、最后一个线程结束、迟到的人到达——到达同步点就确立了 happens-before 关系，回到「全局意义上容易理解」的状态。人类对「不齐」极其敏感：相差几十毫秒就能察觉，而这在计算机里已是上亿条指令的时间尺度——同步必须靠显式机制，不能靠「凑时间」。让一组乐手各自等指挥的信号再演奏一拍，就是这个模型的音乐版——课程为此写过一个「乐团同步」的演示程序。

### 15.2 条件变量：不想自旋，怎么办

等条件最直接的办法是自旋：拿锁、查条件、放锁，循环到条件成立。但自旋白白烧处理器——所有等条件的线程都在空转。那就让操作系统提供 API：条件变量。cond_wait(&cv, &lk) 一瞬间同时完成两件事：释放锁、入睡等待；等待者由 cond_signal(&cv)（唤醒一个）或 cond_broadcast(&cv)（唤醒全部）叫醒。于是有了本课的万能模板：

```c
mutex_lock(&lk);
while (!check_condition()) {   // cond can be any computation
    cond_wait(&cv, &lk);       // release lk and sleep; reacquire on wake
}
assert(check_condition());     // now the condition holds and we hold lk
mutex_unlock(&lk);
```

为什么是 while 而不是 if：被唤醒时条件可能已经不成立——别的线程可能抢先一步把资源取走；POSIX 也明文允许「无缘无故」的虚假唤醒（spurious wakeup）。所以醒来第一件事是把条件重新检查一遍，不成立就接着睡：while 循环是正确性的保险。signal 与 broadcast 的取舍：

| 维度 | cond_signal | cond_broadcast |
| --- | --- | --- |
| 唤醒谁 | 一个等待者 | 全部等待者 |
| 适用 | 只有一类等待者 | 多类等待者共用一个条件变量 |

共用一个条件变量的多类等待者，signal 可能叫醒「不该继续」的那位，真正该醒的还在睡——while 兜住了正确性，但等待者可能永远轮不上；稳妥的做法是 broadcast。

### 15.3 生产者-消费者

经典的生产者-消费者问题：生产者与消费者共享一个缓冲区——有空位才放、否则等；有数据才取、否则等；并且同一个对象的生产必须 happens-before 消费。课堂的说法：99% 的实际并发问题都能用生产者-消费者建模（调度器-工作线程 scheduler–worker 是它的化身）。先玩简化版：生产者打印左括号、消费者打印右括号，要求序列合法、嵌套深度不超过 n（n 为 3 时 ((())()) 合法；(())) 与 (((()))) 不合法）。想清楚条件——深度 d < n 可以生产，d > 0 可以消费——然后抄模板：

```c
void T_producer() {
    mutex_lock(&lk);
    while (!(depth < n)) {      // no space: wait
        cond_wait(&cv, &lk);
    }
    assert(depth < n);          // the condition holds and we hold lk
    depth++;
    printf("(");                // put the object into the buffer
    cond_broadcast(&cv);        // wake everyone who can now proceed
    mutex_unlock(&lk);
}
```

消费者完全对称：等 depth > 0，打印右括号、depth 减一、broadcast。注意生产者结尾刻意用 broadcast 而不是 signal：等待者里既有生产者也有消费者，signal 若唤醒的是另一个等空位的生产者，真正该醒的消费者还在睡——课堂特意标注的坑正打在这里。模板加上想清楚的条件，这个实验（也是绝大多数同步问题）就解决了。

### 15.4 万能同步方法：锁 + while + 条件变量

把套路一般化，就是「万能同步方法」：第一，想清楚同步的条件是什么；第二，条件不成立就 cond_wait；第三，修改可能使条件成立的共享状态之后 broadcast。同步电路、线程 join、不见不散、乐团指挥，全是这一个模板：

```c
// Thread 1: the "producer" side -- make progress
mutex_lock(&lk);
// modify shared state that may make sync_cond() true
cond_broadcast(&cv);    // wake up the waiting threads
mutex_unlock(&lk);

// Thread 2: the "consumer" side -- wait for the condition
mutex_lock(&lk);
while (!sync_cond()) {  // not yet: sleep and re-check
    cond_wait(&cv, &lk);
}
// ... continue: the condition holds and we hold lk
mutex_unlock(&lk);
```

再「奇怪」的同步条件也照解不误：三种线程死循环分别打印 <、>、_，要求屏幕上永远是 <><_ 与 ><>_ 的组合。用条件变量只需要回答一个问题——打印 <、>、_ 的条件分别是什么；把「已经打印了什么」记成状态，条件就是状态上的谓词，模板照抄。

### 15.5 计算图：同步条件的一般化

任意计算任务都可以画成有向无环的计算图 G(V, E)：节点是计算任务，边 (u, v) 表示 v 的计算用到 u 产生的值——每条边就是一个 happens-before 关系：v 开始时必须能看到 u 对共享内存的全部修改。神经网络的反向传播（PyTorch 的 autograd）、GNU Make 的依赖图、电路的并行仿真，都是这个模型；图还可以在运行中动态生长——一边计算，一边产生新节点。两种实现思路：其一，为每个节点开一个线程和一个条件变量，u 完成后给 v 计数：

```c
void T_u() {  // edge u -> v
    // ... computation of u
    mutex_lock(v->lock);
    v->n_done++;               // one more predecessor finished
    cond_signal(v->cv);        // signal is fine: a single kind of waiter
    mutex_unlock(v->lock);
}

void T_v() {
    mutex_lock(v->lock);
    while (!(v->n_done == v->n_predecessors)) {
        cond_wait(v->cv, v->lock);
    }
    mutex_unlock(v->lock);
    // ... computation of v
}
```

其二，「一个调度器 + 一组工作线程」的执行池（Executor Pool）：工作线程生产「就绪」、消费「任务」；调度器消费「就绪」、生产「任务」——还是标准的生产者-消费者，生产 happens-before 消费，同一个模板。

### 15.6 Takeaways

- 同步与互斥是并发控制的两个基本问题：互斥管「不同时」，同步管「有先后」；
- 锁 + while + 条件变量是万能同步方法：想清楚条件，其余抄模板；
- 等待必须写成 while：虚假唤醒与「被人抢先」随时可能发生；
- 生产者-消费者是绝大多数实际并发问题的模型；计算图把任意 DAG 上的并行归约为「生产 happens-before 消费」。

### 15.7 阅读材料

- OSTEP 第 30 章（Condition Variables）；
- man pthread_cond_wait(3)：虚假唤醒的官方表述，值得亲手读一遍；
- 第 16 讲（并发控制：同步（二））接续信号量与更复杂的同步问题。
