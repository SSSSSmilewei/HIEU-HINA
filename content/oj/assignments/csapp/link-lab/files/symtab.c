/*
 * HIANA 迷你 readelf：亲手解析 ELF（站内判题版骨架）。
 *
 * sample.elf 是一个真实的可重定位目标文件（gcc -c 编译产物，带 .symtab）。
 * 判题驱动（test_symtab_hiana.c，只读）把它读进内存后调用下面的函数并打印标准输出。
 * 你要实现的只是「按偏移取字段」——结构体定义在只读的 elf_hiana.h 里，
 * 不许调用任何库（所有指针运算自己做），这六个函数就是第 7 章讲的：
 * ELF 头 → 节表 → .shstrtab / .symtab / .strtab 的完整索引链条。
 *
 * 注意：文件可能没有对齐要求，直接把 unsigned char* 强转到结构体指针在小端
 * x86-64 上可用，但更稳妥的做法是逐字段读（本题两种写法都能过）。
 */
#include "elf_hiana.h"

/* 节表一共有多少项？ */
int elf_num_sections(const unsigned char *elf) {
  /* TODO: 读 ELF 头的 e_shnum */
  return 0;
}

/* 第 i 个节表项（i 从 0 数）。返回指针指向它在文件中的位置。 */
const Elf64_Shdr *elf_section(const unsigned char *elf, int i) {
  /* TODO: e_shoff + i * e_shentsize */
  return 0;
}

/* 第 i 节的名字（在 .shstrtab 里的字符串）。返回指向文件缓冲区内部的指针。 */
const char *elf_section_name(const unsigned char *elf, int i) {
  /* TODO: 先取节表项的 sh_name；.shstrtab 的位置看 ELF 头的 e_shstrndx */
  return 0;
}

/* .symtab 里有多少个符号？没有符号表返回 0。 */
int elf_num_symbols(const unsigned char *elf) {
  /* TODO: 在节表里找类型为符号表的节（sh_type == 2），sh_size / sh_entsize */
  return 0;
}

/* .symtab 里第 i 个符号（i 从 0 数）。 */
const Elf64_Sym *elf_symbol(const unsigned char *elf, int i) {
  /* TODO: 符号表节的 sh_offset + i * sh_entsize */
  return 0;
}

/* 第 i 个符号的名字（在 .strtab 里：符号表节的 sh_link 指向它的字符串表节）。 */
const char *elf_symbol_name(const unsigned char *elf, int i) {
  /* TODO: st_name + 由 .symtab 的 sh_link 找到 .strtab */
  return 0;
}
