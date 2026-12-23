> This lab guide was compiled and adapted into prose by the HIANA Association from the official MiniLab M8 page of Yanyan Jiang's Spring 2026 course (jyywiki.cn, CC BY-NC 4.0) and the recorded Bilibili lectures; the official page states the requirements, and this page adds background explanations and notes on the in-site judged version — it is not an official transcript. The lab assignments belong to the Operating Systems course group of Nanjing University; for non-commercial, on-campus study only.

## [M8] File-System Recovery, fsrecov (In-Site Judged)

We all know removable storage is not to be trusted, and most of us long ago moved precious data to the cloud. That does not make the FAT family "obsolete": on small devices it is compact and simple (the EFI partition is mandated to be FAT), and camera SD cards still use exFAT today; when files are mostly large and writes infrequent, FAT performs fine. This lab uses a real data-recovery scenario to make you actually read a file system's on-disk format — the weightiest hands-on of the "persistence" thread. Five parts: background, the official requirements, the in-site judged version, the official judge and local workflow, and the AIGC policy.

### 1.1 Background: What Does Formatting Actually Delete

The secret of FAT's "quick format" is one sentence in data-structure language. Take a binary tree in memory; to "completely destroy" it, all you need is:

```c
root->left = root->right = NULL;
```

The rest of the structure becomes unreachable — a perfect "memory leak"; resetting the allocator's state then marks every disk block allocatable again, and the disk is "brand new". That is exactly why formatting a 1TB disk takes a blink: a FAT32 quick format **resets only the FAT (file allocation table) and the root directory** — it zeroes every "where is the file's next cluster" pointer — while **not touching a single byte in the data clusters**. In principle, the data can be rescued.

This cuts both ways. The bright side is salvation: accidentally delete a day's photos, and recovery software pulls you back from the edge — the file system's designers left you "the grace of not killing". The dark side is danger: a formatted SD card or a factory-reset phone can become blackmail material; hence "file shredding" (overwrite blocks with random bytes, then delete) — and today SSDs and file-system-level encryption have greatly lowered such risks. Either way, the premise is the same: **you understand the data structure on the disk**.

One more piece of tool knowledge you will need: sha1sum computes a one-way "fingerprint" of a byte sequence — it compares two files for equality without transferring them, and beyond integrity checks it enables deduplication (the "instant upload" in messaging apps is exactly this). Handing recovered files to sha1sum for a fingerprint is this lab's output convention.

One engineering intuition on the side: since adopting git and the habit of pushing on time, the loss of important data stays minimal — the moment a git push succeeds always feels safe. Data is precious to everyone.

### 1.2 Overview of the Official Requirements

The official lab asks for a command-line tool fsrecov: given a quick-formatted FAT32 image, recover the BMP pictures inside. The official test images are created like this (your basis for hard-coding the parsing parameters):

```bash
cat /dev/zero | head -c $(( 1024 * 1024 * 64 )) > fs.img
mkfs.fat -v -F 32 -S 512 -s 8 fs.img
```

`-S 512` is 512 bytes per sector, `-s 8` is 8 sectors per cluster (4096 bytes). The officials mount the image, repeatedly copy real pictures (24-bit BMPs created with PIL) in and out of a DCIM directory, unmount, then quick-format once more with the same command — that mangled fs.img is what your fsrecov gets.

**Output format** (the Online Judge parses line by line): for every complete recovered file (BMP header + all data), invoke the system `sha1sum` and print one line — the 40-hex-digit sha1, some spaces, then the filename; both the checksum and the name must be right:

```text
d60e7d3d2b47d19418af5b0ba52406b86ec6ef83  0M15CwG1yP32UPCp.bmp
```

**Grading** has three tiers: recovering over 10% of the filenames passes all easy tests; over 50% of filenames passes one hard test; over 75% of filenames and 50% of the picture data passes all hard tests. The image is at most 128 MiB with a 10-second limit; print and flush each picture as you recover it (output produced before a timeout still counts), and you may fork multiple processes to recover in parallel (the judge is serial; use all the cores).

Before you start, sketch FAT32's disk layout on paper (against the Microsoft FAT Specification and the fat32.h in the framework):

| Region | Contents | After quick format |
| --- | --- | --- |
| Boot sector (BPB) | bytes per sector, sectors per cluster, reserved sectors, number of FATs, sectors per FAT | preserved as-is |
| FAT tables × 2 | one entry per cluster, chaining "where the next cluster is" | zeroed entirely |
| Root directory cluster | 32-byte directory entries (short name, attributes, size, first cluster) | zeroed |
| Data area (from cluster 2) | subdirectory entries, file contents | **survives as-is** |

For BMP files you only need three fields: the two-byte `BM` magic at the head, the offset where pixel data begins, and the image's width and height. In a 32-byte directory entry: the 8.3 short name takes 11 bytes (8 name + 3 extension), the attribute byte sits at offset 11, the first cluster at offset 26 (low 16 bits) and offset 20 (high 16 bits), and the file size at offset 28.

