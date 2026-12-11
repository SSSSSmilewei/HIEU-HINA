> This lecture note was compiled into prose by the HIANA Association from the official slides of Lecture 29 of Yanyan Jiang's Spring 2026 course (jyywiki.cn, CC BY-NC 4.0) and the recorded Bilibili lecture; the slides are outlines and this page fills in the explanations and examples — it is not an official transcript. The course and lab assignments belong to the Operating Systems course group of Nanjing University; for non-commercial, on-campus study only.

## Lecture 29: Virtual Machines and Containers

### 29.1 Full-System Virtualization

This lecture answers an engineering question: how can one set of hardware be made to behave as several mutually isolated machines at once? It continues the security topic of the previous lecture — isolation and least privilege need concrete mechanisms — and there are two answers: virtual machines virtualize the whole machine, while containers virtualize the operating system's view.

"One process, one machine" was the original dream of virtualization. The most direct approach is full-system emulation: fetch, decode, execute — a whole machine implemented as an interpreter, the way NEMU does it. Its fatal weakness is performance: interpretation typically delivers well under a tenth of native speed. The fix is JIT: assemble runs of non-branching instructions and hand them to an optimizing compiler. QEMU's early dyngen did exactly this — a scheme "somewhat better than interpretation": translation is given to the compiler and done slowly in the background, profile-guided:

```c
// helpers hand-written in assembly-like C (T0 is usually a register)
// op_movl_T0_r1; op_addl_T0_im; op_movl_r1_T0
void op_addl_T0_im(void) {
    T0 = T0 + ((long)(&__op_param1));
}
```

