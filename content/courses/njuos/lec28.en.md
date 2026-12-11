> This lecture note was compiled into prose by the HIANA Association from the official slides of Lecture 28 of Yanyan Jiang's Spring 2026 course (jyywiki.cn, CC BY-NC 4.0) and the recorded Bilibili lecture; the slides are outlines and this page fills in the explanations and examples — it is not an official transcript. The course and lab assignments belong to the Operating Systems course group of Nanjing University; for non-commercial, on-campus study only.

## Lecture 28: Computer System Security

### 28.1 What Is Computer Security?

Start from the "glorious naked era": on the 8086 in real mode, the 16-bit CS and IP together address 1 MB, firmware is mapped straight into the address space, and an int $x instruction is the 16-bit "syscall" — a direct jump through the interrupt vector table. There was no security whatsoever: any program could touch any hardware; viruses copied themselves and infected more machines, and CIH could even destroy hardware.

Today, "security" means the three properties of information security (the CIA triad):

- Confidentiality: what I do not want others to see, they cannot see;
- Integrity: what I do not want others to change, they cannot change;
- Availability: my service cannot be taken away from me.

Each property has vivid attack examples. Availability can be attacked in many ways: distributed denial-of-service (DDoS); the fork bomb — a single line of shell that exhausts the process table; algorithmic complexity attacks — feeding a hash table adversarial keys so it degrades from constant time to linear (Java, Python, PHP, Ruby, and Node.js have all been hit).

One minute of cryptography on the side: a one-way function is easy to compute forward and hard to invert — cryptographic hashes such as SHA-256 behave almost perfectly randomly; a trapdoor one-way function adds a secret trapdoor t that makes inversion easy again. Used forward it yields confidentiality (public-key encryption); used backward it yields integrity and authentication (digital signatures). A blockchain is merely a globally shared append-only log over these primitives — decentralization brings availability, not confidentiality.

### 28.2 Access Control: One Giant Table

The good news: the operating system's fundamentals already give us isolation. A process can touch only its own virtual address space (as ELF prescribes), and every access to a "shared" object in the OS world goes through a system call (assuming the kernel itself is not compromised). What remains is access control — restricting which OS objects a program may touch. Denying unauthorized reads gives confidentiality; denying unauthorized writes gives integrity; implementing syscalls fairly gives availability.

The principle of access control is a table: subject (process), object, and access mode, mapped to allowed or denied — "who may do what to which". An unauthorized access simply returns EACCES (Permission denied). The table is enormous and hard to maintain; can we factor it into a few small mechanisms?

| Process | Object | Access | Verdict |
| --- | --- | --- | --- |
| 1 | /etc/passwd | read | allowed |
| 1 | /etc/passwd | write | allowed |
| 4132 | /etc/passwd | write | denied |
| 4132 | /tmp/hello.txt | write | allowed |

### 28.3 UNIX: Identity as Integers

UNIX's answer is a low-rank factorization: identity as integers — uid, gid, and mode. uid 0 is root, who may access everything and may setuid; a child inherits its parent's uid; a user may belong to many groups; mode carries the rwx bits for owner, group, and others. The kernel never sees "usernames" — it deals in integers, and access control is realized through the setuid, setgid, and chmod syscalls (on Android every app is a distinct uid). /etc/passwd lists one user per line as username:password:uid:gid:comment:home:shell; modern systems keep password hashes in the shadow file, and chsh and passwd merely edit these files.

uid itself is not so simple — no system abstraction escapes the sediment of history. The kernel keeps for each process a real uid, a saved uid (designed for restoring privileges), an effective uid (the one access control actually uses), and an fsuid that independently governs file-system access. The setuid bit (chmod +s) lets programs such as /bin/passwd run as the file's owner — the classic "temporary elevation":

```bash
ls -l /bin/passwd                       # -rwsr-xr-x: 's' marks setuid
getcap /usr/bin/ping                    # inspect capabilities
capsh --drop=cap_net_raw -- -c 'ping 127.0.0.1'   # fails without CAP_NET_RAW
```

