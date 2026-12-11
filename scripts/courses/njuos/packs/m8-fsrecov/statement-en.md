## Background

We all know removable storage is not to be trusted. Yet FAT-family file systems are everywhere — cameras, EFI partitions, small devices — and a FAT "quick format" only resets the file allocation table (FAT) and the root directory cluster: **data clusters and sub-directory entries stay on the disk**, so the data can in principle be rescued. This problem is adapted from MiniLab M8 of Nanjing University's Operating Systems course (Spring 2026): build the filesystem-recovery tool `fsrecov`.

The official lab reads a quick-formatted FAT32 image file; the in-house judged version delivers the relevant regions of that image as a hexadecimal dump on standard input (the judging text channel cannot carry binaries). Layout fields, directory entries, and the recovery rules match the official lab exactly.

## Task

Read a sparse hexadecimal dump from standard input (format below), recover the BMP images in it, and for every **complete** recovered file print one line `<sha1> <filename>` (the sha1 checksum of the file content, **computed by invoking the system's `sha1sum` command** — the sandbox has `/usr/bin/sha1sum`; writing the recovered file to the current directory and then `fork` + `execve` is the original approach of the official lab). Print lines sorted by filename ascending.

Recovery rules (identical to the official lab; fully pinned down for the in-house images):

1. **Dump format**: each line reads `00000000: eb 58 90 ...` — an 8-digit lowercase hex offset, a colon, then 16 space-separated two-digit hex bytes. The dump consists of **contiguous segments** only: the boot sector (512 bytes at offset 0) and a number of **complete data clusters** (4096 bytes each); bytes absent from the dump are unknown and must not be relied upon.
2. **Parse the boot sector (BPB)**: bytes per sector (offset 11, u16 LE), sectors per cluster (13, u8), reserved sectors (14, u16 LE), number of FATs (16, u8), sectors per FAT (36, u32 LE). The data region starts at (reserved + nfats × fat_sectors) × bytes_per_sector; cluster k (k ≥ 2) lives at data_start + (k − 2) × cluster_bytes.
3. **Scan directory entries**: inspect every fully known 32-byte window aligned to 32-byte boundaries inside the data region, treating it as a FAT directory entry: only regular-file entries with attribute byte (offset 11) exactly `0x20` are considered (skip directories `0x10`, long file names `0x0F`, volume labels `0x08`, and deleted entries whose first byte is `0xE5`); all 11 bytes of the 8.3 short name must be from `[A-Z0-9]` and space (with extension exactly `BMP`); the file size sits at offset 28 (u32 LE) and the first cluster = u16 LE at offset 26, OR-ed with the u16 LE at offset 20 shifted left by 16.
4. **Validate and recover**: the first cluster must start with `BM`, and the u32 LE size field at byte 2 of the BMP header must **equal** the entry size; the file spans ceil(size ÷ cluster_bytes) **consecutive** clusters, all of which must be present in the dump. Concatenating those bytes recovers the file; entries failing validation (overwritten or fragmented data) are skipped — "recover as much as you can" is the official stance.

## Input

A sparse hexadecimal dump (16 bytes per line, offsets starting at 0 within each segment; at most 1 MB in total).

## Output

Lines of `<40-hex-digit sha1> <filename like IMG001.BMP>`, sorted by filename ascending; one line per recovered file.

## Examples

A minimal example (boot sector omitted): if a directory cluster holds an entry `ALPHA  BMP` with size 3126 and first cluster 5, and the bytes at cluster 5's offset in the dump start with `BM` with the u32 at byte 2 equal to 3126, write out 3126 bytes starting at cluster 5, run `sha1sum`, and print:

```text
1ea6a5085c68db325da27eb6bf049cbcebf6513d ALPHA.BMP
```

## Notes

- All files in this problem use 8.3 short names (the in-house images involve no long-file-name entry stitching); real-world filenames are longer and require assembling LFN entries.
- In the in-house images every surviving directory entry points to intact, contiguous data; the real lab's repeated create/delete cycles fragment files, hence "recover as much as you can".
- A parser that turns the dump back into a sparse byte store (per-segment arrays plus binary search) is the foundation of the whole problem; the `fork` + `pipe` + `execve` combination was already practiced in MiniLab M3.

## Constraints

- Images are created with `mkfs.fat -F 32 -S 512 -s 8`: 4096-byte clusters, 32 + 2×128 reserved sectors before the data region.
- Dump at most 1 MB; each recovered file at most 100 KB; time limit 4000 ms, memory limit 256 MB.
