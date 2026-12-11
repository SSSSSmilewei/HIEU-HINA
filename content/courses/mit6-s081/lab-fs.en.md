> This page was written by the HINA Association based on the official MIT 6.1810 Fall 2024 lab handouts (pdos.csail.mit.edu/6.828/2024/labs/) for bilingual on-campus teaching; the lab content is copyrighted by the MIT course staff and is for on-campus, non-commercial learning use only.

## Lab 8: File System — Large Files and Symbolic Links

This lab adds two features to the xv6 file system: first "large files"—a doubly-indirect block for the inode, lifting the per-file ceiling from 268 blocks to 65,803; second "symbolic links" (soft links)—a new symlink system call that references another file by path, plus open logic that follows links level by level. Both changes live at the disk-format and metadata layer, touching kernel/fs.h and kernel/fs.c—the file system itself—the closest you get to persistent data in the whole course. This lab is not auto-graded on this site; you need to run the real xv6 kernel under QEMU locally.

### Lab Goal and Background

Large files: an xv6 inode addresses data with 12 direct block numbers plus 1 singly-indirect block number (which stores 256 more), capping files at 12+256=268 blocks (1024 bytes each, about 268KB). This lab frees one direct slot for a doubly-indirect block number: the doubly-indirect block stores 256 addresses of singly-indirect blocks, each of which stores 256 data-block addresses. The ceiling becomes 11+256+256×256=65,803 blocks. Mind the constraint: the on-disk inode's size must not change—you trade a direct block for the doubly-indirect slot. This branch also raises the file system's total block count FSSIZE to 200,000 (kernel/param.h); mkfs prints a one-line metadata summary when building the image, and you should be able to read it.

Symbolic links: a soft link references its target by path name, and the kernel resolves that path when the link is opened; hard links can only point at inodes on the same disk, cannot refer to directories, and are bound to one specific inode—whereas a soft link refers to "whatever currently sits at that name", even if nothing does. Only open needs to follow soft links in this lab; other system calls such as link and unlink operate on the link itself. The course credits the symlink exercise to the staff of UW's CSEP551 (Fall 2019).

Before touching code, separate the two layers of inode: the on-disk struct dinode (kernel/fs.h) is the persistent truth, while the runtime struct inode (kernel/file.h) is merely an in-memory copy in the kernel's inode cache; iupdate() writes back with a memmove of the whole addrs array by size, and ialloc/mkfs lay out the disk according to the macros in fs.h. Changing one constant therefore drags three places along—the on-disk layout (mkfs and dinode), the in-memory copy (inode), and the code on both the read and write ends—and they must always agree. That is the hidden constraint this lab trips people on most.

### Prerequisites

Read the material before touching code; site lecture notes map to the official textbook as follows:

- Read Chapter 8, "File System" (site book-10, Lecture 13) in full; study Sections 8.1–8.3 and the inode layer especially closely—Figure 8.3 diagrams the standard inode addressing.
- Source: kernel/fs.h (struct dinode, NDIRECT, NINDIRECT, MAXFILE, addrs[]), kernel/fs.c (bmap, itrunc, balloc, bfree, ialloc, iupdate), kernel/file.h (struct inode, whose addrs[] must match dinode), kernel/stat.h (file types T_DIR/T_FILE...), kernel/fcntl.h (O_ flags), kernel/sysfile.c (sys_open, the namei family), kernel/param.h (FSSIZE), mkfs/mkfs.c (builds the file-system image).
- user/bigfile.c and user/symlinktest.c (tests shipped with this branch).

### Preparation

The official course packs all nine labs as nine branches of one repository; this lab uses the fs branch:

```bash
git fetch
git checkout fs
make clean
make qemu
```

While building, notice this mkfs/mkfs line in the make output—it says the image has 70 metadata blocks and 199,930 data blocks, 200,000 in all:

```text
nmeta 70 (boot, super, log blocks 30 inode blocks 13, bitmap blocks 25) blocks 199930 total 200000
```

Two image disciplines: make qemu rebuilds fs.img every time (the old image is backed up as fs.img.bk), while make qemu-fs reuses the existing image; if you corrupt the file system (say, an experimental kernel scribbles on disk), delete fs.img from the host and run make to get a clean image—do not try to repair it inside xv6. Start with make grade and read the list.

### Task Breakdown

#### Subtask 1: Large files — a doubly-indirect block for the inode

The changes concentrate on inode addressing; files involved:

- kernel/fs.h: NDIRECT goes from 12 to 11, add constants for the doubly-indirect level, and MAXFILE becomes 11+NINDIRECT+NINDIRECT*NINDIRECT; struct dinode's addrs[] becomes NDIRECT+2 long (11 direct, the 12th singly-indirect, the 13th doubly-indirect)—the array's total length is unchanged, so the on-disk inode size is unchanged.
- kernel/file.h: struct inode's addrs[] changes in lockstep with dinode; the two element counts must agree.
- bmap() in kernel/fs.c: handle the logical block number bn in three ranges—bn<11 takes a direct block; bn<11+256 takes the singly-indirect path; above that, the doubly-indirect path: subtract 267 from bn to get the double-indirect offset, divide by 256 for the outer index and take the remainder for the inner index; allocate the doubly-indirect block and each singly-indirect block lazily with balloc, as the existing code does for data blocks. Remember that inside bmap, bn is a logical block number within the file, while addrs[] and bread() use disk block numbers—do not mix them.
- itrunc() in kernel/fs.c: when truncating, free the direct blocks, the singly-indirect block and everything it points to, the doubly-indirect block and every singly-indirect block under it plus all their data blocks; skip pointers that were never allocated (0); brelse every block you bread.

bigfile currently ends at 268 blocks complaining that the file is too small; after the change it must fill 65,803 blocks:

```text
$ bigfile
wrote 65803 blocks
done; ok
$ usertests -q
...
ALL TESTS PASSED
```

Acceptance: bigfile prints wrote 65803 blocks and done; ok (the course warns this takes at least a minute and a half—do not kill it midway); usertests -q fully green (usertests is also slower in this lab because FSSIZE grew—that is expected).

#### Subtask 2: Symbolic links — symlink and a following open

Implement the symlink(target, path) system call and open's following logic:

- The usual four-piece system-call plumbing: a fresh SYS_symlink number in kernel/syscall.h, the table and prototypes in kernel/syscall.c, entry("symlink"); in user/usys.pl, the prototype in user/user.h; write an empty sys_symlink in kernel/sysfile.c first.
- Add the file type T_SYMLINK to kernel/stat.h.
- Add the O_NOFOLLOW flag to kernel/fcntl.h (a bit that does not overlap O_RDONLY/O_WRONLY/O_RDWR/O_CREATE/O_TRUNC, for example 0x800); with it user/symlinktest.c compiles—remember to add it to the Makefile.
- sys_symlink(): create an inode of type T_SYMLINK (follow the existing create()/ialloc patterns), and write the target path into the inode's data blocks (a path fits in one block with room to spare; no fancy layout needed); the target need not exist for the call to succeed; return 0 or -1.
- sys_open(): after resolving the path, if it hit a T_SYMLINK inode and O_NOFOLLOW is absent, read the target path and follow recursively until landing on a non-link file; if depth 10 is reached and everything is still links, treat it as a cycle and return an error; if the ultimate target does not exist, open fails. With O_NOFOLLOW, open the link itself. All other system calls (link, unlink, ...) never follow—they operate on the link file itself.
- Mind inode-lock discipline inside the follow loop: namei returns a locked inode; before recursing, either finish with it and release, or idup it and release—never call namei again while holding a lock, or you deadlock.

Acceptance (after adding symlinktest to the Makefile):

