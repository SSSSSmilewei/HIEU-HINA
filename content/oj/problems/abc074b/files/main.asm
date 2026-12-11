; NASM x86-64 Linux；系统调用读入示例（rax=0 read, rax=1 write, rax=60 exit）：
; section .bss
; buf: resb 65536
; section .text
; global _start
; _start:
;     mov rax, 0
;     mov rdi, 0
;     mov rsi, buf
;     mov rdx, 65536
;     syscall
;     ; 在这里写代码
;     mov rax, 60
;     xor rdi, rdi
;     syscall
section .text
global _start
_start:
    mov rax, 60
    xor rdi, rdi
    syscall
