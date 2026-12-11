> 本页讲义由海纳协会依据蒋炎岩老师 2026 春季学期第 21 讲的官方幻灯片（jyywiki.cn，CC BY-NC 4.0）与 B 站课堂录播整理编纂成文；幻灯片为提纲，本页补全了讲解与例子，并非官方逐字稿。课程与实验题目版权归南京大学《操作系统》课程组所有，仅限本校非商业学习交流使用。

## 第 21 讲：数据中心和并发编程

### 21.1 一个 Token 的旅程：从浏览器到数据中心

并发部分收官，看一个真实系统。想和 DeepSeek 聊天，对着官方 API 只需要一行 curl：

```text
curl https://api.deepseek.com/chat/completions \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer ${DEEPSEEK_API_KEY}" \
  -d '{
        "model": "deepseek-v4-flash",
        "messages": [
          {"role": "user", "content": "Hooo."}
        ],
        "stream": true
      }'
```

在地球上任何能接入互联网的角落，这一行都能启动一次与 AI 的对话——短短几年，一套全人类共用的全新基础设施就已经建成。拆开这行 curl，Token 的旅程开始了。第一步是 DNS 解析，把域名变成 IP：dig api.deepseek.com +short 返回的地址不止一个——DNS 在第一跳就开始做负载均衡。第二步是逐跳转发：你的机器先把包交给默认网关（「不知道往哪走就往这扔」），再由 ISP 一路接力到数据中心；traceroute 靠操纵 TTL 让沿途路由器吐出 ICMP Time Exceeded，把每一跳画出来。典型的延迟量级：局域网不到 1 毫秒、同城几毫秒、跨国约 200 毫秒。

到了数据中心，最先接住请求的大概率只是一台负载均衡器，它把请求转发给真正的业务服务器。用 curl -i 可以看到 api 与 www 是两个不同的服务：一个响应头里是 server: openresty，另一个是别的。业务节点收到请求后，鉴权（Header 里的 API key）、计费、审计、频率限制轮番上阵，后面还连着数据库、缓存、消息队列；一个「下单」动作要联动多个子系统，本身就是一张计算图。我们课程里学的系统调用与并发编程，默默支撑着这一切：

```text
HTTP/2 200
server: openresty
content-type: text/event-stream
cache-control: no-cache
connection: keep-alive
```

这套架构是被逼出来的。1999 年 Dan Kegel 提出 C10K 问题：web 服务器要能同时应付一万个客户端。每来一个请求就 pthread_create 一个线程——每个线程一个栈、一份内核状态——软件写得不好就撑不住：

```text
while (true) {
    Request *rq = get_request();
    pthread_create(&tid, NULL, handle_request, rq);
    // poor software cannot survive the C10K test
}
```

C10K 逼出了 epoll、Nginx 与事件驱动架构，也正是协程与 goroutine 大行其道的原因；等并发涨到千万级（C10M），单机彻底无能为力，必须走向分布式系统。

### 21.2 数据中心里的并发编程

数据中心是一组联网的计算与存储资源，支撑共享的应用与数据。它的上半场是应用后端：从静态的 http 页面，到 Web 2.0 与移动互联网，「云端」存着你的个性与数据（也意味着隐私的让渡）；下半场自 2022 年起是 AI 推理——官方页面里的模型已是千亿乃至万亿参数的量级，而且每个 token 的计算量还不包括 attention 的成本。数据中心里的海量数据处理天然分三类：实时的「小数据」——订单事务、内容分发、用户鉴权、弹幕、计费、视频串流；半离线的「中数据」——周期记账、备份、数据看板；离线的「大数据」——内容索引、数据挖掘、流量分析。

所有应用，无一例外，都要同时满足高吞吐、低延迟与超高可靠。难点在分布式：P99、P999 延迟（最慢的千分之一、万分之一请求）也不能卡——一个把整张哈希表锁住的扩容就能酿成性能事故；数万请求同时涌向一台服务器就是拒绝服务（DoS）——发布会上全国的小爱音箱同步瘫痪即是前车之鉴；还要保证数据的绝对正确与服务的持续可用。而 CAP 定理给了当头一棒：数据一致（C）、时刻可用（A）、容忍机器离线（P）三者不可兼得。

API key 就是最小的例子：一个 key 要能被多台机器同时校验（真正的并行），用户还能随时 disable 它——立刻撞上 CAP 的墙。你在 mymalloc 里吃过的苦，分布式场景放大千倍：锁的代价从纳秒级涨到毫秒级，还要应付随时发生的非确定性延迟与宕机。出路不是修补 UNIX 的接口，而是为分布式重新设计系统接口：UNIX 假设机器与进程可靠、把数据带给计算（管道），分布式系统必须假设一切都会失败、把计算带给数据。Google 的三件套正是这样的重新设计：GFS 让数据依然是文件（字节数组）；BigTable 在文件之上构建 key-value 数据库，解决在线事务（OLTP）；MapReduce 限制计算必须能横向扩展，解决离线分析（OLAP）。

再往后，答案又一次是「抄 Promise 的作业」：足够好的存储系统，加上描述数据上计算图的函数，就是 Serverless（FaaS）——用函数的写法表达分布式流程，C10M 交给云厂商去头疼。函数允许重试，因此大部分功能需要幂等性——重复执行不改变结果：

