> This page was written by the Haina Association (INAA) based on the MIT 6.1810 (Fall 2024) course materials and the papers cited herein, for in-site bilingual teaching; the course and the papers are copyrighted by MIT and their original authors, and are used for non-commercial study within our school only.

## Lecture 18: Virtual Machines (Paper Reading)

The operating system gives user programs two identities. One is the process: an address space, a scheduler, fork/exec — but no privileged instructions. The other is the virtual machine: access to "a whole machine", but in the form of another complete operating system — installing a guest OS to run one application is disproportionally heavy. In 2012 Stanford's Dune asked a question in between: could an ordinary process "borrow" privileged hardware — its own page-table view, its own exception handling, its own privilege level — while the operating system keeps managing its scheduling and lifecycle? Its answer: Intel's hardware virtualization extensions (VT-x) were built for virtual machines, but nothing prevents lending the machinery to a single process. As you read, notice the echo of Lecture 16: Appel and Li asked the kernel to "deliver the fault faster"; Dune arranges for the fault to never enter the kernel at all — the handler runs in the process's own privileged mode.

### Paper information

| Item | Content |
| --- | --- |
| Paper | Dune: Safe User-level Access to Privileged CPU Features |
| Authors | Adam Belay, Andrea Bittau, Ali Mashtizadeh, David Terei, David Mazières, John Ousterhout, Mendel Rosenblum (Stanford University) |
| Year and venue | 2012, OSDI |
| Place in the course | Lecture 18 reading (virtual machines) |
| How to read | Read Sections 1–2 for the "process abstraction + VT-x" combination; Section 3 is the security model (the crux); of the three applications in Section 5, read two closely; the Section 6 evaluation figures deserve a slow walk |

### A section-by-section guide to the paper

Section 1's problem statement descends directly from the Lecture 16 lineage: applications want page tables, exceptions, and privilege levels, and the kernel will not hand them over. Section 2 gives the scheme: a small kernel module managing the VT-x hardware, and a user-level library helping processes use it. Section 3 answers "why is this safe" and is the pivot of the paper — the privilege is lent out, so what keeps it from escaping? The answer: two-level translation at the hardware level plus a division of duties. Section 4 covers implementation, Section 5 presents three applications, Section 6 measures. The paper's argumentative structure is isomorphic to the L4 paper: assert something common sense rejects, then dismantle the disbelief measurement by measurement.

### Background: between two identities

Processes and virtual machines are each expensive in their own way. A process is light — microseconds to create, shared page cache, a uniform system call interface — but it cannot reach the hardware's lower deck: it cannot change its own protection bits, receive its own exceptions, let alone execute privileged instructions. A virtual machine touches everything, but it is "another machine": a guest OS, a second level of page translation, every system call doubled. For two decades a crowd of applications has been stuck in between: sandboxes that want page-table isolation for untrusted code, garbage collectors that want to read dirty bits directly, runtimes that want several privileged domains inside one process — all of them ended up begging the kernel for interfaces, or accepting slow software emulation.

Dune's insight: VT-x already implements "give one piece of software a fake full set of privileges while the real machine stays with the manager" — exactly what these applications want. The designers of VT-x merely assumed that "the software" is a virtual machine; Dune says: it can be a process. So the process gains a privilege level (it runs in ring 0 of VMX non-root mode), its own page table (its own view), and its own exception handling (page faults and divide-by-zero are delivered straight to it), while the OS kernel remains the manager of the true ring 0, holding the EPT, the device interrupts, and the system calls.

### The mechanism: how privilege is "lent" safely

Remember the layout like this:

```text
Linux kernel (real ring 0, runs Dune module)
   |  VMLAUNCH / VMRESUME          VM exits: device IRQs, syscalls
   v  ^
Dune process: VMX non-root mode, "ring 0", own page table
   memory access = two translations: own page table -> EPT -> physical
```

Three gates ensure "lending" is not "giving". First, the EPT (extended page tables): the process believes it owns a full page table, but every address translation passes through a second level controlled by the kernel module — how much physical memory, with what permissions, is decided by the kernel; the process cannot lie to its own hardware. Second, the division of duties: device interrupts (including the timer that drives involuntary context switches) always go to the real kernel; the process receives only "its own" exceptions such as page faults and divide-by-zero; since the clock is not in its hands, it cannot steal the scheduler. Third, control registers are guarded at entry: entering the process (VMLAUNCH) saves the real kernel's control state and exiting restores it, so the process cannot tamper with the manager's registers.

