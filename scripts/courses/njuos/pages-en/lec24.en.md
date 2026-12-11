> This lecture note was compiled into prose by the HIANA Association from the official slides of Lecture 24 of Yanyan Jiang's Spring 2026 course (jyywiki.cn, CC BY-NC 4.0) and the recorded Bilibili lecture; the slides are outlines and this page fills in the explanations and examples — it is not an official transcript. The course and lab assignments belong to the Operating Systems course group of Nanjing University; for non-commercial, on-campus study only.

## Lecture 24: File System API (1)

### 24.1 From Block Devices to Files

The previous lecture abstracted a storage device into "a randomly block-accessible sequence of bytes", with a startlingly small interface: read_block(id), write_block(id, data) — the remaining complexity is absorbed by the little "computer" inside the device (the FTL and friends). Why not let processes open the device file and manage those bytes themselves? Nothing stops you — open("/dev/mmcblk0p1", O_RDWR), then lseek wherever — but the moment two processes do this, the data structures on that disk are wrecked. We need a higher abstraction that manages the disk jointly for all processes: the file system.

The object handed to users is the file: a sequence of bytes plus some metadata, supporting read, write, lseek, ftruncate and friends. This is still virtualization — memory becomes the address space, the disk becomes files. The data-structure view also holds: if malloc, list and map can be built on RAM, nothing prevents building any abstract data type on a disk; only the access granularity changes from words to blocks. But to humans a pid is already a terrible abstraction; if files showed up as bare numbers (fids), the system would fall apart. Files need names, and names need organization — this lecture is about that "file system API for humans".

### 24.2 File Descriptors and read/write/lseek

open(path, flags, mode) returns a file descriptor fd — a small integer handle in the process, pointing at an entry of the kernel's open-file table, whose most important state is the offset (the current read/write position). read(fd, buf, n) moves up to n bytes from the offset and advances it; write likewise; at end-of-file read returns 0. lseek(fd, off, whence) moves the offset explicitly: SEEK_SET from the head, SEEK_CUR from the current position, SEEK_END from the tail — and lseek(fd, 0, SEEK_END) returns exactly the file size. ftruncate(fd, len) shrinks or extends the file to a given length.

```c
int fd = open("hello.txt", O_RDWR | O_CREAT, 0644);
off_t size = lseek(fd, 0, SEEK_END);   // offset jumps to end-of-file
write(fd, "!", 1);                     // append one byte at the end
```

The most common semantic trap: the offset belongs to the open-file-table entry, not to the file itself. After fork, parent and child share one entry — wherever one process has read, the other continues, which is essential for pipes and redirection; separate opens of the same file each get an independent offset. To keep concurrent appends from overwriting each other's fresh bytes, use O_APPEND: before each write the kernel atomically moves the offset to end-of-file. Together, these small rules are the complete read/write semantics of "file = seekable byte sequence".

### 24.3 The Directory Tree: How Files Are Organized

Manage files the way a library manages books: organize them into a hierarchical index (a directory tree). The principle behind this is locality of information — related files live in one directory, and a path is simply an address in this tree. Two special entries live inside every directory: "." refers to the directory itself and ".." to its parent; "hidden" dot-files do exist and are visible to the API — ls merely hides them by convention, which is the command-line tools' laziness, not the operating system's rule.

