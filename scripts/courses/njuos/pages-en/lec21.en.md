> This lecture note was compiled into prose by the HIANA Association from the official slides of Lecture 21 of Yanyan Jiang's Spring 2026 course (jyywiki.cn, CC BY-NC 4.0) and the recorded Bilibili lecture; the slides are outlines and this page fills in the explanations and examples — it is not an official transcript. The course and lab assignments belong to the Operating Systems course group of Nanjing University; for non-commercial, on-campus study only.

## Lecture 21: Data Centers and Concurrent Programming

### 21.1 The Journey of a Token: From the Browser to the Data Center

As the concurrency part draws to a close, let us look at a real system. To chat with DeepSeek, one line of curl against the official API suffices:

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

From any corner of the earth with Internet access, this one line starts a conversation with an AI — within a few years, an entirely new piece of infrastructure shared by all of humanity has been built. Unpack this curl, and the token's journey begins. Step one is DNS resolution, domain to IP: dig api.deepseek.com +short returns more than one address — load balancing starts at the very first hop. Step two is hop-by-hop forwarding: your machine hands the packet to the default gateway ("if you don't know where it goes, throw it here"), and ISPs relay it all the way to the data center; traceroute manipulates the TTL so routers along the path vomit ICMP Time Exceeded messages, drawing each hop. Typical latency magnitudes: under 1 ms on the LAN, a few ms within a city, roughly 200 ms across countries.

At the data center, the request most likely lands first on a load balancer, which forwards it to the real application servers. curl -i reveals that api and www are different services: one answers with server: openresty in the headers, the other with something else. Once the request reaches a business node, authentication (the API key in the header), billing, auditing, and rate limiting take their turns, backed by databases, caches, and message queues; a single "place an order" action coordinates several subsystems and is itself a computation graph. The system calls and concurrent programming of this course quietly hold up all of it:

```text
HTTP/2 200
server: openresty
content-type: text/event-stream
cache-control: no-cache
connection: keep-alive
```

This architecture was forced into being. In 1999 Dan Kegel posed the C10K problem: web servers must handle ten thousand clients simultaneously. pthread_create for every request — a stack and a chunk of kernel state per thread — and badly written software collapses:

```text
while (true) {
    Request *rq = get_request();
    pthread_create(&tid, NULL, handle_request, rq);
    // poor software cannot survive the C10K test
}
```

C10K forced out epoll, Nginx, and event-driven architectures — the very reason coroutines and goroutines thrive; when concurrency climbs to tens of millions (C10M), no single machine can cope, and distribution becomes mandatory.

### 21.2 Concurrent Programming in the Data Center

A data center is a network of computing and storage resources delivering shared applications and data. Its first half was application backends: from static http pages through Web 2.0 to the mobile Internet, the "cloud" holds your personality and data (which also means a surrender of privacy); its second half, from 2022 on, is AI inference — the models on the official pages are at the scale of hundreds of billions to trillions of parameters, and that is only the per-token compute, excluding the cost of attention. Massive data processing in the data center falls into three classes: real-time "small data" — order transactions, content delivery, authentication, bullet comments, billing, video streaming; semi-offline "medium data" — periodic accounting, backups, dashboards; offline "big data" — content indexing, data mining, traffic analysis.

Every application, without exception, must deliver high throughput, low latency, and extreme reliability at once. The difficulty is distribution: P99/P999 latency (the slowest one in a hundred, one in a thousand) must not stall either — one resize that locks an entire hash table is a performance incident in the making; tens of thousands of requests hitting one server at once is a denial of service — the nationwide synchronized collapse of smart speakers during a product launch is a cautionary tale; and absolute data correctness and continuous availability are table stakes. Then the CAP theorem delivers the blow: consistency (C), availability (A), and partition tolerance (P) cannot all be had at once.

The API key is the smallest example: one key must be verifiable by many machines in parallel (true parallelism), while the user can disable it at any moment — the CAP wall, immediately. The pain you suffered in mymalloc is amplified a thousandfold in the distributed world: locks go from nanoseconds to milliseconds, plus nondeterministic delay and crashes at any moment. The way out is not patching UNIX interfaces but redesigning system interfaces for distribution: UNIX assumes reliable machines and processes and moves data to computation (pipes); distributed systems must assume everything fails and move computation to data. Google's trio is exactly such a redesign: GFS keeps data as files (byte arrays); BigTable builds a key-value database on those files for online transactions (OLTP); MapReduce restricts computation to horizontally scalable forms for offline analysis (OLAP).

