> This lecture note was compiled into prose by the HIANA Association from the official slides of Lecture 25 of Yanyan Jiang's Spring 2026 course (jyywiki.cn, CC BY-NC 4.0) and the recorded Bilibili lecture; the slides are outlines and this page fills in the explanations and examples — it is not an official transcript. The course and lab assignments belong to the Operating Systems course group of Nanjing University; for non-commercial, on-campus study only.

## Lecture 25: File System API (2)

### 25.1 Beyond Create-Read-Update-Delete

The previous lecture assembled the file system API: management of directory trees (mount, umount), CRUD on directories (mkdir, rmdir, getdents), links (link, symlink), metadata (mode, xattr, ACL). All of them are "small single-step operations" — each touches one object, one name. Time to return to the fundamental question: as an abstract data type, what else can a file system support?

Data structure courses offer hints: persistent data structures support "time travel" — old versions remain and can be revisited; sets support "bulk operations" — snapshot a subtree, stitch two trees together. Once the file system is viewed as a data structure, monitoring (notify me on change), snapshots (store the current state) and overlaying (stack several trees into one) all become natural API design problems. This lecture implements them in turn, and finally hands the very "definition" of file systems back to applications.

### 25.2 Monitoring: Tell Me When the File System Changes

The need is common: web servers want to reload when the code changes — Flask and next.js debug modes both do this. With plain CRUD you can fake it: list every file's modification time twice a few seconds apart and diff the two listings:

```bash
diff <(stat -c '%n %y' **) <(sleep 2; date > a.txt; stat -c '%n %y' **)
```

But with millions of files in a directory, polling is a disaster. The data structure "knows" exactly where every change happened, so it should support O(d) notification instead of repeated full scans. The kernel provides inotify:

```c
int inotify_init(void);  // returns a watch fd
int inotify_add_watch(int fd, const char *pathname, uint32_t mask);
```

Add a directory to the watch list, and what you read from the fd is a stream of "which file, what happened" events; Python's watchdog library builds cross-platform Observers on top — comparing the strace of Observer with the polling PollingObserver shows the syscall difference directly. One step further: "any monitoring" is essentially extracting information from "the kernel executing" — the ideal form is a programmable probe inside the kernel. Congratulations, you have reinvented eBPF: a lightweight in-kernel "read-only" virtual machine with eleven RISC-style registers, executing at probe entry points, helper functions (fetch pid, look up map) with strictly controlled side effects, and a verifier that admits only bounded executions.

A thought-provoking reflection: ask an AI to "implement the diff above efficiently, using any Linux mechanism", and every model will mention inotify and eBPF — even though you did not know they existed. Specification is all you need: once mechanism and policy are fully separated, "just-in-time synthesizing a system that is exactly good enough" is becoming a new game in the LLM era.

### 25.3 Atomicity, Crash Consistency, and the Journal

Scanning the API list reveals a gap: almost no operation is "atomic across multiple objects" — except rename. rename promises that either the old name remains fully intact or the new content fully takes over; an observer never sees a half-written file. Hence the fixed pattern for "safely replacing a file":

```text
write a.txt.tmp               # 1. write the new content to a temporary file
fsync(a.txt.tmp)              # 2. force it all the way to stable storage
rename("a.txt.tmp", "a.txt")  # 3. atomically swap the name in
```

Why the detour? Because one logical modification often writes several places on disk, while the page cache, request queues and device firmware reorder the flushing in whatever order each deems "best" (the layered path from the previous lecture) — at a power cut, any intermediate state can surface. To give "several writes" the effect of "one atomic operation", file systems adopted the journal (write-ahead log) idea: first append what you intend to do to the log and confirm it is on disk, then modify the real data structure; after a crash, replay the log. The beauty is that appending is exactly the fastest write pattern on modern storage — one plus one beats two. Lecture 26 expands the full machinery; what applications get directly is the three-step pattern above.

### 25.4 Snapshots: Git and Persistent Data Structures