There is usually more than one storage device: every device, every partition is its own tree, and the OS must first put them "into the world". mount grafts a device's tree onto a directory — `mount -t iso9660 /dev/cdrom /mnt/cdrom` attaches a CD-ROM; util-linux's mount command reads the superblock, identifies the file system type, and finally invokes the mount syscall. Mounting an image file fs.img instead of a device? Create a loopback device — the driver translates "device reads and writes" into "file reads and writes". Windows hides the same machinery behind the `\??\` object namespace and drive letters like `C:\`, sparing users enormous complexity; where each directory lives on a Linux distribution is standardized by the Filesystem Hierarchy Standard (FHS) — macOS, a UNIX-blooded BSD system, does not follow Linux's FHS.

The tree itself gets its own CRUD API:

```c
int mkdirat(int dirfd, const char *pathname, mode_t mode);
int unlinkat(int fd, const char *path, int flag);
ssize_t getdents64(int fd, void *dirp, size_t count);
```

getdents64 reads directory entries in batches and is the foundation of directory traversal: ls, find, fzf and bash's `echo /etc/**/*` are all built on it, and the C library's glob() translates wildcard patterns into paths. Globbing is also one of the AI agent's "four skills" (Read, Write, Grep, Glob) — add Bash and almost all operations work can be done; in MiniLab M2 we rebuilt the whole process tree by walking /proc.

### 24.4 Links: inodes and Directory Entries

Inside the file system, every file has a number — the UNIX world calls it the inode number (visible via ls -i); a directory itself is a table of "name → inode" entries. Because names are separate from file bodies, one file can perfectly well be referenced by several directory entries: these are hard links. When a system carries libc-2.26.so and libc-2.27.so and also needs a "current libc", no second copy is required.

The rules of hard links: no linking directories (the tree would become a graph and traversal would break), no crossing file systems (inode numbers only mean something within one file system); consequently, the syscall that deletes a file is named unlink — it removes a directory entry and decrements the reference count; only when it reaches zero are the data blocks truly freed. Modern systems use the "almighty" unlinkat, which can also remove empty directories.

The soft (symbolic) link takes another road: it is itself a file whose content is "the path of another file" — referencing it makes the OS open that path instead. It has almost no limits: it crosses file systems and may point at directories, much like a "shortcut" — but shortcuts are more complicated than they look: what happens after the target is renamed, moved, or the drive letter changes are all corner cases — solving one problem brought in more problems. Symlinks can weave nearly arbitrary directory structures (including cycles) that the OS resolves correctly — the origin of all the "Symlink Game" stunts.

Nix takes this to the extreme: all versions of all packages are stored centrally under /nix/store (paths are determined by content hashes, fully reproducible), and symlinks weave a completely virtual environment — roll back anytime, build anywhere: `nix-shell -p python3 nodejs` yields an environment with Python and Node in one line. /nix/store only grows and symlinks provide the random reads — "random read + append-only write = any data structure" once again; this is exactly a persistent data structure. Compared with in-place package managers such as apt, Nix can return to any historical generation at any time.

The two kinds of links side by side:

| | Hard link | Soft (symbolic) link |
| --- | --- | --- |
| Essence | Several directory entries for one inode | A file whose content is another path |
| Across file systems | No | Yes |
| Linking directories | No | Yes |
| After the "original" is deleted | Data stays while links remain | Dangles once the target is gone |

### 24.5 File Metadata

A file is not just a byte sequence; it carries its own personality — metadata. One line of ls -l shows most of it:

```text
$ ls -l example.txt
-rw-r--r-- 1 alice staff 1024 Mar 10 12:34 example.txt
mode       links owner group size modified      name
```

- The first character is the type: d directory, l link, p pipe, c character device, b block device; then three groups of rwx permission bits (user, group, other) — 0o755 is rwxr-xr-x; the Links column counts hard links (a directory's count includes its own "." and the ".." of its subdirectories); then owner, group, size and modification time.
- Extended Attributes (xattr) attach an arbitrary key-value dictionary to every file — for example, macOS records the source URL of every downloaded file. It is "useful but unpopular": a later addition, not supported by every file system, with poor compatibility — cp needs --preserve=xattr to keep them.
- Access Control Lists (ACL) offer finer-grained access control than user/group/other, managed by setfacl and getfacl with formats like u:jyy:rw. For a "Feishu-doc"-style fine-grained sharing feature, ACL is the ready-made mechanism; even if you do not need it now, knowing that fine-grained access control is possible will help you prompt an AI with it when the time comes.

### 24.6 Takeaways

- A file = byte sequence + metadata; a directory = a mapping from names to files; the "objects + API" view now extends from processes to storage;
- The offset lives in the open-file-table entry: read/write advance it, lseek moves it, O_APPEND makes concurrent appends safe;
- mount stitches many trees into one world; getdents underlies directory traversal and globbing;
- Directory entries and inodes are separate; hard and symbolic links each have their limits — and Nix fakes an entire environment with them;
- Metadata (mode, xattr, ACL) gives the byte sequence a personality and leaves interfaces for future applications.

### 24.7 Reading

- OSTEP Chapter 37, Files and Directories;
- OSTEP Chapter 53, Intro Security, and Chapter 54, Authentication (not exam material);
- OSTEP Chapter 55, Access Control.
