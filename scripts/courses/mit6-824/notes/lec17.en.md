# Lecture 17: AWS Lambda (Guest Lecture by Marc Brooker)

> This page is adapted from the official MIT 6.5840 lecture notes (© MIT, Robert Morris / Frans Kaashoek), for non-commercial study within the HIANA association only. Read the assigned paper alongside this page.

This lecture has no public recording; please rely on the notes and the paper.

This is a guest lecture by Marc Brooker, VP/Distinguished Engineer at Amazon Web Services,
about AWS Lambda — specifically container loading and SnapStart. The official source is a slide
deck, so this page organizes the slides into a continuous narrative; the assigned paper
(*On-demand Container Loading in AWS Lambda*, USENIX ATC '23) supplies the details and the
numbers.

## What Is AWS Lambda?

"AWS Lambda is a compute service that runs your code in response to events and automatically
manages the compute resources."

Why did AWS build such a service?

- Building scalable, fault-tolerant systems is hard.
- Driving high hardware utilization is hard; multi-tenancy makes it easier.
- The cloud needs glue.
- Is code close to data more efficient?

Lambda is part of a category of cloud compute offerings sometimes called Function-as-a-Service
(FaaS). Customers upload code, and Lambda runs it in response to events and bills by request;
the compute resources behind it are managed entirely by the service. First launched in 2015,
Lambda today runs millions of times per second over millions of unique customer workloads. A
big attraction is scale-up in less than a second — often as quickly as 50ms — which customers
have come to call the cold-start time.

## From .zip Files to Container Images

When Lambda first launched, functions were limited to 250MB of code and dependencies, packaged
as a compressed archive (.zip). In 2020, Lambda added support for deploying container images as
large as 10GiB, letting customers bring much larger code bases and standard container tooling
(such as Docker) to the service:

| | Before | After |
|---|---|---|
| Maximum package size | 250MB | 10GB |
| Packaging | Code or .zip | Container image |
| Tooling | Custom tools | Standard tools |

And the hard part: do all of this **without slower cold starts!**

Why did customers want container images at all? The paper's broader lessons observe that
customers use containers as "static linking in the large" dependency closures: a way to build,
test, and deploy a function together with all its dependencies in one atomic unit, when
traditional static linking is unavailable or inconvenient. But containers are also highly
inefficient in this role — they drag along far more data than the function needs — which is
exactly why deduplication and sparse loading turn out to be necessary.

The scale is what makes everything hard. From the paper: Lambda must support adding up to
15,000 new containers per second for a single customer (and much more in aggregate), millions
of requests per second, millions of unique workloads, and start-up times as low as 50ms. Simply
moving and unpacking a 10GiB image for each of those 15,000 containers would require 150 Pb/s
of network bandwidth.

## Three Observations That Make It Feasible

To achieve the scalability and cold-start latency goals, the team took advantage of three
factors that simplify the problem:

1. **Cacheability.** While Lambda serves hundreds of thousands of unique workloads, large scale-up spikes tend to be driven by a smaller number of images, suggesting that the workload is highly cacheable.
2. **Commonality.** Many popular images are based on common base layers (such as AWS's own base layers, or open source offerings like Alpine). Caching and deduplicating these common base layers reduces data movement for all containers that build on them.
3. **Sparsity.** Most container images contain lots of files, and file contents, that applications don't need at startup (or potentially ever). Harter et al found that on average only 6.4% of container data is needed at startup.

The goal, in one sentence from the slides: find a way, invisible to applications, to load data
on demand and deduplicate common data. The solution the team built combines caching,
deduplication, erasure coding, and block-level demand loading — invisible to customers, who
simply upload a container image to a convenient repository.

## The Execution Model: Firecracker MicroVMs

Requests to execute a function (invokes) arrive at a load-balanced, stateless frontend, which
loads the request's metadata, performs authentication and authorization, and asks the Worker
Manager for capacity. The Worker Manager is a stateful, sticky load balancer: for every unique
function it tracks what capacity exists and where, and predicts when new capacity will be
needed. If capacity exists, the frontend forwards the request payload to a worker; otherwise
the Worker Manager picks a worker with free CPU and RAM and starts a new sandbox there, after
which the frontend is notified and the function executes.

Each Lambda worker runs a small controller process (the Micro Manager), some logging and
monitoring agents, and a large number of MicroVMs. Each MicroVM runs the code of a single
function for a single customer, and is built on the Firecracker hypervisor (Agache et al,
"Firecracker: Lightweight Virtualization for Serverless Applications", 2020). Inside the
MicroVM are a minimized Linux guest kernel, a small shim that provides Lambda's programming
model, any provided runtime (e.g. the JVM for Java or CoreCLR for .NET), and the customer's
code and libraries.

Security is the key concern: customer code and data are not trusted, and the only communication
between the workload inside the MicroVM and the shared worker components is over a simple,
well-tested, formally verified implementation of virtio (specifically virtio-net and
virtio-blk).

One slide marks a spot on this stack: "Insert lies here." The block device that the guest sees
is a lie — it claims to contain the whole container filesystem, but the data is actually
fetched on demand, as the guest reads it. The lie is load-bearing: the guest gets an ordinary
ext4 filesystem it can mount, with unmodified applications and libraries, while the data behind
it arrives only as needed.

In the first-generation architecture, when a new MicroVM was created, the Worker downloaded the
function image (a .zip file up to 250MiB) from Amazon S3 and unpacked it into the guest's
filesystem before the MicroVM could do any work. That model is simple and works well for small
images, but it requires the full archive to be downloaded and unpacked before startup —
hopeless for 10GiB images. The team wanted to avoid this blocking download, and to avoid the
storage cost of unpacking the entire archive when only part of it is used.

## Container Images Are Not Filesystems

But… container images aren't filesystems. Per the OCI image specification, a container image is
a stack of tarball layers, overlaid at runtime using overlayfs. Prior systems such as Slacker
(Harter et al, FAST '16) and Starlight do lazy loading at the filesystem level — a natural fit
for containers, but not the right approach for Lambda: the inherent complexity of filesystems,
and the additional complexity of overlaying multiple filesystems, would unacceptably increase
the attack surface of Lambda's shared components. Instead, Lambda kept the block-level
virtio-blk interface between the MicroVM guest and the hypervisor, performs all filesystem
operations inside the guest, and does sparse loading at the block level. Later systems
approached the same problem from other directions — DADI also loads at block level, but
peer-to-peer and without deduplicating as widely; FaaSNet works at the layer level and does not
appear to deduplicate; Cntr and Yolo break images into classes of data by how urgently they are
needed at startup.

## Deterministic Flattening and 512 KiB Chunks

The first step is to collapse the container image into a block device image. At
function-creation time — a low-rate control-plane process; even the most aggressive adopters of
continuous integration make changes on the order of minutes, while function invocation can
happen up to millions of times a second — a deterministic flattening process applies each
tarball in order to create a single ext4 filesystem.

The flattener is deliberately deterministic: it is serial, and it deterministically chooses
normally-variable parameters like modification times. Any nondeterminism would make
byte-identical files come out as different blocks, and block-level deduplication would quietly
evaporate. As it is, blocks of the filesystem that contain unchanged files are identical for
all containers that share common base layers, so the flattened images deduplicate at block
level.

The flattened filesystem is then broken into fixed-size chunks of 512 KiB, which are uploaded
to the origin tier of a three-tiered cache. Chunks are named according to their content, so
chunks with the same content have the same name and can be cached once — deduplication without
a central directory or index. The chunk size is a trade-off: smaller chunks deduplicate better
(by minimizing false sharing) and suit workloads with random access; larger chunks reduce
metadata size and request count, and give natural read-ahead for sequential access. The optimal
value, the paper notes, will change as the system and its workloads evolve.

Deduplication pays off in practice: about 80% of newly uploaded functions have zero unique
chunks (mostly automated CI/CD re-uploads); among the rest, the mean upload contains 4.3%
unique chunks (median 2.5%). Overall, deduplication reduces storage by as much as 23x.

## Loading Blocks On Demand

But… real storage is really fast (under 100 μs), so loading on demand must be really fast too.
To take advantage of sparsity, the system loads — and stores — only the data the application
needs, ideally at the time it needs it. Two components were added to each worker:

- A per-function local agent, which presents a block device to the per-function Firecracker hypervisor (via FUSE), forwarded through the existing virtio interface into the guest, where the guest kernel mounts it.
- A per-worker local cache, which caches the chunks frequently used on that worker and talks to the remote cache tiers.

Each new MicroVM gets two virtio block devices: a root device that is the same for all
MicroVMs, and the agent-backed device holding the container filesystem. When the application
reads a block, the read is served by the guest kernel's page cache if it can be; otherwise it
becomes a virtio-blk request, processed by Firecracker and handed off to the local agent. The
agent reads the containing chunk from the local cache if it is present, or fetches it from the
tiered cache.

Writes go to a per-MicroVM block overlay on encrypted storage on the worker; a page-granularity
bitmap records whether each page should be read from the overlay or from the backing container
image (writes from the guest that don't cover a whole page require a read-modify-write). This
page-level copy-on-write lets the MicroVM guest handle both reads and writes while keeping the
data in the local cache — and in all other caching tiers — immutable, so it can be shared
across multiple guests.

## A Three-Tier Cache

The chunks live in a three-tier cache:

- **L1 — the on-worker local cache.** "Really fast storage with the Lambda worker": end-to-end reads from the local cache return in well under a millisecond. (The slide's latency figures are, in the speaker's words, "fake data, aimed to give the general idea, because I can't share the real numbers.")
- **L2 — the in-AZ distributed cache.** A shared cache spread across the availability zone (AZ), serving all the workers in that AZ.
- **L3 — the backing store: Amazon S3.** The origin tier, and the authority for the data.

The ATC '23 paper gives real production numbers: over one week in one large AWS region, a
median of 67% of chunks were loaded from the on-worker cache, 32% from the in-AZ cache, and the
remaining 0.06% from the backing store. From the worker's perspective, a hit on the in-AZ cache
takes a median 550 μs, versus 36 ms for a fetch from S3 (99.9th percentile: 3.7 ms versus 175
ms).

The in-AZ cache is a custom implementation of a fairly standard design: chunks are fetched over
HTTP2; storage is two-tiered, with an in-memory tier for hot chunks and a flash tier for colder
ones; eviction is LRU-k, a scan-resistant variant of Least Recently Used; and chunks are placed
by a variant of consistent hashing with optimizations for load spreading. Its hit rate is
remarkably high — a 99.9% median over a week in one production availability zone — with the
left tail of the distribution associated with large spikes of traffic to newly created
functions; the team considered flattening that tail by priming the in-AZ caches during chunk
creation.

From the local agent's perspective, end-to-end read latency is visibly multi-modal: a mode
below 100 μs for local cache hits, a mode around 2.75 ms for L2 hits (including the subsequent
work like decryption), and a rare, far-out mode for origin fetches. Multi-modality like this is
the norm in storage systems, the paper notes, and it makes operations harder: a small change in
the relative frequencies of the modes can significantly change the mean latency clients
observe, while the percentile summaries operators tend to watch can obscure what is really
going on.

## How Big Should the Cache Be?

The slides reach for the classic caching trade-off — the cost of caching equals the cost of
reloading — attributed to Jim Gray and Franco Putzolu, IBM Research, 1977 (Translator's note:
the classic "Five Minute Rule" paper was published in 1987; the slide's year appears to be a
typo). The cache should be sized as the larger of:

$$\text{cache size} = \max(\text{size needed for cost},\ \text{size needed for latency})$$

In the paper's terms: the minimum desirable cache size is the one that makes the cost of
retaining data equal to the cost of fetching chunks from S3. But the cache is not only about
reducing costs — it also targets customer-observed latency — so Lambda additionally sets a
hit-rate goal: the total cache size is the larger of the size needed to meet the hit-rate goal
and the size needed to optimize costs.

Eviction policy is part of sizing too. Traditional policies like LRU and FIFO have a
significant downside for this workload: a lack of scan resistance. A large number of
infrequently used functions starting up — the weekly, daily, and hourly spikes of periodic
cron-job functions — can replace all the hot entries in the cache with entries that will never
be read again, dropping hit rates for the frequently-used entries. To avoid these hit-rate
drops, the caches use LRU-k, which tracks the last k times each item was used rather than only
the most recent.

## What About Failures?

Failures are the norm at this scale (the slide borrows its figure from DeCandia et al, Dynamo,
SOSP '07). For the shared cache tiers, the options were:

- One Copy — not durable enough.
- Two Copies — 2x the cost! (or, half the effective cache size)
- Erasure coding — "any 4 of 6": the data is stored as coded chunks such that any 4 of them reconstruct it.

Erasure coding is not widely used in caches, but the paper argues it addresses all three
practical concerns at once: tail latency, hit-rate drops when cache nodes fail or are taken
down for deployment, and per-object throughput bounds. Tail latency is the largest of these: a
container start that fetches 1000 chunks will experience the cache's 99.9th-percentile tail
latency on 63% of tasks. Production uses a 4-of-5 code — 25% storage overhead and a 25%
increase in request rate — in exchange for a significant decrease in tail latency, and the same
amount of work is performed in success and failure cases, a design philosophy the paper calls
constant work. The trade-off to keep in mind: erasure coding vs complexity.

There is a subtler failure mode, which the paper discusses under stability and metastability.
Caches with very high hit rates have a hidden downside: if the cache becomes empty (a power
loss, an operational mistake) or the hit rate suddenly drops, the downstream service can see
far more traffic than it is used to — with an end-to-end hit rate typically exceeding 99.8%,
the increase could be up to 500 times normal. S3 can tolerate the full uncached load, but the
increased latency leads customers' applications to demand more concurrency (by Little's Law),
which increases demand for new Lambda slots, which in turn changes the size and composition of
the working set — and the system can enter a metastable state in which it isn't able to refill
the empty cache.

Lambda mitigates this at higher layers. The system is designed to be concurrency-limited: when
container starts slow down and the number of in-flight tasks exceeds the limit, new starts are
rejected until in-flight ones complete. And the team actively tests the system's ability to
cold start from an empty cache at maximum concurrency, so that they can be confident the system
can restart cold, or tolerate workload changes that sharply reduce the hit rate.

## Beyond the Filesystem: Memory Snapshots

What about chunks of other stuff — like memory? The same idea applies: Lambda SnapStart reduces
cold-start latency by resuming functions from memory snapshots, and those snapshots are split
into content-addressed chunks and deduplicated too. The details are in "Restoring Uniqueness in
MicroVM Snapshots" (Brooker et al, arXiv:2102.12892). That use case is especially
latency-sensitive, which motivated significant investment in both average-case and tail
latency.

For loading these pages, the team is moving away from FUSE to userfaultfd — "create a file
descriptor for handling page faults in user space" — combined with mmap, which removes two
layers from the IO path. The paper explains why: each FUSE IO had to pass through the guest
kernel, Firecracker, the host kernel's FUSE layer, and the local agent, requiring four
different threads to be scheduled by the host kernel — a source of inefficiency in steady state
and significant jitter under load.

## Implementation and Production Experience

The local agent, the worker-local cache, and the remote cache server were all written in Rust,
on the tokio runtime, using reqwest and hyper for HTTP. The team chose Rust based on good
experiences with the Rust components already in the Lambda invoke path (which otherwise spans
Java, Go, and C), and encountered no major production bugs in the libraries they chose. They
were also attracted by the success other AWS teams — such as the S3 team — have had applying
formal methods to Rust code, even with non-expert programmers.

One implementation war story: the parity calculation used for erasure coding is nearly 5x
faster when performed 64 bytes at a time (AVX512) or 32 bytes at a time (AVX/NEON) than 8 bytes
at a time, and 10x faster than byte-at-a-time. But the naive Rust loop emitted byte-at-a-time
machine code despite the compiler being able to auto-vectorize, and small changes to the code —
even changes outside the function — could flip auto-vectorization on and off. The team settled
on a carefully constrained implementation, and used Rust's build-time microbenchmarks (the
criterion crate) to assert that vectorization had succeeded, effectively stopping such
regressions from entering production.

On the cache-server side, production numbers are excellent: GET latency has a median below 50
μs, and PUTs a median of 125 μs with a 99.99th percentile of 413 μs. Having p99.99 at less than
4x the median, the paper notes, is a very desirable property, and difficult to achieve with
garbage-collected languages like Java and Go. The team chose HTTP2 as the wire protocol for
convenience, intending to replace it with a more efficient binary protocol later — but the
overhead turned out to be so low that they never bothered.

## Not Only Cold Starts

This machinery is useful beyond cold starts:

- Tenant isolation, for multi-tenant services handling untrusted code.
- Session isolation, e.g. for AI agents.

## Security: Deduplication Without Trust

Who is allowed to do what?

- The deterministic flattener can only put chunks, not read them.
- A worker can only read chunks for the functions it is running.
- Everybody else can do basically nothing.

But how do you deduplicate encrypted data? Deduplication exploits identical content, while
encryption attempts to make all content appear random: the same content encrypted with two
different keys results in very different ciphertexts (Storer et al). The naive scheme names
each chunk by its plaintext content:

$$\text{chunk name} = \mathrm{SHA2}(\text{chunk data})$$

But Lambda must encrypt each customer's data, without any customer trusting another with their
keys. The answer is convergent encryption (Douceur et al, "Reclaiming Space from Duplicate
Files in a Serverless Distributed File System", 2002): derive each chunk's encryption key from
the chunk's own content, so that the same plaintext always yields the same ciphertext:

$$\text{chunk ciphertext} = \mathrm{AES}(\text{chunk data},\ \text{key} = f(\text{chunk data}),\ \text{iv} = 0)$$

$$\text{chunk name} = \mathrm{SHA2}(\text{chunk ciphertext})$$

In the production scheme (per the paper), the flattener derives the key by computing the
chunk's SHA256 digest, and encrypts the chunk with AES-CTR using a deterministic (all-zero) IV
— safe because SHA256's collision resistance ensures that a key, IV pair is only used for one
plaintext block. A manifest of chunks is then created, recording each chunk's offset, unique
key, and SHA256 hash, and is authenticated with AES-GCM under a unique per-customer key managed
by AWS KMS. Only the key table inside the manifest is encrypted with the customer's key, so the
garbage-collection process can see the list of chunks but has no access to the chunk keys;
workers are granted KMS access only to the keys of the functions placed on them. Manifests are
tiny: less than 3 MiB for a 16 GiB container image, about 0.02% overhead.

Deduplication has a risk side too, which the paper calls limiting the blast radius: popular
chunks are widely referenced, so anything that makes access to them break or become slow has a
very wide impact — and highly popular chunks cause hot-spotting in distributed storage. To
bound this, the key-derivation step includes a varying salt, which can change over time, with
chunk popularity, or with infrastructure placement (different availability zones or datacenters
use different salts). Otherwise-identical chunks with different salts get different keys and
ciphertexts, and do not deduplicate against each other; by controlling how often the salt is
rotated, the system continuously trades deduplication efficiency against blast radius, and no
other component needs to know.

The system does not compress chunk plaintexts before encryption, for two reasons. First, given
the network bandwidth available, the extra latency of decompression and the difficulty of
random access into compressed data would make the latency benefit marginal. Second, compression
before encryption would let attackers infer plaintext contents from compressed sizes — a
compression side channel.

Garbage collection is the one place where the system deletes customer data, and the paper
treats it with corresponding care. Exact reference counting is infeasible without a central
directory, so the system uses generational roots: new uploads go into the active root;
periodically a new root is created and the old one is retired, still serving reads while
still-referenced manifests — and the chunks they reference — are migrated into the new root;
only then does the old root enter an expired state, where reads are still allowed but any
access raises an alarm that engages an operator and automatically halts further deletion. The
active root's identifier is also mixed into the deduplication salt, so chunks are never shared
across roots.

The slides ask: why not use the AES-GCM tag as the chunk name? The paper's footnote explains:
AEAD modes like AES-GCM do not commonly provide collision resistance against attackers who know
the data key — a property this security scheme depends on.

## Paper Reading Guide

- Focus on Section 1's three factors — cacheability, commonality, sparsity — and the 150 Pb/s back-of-envelope behind them: they justify the whole design.
- Follow the data path through Sections 2–4: deterministic flattening into 512 KiB content-addressed chunks; the per-function FUSE local agent with page-granularity copy-on-write; the three-tier cache with LRU-k eviction and consistent hashing; and the measured hit rates (67% L1, 32% L2, 0.06% S3) and latencies.
- Section 3 is the security heart: understand how convergent encryption enables cross-customer deduplication without key sharing, why the deterministic IV is safe, how the salt in the key-derivation step (Section 3.3) limits the "blast radius" of corruption or deletion bugs, and how the root-based garbage collector (Section 3.4) makes deletion safe. Section 5.1's trade-off — decryption adds latency to every chunk fetch — is the price paid for this scheme.
- Read Sections 4.1–4.2 on tail latency and metastability: why an empty cache can drive up to a 500x traffic increase downstream, how the 4-of-5 erasure code with redundant stripe requests brings down the p99.9, and how concurrency limits and constant-work design keep the system from entering a metastable failure state.