Beyond that, the answer is once again "copy Promise's homework": a good-enough storage system plus functions describing the computation graph over the data is Serverless (FaaS) — express distributed flows by writing functions, and leave C10M to the cloud vendor. Functions may be retried, so most functionality needs idempotence — re-execution must not change the result:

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

### 21.3 From Token to Tensor: Inference on the GPU

do_llm_inference brings us back to the world of SIMT. What a large language model does is next-token prediction — sampling the next token from an enormous "learned" function; it is a gigantic computation graph that admits a very short generator (the course's few-hundred-line gpt.c runs GPT-2). Generating a token takes two steps: Prefill runs the whole prompt through the network and computes the "library" of Ks and Vs for every layer and head, saved as the KV Cache; Decode, for every token generated, reads the complete KV Cache, retrieves K/V to compute the "short-term memory" against the current Q, rewrites it through the fully connected layers, predicts the next token, and updates the cache. It helps to picture each attention head as a book: Q is the sentence you want completed (what am I looking for), K the table of contents (what does the book have), V the body text (what the content actually is) — read the book, form the short-term memory, and never flip back through the context.

The code of attention_forward and matmul_forward looks remarkably like mandelbrot() — and it, too, can be parallelized with spawn, SIMD, or SIMT, whichever you like. The matrix-multiply kernel of llm.c is launched like this:

```c
void matmul_forward(float* out, ..., int B, int T, int C, int OC) {
    int sqrt_block_size = 16;

    dim3 gridDim(CEIL_DIV(B * T, 8*sqrt_block_size), CEIL_DIV(OC, 8*sqrt_block_size));
    dim3 blockDim(sqrt_block_size, sqrt_block_size);
    matmul_forward_kernel4<<<gridDim, blockDim>>>(out, inp, weight, bias, C, OC);
    cudaCheck(cudaGetLastError());
}
```

The triple angle brackets ship the parameters to the GPU; the CPU returns immediately and the GPU executes the kernels in order. To squeeze further, fold SIMD into the instruction set — SIMT plus SIMD drives the decode overhead toward zero, which is precisely the Tensor Core's mixed-precision FMA (D[m×n] += A[m×k]×B[k×n]); but the real problem is never the arithmetic — it is memory movement and layout: multi-dimensional addressing, sparse data transfers, strided access, transposes, asynchronous copies — modern GPUs ship dedicated instructions such as cp.async.bulk.tensor. Zooming out, this is a whole industry chain: at the bottom, GPUs with CUDA, cuBLAS, and NCCL; in the middle, the FlashAttention and Triton compilers and the vLLM inference framework; above them, PyTorch and model distribution; at the top, applications like ollama — everything you can think of, someone is building.

Batching and throughput are the economics of the data center. One request cannot fill a GPU: inference clusters pack hundreds or thousands of concurrent requests into batches that flow through the matrix multiplies together — throughput (tokens produced per second) is stacked up by batching; latency (the gap between two tokens) is governed mostly by memory bandwidth — prefill is compute-intensive, decode is memory-intensive. For models with trillions of parameters and million-token contexts, O(n²) full attention is astronomical and must be cut down by sparsification and low-rank approximation; energy and cost thus become first-order metrics — an inference cluster's cost is electricity plus GPU depreciation, and the takeoff of GPU vendors' stock after ChatGPT exploded was absolutely foreseeable.

Journey's end: the token is born. Inside the inference cluster it crosses tensor parallelism (TP), pipeline parallelism (PP), and expert parallelism (EP), ending up as a mere integer; the backend code then runs again — auditing (models often clam up mid-generation), accounting (append to a log, update the dashboard lazily) — before the reply is packaged as an HTTP event stream (JSONL chunks pushed as they come) and travels back to your screen:

```text
HTTP/2 200
content-type: text/event-stream; charset=utf-8

data: {"id":"8fd70919-...","object":"chat.completion.chunk",
"model":"deepseek-v4-flash","choices":[{"index":0,
"delta":{"role":"assistant","content":null},"finish_reason":null}]}
```

### 21.4 Takeaways

- The journey of a token crosses the entire systems stack: browser, DNS, hop-by-hop forwarding, load balancing, authentication and billing, distributed storage, and finally a matrix multiply on the GPU;
- C10K forced out epoll and event-driven designs; CAP dictates that distributed systems must redesign their interfaces — move computation to data, and assume failures happen at any moment;
- GFS, BigTable, MapReduce, and Serverless are the distributed rewrite of "Promise's homework": describing computation graphs with functions runs all the way through;
- Prefill builds the KV Cache, Decode reads it: throughput rides on batching, latency on memory access, and energy and cost are the data center's first-order metrics;
- What the classroom teaches is not these specific technologies, but the reduction methodology you build while understanding them, ready for challenges no one has seen yet.