```text
const dynamo = new AWS.DynamoDB.DocumentClient();
exports.handler = async (event) => {
    const apiKey = event.headers['Authorization']?.replace('Bearer ', '');
    const user = await dynamo.send(new GetCommand({
        TableName: 'APIKeys', Key: { apiKey }
    })).Item;
    if (!user || user.disabled) {
        return { statusCode: 401, body: ... };
    }
    return {
        statusCode: 200,
        body: do_llm_inference(...),  // the only part left for us
    }
}
```

### 21.3 从 Token 到 Tensor：GPU 上的推理

do_llm_inference 把我们带回 SIMT 的世界。大语言模型做的是 next-token prediction——从一个「学到的」巨大函数里采样出下一个 token；它是一张极大的计算图，却存在一个很短的生成器（课程实验里几百行 C 的 gpt.c 就能跑通 GPT-2）。生成一个 token 分两步：Prefill 把整个 prompt 过一遍，算出每一层、每个头的「书库」——K 和 V，保存为 KV Cache；Decode 每生成一个 token，就读取完整 KV Cache，取出 K/V 与当前的 Q 计算「短时记忆」，再经全连接层重写，预测下一个 token 并更新 KV Cache。把每个注意力头想成一本「书」很有帮助：Q 是你要补全的句子（我在找什么），K 是目录（书里有什么），V 是正文（具体内容是什么）——读完书生成短时记忆，不必再回头翻 context。

attention_forward、matmul_forward 的代码与 mandelbrot() 何其相似——它们同样可以随意用 spawn、SIMD、SIMT 任何一种方式并行化。llm.c 的矩阵乘内核这样启动：

```c
void matmul_forward(float* out, ..., int B, int T, int C, int OC) {
    int sqrt_block_size = 16;

    dim3 gridDim(CEIL_DIV(B * T, 8*sqrt_block_size), CEIL_DIV(OC, 8*sqrt_block_size));
    dim3 blockDim(sqrt_block_size, sqrt_block_size);
    matmul_forward_kernel4<<<gridDim, blockDim>>>(out, inp, weight, bias, C, OC);
    cudaCheck(cudaGetLastError());
}
```

三重尖括号把参数发往 GPU，CPU 立即返回，GPU 内部按顺序执行所有 kernel。还想压榨，可以把 SIMD 引入指令集——SIMT 加 SIMD 让指令译码的开销趋近于零，这就是 Tensor Core 的混合精度 FMA（D[m×n] += A[m×k]×B[k×n]）；但真正的难题从来不是算术，而是内存的移动与布局：多维寻址、稀疏数据搬运、跨步访问、转置、异步拷贝——现代 GPU 为此准备了 cp.async.bulk.tensor 这类专门指令。回头看，这是一整条产业链：底层是 GPU 与 CUDA、cuBLAS、NCCL；中层是 FlashAttention、Triton 编译器与 vLLM 推理框架；再上是 PyTorch 与模型分发；顶层是 ollama 这类应用——你能想到的一切，都有人做。

批处理与吞吐是数据中心的经济学。单个请求喂不满一颗 GPU：推理集群把成百上千个并发请求拼成批次一起过矩阵乘法，吞吐（每秒产出的 token 数）靠批处理堆上去；延迟（两个 token 之间的间隔）则主要由访存带宽决定——prefill 算力密集，decode 访存密集。对万亿参数、百万上下文的模型，O(n²) 的 full attention 是天文数字，必须靠稀疏化、低秩化来削减；于是能耗与成本成为第一性的指标——推理集群的成本是电费与 GPU 折旧，ChatGPT 爆火之后 GPU 厂商股价的起飞，绝对是可以预见的。

旅程的终点：token 生成了。它在推理集群内穿越张量并行（TP）、流水线并行（PP）、专家并行（EP），最终只是一个整数；后端代码再次开始执行——审计（模型经常生成到一半闭嘴）、记账（追加到日志再延迟更新到看板）——然后打包成 HTTP 事件流（event-stream，按 JSONL 一段段推送），原路返回你的屏幕：

```text
HTTP/2 200
content-type: text/event-stream; charset=utf-8

data: {"id":"8fd70919-...","object":"chat.completion.chunk",
"model":"deepseek-v4-flash","choices":[{"index":0,
"delta":{"role":"assistant","content":null},"finish_reason":null}]}
```

### 21.4 Takeaways

- 一个 Token 的旅程贯穿整个计算机系统栈：浏览器、DNS、逐跳转发、负载均衡、鉴权计费、分布式存储，最后落在 GPU 的矩阵乘法上；
- C10K 逼出 epoll 与事件驱动；CAP 决定分布式系统必须重新设计接口——把计算带给数据、假设失败随时发生；
- GFS、BigTable、MapReduce 与 Serverless 是「Promise 作业」的分布式重写，用函数描述计算图的思路一路贯通；
- Prefill 建 KV Cache、Decode 读 KV Cache：吞吐靠批处理，延迟看访存，能耗与成本是数据中心的第一性指标；
- 课堂的意义不是记住这些技术，而是在理解它们的过程中，练出面对未知挑战的还原能力。