"Random read + append-only write = persistent data structure" — Git knows this by heart. Under .git/objects/ live three content-addressed object types: blobs (file contents), trees (directory structures) and commits, all stored compressed; a branch is merely a "pointer file" under refs/heads/ holding a commit hash, and HEAD is a "pointer to the pointer", containing text like ref: refs/heads/main. The reflog keeps every piece of history — short of running git gc, even a working tree lost to reset --hard can be recovered: snapshots are nearly free.

Everyday branching and committing are pure data structure operations: checkout -b creates a new pointer file; a commit creates new tree/commit objects and moves the pointer; a stash is a temporary commit hung between HEAD and the previous stash with two parents. When histories diverge, merge adds a merge node; rebase picks local commits up and replays them onto the remote history — a cherry-pick is essentially git diff X Y | git apply — and when there is nothing local, fast-forward applies. Rebasing is dangerous: once auto-cherry-picking hits conflicts you mostly have to give up; even when it succeeds, review the result, for it may plant the bomb of a logical conflict.

Git is designed for "single-threading": one working tree, one HEAD. Yet we are forever told to "urgently switch to a higher-priority branch" — git stash hell. Worktree (since Git 2.5) hangs another working tree in another directory:

```bash
git worktree add ../experiment   # check out branch "experiment" in another dir
```

A persistent data structure manages snapshots anyway, so hanging one more costs nothing. In the Agent Swarm (test-time scaling) era this is a hard requirement: sub-agents commit on clean branches while the main agent merges. File-system-level snapshots exist too: btrfs photographs a subvolume with a single ioctl, ready to roll back.

### 25.5 Overlaying: OverlayFS

A magical idea: the directory you see can be "stitched" — stack lower/ and upper/ into a virtual directory; all writes land in upper/, and on name clashes the upper version wins. Two killer applications appear immediately: a disc-burning tool producing many discs with different CD-Keys from the same lower (sixteen burners, one lower, different verify-key.exe); and "trial upgrades" — run the whole system inside an overlay, and rsync to commit when satisfied — which also solves the "one-click restore" of internet-café machines and exam computers.

```bash
mount -t overlay overlay \
    -o lowerdir=L1:L2,upperdir=U,workdir=W \
    /mnt/merged
```

Details: the workdir is scratch space used internally by the file system (it implements atomicity); there may be many lowers but only one upper; deleting a lower file inside merged creates a whiteout in upper to "cover" it. Docker turns every Dockerfile instruction into one overlay layer: each RUN works on an upper, which then becomes part of the lower stack of the next RUN — so to "add one more package" you add a new RUN, not edit an old one.

### 25.6 The Ultimate Virtualization: FUSE and mmap

The last layer of paper on the window: a file system is just a data structure — why not simply write an fs.c? FUSE (Filesystem in Userspace) lets the kernel forward VFS calls such as lookup, readdir, write and setxattr to a user-space process — implement struct fuse_operations and you own a file system; file systems are no longer CRUD but "any data structure you like":

```c
// The kernel forwards VFS calls to your user-space daemon;
// implement whichever operations you care about.
struct fuse_operations {
    int (*getattr) (const char *, struct stat *);
    int (*readdir) (const char *, void *, off_t);
    int (*read)    (const char *, char *, size_t, off_t);
    /* ... write, lookup, setxattr, ... */
};
```

FUSE hacks are endless: sshfs turns a remote directory into a local one; dbfs stores files in a database; ffs turns any JSON "database" into a file system — and suddenly every command-line tool in the UNIX world works on it; you can even build a truly hidden directory that getdents cannot see but cd can enter. This is the ultimate realization of "Everything is a file". The other direction is mmap: map a file directly into the address space, and once a disk image is mapped it truly becomes an in-memory data structure, with some "pointers" requiring arithmetic — the readfat demo of Lecture 26 and MiniLab M8 both rely on it.

### 25.7 Takeaways

- Drop the fixed impression of "block devices" and view the file system as a data structure, and you can design operating-system mechanisms without constraints;
- Monitoring (inotify, eBPF), atomic replacement (write + fsync + rename), snapshots (Git, worktree, btrfs), overlaying (OverlayFS), customization (FUSE) — every layer is a variation on the motif "random read + append-only write";
- The crash-safe file replacement pattern — write a temporary file, fsync, rename — is the minimal application-level form of the journal idea; Lecture 26 unfolds its full implementation.