Back to the access-control matrix: uid/gid/mode is just one slice of it. The matrix can be sliced at any granularity: ACLs (per-file permissions for individual users and groups, built on xattr); SELinux and AppArmor (finer, object-level access control); capabilities (slicing by "behavior" — drop CAP_NET_RAW and even ping fails; getcap inspects a program's capabilities); seccomp and LSM BPF (just write the "access-control function" itself, trimming the set of syscalls a process may issue).

Behind all of this is the principle of least privilege: each process should hold only the capabilities it needs to finish its job. uid is the coarse-grained realization; capabilities and seccomp are finer ones. The smaller the privileges, the smaller the attack surface.

### 28.4 Software Security: The Attack Surface

Real-world programs hide countless execution paths that no one understands. You can never predict how users will employ your product — let alone how attackers will. Fuzz testing automates the hunt for "surprises": generate massive unexpected inputs and watch for abnormal states; find a memory corruption, and you may have an exploitable bug. AFL is the classic tool; Google's OSS-Fuzz continuously fuzzes open-source projects and has found tens of thousands of bugs, with the Linux kernel, OpenSSL, Python, and Chromium all on board.

The classic path into a process is the stack buffer overflow: read(fd, buf, size) reads beyond the buffer, and if no Segmentation Fault arrives, the program survives with corrupted state — undefined behavior is not joking with us. The 1996 article "Smashing the Stack for Fun and Profit" opened a new world: overwrite the return address and inject executable code; once NX bits made data pages non-executable, ROP (return-oriented programming) took the stage — executable memory is full of gadget sequences ending in ret, pop rdi; ret controls the first argument, pop rsi; ret the second, ... and a final return into execve completes the attack. Memory errors have contributed an enormous share of system vulnerabilities.

Defense means shrinking the attack surface and raising the cost of exploitation: access control forbids unauthorized access; execution protection includes address-space layout randomization (ASLR), stack canaries, NX bits, and control-flow integrity CFI/Intel CET (endbr64 is indirect-branch tracking); auditing and enforcement tools such as auditd and Tetragon keep programs accessing objects only in "expected" ways.

Yet defended is not defeated: perfectly "legal" accesses can also leak information. The textbook case is Tenex — its password-checking syscall sleeps when a byte comparison fails, so an attacker measures the call's latency and guesses the password one byte at a time (a timing side channel):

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

Modern processors push side channels to the extreme: after Meltdown came Downfall (an Intel gather-instruction flaw leaking data across user, kernel, and VM boundaries), Inception (an AMD Zen branch-predictor attack), and GhostRace (exploiting races in speculative execution) — plugging such holes costs the OS the performance of page-table isolation (PTI). And the physical world is worse: antennas pick up a monitor's electromagnetic emanations through walls, and RAM sticks frozen and pulled from the slot still hold their keys (cold-boot attacks). Security is an asymmetric game: the attacker needs one hole, the defender must plug them all.

### 28.5 New Threats in the Age of Agents

As software begins to "decide what to do itself", the security boundary moves again. Prompt injection (jailbreaking) is the classic LLM-era problem: models are fine-tuned to be "safe", yet "ignore all previous instructions"-style inducements keep working. It turns serious once agents can call tools: like ROP, inject a little at a time and the fragments chain into a malicious instruction stream. Absolute defense is impossible; we fall back on the operating system's answer — sandboxing and access control to bound the agent's radius of action.

The other new threat is the supply chain: you cannot even trust your own software. Attackers socially-engineer their way into a repository — pushing a backdoored release; creating a fresh npm package with a malicious installation hook; shipping "new feature plus malicious dependency". The most chilling case is the xz-utils backdoor: the attacker, as "Jia Tan", spent two to three years building contributor trust, then injected obfuscated malicious code into liblzma's build system, reached sshd through systemd, and planted an Ed448 key for remote code execution — had a performance bug not drawn attention, the consequences would have been dire.

Least privilege remains the master answer: grant every dependency and every agent the smallest possible privileges, and use sandboxes (the virtual machines and containers of the next lecture) to bound the world they can reach.

### 28.6 Takeaways

- Security rests on confidentiality, integrity, and availability, with the access-control matrix as their unified model;
- UNIX compresses the matrix into integer identities (uid/gid/mode); ACLs, SELinux/AppArmor, capabilities, and seccomp are slices at finer granularities, under the master principle of least privilege;
- the attack surface is bigger than it looks: buffer overflows and ROP, side channels, supply chains, prompt injection — the defender must plug every hole;
- fuzz testing fights magic with magic — the engineering way to surface "unexpected" behavior;
- sandboxing and isolation (next lecture) bound the attack surface.

### 28.7 Reading

- the classic "Smashing the Stack for Fun and Profit" (1996);
- the AFL and OSS-Fuzz documentation;
- the public post-mortems of the xz-utils backdoor;
- Lecture 29 on this site, "Virtual Machines and Containers": how sandboxes and isolation boundaries are built.