The golden age opened with Disco (SOSP'97): the paper "brought back an idea popular in the 1970s", and the virtual machine monitor returned. Its author, Mendel Rosenblum, was the author of LFS; he and his wife founded VMware in 1998. The business was obvious: ISPs sold physical machines while applications (BBS, mail, web) left CPUs more than ninety percent idle; a virtual machine behaves exactly like a physical one, and one machine can be sold as n. Most speculators died; the technology stayed.

The key technique is direct execution of privileged code: inside the guest, whether operating system or process, everything sees a virtual address space; the difference is that the OS may modify the "VR goggles" — CR3 and the page mappings. The VMM's job is to seize the goggles: emulate every instruction with system-wide side effects (disabling interrupts, I/O), intercept writes to CR3 and page tables, and maintain a rewritten shadow page table installed into the real CR3 — privileged code then runs at a lower privilege. In practice the guest kernel often runs in Ring 1, or privileged instructions are simply patched into calls that trap to the VMM.

The route flourished: Xen (2003) introduced paravirtualization — modify the guest OS so it cooperates with the hypervisor; unprivileged code runs natively while paging and interrupts trap to the VMM. Hardware followed: Intel shipped VT-x, then VT-d and EPT, and virtio became the standard for virtual I/O devices. Virtual machines also made "OS state" itself manageable: ReVirt replays a machine's instruction-by-instruction execution from a log (time travel), and live migration moves a computer's state over a slow network in minutes (space travel).

Put the threads back on a timeline: VMware founded in 1998, Xen in 2003, Intel moving virtualization into hardware in 2005, EPT in 2008 — virtualization went from software magic to hardware standard, and the cloud became possible; precisely because hardware took over the hardest privileged-instruction problems, today's hypervisors can be thin and fast.

### 29.2 OS-Level Virtualization: Namespaces

There is another road: the OS thinks — "I can virtualize myself". Applications see only the syscall API, so just "pretend" to be a virtual machine while serving system calls. Imagine giving each process an osid (operating-system id) and a syscall vos(fs_root) that creates a new one: pids number from 1 again, and fork inherits the osid. Every osid then has its own pid 1 in pstree — the whole virtualization idea loops back to the OS itself.

A side note: pids get recycled. ps | grep SomeProcess followed by kill -9 kills the wrong process if you are slow — the pid mechanism carries a built-in TOCTTOU problem. pidfs makes "Everything is a File" real: pidfd_open(pid) returns a descriptor and pidfd_send_signal(fd, sig) sends a signal; the fd is a stable reference immune to pid recycling. pid is a leaky abstraction: zombies, orphan hand-offs, recycling — all abstraction details leaking out.

The idea is in fact old: chroot dates from 1979 (Version 7 Unix) — it confines a process's file-system view to a subdirectory, so the process's / is that subdirectory. But chroot virtualizes only one namespace: pids, network, and users stay shared, and escaping is easy.

To build a "fully virtual" operating system, isolating pid and the file system already does most of the functional work; what remains becomes clear by counting "what objects live in an operating system" — congratulations, you have invented Linux namespaces:

| Namespace | What it isolates |
| --- | --- |
| pid | process ids (renumbered per namespace; pid 1 is no longer unique) |
| user | users and groups (root in a container is not root on the host) |
| mnt | the file-system view and mount points |
| ipc | semaphores, message queues, shared memory |
| net | network devices, protocol stacks, ports |
| time | system time and time zone |
| uts | hostname and domain name |

At the syscall level: clone takes CLONE_NEW_xxx flags (CLONE_NEWPID, CLONE_NEWIPC, ...) to enter fresh namespaces in one step; setns and unshare switch into or detach from a namespace; /proc/[pid]/ns/ lists a process's namespaces, and lsns lists them system-wide. strace on lsns, or on a starting container, reveals clone with a long list of CLONE_NEW* flags.

With everything in place, "osid" is no longer a thought experiment: processes still fork and execve, but each namespace sees its own pid tree, its own /proc, its own hostname — to the application, it is a standalone machine. That is the whole secret of why a container feels like a standalone machine: it does not virtualize the hardware — it virtualizes the operating system's view of its own objects.

### 29.3 cgroups and Containers: The Three Bricks of Docker

Beyond isolation there is resource accounting: "group some processes and set their resource policy" — congratulations, you have invented cgroups; /proc/*/cgroup and /sys/fs/cgroup show each process's group. cgroups and namespaces are orthogonal: one governs "what you can see" (isolation and visibility), the other "how much you may use" (quotas — CPU time, memory, and I/O bandwidth can all be limited per group).

Use both together and you have a container; add the OverlayFS we have seen — layered images — and congratulations, you have invented Docker. A Docker image is a stack of read-only layers: the application and all its dependencies are packed into layers that images share — stored once on disk, mapped once in memory; a container starts with a writable layer on top, where all modifications land, while deletions of lower-layer content are marked with whiteouts. This is exactly what OverlayFS was built for, and it turns image distribution and rollback into copying layers.

Try the minimal toy: drop a single busybox into a directory and use namespaces plus chroot to build a "system within the system" a few megabytes in size — its own pid 1, its own file-system view. Add images and resource quotas to this embryo and you have a production container. In truth "VMware led humanity astray": FreeBSD Jails existed in 2000; Linux gained cgroups and namespaces in 2006, and LXC followed in 2008. Containers are not new technology — old ideas screwed together.

The cloud-era arithmetic is plain: if all you need is Linux, a container works exactly like a virtual machine at far lower cost (no separate kernel to boot), so one physical machine hosts more services. Kubernetes turns container orchestration into a declarative system: stateless pods that crash, lose network, or lose their node simply restart elsewhere; the Gateway API routes traffic to healthy containers, with load balancing and health checks automated. Machines unreliable — replicate and fail over; humans unreliable — declare and let the system run it; environments unreliable — containerize for determinism. That is "cloud native".

So where exactly do virtual machines and containers differ? In the isolation boundary:

| Dimension | Virtual machines | Containers |
| --- | --- | --- |
| Boundary | the hypervisor virtualizes the whole machine; each VM has its own kernel | the host kernel is shared; namespace/cgroup draw the boundary |
| Overhead | virtualization cost; booting a whole system | near native; much faster to start |
| Strength | harder — a guest-kernel bug stays inside | softer — a host-kernel bug is global |
| Sweet spot | heterogeneous kernels, hard isolation, multi-tenant | same kernel, high density, fast scaling |

### 29.4 Takeaways

- full-system virtualization: the VMM seizes CR3 and page tables and emulates privileged instructions; hardware (VT-x/EPT) finally paved the road;
- OS-level virtualization: the osid idea realized as namespaces (pid/user/mnt/ipc/net/time/uts);
- a container = namespaces (visibility isolation) + cgroups (resource quotas) + layered images (OverlayFS);
- boundary compared: VMs are hard and heavy, containers soft and dense — engineering is always a trade-off;
- cloud native in three lines: unreliable machines — replicate; unreliable humans — declare; unreliable environments — containerize.

### 29.5 Reading

- the namespaces(7), clone(2), and cgroups manual pages;
- the Disco (SOSP'97) and Xen papers — two classics of the golden age;
- the Docker and Kubernetes documentation;
- Lecture 28 on this site (computer system security): sandboxes and access control.