The official page hands you the solution sketch: the FAT header survives (the two formats used identical parameters), the FAT tables are zeroed, the data area is nearly untouched. What remains is "classification": scan every cluster in the data area and label it a directory cluster (full of "BMP" strings), a BMP-header cluster (starting with "BM"), bitmap-data cluster, or free. From directory clusters, parse directory entries to obtain filenames, sizes, and first cluster IDs (entries spanning clusters may be abandoned — but the program must not crash); if the first cluster is a BMP header, recover the file under the "contiguous clusters" assumption. To go further, model "which block plausibly follows which" as a probability problem on a graph — differences and pixel continuity are heuristics. This is not a machine-learning problem: hand-coded features suffice; the point is robust code that survives misclassification without crashing.

### 1.3 The In-Site Judged Version: Doing the Lab in the Workbench

M8 ships with an in-site judging package: open the "[M8] File System Recovery fsrecov (In-Site Judge)" item in the course catalog to reach the workbench — one problem, fsrecov, editing fsrecov.c.

The only difference from the official lab is the data channel: **the official one reads an image file; the in-site one reads a sparse hexadecimal dump from standard input**. The judging text channel cannot carry a binary image, so the in-site version presents the boot sector and a number of complete data clusters (4096 bytes each) as `offset: bytes` hex lines; bytes absent from the dump are unknown. Volume parameters, directory-entry structure, and recovery conventions are all identical to the official — 8.3 short-name entries (attribute byte 0x20, extension BMP), BMP header validation (first two bytes `BM`, size field matching the entry), contiguous-cluster concatenation, computing checksums via sha1sum, everything.

Restoring the dump into a "sparse byte array" (store segments + binary search) is the foundation of the whole problem; the fork + pipe + execve dance to call sha1sum you already practiced in M3. The judging environment matches the official judge (an Ubuntu container + gcc, single-file compile, /usr/bin/sha1sum available). Three levels of hints; time limit 4000 ms, memory limit 256 MB; "Submit" runs every case (including hidden ones); expected outputs were generated by running the reference solution in the judging environment and are compared byte for byte. The in-site images are far smaller than the official 128 MiB (dumps stay under 1 MB, each file under 100 KB), so the in-site version tests correctness of the parsing and the algorithm, while recovery throughput is left to the official version.

### 1.4 The Official Judge and Working Locally

To do the original lab on the official judge: same flow as M1 (clone the repo, `git pull origin M8`, `make submit` inside the lab directory; the TOKEN arrives by campus email). M8 has no early soft deadline (it falls after the final, no bonus). The judge collects only what is in os-workbench/.git — no lab report needed.

Reproducing the official scenario locally needs no judge: install mkfs.fat and mtools (or use root mounts), build your own images, format them yourself, and recover — the whole "chain of evidence" lives on your machine:

```bash
# build an image, copy BMPs, delete some, then quick-format
mkfs.fat -F 32 -S 512 -s 8 fs.img
mcopy -i fs.img picture.bmp ::DCIM/picture.bmp
mdel -i fs.img ::DCIM/picture.bmp
mkfs.fat -F 32 -S 512 -s 8 fs.img   # the "accident"
```

The officials also provide a reference image (the real test pictures come from the same WikiArt dataset); mounting the unformatted copy yields the ground-truth sha1s to check your recoveries one by one. The best debugging method is visualization: dump the recovered pictures into a directory and inspect them by eye — a wrongly recovered picture "looks broken" immediately, far faster than hunting hex bytes. In building the in-site judged version, the HIANA Association verified mkfs.fat 4.2's behavior on a real machine: after formatting, the BPB boot sector is unchanged, the FAT tables are zeroed, the root directory cluster is zeroed, but the DCIM subdirectory clusters and BMP data clusters survive intact — we re-verified on our own machine the premise the official scenario stands on.

### 1.5 AIGC Policy and Hints

The AIGC policy matches the official one: the red line for this lab is "only ask real-time questions and generate individual API call examples". What the course wants you to experience is **parsing a data structure from its specification, with AI's help** — the first 512 bytes of the Microsoft FAT Specification are the best exercise; read the manual alongside the reference code (readfat, demoed in class) and copy fat32.h out by hand, and you gain first-hand command over the system.

Hints: get the "cluster number → offset" arithmetic right first (data-area start = (reserved sectors + number of FATs × sectors per FAT) × bytes per sector; cluster k sits at data-area start + (k−2) × cluster bytes) — one wrong constant and everything after it is wrong; keep only printable ASCII in recovered filenames before printing, or the judge's utf-8 decoding may fail; print and fflush(stdout) as soon as each file is recovered; and misclassification is fine, crashing is not — validate every suspicious field before declaring a cluster a BMP header. Data recovery is itself the deepest footnote to "a file system is a data structure on disk" — and the reason this course puts persistence last.