```text
$ symlinktest
Start: test symlinks
test symlinks: ok
Start: test concurrent symlinks
test concurrent symlinks: ok
$ usertests -q
...
ALL TESTS PASSED
```

symlinktest's concurrent case has many processes creating and opening links simultaneously, aimed squarely at your locking discipline. Symlinks to directories are out of scope for this lab.

### Grading and Submission

The grading script grade-lab-fs checks the following in order (point details are up to Gradescope; for MIT students the final grade is the online one):

| Test | What it checks |
| --- | --- |
| bigfile | a single file fills 65,803 blocks |
| symlinktest | creating links, following, O_NOFOLLOW, cycle detection, and concurrency all ok |
| usertests -q | regression: no other file-system path broke |
| time.txt | one integer: hours spent |

The submission flow matches the official one: commit your changes (git add the specific files, never add -A), write time.txt, then:

```bash
make grade      # full local self-check until every test is OK
git commit -am "my solution for lab fs"
make zipball    # produces lab.zip (MIT students upload to Gradescope)
```

Association members do not submit to Gradescope; just keep the full make grade output. The official challenge: support triply-indirect blocks.

### Common Pitfalls and Debugging Tips

- Changing fs.h but not file.h (or vice versa): struct inode and struct dinode disagree on the addrs[] element count—at best a compile error, at worst silent misalignment; always change both together.
- Not rebuilding the image after changing NDIRECT: mkfs builds the image using NDIRECT, so an old fs.img no longer matches the new kernel; make clean or delete fs.img and start over.
- bmap not checking bn's upper bound first: out-of-range indexing drags kernel memory in and wrecks things; bn >= MAXFILE must return 0 as an error.
- Off-by-one in the doubly-indirect math: the double-indirect range starts only after 11+256=267; outer index divides by 256, inner takes the remainder—hand-verify with small numbers before firing bigfile, because a wrong bigfile costs a ninety-second rerun.
- itrunc missing frees: after truncation the bitmap blocks never come back, and a few runs "fill" the disk; skip never-allocated (0) indirect pointers.
- Forgetting brelse after bread: the buffer cache refcnt leaks, nobody can get that buffer again, and the system wedges.
- O_NOFOLLOW colliding with an existing flag bit: open's mode bits get misread and you see poltergeists like "O_NOFOLLOW creating files"; list the existing values before choosing a bit.
- No depth cap on following: a symlink pointing at itself recurses forever until the kernel stack overflows and panics; the suggested threshold is 10.
- open creating a file when the followed target does not exist: the semantics demand failure—an open without O_CREATE failing to find the target is a failure, and the O_CREATE case deserves a deliberate decision too.
- Holding an inode lock across recursive namei calls: the concurrency test deadlocks on the spot; the rule is "finish and release, or idup then release".
- Ignoring writei's return value when storing the target path: the path is at most MAXPATH, one block is plenty—but check the return instead of assuming success.
- Making link/unlink follow soft links too: the course explicitly says they do not follow—they operate on the link itself; following them trips the concurrency test.
- fs.img.bk confusion: make qemu rebuilds every time and make qemu-fs is the one that reuses; when "changes don't take effect", first figure out which image you are running.
- bigfile being slow is by design (65,803 rounds of bread/bwrite), and usertests is slower in this lab too; do not mistake slow for hung, and do not kill it midway and leave the image half rebuilt—let it finish.
- iupdate memmoves the addrs array by its full size: if the two arrays disagree in length, the write-back silently overruns into neighboring fields of the same dinode such as type and size, with symptoms far away (other files mysteriously corrupt)—start your search here.
- Testing only the read path: the course notes bmap is called both when reading and when writing a file, and the write path equally depends on it to allocate new blocks; itrunc bugs usually surface only after 65,803 blocks are written.
- After opening the link itself with O_NOFOLLOW, read should return the target path string stored in its data block; do not implement "open the link" as "open the target"—the two open semantics of a symlink must stay separate.
