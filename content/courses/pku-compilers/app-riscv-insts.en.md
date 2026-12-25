> This page is an English translation of the official Chinese documentation of PKU Compilers Practice (pku-minic/online-doc, doc v2.0.0, © MaxXing, CC BY-NC-SA 4.0), machine-assisted and spot-checked by the HINA Association. It is an unofficial translation; in case of any discrepancy the Chinese original—shown above each paragraph or via the language toggle—is authoritative. Both are provided for internal, non-commercial study within our school only and must not be redistributed. Original: pku-minic.github.io/online-doc.

# RISC-V Instruction Quick Reference

> **Note:** This section only provides brief definitions of the RISC-V instructions that you may use in compiler practice. If you need to learn various details of the RISC-V ISA in detail, please refer to [RISC-V specification](https://github.com/riscv/riscv-isa-manual/releases/download/Ratified-IMAFDQC/riscv-spec-20191213.pdf).

## Register Overview

| Register    | ABI Name  | Description                | Saved by    |
| -         | -         | -                   | -         |
| `x0`      | `zero`    | Always 0              | N/A       |
| `x1`      | `ra`      | Return address            | Caller    |
| `x2`      | `sp`      | Stack pointer              | Callee  |
| `x3`      | `gp`      | Global pointer            | N/A       |
| `x4`      | `tp`      | Thread pointer            | N/A       |
| `x5`      | `t0`      | Temporary/alternate link register | Caller    |
| `x6-7`    | `t1-2`    | Temporary register          | Caller    |
| `x8`      | `s0`/`fp` | Saved register/frame pointer   | Callee  |
| `x9`      | `s1`      | Saved register          | Callee  |
| `x10-11`  | `a0-1`    | Function argument/return value     | Caller    |
| `x12-17`  | `a2-7`    | Function argument            | Caller    |
| `x18-27`  | `s2-11`   | Saved register          | Callee  |
| `x28-31`  | `t3-6`    | Temporary register          | Caller    |

## Instruction Notation

In the instruction descriptions that follow, you may see the following notation:

* `imm12`: 12-bit signed immediate, with a range of $[-2048, 2047]$. When performing operations with 32-bit data, `imm12` will be sign-extended to 32-bit.
* `imm`: 32-bit signed immediate.
* `rs`: Source register.
* `rd`: Destination register.
* `label`: A label in assembly, for example `main:`.

## Instruction Overview

### Control Transfer Instructions

#### beqz/bnez

* **Category:** pseudo-instruction.
* **Assembly format:** `beqz/bnez rs, label`.
* **Behavior:** If the value of register `rs` is equal to (`beqz`) or not equal to (`bnez`) 0, then branch to target `label`.

#### j

* **Category:** pseudo-instruction.
* **Assembly format:** `j label`.
* **Behavior:** Unconditionally branch to target `label`.

#### call/ret

* **Category:** pseudo-instruction.
* **Assembly format:** `call label`, `ret`.
* **Behavior:** The `call` instruction stores the address of the next instruction into register `ra` and unconditionally branches to target `label`. The `ret` instruction unconditionally branches to the address saved in register `ra`.

### Memory Access Instructions

#### lw

* **Category:** Instruction.
* **Assembly format:** `lw rd, imm12(rs)`.
* **Behavior:** Compute the result of adding the value of register `rs` and `imm12` as the memory access address, read 32-bit data from memory, and store it into register `rd`.

#### sw

* **Category:** Instruction.
* **Assembly format:** `sw rs2, imm12(rs1)`.
* **Behavior:** Compute the result of adding the value of register `rs1` and `imm12` as the memory access address, and store the value of register `rs2` (32-bit) into memory.

### Arithmetic

#### add/addi

* **Category:** Instruction.
* **Assembly format:** `add rd, rs1, rs2`, `addi rd, rs1, imm12`.
* **Behavior:** Compute the sum of register `rs1` and register `rs2` (`add`) or `imm12` (`addi`), and store it into register `rd`.

#### sub

* **Category:** Instruction.
* **Assembly format:** `sub rd, rs1, rs2`.
* **Behavior:** Compute the value of the `rs1` register minus the `rs2` register, and store it in the `rd` register.

#### slt/sgt

* **Category:** `slt` is an instruction, `sgt` is a pseudo-instruction.
* **Assembly format:** `slt/sgt rd, rs1, rs2`.
* **Behavior:** Determine whether the `rs1` register is less than (`slt`) or greater than (`sgt`) the `rs2` register; if the condition holds, write 1 to the `rd` register; otherwise, write 0.

#### seqz/snez

* **Category:** Pseudo-instruction.
* **Assembly format:** `seqz/snez rd, rs`.
* **Behavior:** Determine whether the `rs` register is equal to (`seqz`) or not equal to (`snez`) 0; if the condition holds, write 1 to the `rd` register; otherwise, write 0.

#### xor/xori

* **Category:** Instruction.
* **Assembly format:** `xor rd, rs1, rs2`, `xori rd, rs1, imm12`.
* **Behavior:** Compute the bitwise XOR of the `rs1` register and the `rs2` register (`xor`) or `imm12` (`xori`), and store it in the `rd` register.

#### or/ori

* **Category:** Instruction.
* **Assembly format:** `or rd, rs1, rs2`, `ori rd, rs1, imm12`.
* **Behavior:** Compute the bitwise OR of register `rs1` and register `rs2` (`or`) or `imm12` (`ori`), and store the value into register `rd`.

#### and/andi

* **Category:** Instruction.
* **Assembly format:** `and rd, rs1, rs2`, `andi rd, rs1, imm12`.
* **Behavior:** Compute the bitwise AND of register `rs1` and register `rs2` (`and`) or `imm12` (`andi`), and store the value into register `rd`.

#### sll/srl/sra

* **Category:** Instruction.
* **Assembly format:** `sll/srl/sra rd, rs1, rs2`.
* **Behavior:** Perform a logical left shift (`sll`), logical right shift (`srl`), or arithmetic right shift (`sra`) on register `rs1`, with the number of bits shifted being the value of register `rs2`, and store the result into register `rd`.

#### mul/div/rem

* **Category:** Instruction.
* **Assembly format:** `mul/div/rem rd, rs1, rs2`.
* **Behavior:** Compute the value of multiplying (`mul`), dividing (`div`), or taking the remainder (`rem`) of register `rs1` and register `rs2`, and store it into register `rd`.

### Load and Move Category

#### li

* **Category:** pseudo-instruction.
* **Assembly format:** `li rd, imm`.
* **Behavior:** Load immediate `imm` into register `rd`.

#### la

* **Category:** pseudo-instruction.
* **Assembly format:** `la rd, label`.
* **Behavior:** Load the absolute address of label `label` into register `rd`.

#### mv

* **Category:** pseudo-instruction.
* **Assembly format:** `mv rd, rs`.
* **Behavior:** Copy the value of register `rs` into register `rd`.