For a Lecture 16 reader, the sweetest part is this: a page fault no longer needs the relay of "kernel catches it → converts to signal → user-mode handler takes over" — the hardware hands it straight to the process's own code, deleting the middleman's entire leg of the trip. The price list Appel and Li complained about in 1991 is torn up by a hardware mechanism.

### Three applications

The paper proves "the privilege is worth borrowing" with three applications. Note which privilege each one consumes:

- **Sandbox**: isolating untrusted code inside a process. The classical alternatives are software instrumentation of every memory access (slow) or repeated protection-bit calls through the kernel (Lecture 16's price list). The Dune sandbox fences untrusted code into a region of the address space using page tables plus EPT, with access checks done entirely by hardware; the result "approaches zero overhead" — a notch better than everything before. Note the security detail: the ELF loader parses untrusted input, so loading is two-stage — a trusted first-stage loader places a known-harmless second-stage loader inside the sandbox, which then parses the untrusted program in there, keeping the attack surface inside the sandbox.
- **Garbage collection (Boehm GC)**: incremental collection needs to know "which pages were written". Traditionally only software write barriers or Lecture-16-style protection polling were available; the Dune version reads the hardware dirty bits directly — fewer than a hundred lines changed, throughput up to 40%. This is exactly the bill Appel and Li charged to the OS in 1991 for refusing to expose the dirty bit.
- **Privilege separation**: splitting one process into several protection domains (like splitting a kernel into user and kernel). xv6 does kernel/user switching with page table switches through the kernel; Dune replicates the structure inside the process using "multiple page-table roots + tagged TLB", at about one third of the context switch overhead of the pure-software approach.

Seen together, the three use cases share one pattern: each is an application "re-creating a small operating system inside the process" — the sandbox builds isolation domains, the GC builds its own memory view, privilege separation builds protection rings. Dune's contribution is not saving some application a few system calls, but changing the raw material for "building that small OS" from "begging the kernel for interfaces" to "supplied directly by hardware". The view also predicts which later applications benefit naturally: any host program that must distinguish "trusted kernel from untrusted plugin" inside one process — databases with user-defined functions, extensible runtimes, observability and security agents — is structurally isomorphic to these three use cases.

### Results and how to read them

Three headlines from the evaluation: the sandbox's system-call filtering approaches zero overhead; the GC's throughput improves by up to 40.7%; privilege separation's domain switch overhead drops roughly three-fold. The paper honestly reports the costs too: entering Dune mode is much more expensive than plain fork (a VMCS and an EPT must be built); the EPT adds a translation level, so every step of a page-table walk is itself translated through the EPT, TLB pressure rises, and large working sets see cache effects; every operation that truly exits the VM (system calls, device interrupts) costs more than in an ordinary process, because it must cross the hardware gate of a VM exit. So Dune's applicability is clear: programs whose work is dominated by privileged operations inside their own page tables (fault handling, permission switching, dirty-bit reading) profit handsomely; syscall-heavy programs may lose. Not a panacea — a precise price list, to be read the same way as the previous lectures.

### The life of one page fault: two paths side by side

Walk the xv6 fault path next to Dune's and you can see exactly what "borrowed privilege" buys. In xv6 (and in Linux): the program touches a protected page and the hardware raises an exception; the kernel's trap vector catches it, saves the 32 registers into a trapframe, and enters the kernel; the kernel recognizes the page fault the program registered for itself and converts it into a signal; after scheduling and signal delivery, the user-mode handler finally takes over; when done, another system call (mprotect) lifts the protection before returning to user mode. The whole trip crosses into the kernel once and back out once, with the signal machinery's queuing and checking in between. Under Dune: the same access, and the hardware hands the exception straight to the process's own privileged code — no kernel involvement, no signal queue, no boundary. Two privilege transitions are replaced by one hardware "redirect". This is not the old path made faster — it is a different path that never enters the kernel, and the most valuable speedups in systems research often look exactly like this.

### Comparison with a virtual machine

Put Dune next to a "real" virtual machine and the differences all come down to the granularity of management. A VM's managed unit is a whole machine (an entire guest OS); Dune's managed unit is one process. In a VM, every system call goes through the guest kernel and then out of the VM; under Dune, a system call exits the VM once. A VM's page table belongs to the guest kernel; Dune's page table belongs to the process itself. Both reuse the same hardware machinery (VT-x, EPT, VM exits); only the management layer is compressed from "hypervisor + guest" into "kernel module + library". Hence the keyword in the paper's title, user-level access: it does not build a small virtual machine — it unbolts the VM's hardware baseplate and straps it onto a process.

| Dimension | Virtual machine | Dune |
| --- | --- | --- |
| Managed unit | a whole machine (with guest OS) | one process |
| System call path | app → guest kernel → VM exit → real kernel | app → VM exit → real kernel |
| Who owns the page table | the guest kernel | the process itself (EPT held by the kernel module) |
| Creation cost | booting a system | fork-like, but still pricier than a plain process |
| Typical use | running whole alien systems | one application wanting privileged abilities |

### Comparison with xv6

xv6 implements kernel/user isolation with privilege levels plus page tables: the kernel runs in supervisor mode, and the user page table does not map the kernel (Lecture 21 will show the security dividend of that design). What Dune does is, in essence, to rebuild that very structure inside a "user process": the trusted code inside the process is the "kernel", the untrusted part is the "user", separated by the process's own page tables and privilege level, with the hardware guaranteeing the real kernel outside is unaffected. Reading this far you realize: the operating system's "kernel/user" is not a fixed pair of identities but a nestable mechanism — provided the hardware supplies one translation layer and one gate per level. VT-x is exactly that borrowable gate. This is also the rhyme with Lecture 17: L4 moves services out of the kernel for isolation, Dune moves privilege into the process for capability — both are redrawing the same line, "where does the trust boundary run".

### Limitations and security notes

Three notes worth copying. First, EPT is an extra translation level; there is no free privilege: a tighter TLB, more expensive faults — the evaluation books these honestly. Second, the security model's center of gravity is "the manager code is small and auditable": Dune's kernel module is a new trusted computing base, and if it has a bug, the whole privilege-lending scheme leaks — an argument isomorphic to the micro-kernel's "small kernel, auditable kernel". Third, reading it as history: the 2012 application list predates WebAssembly and its kin; today's mainstream path for running untrusted code in browsers (WASM, language VMs) chose software verification and software isolation, while Dune-style in-process hardware sandboxes live on in particular niches (server-side, research systems).

### A hardware perspective beyond the limitations

Was Dune's answer exclusive to x86? At publication, yes; today nearly every mainstream CPU has an equivalent: ARM has exception levels EL2/EL1 with two-stage translation, RISC-V has the H (hypervisor) extension with two-stage page tables — the "double translation + hardware gate" idea is now written into instruction-set standards. This gives the xv6 student one more observation angle: in the textbook's Chapter 3, satp points at one page table and translation has one layer; on a machine with virtualization extensions, the act of translation itself can nest two layers, with the hardware accounting per layer. Dune's lesson is that the layers need not be used according to the "virtual machine" original intent — each layer's essence is "one extra level of indirection", and who owns the indirection and what it expresses is the designer's freedom.

### Questions to think about

- Who controls the EPT versus the process's own page table? Why does this split ensure "lending the privilege" is not "handing it over"?
- Why must device interrupts and the timer go to the real kernel rather than the Dune process? If they were handed over, what mischief could the process make?
- Why does the Dune sandbox use a two-stage ELF loader? What does moving "parse the untrusted ELF" inside the sandbox defend against?
- Against Lecture 16's price list: what does Dune reduce trap/prot/dirty to? (Qualitatively: why near zero?)
- What workloads get slower under Dune? Estimate a syscall-dense server with "VM exits × cost per exit".
- Map xv6's kernel/user isolation onto Dune's in-process trusted/untrusted split: which pieces correspond one to one? Which piece does xv6 have that a Dune process lacks?
- Connect Lecture 17's L4 with this one: both redraw the trust boundary; what are their respective cost items, and which was easier for mainstream operating systems to absorb?
- Which layer of xv6's structure does each of the three use cases "re-create inside the process"? Draw a correspondence table.
- When a Dune process crashes in VMX non-root mode, who cleans up? Write both sides' steps against xv6's handling of a user-process crash.
